Amazon DynamoDB – SmartBank

1. Project Overview

Amazon DynamoDB is used as the NoSQL database service in the SmartBank application.

It stores customer details, account information, banking transactions, fraud alerts and idempotency records.

2. AWS Configuration

- AWS Service: Amazon DynamoDB
- AWS Region: ap-south-1 (Mumbai)
- Database Type: NoSQL
- Integration: AWS Lambda

3. DynamoDB Tables

SmartBank uses the following DynamoDB tables:

Table Name| Purpose
customer| Stores customer information and Cognito identity mapping
accounts| Stores customer account details and available balances
transaction| Stores banking transaction records
fraudalerts| Stores fraud detection alerts
idempotrncy| Stores idempotency records to prevent duplicate transactions

4. Customer Table

Table Name: "customer"

Purpose:

- Stores customer information.
- Maintains customer identity mapping.
- Connects Cognito users with banking customer IDs.

Global Secondary Index:

- Index Name: "cognito-index"
- Partition Key: "cognito_sub"

Example customer mapping:

Customer ID| Customer
CUST001| Rahul
CUST002| Priya

5. Accounts Table

Table Name: "accounts"

Purpose:

- Stores customer account information.
- Maintains account balances.
- Supports account balance retrieval.
- Supports balance validation before transactions.

Global Secondary Index:

- Index Name: "customer-id-index"
- Partition Key: "Customer_id"

Example account:

- Customer ID: CUST001
- Account ID: ACC001
- Currency: INR

6. Transaction Table

Table Name: "transaction"

Purpose:

- Stores banking transaction records.
- Maintains transaction history.
- Records transaction processing results.

Key Configuration:

- Partition Key: "account_id"
- Sort Key: "transaction_sort_key"

7. Fraud Alerts Table

Table Name: "fraudalerts"

Purpose:

- Stores suspicious transaction alerts.
- Maintains fraud detection information.
- Records transactions flagged for review.

Partition Key:

- "alert_id"

8. Idempotency Table

Table Name: "idempotrncy"

Purpose:

- Prevents duplicate transaction processing.
- Stores idempotency keys.
- Helps ensure that repeated requests are not processed as new transactions.

Partition Key:

- "idempotency_key"

9. Lambda Integration

DynamoDB is integrated with AWS Lambda functions.

Main Lambda functions:

1. "banking-function" – Customer-related processing.
2. "banking-account-balance" – Retrieves account balance.
3. "banking-fraud-detection" – Processes transactions and fraud detection.

The Lambda functions access DynamoDB using their assigned IAM execution roles.

10. Transaction Processing

The banking transaction workflow uses DynamoDB to:

1. Retrieve the customer account.
2. Check the available account balance.
3. Validate the transaction request.
4. Perform fraud detection.
5. Update account balance when approved.
6. Store transaction records.
7. Store fraud alerts when applicable.
8. Store idempotency records.

DynamoDB TransactWriteItems is used to support atomic database writes across the relevant tables.

11. Security

- IAM-based database access.
- Lambda execution roles.
- Controlled access to DynamoDB tables.
- Atomic transaction writes using TransactWriteItems.

12. AWS Services Used

- Amazon DynamoDB – Database storage.
- AWS Lambda – Backend processing.
- Amazon Cognito – Customer authentication.
- Amazon API Gateway – API communication.
- Amazon S3 – Frontend hosting.

13. Conclusion

Amazon DynamoDB provides scalable NoSQL storage for SmartBank. It supports customer management, account balance tracking, transaction history, fraud alerts and duplicate transaction prevention.

Project: Cloud-Based Smart Banking & Real-Time Financial Fraud Detection System

AWS Region: ap-south-1 (Mumbai)
