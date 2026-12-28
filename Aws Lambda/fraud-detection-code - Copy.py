import json
import os
import uuid
import boto3

from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone
from boto3.dynamodb.types import TypeSerializer
from botocore.exceptions import ClientError


# ---------------- CONFIGURATION ----------------

REGION = os.environ.get("AWS_REGION", "ap-south-1")

ACCOUNT_TABLE = os.environ.get("ACCOUNT_TABLE", "accounts")
TRANSACTION_TABLE = os.environ.get("TRANSACTION_TABLE", "transaction")
FRAUD_ALERTS_TABLE = os.environ.get("FRAUD_ALERTS_TABLE", "fraudalerts")
IDEMPOTENCY_TABLE = os.environ.get("IDEMPOTENCY_TABLE", "idempotrncy")

dynamodb = boto3.resource("dynamodb", region_name=REGION)
client = boto3.client("dynamodb", region_name=REGION)

accounts = dynamodb.Table(ACCOUNT_TABLE)
transactions = dynamodb.Table(TRANSACTION_TABLE)
fraud_alerts = dynamodb.Table(FRAUD_ALERTS_TABLE)
idempotency = dynamodb.Table(IDEMPOTENCY_TABLE)

serializer = TypeSerializer()


# ---------------- RESPONSE ----------------

def response(code, body):
    return {
        "statusCode": code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type,Authorization",
            "Access-Control-Allow-Methods": "OPTIONS,POST"
        },
        "body": json.dumps(body, default=str)
    }


# ---------------- MAIN FUNCTION ----------------

def lambda_handler(event, context):

    try:
        print("RECEIVED EVENT:", json.dumps(event, default=str))

        # OPTIONS REQUEST

        if event.get("httpMethod") == "OPTIONS":
            return response(200, {"success": True})

        # REQUEST BODY

        if "body" in event:
            body = event["body"]

            if isinstance(body, str):
                data = json.loads(body)
            elif isinstance(body, dict):
                data = body
            else:
                return response(400, {
                    "success": False,
                    "message": "Invalid request body"
                })
        else:
            data = event

        # INPUT

        account_id = data.get("account_id")
        customer_id = data.get("customer_id")
        transaction_id = data.get("transaction_id")
        idempotency_key = data.get("idempotency_key")

        transaction_type = str(
            data.get("transaction_type", "UPI")
        ).upper()

        location = str(data.get("location", "Unknown"))

        try:
            amount = Decimal(str(data.get("amount", "0")))
        except (InvalidOperation, TypeError):
            return response(400, {
                "success": False,
                "message": "Invalid transaction amount"
            })

        if not all([
            account_id,
            customer_id,
            transaction_id,
            idempotency_key
        ]):
            return response(400, {
                "success": False,
                "message": "Missing required fields"
            })

        if not amount.is_finite() or amount <= 0:
            return response(400, {
                "success": False,
                "message": "Amount must be greater than zero"
            })

        if transaction_type not in ["UPI", "NEFT", "IMPS", "RTGS"]:
            return response(400, {
                "success": False,
                "message": "Invalid transaction type"
            })

        # IDEMPOTENCY CHECK
        # Actual DynamoDB key: idempotrncy_key

        print("CHECKING IDEMPOTENCY")

        existing_request = idempotency.get_item(
            Key={
                "idempotrncy_key": idempotency_key
            },
            ConsistentRead=True
        ).get("Item")

        if existing_request:
            return response(200, {
                "success": True,
                "message": "Duplicate request. Already processed.",
                "transaction_id": existing_request.get("transaction_id"),
                "status": existing_request.get("status")
            })

        # ACCOUNT VALIDATION

        print("CHECKING ACCOUNT:", account_id)

        account_result = accounts.get_item(
            Key={
                "account_id": account_id
            },
            ConsistentRead=True
        )

        account = account_result.get("Item")

        if not account:
            return response(404, {
                "success": False,
                "message": "Account not found"
            })

        if account.get("Customer_id") != customer_id:
            return response(403, {
                "success": False,
                "message": "Customer does not own this account"
            })

        if account.get("status") != "ACTIVE":
            return response(400, {
                "success": False,
                "message": "Account is not active"
            })

        balance = Decimal(str(account.get("balance", "0")))

        if balance < amount:
            return response(400, {
                "success": False,
                "message": "Insufficient balance",
                "available_balance": str(balance),
                "requested_amount": str(amount)
            })

        # FRAUD DETECTION

        fraud_detected = False
        fraud_reason = []

        if amount >= Decimal("50000"):
            fraud_detected = True
            fraud_reason.append("High transaction amount")

        allowed_locations = [
            "pune",
            "mumbai",
            "jalna",
            "chhatrapati sambhajinagar",
            "sambhajinagar"
        ]

        if location.lower() not in allowed_locations:
            fraud_detected = True
            fraud_reason.append("Unusual transaction location")

        status = (
            "FLAGGED_FOR_REVIEW"
            if fraud_detected
            else "APPROVED"
        )

        # TRANSACTION DATA

        now = datetime.now(timezone.utc).isoformat()
        sort_key = now + "#" + transaction_id

        transaction_item = {
            "account_id": account_id,
            "transaction_sort_key": sort_key,
            "transaction_id": transaction_id,
            "customer_id": customer_id,
            "amount": amount,
            "transaction_type": transaction_type,
            "location": location,
            "status": status,
            "fraud_detected": fraud_detected,
            "created_at": now
        }

        # ATOMIC DATABASE WRITE

        transaction_items = [
            {
                "Update": {
                    "TableName": ACCOUNT_TABLE,
                    "Key": {
                        "account_id": serializer.serialize(account_id)
                    },
                    "UpdateExpression": "SET balance = balance - :amount",
                    "ConditionExpression": (
                        "balance >= :amount "
                        "AND Customer_id = :customer "
                        "AND #status = :active"
                    ),
                    "ExpressionAttributeNames": {
                        "#status": "status"
                    },
                    "ExpressionAttributeValues": {
                        ":amount": serializer.serialize(amount),
                        ":customer": serializer.serialize(customer_id),
                        ":active": serializer.serialize("ACTIVE")
                    }
                }
            },
            {
                "Put": {
                    "TableName": TRANSACTION_TABLE,
                    "Item": {
                        k: serializer.serialize(v)
                        for k, v in transaction_item.items()
                    },
                    "ConditionExpression": (
                        "attribute_not_exists(account_id) "
                        "AND attribute_not_exists(transaction_sort_key)"
                    )
                }
            },
            {
                "Put": {
                    "TableName": IDEMPOTENCY_TABLE,
                    "Item": {
                        "idempotrncy_key": serializer.serialize(idempotency_key),
                        "transaction_id": serializer.serialize(transaction_id),
                        "status": serializer.serialize(status),
                        "created_at": serializer.serialize(now)
                    },
                    "ConditionExpression": (
                        "attribute_not_exists(idempotrncy_key)"
                    )
                }
            }
        ]

        # FRAUD ALERT

        alert_id = None

        if fraud_detected:

            alert_id = "ALERT-" + str(uuid.uuid4())

            alert_item = {
                "alert_id": alert_id,
                "account_id": account_id,
                "customer_id": customer_id,
                "transaction_id": transaction_id,
                "amount": amount,
                "location": location,
                "reason": ", ".join(fraud_reason),
                "status": "OPEN",
                "created_at": now
            }

            transaction_items.append({
                "Put": {
                    "TableName": FRAUD_ALERTS_TABLE,
                    "Item": {
                        k: serializer.serialize(v)
                        for k, v in alert_item.items()
                    }
                }
            })

        # EXECUTE DATABASE TRANSACTION

        print("EXECUTING DATABASE TRANSACTION")

        client.transact_write_items(
            TransactItems=transaction_items
        )

        # SUCCESS RESPONSE

        return response(200, {
            "success": True,
            "message": "Transaction processed successfully",
            "account_id": account_id,
            "customer_id": customer_id,
            "transaction_id": transaction_id,
            "transaction_amount": str(amount),
            "transaction_type": transaction_type,
            "transaction_status": status,
            "fraud_detected": fraud_detected,
            "fraud_reason": fraud_reason,
            "alert_id": alert_id,
            "remaining_balance": str(balance - amount)
        })

    except ClientError as e:

        error_code = e.response.get("Error", {}).get("Code")
        error_message = e.response.get("Error", {}).get("Message")

        print("DYNAMODB ERROR:", error_code, error_message)

        if error_code == "ConditionalCheckFailedException":
            return response(400, {
                "success": False,
                "message": "Transaction condition failed"
            })

        if error_code == "TransactionCanceledException":

            print(
                "CANCELLATION REASONS:",
                e.response.get("CancellationReasons")
            )

            return response(400, {
                "success": False,
                "message": "Transaction cancelled",
                "error_code": error_code
            })

        return response(500, {
            "success": False,
            "message": "Database operation failed",
            "error_code": error_code,
            "error_details": error_message
        })

    except Exception as e:

        print("UNEXPECTED ERROR:", str(e))

        return response(500, {
            "success": False,
            "message": "Internal server error",
            "error_details": str(e)
        })
    