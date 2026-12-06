# Serverless API Health and Incident Monitoring System

A serverless API monitoring application built with AWS Lambda, API Gateway, DynamoDB, and S3.

## Overview
The system performs on-demand API health checks, measures response latency, records health-check history and incidents, and generates CSV reports in Amazon S3.

## Architecture
- **TestHealthAPI Lambda + API Gateway:** controlled service used for healthy, slow, and failed test scenarios.
- **APIHealthMonitor Lambda + API Gateway:** performs checks and exposes the monitoring endpoints.
- **DynamoDB:** stores `HealthChecks` and `Incidents`.
- **Amazon S3:** stores generated CSV reports.
- **IAM / CloudWatch:** permissions and execution logs.

## Monitoring endpoints
| Method | Path | Purpose |
|---|---|---|
| POST | `/health-check?mode=healthy` | Run a healthy test |
| POST | `/health-check?mode=slow` | Simulate high latency |
| POST | `/health-check?mode=failed` | Simulate HTTP 500 |
| GET | `/history` | Retrieve health-check history |
| GET | `/incidents` | Retrieve incidents |
| GET | `/report` | Generate and upload a CSV report |

## Repository layout
- `src/APIHealthMonitor/lambda_function.py`: main monitoring Lambda. Replace the placeholder with the code deployed in AWS.
- `src/TestHealthAPI/lambda_function.py`: test API Lambda. Replace the placeholder with the code deployed in AWS.
- `docs/`: architecture image, screenshots, and presentation materials.
- `tests/`: test scenario notes.

## Configuration
The monitoring Lambda uses these environment variables:
- `HEALTH_TABLE`
- `INCIDENT_TABLE`
- `REPORT_BUCKET`
- `TEST_API_URL`
- `LATENCY_THRESHOLD_MS`

Do not commit AWS credentials, access keys, session tokens, `.env` files, or other secrets. Review screenshots for account IDs and sensitive information before making this repository public.

## Current scope
The implementation is on-demand monitoring through HTTP requests. Scheduled checks, notifications, dashboards, and production-grade authentication are potential future improvements.
