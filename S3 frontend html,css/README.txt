SMARTBANK FRONTEND - SETUP GUIDE

Files:
- index.html
- style.css
- config.js
- script.js

IMPORTANT:
This is a static frontend starter. Before uploading, edit config.js and replace all PASTE_... values.

1) API Gateway
API_BASE_URL = your API Gateway Invoke URL only, for example:
https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com/prod
Do not append /transaction or /account/balance if those are already route paths.
If your API has no stage segment, use the URL exactly as shown in API Gateway.

2) Cognito
COGNITO_DOMAIN = your Cognito Hosted UI domain, for example:
https://your-domain.auth.ap-south-1.amazoncognito.com
COGNITO_CLIENT_ID = App client ID for Banking-Web-Client
COGNITO_REDIRECT_URI = exact website URL where index.html opens, including trailing slash if used.

3) Cognito App client settings
- Public client; no client secret.
- Authorization code grant enabled.
- PKCE S256 supported.
- Allowed OAuth scopes: openid and email.
- Callback URL must exactly match COGNITO_REDIRECT_URI.
- Sign-out URL must exactly match COGNITO_REDIRECT_URI.
- Cognito domain must be configured.

4) API Gateway
Routes expected:
GET /account/balance
POST /transaction
Both should be attached to the correct Lambda integrations.
JWT authorizer should accept the Cognito User Pool issuer and the app client ID as audience.
The API must allow the Authorization and Content-Type headers in CORS.
The frontend sends: Authorization: Bearer <Cognito ID token> (preferred for the existing API authorizer setup).

5) Balance API note
This frontend sends account_id as a query parameter:
GET /account/balance?customer_id=CUST001
If your balance Lambda expects a different query parameter or request shape, update loadBalance() in script.js accordingly.

6) Transaction API
Sends JSON:
{
  "account_id": "CUST001",
  "transaction_id": "unique value",
  "idempotency_key": "unique value",
  "amount": 60000,
  "location": "Pune",
  "transaction_type": "UPI"
}
This matches the transaction Lambda input described in the project setup.

7) Upload to S3
Upload all four files to the bucket root (not inside another folder).
Enable Static website hosting and set index document to index.html.
For a quick student demo, S3 website hosting requires public read access to website files and an appropriate bucket policy. For a safer deployment, use CloudFront with Origin Access Control instead of making the bucket public.
Use HTTPS hosting for Cognito OAuth callbacks (CloudFront is recommended). The S3 website endpoint is HTTP and may not be accepted as a secure OAuth callback in every setup.

No AWS access keys, secret keys, or Cognito client secret belong in frontend files.
