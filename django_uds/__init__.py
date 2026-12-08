"""
django-uds
~~~~~~~~~~
Professional Django & Python SDK for UDS (United Discount System) Partner API v2.
"""
from .client import UDSClient
from .conf import uds_settings
from .exceptions import (
    UDSError,
    UDSAuthError,
    UDSNotFoundError,
    UDSValidationError,
    UDSInvalidChecksumError,
    UDSInsufficientFundsError,
    UDSWithdrawNotPermittedError,
    UDSDiscountLimitExceedError,
    UDSParticipantBlockedError,
    UDSWebhookSignatureError,
    UDSConnectionError,
)

__version__ = "0.1.0"

__all__ = [
    "UDSClient",
    "uds_settings",
    "UDSError",
    "UDSAuthError",
    "UDSNotFoundError",
    "UDSValidationError",
    "UDSInvalidChecksumError",
    "UDSInsufficientFundsError",
    "UDSWithdrawNotPermittedError",
    "UDSDiscountLimitExceedError",
    "UDSParticipantBlockedError",
    "UDSWebhookSignatureError",
    "UDSConnectionError",
]
