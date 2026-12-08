"""
UDS Webhook Signature Verification.
Official formula: md5(concat(X-RequestId, X-Timestamp, Client-Id, Api-Key))
"""
import hashlib
import logging
from typing import Optional
from django_uds.conf import uds_settings
from django_uds.exceptions import UDSWebhookSignatureError

logger = logging.getLogger("django_uds.webhooks")


def compute_webhook_signature(
    request_id: str,
    timestamp: str,
    company_id: Optional[str] = None,
    api_key: Optional[str] = None,
) -> str:
    """
    Computes expected MD5 signature for UDS Webhook.
    """
    cid = company_id or uds_settings.COMPANY_ID or ""
    key = api_key or uds_settings.API_KEY or ""
    raw = f"{request_id}{timestamp}{cid}{key}"
    return hashlib.md5(raw.encode("utf-8")).hexdigest()


def verify_webhook_signature(
    signature: str,
    request_id: str,
    timestamp: str,
    company_id: Optional[str] = None,
    api_key: Optional[str] = None,
) -> bool:
    """
    Verifies that the incoming X-Signature matches the expected hash.
    Raises UDSWebhookSignatureError if invalid.
    """
    if not signature or not request_id or not timestamp:
        logger.warning("Webhook missing signature or transport headers.")
        raise UDSWebhookSignatureError("Missing required signature or timestamp headers.")

    expected = compute_webhook_signature(
        request_id=request_id,
        timestamp=timestamp,
        company_id=company_id,
        api_key=api_key,
    )

    if signature.lower() != expected.lower():
        logger.warning(
            "Webhook signature mismatch. Expected %s, got %s", expected, signature
        )
        raise UDSWebhookSignatureError(
            f"Invalid webhook signature. Expected: {expected}, Got: {signature}"
        )

    return True
