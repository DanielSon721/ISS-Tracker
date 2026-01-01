import urllib.request
import json
import boto3
from datetime import datetime

# Config
ROLE_ARN = "arn:aws:iam::007528838759:role/s3_uploader"
BUCKET_NAME = "locationofiss"

def lambda_handler(event, context):
    # 1. Fetch ISS JSON
    with urllib.request.urlopen(
    "http://api.open-notify.org/iss-now.json",
    timeout=5
    ) as r:
        data = json.load(r)

    # 2. Assume role in Account B
    sts_client = boto3.client("sts")
    assumed_role = sts_client.assume_role(
        RoleArn=ROLE_ARN,
        RoleSessionName="LambdaToS3Session"
    )

    credentials = assumed_role["Credentials"]

    # 3. Create S3 client using assumed role credentials
    s3_client = boto3.client(
        "s3",
        aws_access_key_id=credentials["AccessKeyId"],
        aws_secret_access_key=credentials["SecretAccessKey"],
        aws_session_token=credentials["SessionToken"]
    )

    # 4. Generate filename
    timestamp = datetime.utcnow().strftime("%Y-%m-%dT%H-%M-%SZ")
    s3_key = f"iss-location-{timestamp}.json"

    # 5. Upload to S3
    s3_client.put_object(
        Bucket=BUCKET_NAME,
        Key=s3_key,
        Body=json.dumps(data),
        ContentType="application/json"
    )

    return {
        "status": "success",
        "s3_key": s3_key
    }
