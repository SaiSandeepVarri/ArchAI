"""Validation, prompt construction, and deterministic demo-blueprint utilities."""

from __future__ import annotations

import json
import re
from typing import Any

MAX_PROMPT_LENGTH = 4_000


class ValidationError(ValueError):
    """Raised when an API request is invalid."""


def validate_request(payload: Any) -> tuple[str, dict[str, Any]]:
    if not isinstance(payload, dict):
        raise ValidationError("Request body must be a JSON object.")

    prompt = payload.get("prompt", "")
    if not isinstance(prompt, str):
        raise ValidationError("'prompt' must be a string.")

    prompt = re.sub(r"\s+", " ", prompt).strip()
    if len(prompt) < 15:
        raise ValidationError("Prompt must contain at least 15 characters.")
    if len(prompt) > MAX_PROMPT_LENGTH:
        raise ValidationError(f"Prompt must not exceed {MAX_PROMPT_LENGTH} characters.")

    preferences = payload.get("preferences", {})
    if preferences is None:
        preferences = {}
    if not isinstance(preferences, dict):
        raise ValidationError("'preferences' must be a JSON object.")

    return prompt, preferences


def build_system_prompt() -> str:
    return """
You are ArchAI, a senior AWS solutions architect. Return only valid JSON.
Design practical, secure, scalable, cost-aware architectures.

Required JSON schema:
{
  "title": "string",
  "summary": "string",
  "services": [
    {
      "name": "string",
      "purpose": "string",
      "configuration": ["string"]
    }
  ],
  "data_flow": ["string"],
  "security": ["string"],
  "reliability": ["string"],
  "observability": ["string"],
  "cost_notes": ["string"],
  "assumptions": ["string"]
}

Do not include Markdown fences. Do not claim exact performance or cost without
measurements. Prefer managed services and least-privilege security.
""".strip()


def build_user_prompt(prompt: str, preferences: dict[str, Any]) -> str:
    return (
        f"User requirements:\n{prompt}\n\n"
        f"Preferences:\n{json.dumps(preferences, ensure_ascii=False)}"
    )


def normalize_blueprint(value: Any) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValueError("Model output must be a JSON object.")

    list_fields = (
        "services",
        "data_flow",
        "security",
        "reliability",
        "observability",
        "cost_notes",
        "assumptions",
    )
    normalized = {
        "title": str(value.get("title") or "Generated Cloud Architecture"),
        "summary": str(value.get("summary") or "Architecture generated from the supplied requirements."),
    }
    for field in list_fields:
        item = value.get(field, [])
        normalized[field] = item if isinstance(item, list) else [str(item)]
    return normalized


def demo_blueprint(prompt: str, preferences: dict[str, Any]) -> dict[str, Any]:
    """Create a deterministic output so the portfolio UI remains demonstrable."""
    region = str(preferences.get("region") or "us-east-1")
    return {
        "title": "Secure Serverless Application Blueprint",
        "summary": (
            "A managed, event-driven AWS architecture generated in demo mode. "
            "Deploy the backend and configure a Bedrock model for AI-generated recommendations."
        ),
        "services": [
            {
                "name": "Amazon CloudFront + Amazon S3",
                "purpose": "Deliver the static web interface globally.",
                "configuration": [
                    "Use Origin Access Control for the private S3 origin.",
                    "Redirect HTTP traffic to HTTPS.",
                ],
            },
            {
                "name": "Amazon API Gateway",
                "purpose": "Expose a controlled HTTPS endpoint for blueprint requests.",
                "configuration": [
                    "Enable throttling and access logs.",
                    "Restrict CORS to the deployed frontend origin.",
                ],
            },
            {
                "name": "AWS Lambda",
                "purpose": "Validate requests and orchestrate model inference.",
                "configuration": [
                    "Use Python 3.12 with reserved concurrency.",
                    "Use least-privilege IAM permissions.",
                ],
            },
            {
                "name": "Amazon Bedrock",
                "purpose": "Generate structured architecture recommendations.",
                "configuration": [
                    f"Invoke models in {region}.",
                    "Configure multiple approved model IDs for failover.",
                ],
            },
        ],
        "data_flow": [
            "The user loads the static frontend through CloudFront.",
            "The browser submits a JSON request to API Gateway.",
            "API Gateway invokes Lambda using proxy integration.",
            "Lambda validates the prompt and calls Amazon Bedrock.",
            "Lambda returns a structured JSON blueprint to the browser.",
        ],
        "security": [
            "Apply least-privilege IAM permissions to the Lambda execution role.",
            "Keep the S3 origin private and grant access through CloudFront Origin Access Control.",
            "Store private signing keys in AWS Secrets Manager, never in source control.",
            "Use AWS WAF and API throttling for internet-facing production deployments.",
        ],
        "reliability": [
            "Configure model failover for retryable Bedrock errors.",
            "Use CloudWatch alarms and structured logs.",
            "Configure a Lambda dead-letter destination where asynchronous processing is added.",
        ],
        "observability": [
            "Record request IDs, latency, selected model and error category.",
            "Create CloudWatch dashboards for Lambda errors, duration and throttles.",
            "Enable API Gateway and CloudFront access logging where appropriate.",
        ],
        "cost_notes": [
            "Use request-based serverless services to avoid idle compute.",
            "Set log-retention periods and Bedrock token limits.",
            "Add AWS Budgets alerts before enabling public traffic.",
        ],
        "assumptions": [
            f"Requested prompt: {prompt[:180]}",
            "The output is an initial design and requires workload-specific validation.",
        ],
    }
