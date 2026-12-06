# Test scenarios

Record the actual results from Postman when you run each test.

| Scenario | Method | Path | Expected monitored result |
|---|---|---|---|
| Healthy | POST | `/health-check?mode=healthy` | HTTP 200, latency below threshold, HEALTHY |
| Slow | POST | `/health-check?mode=slow` | HTTP 200, latency above threshold, FAILED |
| Service failure | POST | `/health-check?mode=failed` | HTTP 500, FAILED |
| History | GET | `/history` | Stored health-check records |
| Incidents | GET | `/incidents` | Stored incident records |
| CSV report | GET | `/report` | Report generated and uploaded to S3 |

Update this file with measured results from your own deployment.
