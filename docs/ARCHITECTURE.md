# Architecture

```text
User
  |
  v
Amazon CloudFront
  |
  +----> Private Amazon S3 origin (HTML/CSS/JavaScript)
  |
  v
Amazon API Gateway HTTP API
  |
  v
AWS Lambda (Python)
  |
  +----> Amazon Bedrock Runtime
  |        ├── Primary model
  |        └── Fallback model
  |
  +----> Amazon CloudWatch logs and metrics
```

## Request lifecycle

1. CloudFront serves the static frontend from a private S3 origin.
2. The browser sends a JSON request to `POST /blueprints`.
3. API Gateway invokes Lambda using proxy integration.
4. Lambda validates the prompt and normalizes preferences.
5. Lambda calls configured Bedrock models in failover order.
6. The model returns a structured JSON architecture blueprint.
7. Lambda validates the structure and sends the response to the browser.
8. If every model fails and demo fallback is enabled, Lambda returns a deterministic blueprint.

## Design decisions

- **Serverless compute:** avoids managing idle servers.
- **Structured JSON:** makes rendering predictable and testable.
- **Failover:** improves graceful degradation when a model is throttled or temporarily unavailable.
- **Private static origin:** prevents direct public access to the S3 bucket.
- **Optional signed URLs:** supports time-limited access to private generated artifacts.
