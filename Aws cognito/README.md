Amazon Cognito – SmartBank

1. Project Overview

Amazon Cognito is used in the SmartBank application to provide secure customer authentication, identity management and access control.

It allows customers to securely log in to their banking accounts.

2. AWS Cognito Configuration

Configuration| Details
Service| Amazon Cognito
User Pool| Banking-Customer-Pool
App Client| Banking-Web-Client
AWS Region| ap-south-1 (Mumbai)
Sign-in Method| Email
Email Verification| Enabled
MFA| Configured
Client Type| Public Browser Client
Client Secret| Not configured
OAuth Flow| Authorization Code Grant
PKCE| S256
Scopes| openid, email

3. User Pool

User Pool Name: "Banking-Customer-Pool"

The User Pool manages customer registration, login, email verification and authentication.

Features:

- Email-based customer sign-in.
- Email verification.
- Multi-Factor Authentication (MFA).
- Secure customer identity management.

4. App Client Configuration

App Client Name: "Banking-Web-Client"

Configuration:

- Public browser application.
- No client secret.
- OAuth 2.0 Authorization Code Grant.
- PKCE with S256.
- OpenID Connect scope.
- Email scope.

5. Authentication Workflow

1. Customer opens the SmartBank frontend.
2. Customer selects the Login option.
3. Frontend redirects the customer to the Cognito login page.
4. Customer enters registered email and password.
5. Cognito verifies the customer credentials.
6. Email verification and MFA are handled according to the configured settings.
7. Cognito authenticates the customer.
8. Authorization code is returned to the frontend.
9. Frontend exchanges the authorization code using PKCE.
10. Authentication tokens are used for authorized API requests.

6. API Gateway Integration

Amazon Cognito is integrated with Amazon API Gateway.

Configuration:

- API Name: Banking-Fraud-Detection-API
- Authorizer: Banking-Cognito-Authorizer
- Authorization: Cognito-based token authorization.

The authorizer validates customer access tokens on protected API routes.

7. Customer Identity Mapping

SmartBank uses the Cognito "sub" attribute as the unique customer identifier.

The customer information is stored in the DynamoDB "customer" table.

A Global Secondary Index (GSI) named "cognito-index" is used with "cognito_sub" as its key.

Example customer records:

Customer ID| Customer Name
CUST001| Rahul
CUST002| Priya

This mapping connects authenticated Cognito users with their banking customer records.

8. Frontend Integration

The frontend integrates with Cognito through its configuration file.

Required configuration:

- Cognito Domain
- App Client ID
- Redirect URI
- OAuth Authorization Code Flow
- PKCE S256

The deployed SmartBank frontend uses the configured Cognito redirect URI.

9. Security Features

- Secure customer authentication.
- Email verification.
- Multi-Factor Authentication.
- OAuth 2.0 Authorization Code Grant.
- PKCE protection.
- Token-based API authorization.
- Public browser client without a client secret.

10. AWS Services Integrated

- Amazon Cognito – Customer authentication.
- Amazon API Gateway – API authorization.
- AWS Lambda – Backend processing.
- Amazon DynamoDB – Customer information storage.
- Amazon S3 – Frontend hosting.

11. Conclusion

Amazon Cognito provides secure customer authentication for the SmartBank application. Its integration with API Gateway and DynamoDB enables authenticated customers to access their banking services securely.

Project: Cloud-Based Smart Banking & Real-Time Financial Fraud Detection System

AWS Region: ap-south-1 (Mumbai)