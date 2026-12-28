import boto3
import base64
import mimetypes
from urllib.parse import unquote

s3 = boto3.client("s3")

BUCKET_NAME = "smart-banking-frountend-2026"

def lambda_handler(event, context):

    path = event.get("rawPath", "/")
    stage = event.get("requestContext", {}).get("stage", "")

    print("RAW PATH:", path)
    print("STAGE:", stage)

    # Remove stage prefix if present
    if stage and path.startswith("/" + stage + "/"):
        path = path[len("/" + stage):]
    elif stage and path == "/" + stage:
        path = "/"

    # Find S3 file key
    if path in ["/site", "/site/"]:
        key = "index.html"
    elif path.startswith("/site/"):
        key = unquote(path[len("/site/"):])
    else:
        print("INVALID PATH:", path)
        return {
            "statusCode": 404,
            "headers": {"Content-Type": "text/plain"},
            "body": "Invalid website path: " + path
        }

    print("S3 KEY BEING REQUESTED:", key)

    try:
        response = s3.get_object(
            Bucket=BUCKET_NAME,
            Key=key
        )

        content = response["Body"].read()

        content_type, _ = mimetypes.guess_type(key)

        if content_type is None:
            content_type = "application/octet-stream"

        return {
            "statusCode": 200,
            "headers": {
                "Content-Type": content_type,
                "Cache-Control": "no-cache"
            },
            "body": base64.b64encode(content).decode("utf-8"),
            "isBase64Encoded": True
        }

    except Exception as e:
        print("S3 ERROR:", str(e))
        print("FAILED KEY:", key)

        return {
            "statusCode": 404,
            "headers": {"Content-Type": "text/plain"},
            "body": "File not found: " + key
        }