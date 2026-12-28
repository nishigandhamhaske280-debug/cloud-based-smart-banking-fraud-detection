Amazon API Gateway – SmartBank

1. Overview

Amazon API Gateway connects the SmartBank frontend with AWS Lambda functions and provides secure HTTP endpoints for banking operations.

2. API Configuration

- API Name: Banking-Fraud-Detection-API
- API Type: HTTP API
- API ID: v9im1ireg6
- AWS Region: ap-south-1 (Mumbai)
- Deployment Stage: prod
- Protocol: HTTPS

3. API Invoke URL

https://v9im1ireg6.execute-api.ap-south-1.amazonaws.com/prod/site

4. Lambda Integrations

The API Gateway integrates with the following Lambda functions:

1. banking-function – Customer authentication and customer-related processing.
2. banking-account-balance – Retrieves customer account balance.
3. banking-fraud-detection – Processes transactions and performs fraud detection.
4. smart-banking-frountend-host – Hosts and serves the frontend website.

5. Configured API Routes

HTTP Method| Route| Purpose
POST| /authenticate| Customer authentication
GET| /account/balance| Retrieve account balance
POST| /transaction| Process banking transactions
GET| /site| Serve frontend website
ANY| /site/{proxy+}| Handle frontend subpaths and resources

Note: Verify the deployed route-to-Lambda integration mapping in API Gateway.

6. Authentication and Authorization

Amazon Cognito is integrated with API Gateway for customer authentication.

- User Pool: Banking-Customer-Pool
- App Client: Banking-Web-Client
- Authorizer: Banking-Cognito-Authorizer
- Authentication: OAuth 2.0 Authorization Code Grant with PKCE
- Token-based authorization for protected endpoints.

7. API Gateway Configuration Steps

1. Open AWS Management Console.
2. Navigate to Amazon API Gateway.
3. Open Banking-Fraud-Detection-API.
4. Configure HTTP API routes.
5. Create Lambda integrations.
6. Connect the appropriate Lambda function to each route.
7. Configure Cognito authorization for protected routes.
8. Configure the deployment stage as prod.
9. Deploy API changes.
10. Copy the Invoke URL.
11. Configure the frontend API base URL.
12. Test the banking endpoints.

8. Request Processing Flow

1. Customer opens the SmartBank website.
2. Customer authenticates through Amazon Cognito.
3. Frontend sends requests to API Gateway.
4. API Gateway forwards requests to the integrated Lambda functions.
5. Lambda functions interact with DynamoDB.
6. The API returns responses to the frontend.
7. Customer views account balance and transaction results.

9. Security

- HTTPS-based API communication.
- Amazon Cognito authentication.
- API Gateway authorizer.
- IAM execution roles for Lambda functions.
- DynamoDB access controlled through IAM permissions.

10. Technologies Used

- Amazon API Gateway (HTTP API)
- AWS Lambda
- Amazon Cognito
- Amazon DynamoDB
- Amazon S3
- Python 3.12

11. Deployment Information

AWS Region: ap-south-1

Deployment Stage: prod

API Type: HTTP API

Project: Cloud-Based Smart Banking & Real-Time Financial Fraud Detection System

12. Conclusion

Amazon API Gateway acts as the communication layer between the SmartBank frontend and backend Lambda functions. It enables customer authentication, account balance retrieval, transaction processing and frontend delivery through HTTP endpoints.
