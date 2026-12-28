import boto3
import json
from boto3.dynamodb.conditions import Key

dynamodb = boto3.resource("dynamodb", region_name="ap-south-1")
accounts_table = dynamodb.Table("accounts")


def get_account_balance(customer_id):
    result = accounts_table.query(
        IndexName="customer-id-index",
        KeyConditionExpression=Key("Customer_id").eq(customer_id)
    )

    items = result.get("Items", [])

    if not items:
        return {
            "success": False,
            "message": "Account not found",
            "customer_id": customer_id
        }

    account = items[0]

    return {
        "success": True,
        "customer_id": customer_id,
        "account_id": account.get("account_id"),
        "balance": account.get("balance"),
        "currency": account.get("currency", "INR")
    }


def lambda_handler(event, context):

    customer_id = event.get("customer_id")

    if not customer_id:
        query_params = event.get("queryStringParameters") or {}
        customer_id = query_params.get("customer_id")

    if not customer_id:
        return {
            "statusCode": 400,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "success": False,
                "message": "Customer ID is required"
            })
        }

    result = get_account_balance(customer_id)

    return {
        "statusCode": 200 if result["success"] else 404,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(result, default=str)
    }