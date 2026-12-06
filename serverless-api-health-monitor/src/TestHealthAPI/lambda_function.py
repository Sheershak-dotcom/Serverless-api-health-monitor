
import json
import time

def lambda_handler(event, context):
    params = event.get("queryStringParameters") or {}
    mode = params.get("mode", "healthy")

    if mode == "slow":
        time.sleep(3)
        status_code = 200
        message = "Service responding slowly"

    elif mode == "failed":
        status_code = 500
        message = "Internal server error"

    else:
        status_code = 200
        message = "Service operating normally"

    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps({
            "service": "TestHealthAPI",
            "mode": mode,
            "message": message
        })
    }
