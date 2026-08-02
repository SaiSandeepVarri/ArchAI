"""Amazon Bedrock inference with configurable model failover."""

from __future__ import annotations

import json
import logging
import os
from typing import Any

import boto3
from botocore.exceptions import BotoCoreError, ClientError

from .blueprint import (
    build_system_prompt,
    build_user_prompt,
    normalize_blueprint,
)

LOGGER = logging.getLogger(__name__)
LOGGER.setLevel(logging.INFO)

DEFAULT_MODELS = (
    "anthropic.claude-3-5-sonnet-20240620-v1:0",
    "anthropic.claude-3-haiku-20240307-v1:0",
)

RETRYABLE_ERROR_CODES = {
    "InternalServerException",
    "ModelErrorException",
    "ModelNotReadyException",
    "ServiceQuotaExceededException",
    "ThrottlingException",
}


class BedrockUnavailable(RuntimeError):
    """Raised after all configured models fail."""


def _model_ids() -> list[str]:
    configured = os.getenv("BEDROCK_MODEL_IDS", "")
    models = [item.strip() for item in configured.split(",") if item.strip()]
    return models or list(DEFAULT_MODELS)


def _extract_json(text: str) -> dict[str, Any]:
    candidate = text.strip()
    if candidate.startswith("```"):
        candidate = candidate.strip("`")
        if candidate.lower().startswith("json"):
            candidate = candidate[4:].lstrip()
    start = candidate.find("{")
    end = candidate.rfind("}")
    if start < 0 or end < start:
        raise ValueError("Model response did not contain a JSON object.")
    return json.loads(candidate[start : end + 1])


def generate_blueprint(prompt: str, preferences: dict[str, Any]) -> tuple[dict[str, Any], str]:
    region = os.getenv("BEDROCK_REGION") or os.getenv("AWS_REGION") or "us-east-1"
    client = boto3.client("bedrock-runtime", region_name=region)
    errors: list[str] = []

    for model_id in _model_ids():
        try:
            response = client.converse(
                modelId=model_id,
                system=[{"text": build_system_prompt()}],
                messages=[
                    {
                        "role": "user",
                        "content": [{"text": build_user_prompt(prompt, preferences)}],
                    }
                ],
                inferenceConfig={
                    "maxTokens": 2_000,
                    "temperature": 0.2,
                    "topP": 0.9,
                },
            )
            content = response["output"]["message"]["content"]
            text = "".join(part.get("text", "") for part in content)
            return normalize_blueprint(_extract_json(text)), model_id
        except ClientError as exc:
            code = exc.response.get("Error", {}).get("Code", "ClientError")
            LOGGER.warning("Bedrock model %s failed with %s", model_id, code)
            errors.append(f"{model_id}: {code}")
            if code not in RETRYABLE_ERROR_CODES:
                continue
        except (BotoCoreError, KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            LOGGER.warning("Bedrock model %s failed: %s", model_id, type(exc).__name__)
            errors.append(f"{model_id}: {type(exc).__name__}")

    raise BedrockUnavailable("All configured models failed: " + "; ".join(errors))
