
import json
import os
import time
import uuid
import csv
import io
import boto3
import urllib.request
import urllib.error

from datetime import datetime, timezone
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")
s3 = boto3.client("s3")

health_table = dynamodb.Table(os.environ["HEALTH_TABLE"])
incident_table = dynamodb.Table(os.environ["INCIDENT_TABLE"])

bucket = os.environ["REPORT_BUCKET"]
test_url = os.environ["TEST_API_URL"]
threshold = int(os.environ["LATENCY_THRESHOLD_MS"])


def response(status, data):
    return {
        "statusCode": status,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(
            data,
            default=lambda x: float(x)
            if isinstance(x, Decimal) else str(x)
        )
    }


# Read all records, including paginated results
def read_records(table):
    result = table.scan()
    items = result.get("Items", [])

    while "LastEvaluatedKey" in result:
        result = table.scan(
            ExclusiveStartKey=result["LastEvaluatedKey"]
        )
        items.extend(result.get("Items", []))

    return sorted(
        items,
        key=lambda x: x.get("timestamp", ""),
        reverse=True
    )


# Perform API health check
def check_health(mode):

    timestamp = datetime.now(timezone.utc).isoformat()
    url = test_url + "?mode=" + mode

    start = time.perf_counter()
    http_status = 0
    error = ""

    try:
        with urllib.request.urlopen(
            url, timeout=5
        ) as result:
            http_status = result.status

    except urllib.error.HTTPError as e:
        http_status = e.code
        error = str(e.reason)

    except Exception as e:
        error = str(e)

    latency = round(
        (time.perf_counter() - start) * 1000
    )

    if http_status != 200:
        health_status = "FAILED"
        reason = error or "Unexpected HTTP status"

    elif latency > threshold:
        health_status = "FAILED"
        reason = "High response latency"

    else:
        health_status = "HEALTHY"
        reason = "Normal operation"

    record = {
        "endpoint_id": "test-api",
        "timestamp": timestamp,
        "mode": mode,
        "http_status": http_status,
        "latency_ms": latency,
        "health_status": health_status,
        "reason": reason
    }

    health_table.put_item(Item=record)

    # Create incident when a failure occurs
    if health_status == "FAILED":

        incident = {
            "incident_id": str(uuid.uuid4()),
            "endpoint_id": "test-api",
            "timestamp": timestamp,
            "mode": mode,
            "http_status": http_status,
            "latency_ms": latency,
            "severity": "HIGH" if http_status != 200
                        else "MEDIUM",
            "reason": reason
        }

        incident_table.put_item(Item=incident)
        record["incident_id"] = incident["incident_id"]

    return response(200, record)


# Generate CSV report and upload to S3
def generate_report():

    records = read_records(health_table)

    output = io.StringIO()

    fields = [
        "endpoint_id",
        "timestamp",
        "mode",
        "http_status",
        "latency_ms",
        "health_status",
        "reason"
    ]

    writer = csv.DictWriter(
        output,
        fieldnames=fields,
        extrasaction="ignore"
    )

    writer.writeheader()
    writer.writerows(records)

    filename = datetime.now(timezone.utc).strftime(
        "%Y%m%d-%H%M%S-%f"
    )

    key = f"reports/health-report-{filename}.csv"

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=output.getvalue().encode("utf-8"),
        ContentType="text/csv"
    )

    return response(200, {
        "message": "Report generated successfully",
        "bucket": bucket,
        "file": key,
        "total_records": len(records)
    })


# Main Lambda handler
def lambda_handler(event, context):

    path = event.get("rawPath") or event.get("path", "")

    method = (
        event.get("requestContext", {})
        .get("http", {})
        .get("method")
        or event.get("httpMethod", "")
    )

    params = event.get("queryStringParameters") or {}

    try:

        if path == "/health-check" and method == "POST":
            mode = params.get("mode", "healthy")

            if mode not in ["healthy", "slow", "failed"]:
                return response(400, {
                    "error": "Invalid test mode"
                })

            return check_health(mode)

        elif path == "/history" and method == "GET":
            return response(200, read_records(health_table))

        elif path == "/incidents" and method == "GET":
            return response(200, read_records(incident_table))

        elif path == "/report" and method == "GET":
            return generate_report()

        else:
            return response(404, {
                "error": "Endpoint not found"
            })

    except Exception as e:
        print(str(e))

        return response(500, {
            "error": "Internal monitoring error"
        })
