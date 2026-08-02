"""AWS Lambda entry point for ArchAI."""

from __future__ import annotations

import base64
import json
import logging
import os
import time
import uuid
from typing import Any

from .bedrock_service import BedrockUnavailable, generate_blueprint
from .blueprint import ValidationError, demo_blueprint, validate_request

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)


def _headers() -> dict[str, str]:
    return {
        "Content-Type": "application/json",
        "Access-Control-Allow-Origin": os.getenv("ALLOWED_ORIGIN", "*"),
        "Access-Control-Allow-Headers": "content-type,x-request-id",
        "Access-Control-Allow-Methods": "OPTIONS,POST",
        "Cache-Control": "no-store",
        "X-Content-Type-Options": "nosniff",
    }


def _response(status_code: int, body: dict[str, Any]) -> dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": _headers(),
        "body": json.dumps(body, ensure_ascii=False),
        "isBase64Encoded": False,
    }


def _parse_body(event: dict[str, Any]) -> Any:
    raw = event.get("body") or "{}"
    if event.get("isBase64Encoded"):
        raw = base64.b64decode(raw).decode("utf-8")
    if isinstance(raw, dict):
        return raw
    return json.loads(raw)


def lambda_handler(event: dict[str, Any], context: Any) -> dict[str, Any]:
    method = (
        event.get("requestContext", {}).get("http", {}).get("method")
        or event.get("httpMethod")
        or "POST"
    ).upper()

    if method == "OPTIONS":
        return _response(204, {})

    request_id = (
        event.get("headers", {}).get("x-request-id")
        or getattr(context, "aws_request_id", None)
        or str(uuid.uuid4())
    )
    started = time.perf_counter()

    try:
        prompt, preferences = validate_request(_parse_body(event))
        try:
            blueprint, model_id = generate_blueprint(prompt, preferences)
            mode = "bedrock"
        except BedrockUnavailable:
            if os.getenv("DEMO_FALLBACK_ENABLED", "true").lower() != "true":
                raise
            LOGGER.exception("Bedrock unavailable; returning demo fallback.")
            blueprint = demo_blueprint(prompt, preferences)
            model_id = None
            mode = "demo-fallback"

        latency_ms = round((time.perf_counter() - started) * 1000)
        LOGGER.info(
            json.dumps(
                {
                    "request_id": request_id,
                    "mode": mode,
                    "model_id": model_id,
                    "latency_ms": latency_ms,
                }
            )
        )
        return _response(
            200,
            {
                "request_id": request_id,
                "mode": mode,
                "model_id": model_id,
                "latency_ms": latency_ms,
                "blueprint": blueprint,
            },
        )
    except (json.JSONDecodeError, UnicodeDecodeError, ValidationError) as exc:
        return _response(400, {"request_id": request_id, "error": str(exc)})
    except BedrockUnavailable:
        return _response(
            503,
            {
                "request_id": request_id,
                "error": "AI service is temporarily unavailable.",
            },
        )
    except Exception:
        LOGGER.exception("Unhandled request failure.")
        return _response(
            500,
            {
                "request_id": request_id,
                "error": "An unexpected error occurred.",
            },
        )
