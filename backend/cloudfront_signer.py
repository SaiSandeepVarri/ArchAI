"""Optional CloudFront signed-URL helper.

Private keys must be stored in AWS Secrets Manager and must never be committed.
The secret value may contain either the PEM text directly or JSON with a
"private_key" field.
"""

from __future__ import annotations

import datetime as dt
import json
import os

import boto3
from botocore.signers import CloudFrontSigner
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding


def _load_private_key() -> bytes:
    secret_id = os.environ["CLOUDFRONT_PRIVATE_KEY_SECRET_ID"]
    secret = boto3.client("secretsmanager").get_secret_value(SecretId=secret_id)
    value = secret["SecretString"]
    try:
        parsed = json.loads(value)
        value = parsed["private_key"]
    except (json.JSONDecodeError, KeyError, TypeError):
        pass
    return value.encode("utf-8")


def create_signed_url(resource_path: str, expires_in_seconds: int = 300) -> str:
    domain = os.environ["CLOUDFRONT_DOMAIN"].rstrip("/")
    key_pair_id = os.environ["CLOUDFRONT_KEY_PAIR_ID"]
    private_key = serialization.load_pem_private_key(_load_private_key(), password=None)

    def rsa_signer(message: bytes) -> bytes:
        return private_key.sign(message, padding.PKCS1v15(), hashes.SHA1())

    signer = CloudFrontSigner(key_pair_id, rsa_signer)
    expires_at = dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=expires_in_seconds)
    return signer.generate_presigned_url(
        f"https://{domain}/{resource_path.lstrip('/')}",
        date_less_than=expires_at,
    )
