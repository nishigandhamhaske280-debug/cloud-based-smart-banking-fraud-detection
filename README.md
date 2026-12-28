🏦 Cloud-Based Smart Banking & Real-Time Financial Fraud Detection System

A cloud-based smart banking application built using AWS services to provide customer authentication, account balance management, secure transaction processing and real-time fraud detection.

---

📌 1. Project Overview

SmartBank is a cloud-based banking demonstration project designed to demonstrate how AWS cloud services can be integrated to build a secure and scalable banking application.

The application allows customers to:

- Log in securely using Amazon Cognito.
- Access their banking account.
- View their account balance.
- Perform banking transactions.
- Validate available account balance.
- Detect suspicious transactions.
- Prevent duplicate transaction processing.
- Store transaction history and fraud alerts.

The project demonstrates serverless architecture using AWS Lambda, API Gateway, DynamoDB, Cognito and S3.

---

🎯 2. Project Objectives

- Develop a cloud-based banking application.
- Implement secure customer authentication.
- Provide real-time account balance retrieval.
- Process transactions with balance validation.
- Implement basic fraud detection logic.
- Prevent duplicate transaction requests.
- Store banking data securely using DynamoDB.
- Use serverless AWS services for backend processing.

---

☁️ 3. AWS Architecture

The project uses an AWS serverless architecture.

Architecture Flow

                 CUSTOMER
                     |
                     v
              SMARTBANK WEBSITE
                     |
                Amazon S3
                     |
                     v
              Amazon Cognito
              Customer Login
                     |
                     v
              API GATEWAY
                     |
          -----------------------
          |          |          |
          v          v          v
       Customer   Account    Transaction
       Lambda     Balance     Lambda
                  Lambda         |
          |          |           |
          -----------|-----------
                     |
                     v
              Amazon DynamoDB
                     |
          -----------------------
          |          |          |
       Accounts  Transactions  Fraud Alerts
                     |
                     v
              API Response
                     |
                     v
               CUSTOMER

---

🛠️ 4. Technologies Used

Technology| Purpose
AWS Lambda| Serverless backend processing
Amazon API Gateway| API management and routing
Amazon Cognito| Customer authentication
Amazon DynamoDB| NoSQL database
Amazon S3| Frontend hosting
AWS IAM| Access and permission management
Python 3.12| Backend programming
HTML| Frontend structure
CSS| Frontend styling
JavaScript| Frontend functionality
GitHub| Source code and documentation management

---

🔐 5. Amazon Cognito – Authentication

Amazon Cognito manages customer authentication and identity.

Configuration:

- User Pool: Banking-Customer-Pool
- App Client: Banking-Web-Client
- Sign-in: Email
- Email verification: Enabled
- MFA: Configured
- OAuth 2.0 Authorization Code Grant
- PKCE: S256
- Scopes: openid, email

Customer Authentication

1. Customer opens the website.
2. Customer selects Login.
3. Cognito handles authentication.
4. Customer receives authentication tokens after successful login.
5. The application uses the authenticated identity to retrieve customer information.

---

⚡ 6. AWS Lambda – Backend Functions

AWS Lambda executes the backend business logic without managing servers.

Main Lambda Functions

Lambda Function| Responsibility
banking-function| Customer authentication and customer lookup
banking-account-balance| Retrieves customer account balance
banking-fraud-detection| Transaction processing and fraud detection
smart-banking-frountend-host| Serves the frontend website

Account Balance Function

The banking-account-balance Lambda:

- Retrieves customer account information.
- Identifies the associated account.
- Fetches the available balance.
- Returns account details to the frontend.

Transaction and Fraud Detection Function

The banking-fraud-detection Lambda:

- Validates transaction requests.
- Checks available account balance.
- Rejects insufficient-balance transactions.
- Performs fraud detection checks.
- Processes approved transactions.
- Records transaction information.
- Creates fraud alerts when applicable.
- Uses idempotency to prevent duplicate processing.

DynamoDB TransactWriteItems supports atomic database writes for transaction processing.

---

🌐 7. Amazon API Gateway

API Gateway connects the frontend with backend Lambda functions.

API Configuration

- API Name: Banking-Fraud-Detection-API
- API Type: HTTP API
- API ID: v9im1ireg6
- Region: ap-south-1 (Mumbai)
- Stage: prod

Invoke URL

https://v9im1ireg6.execute-api.ap-south-1.amazonaws.com/prod

API Routes

Method| Route| Purpose
POST| /authenticate| Customer authentication
GET| /account/balance| Retrieve account balance
POST| /transaction| Process banking transactions
GET| /site| Serve frontend
ANY| /site/{proxy+}| Handle frontend subpaths

API Gateway integrates with Lambda functions and uses the configured Cognito authorizer for protected endpoints.

---

🗄️ 8. Amazon DynamoDB – Database

Amazon DynamoDB stores the application's banking information.

Database Tables

Table| Purpose
customer| Customer information
accounts| Account information and balances
transaction| Banking transaction records
fraudalerts| Fraud detection alerts
idempotrncy| Duplicate transaction prevention

Global Secondary Indexes

Customer Table

- Index: cognito-index
- Partition Key: cognito_sub

Accounts Table

- Index: customer-id-index
- Partition Key: Customer_id

Primary Key Configuration

Table| Partition Key| Sort Key
transaction| account_id| transaction_sort_key
fraudalerts| alert_id| Not configured
idempotrncy| idempotency_key| Not configured

The remaining primary keys should be verified against the actual DynamoDB table definitions.

---

🛡️ 9. AWS IAM – Security and Permissions

AWS IAM controls access to AWS resources.

The project uses IAM execution roles for Lambda functions.

Known roles:

- banking-fraud-detection-role-kly09tnz
- smart-banking-frountend-host-role-hqt28bur

Required Permissions

Depending on the Lambda function:

- dynamodb:GetItem
- dynamodb:Query
- dynamodb:TransactWriteItems
- s3:ListBucket
- s3:GetObject

Permissions are assigned according to the resources each function needs.

---

🔍 10. Fraud Detection Features

SmartBank implements basic transaction risk checks.

Features include:

- High transaction amount detection.
- Available balance validation.
- Transaction approval or rejection.
- Suspicious transaction flagging.
- Fraud alert storage.
- Duplicate request prevention.

The fraud detection component is designed as a demonstration of basic transaction monitoring, not a production-grade banking fraud engine.

---

🔄 11. Transaction Processing Workflow

1. Customer logs into SmartBank.
2. Customer enters transaction details.
3. Frontend sends the transaction request to API Gateway.
4. API Gateway invokes the transaction Lambda.
5. Lambda validates the transaction request.
6. Available account balance is checked.
7. Fraud detection rules are evaluated.
8. Approved transactions update the account balance.
9. Transaction records and idempotency information are stored.
10. Fraud alerts are recorded when required.
11. The result is returned to the frontend.

---

📂 12. GitHub Repository Structure

SmartBank/
│
├── README.md
│
├── API-Gateway/
│   └── README.md
│
├── Cognito/
│   └── README.md
│
├── DynamoDB/
│   └── README.md
│
├── IAM/
│   ├── README.md
│   └── policies/
│       ├── banking-account-balance-policy.json
│       ├── banking-fraud-detection-policy.json
│       ├── banking-customer-auth-policy.json
│       └── frontend-host-policy.json
│
├── Lambda/
│   ├── banking-function/
│   ├── banking-account-balance/
│   ├── banking-fraud-detection/
│   └── smart-banking-frountend-host/
│
└── Frontend/
    ├── index.html
    ├── style.css
    ├── script.js
    └── config.js

Repository structure represents the planned organization. Add the source files to these folders as they are collected and verified from AWS.

---

🚀 13. Deployment Information

AWS Region

Asia Pacific (Mumbai): ap-south-1

Deployment Services

1. Backend functions deployed using AWS Lambda.
2. APIs configured using Amazon API Gateway.
3. Customer authentication configured using Amazon Cognito.
4. Database tables created using Amazon DynamoDB.
5. Frontend hosted using Amazon S3.

API Endpoint

https://v9im1ireg6.execute-api.ap-south-1.amazonaws.com/prod

---

🔒 14. Security Considerations

- Cognito-based customer authentication.
- Token-based authorization for protected APIs.
- IAM roles for AWS resource access.
- HTTPS API communication.
- Restricted database permissions.
- No hardcoded AWS credentials.
- Sensitive configuration values must not be published in GitHub.

---

📈 15. Future Enhancements

- Advanced machine-learning-based fraud detection.
- Improved transaction monitoring.
- Customer transaction history dashboard.
- Email and SMS transaction notifications.
- Enhanced security monitoring.
- Additional banking features.

---

👨‍💻 16. Project Information

Project Name: Cloud-Based Smart Banking & Real-Time Financial Fraud Detection System

Project Category: Cloud Computing | Serverless Architecture | Financial Technology

Cloud Platform: Amazon Web Services (AWS)

Programming Language: Python

Database: Amazon DynamoDB

Source Code Management: GitHub

---

📝 17. Conclusion

SmartBank demonstrates how AWS cloud services can be integrated to develop a serverless banking application with customer authentication, account balance management, transaction processing and basic fraud detection.

The project provides practical experience with cloud computing, serverless architecture, database integration, API development and cloud security.

Built using AWS Cloud Services.#   c l o u d - b a s e d - s m a r t - b a n k i n g - f r a u d - d e t e c t i o n  
 