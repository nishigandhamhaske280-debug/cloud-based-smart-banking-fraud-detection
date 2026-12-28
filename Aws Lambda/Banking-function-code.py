import json
import os
import boto3
import logging

# Logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# DynamoDB connection
dynamodb = boto3.resource("dynamodb")

CUSTOMER_TABLE = os.environ.get(
    "CUSTOMER_TABLE", "customer"
)

CUSTOMER_INDEX = os.environ.get(
    "CUSTOMER_INDEX", "cognito-index"
)

table = dynamodb.Table(CUSTOMER_TABLE)


def create_response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }


def lambda_handler(event, context):

    try:
        # Read Cognito claims validated by API Gateway
        claims = (
            event.get("requestContext", {})
            .get("authorizer", {})
            .get("jwt", {})
            .get("claims", {})
        )

        cognito_sub = claims.get("sub")

        # Authentication check
        if not cognito_sub:
            return create_response(401, {
                "success": False,
                "message": "Authentication required"
            })

        # Find customer using Cognito GSI
        result = table.query(
            IndexName=CUSTOMER_INDEX,

            KeyConditionExpression="#key = :value",

            ExpressionAttributeNames={
                "#key": "cognito_sub-index"
            },

            ExpressionAttributeValues={
                ":value": cognito_sub
            },

            Limit=2
        )

        customers = result.get("Items", [])

        # Customer not found
        if not customers:
            return create_response(404, {
                "success": False,
                "message": "Customer record not found"
            })

        # Duplicate mapping check
        if len(customers) > 1:
            logger.error("Duplicate customer mapping")

            return create_response(500, {
                "success": False,
                "message": "Duplicate customer mapping"
            })

        customer = customers[0]

        # Check customer status
        if customer.get("status") != "ACTIVE":
            return create_response(403, {
                "success": False,
                "message": "Customer account is inactive"
            })

        # Successful response
        return create_response(200, {
            "success": True,
            "message": "Customer authenticated successfully",
            "customer_id": customer.get("customer_id"),
            "customer_name": customer.get("customer_name"),
            "status": customer.get("status")
        })

    except Exception:
        logger.exception("Customer authentication failed")

        return create_response(500, {
            "success": False,
            "message": "Internal server error"
        })