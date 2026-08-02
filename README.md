# ArchAI

ArchAI is a portfolio-ready, serverless application that converts natural-language requirements into structured cloud-infrastructure blueprints.

**Tech stack:** Python, Amazon Bedrock, AWS Lambda, Amazon API Gateway, Amazon S3, Amazon CloudFront, AWS SAM, HTML, CSS, JavaScript

> This repository contains a complete demonstrator. The frontend opens in demo mode immediately. A real AI response requires deployment to an AWS account with Amazon Bedrock model access.

## Features

- Converts prompts into structured architecture recommendations
- Uses Amazon Bedrock through the AWS SDK for Python
- Supports model failover through a configurable model list
- Validates and limits user input
- Returns API Gateway-compatible responses with CORS headers
- Includes optional CloudFront signed-URL generation
- Includes infrastructure as code for Lambda, API Gateway, S3 and CloudFront
- Provides a browser-based demo and sample input/output

## Repository structure

```text
ArchAI/
├── backend/
│   ├── app.py
│   ├── bedrock_service.py
│   ├── blueprint.py
│   ├── cloudfront_signer.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   └── config.js
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DEPLOYMENT.md
│   └── SECURITY.md
├── examples/
│   ├── sample-input.json
│   └── sample-output.json
├── tests/
│   └── test_blueprint.py
├── template.yaml
├── .gitignore
├── LICENSE
└── README.md
```

## Try the frontend without installing anything

1. Open the `frontend` folder.
2. Open `index.html` in a browser.
3. Enter a prompt and select **Generate blueprint**.

The page uses demo mode until `frontend/config.js` contains a deployed API URL.

## Example prompt

```text
Design a secure, highly available web application for 50,000 users.
Use a React frontend, Python APIs, PostgreSQL, file uploads, monitoring,
automatic scaling and a disaster-recovery strategy.
```

## API request

```json
{
  "prompt": "Design a secure serverless document-processing platform.",
  "preferences": {
    "cloud": "AWS",
    "region": "us-east-1"
  }
}
```

## API response

```json
{
  "request_id": "example-id",
  "mode": "bedrock",
  "blueprint": {
    "title": "Serverless Document Processing Platform",
    "summary": "A secure event-driven architecture...",
    "services": [],
    "data_flow": [],
    "security": [],
    "reliability": [],
    "cost_notes": []
  }
}
```

## Configuration

Lambda environment variables:

| Variable | Purpose |
|---|---|
| `BEDROCK_MODEL_IDS` | Comma-separated model IDs used in failover order |
| `BEDROCK_REGION` | Region for Bedrock Runtime |
| `ALLOWED_ORIGIN` | Browser origin allowed by CORS |
| `DEMO_FALLBACK_ENABLED` | Returns deterministic demo output if all models fail |
| `CLOUDFRONT_DOMAIN` | Optional private-content domain |
| `CLOUDFRONT_KEY_PAIR_ID` | Optional CloudFront public-key ID |
| `CLOUDFRONT_PRIVATE_KEY_SECRET_ID` | Optional Secrets Manager secret ID |

## Important security notes

Never upload AWS credentials, `.env` files, private keys, account IDs, customer data or secret values. This repository intentionally contains placeholders only.

## Resume description

- Developed an AI-powered platform that converts natural-language prompts into cloud infrastructure blueprints.
- Built serverless workflows using AWS Lambda, API Gateway and Amazon Bedrock with model-failover handling.
- Designed a cloud-native delivery architecture using S3 and CloudFront, including optional signed URL support.

Quantified resume claims should only be used when supported by measurements from an actual deployment.
