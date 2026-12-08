"""
UDS API Exception Hierarchy.
Maps official UDS API error codes and HTTP statuses to Python exceptions.
"""
from typing import Any, Dict, List, Optional


class UDSError(Exception):
    """Base exception for all UDS errors."""

    def __init__(
        self,
        message: str,
        error_code: Optional[str] = None,
        status_code: Optional[int] = None,
        raw_response: Optional[Dict[str, Any]] = None,
        errors: Optional[List[Dict[str, Any]]] = None,
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.status_code = status_code
        self.raw_response = raw_response or {}
        self.errors = errors or []

    def __str__(self) -> str:
        code_str = f" [{self.error_code}]" if self.error_code else ""
        status_str = f" (HTTP {self.status_code})" if self.status_code else ""
        return f"{self.message}{code_str}{status_str}"


class UDSAuthError(UDSError):
    """Raised on 401 Unauthorized or 403 Forbidden."""
    pass


class UDSNotFoundError(UDSError):
    """Raised on 404 Not Found (Customer, Order, Good, or promo code not found)."""
    pass


class UDSValidationError(UDSError):
    """Raised on 400 Bad Request with field validation errors."""
    pass


class UDSInvalidChecksumError(UDSError):
    """
    Raised when 'cash', 'points', or 'total' do not match the discount/points policy.
    Total must equal cash + points (for points mode) or (cash + points) / (1 - rate) (for discount mode).
    """
    pass


class UDSInsufficientFundsError(UDSError):
    """Raised when customer does not have enough points."""
    pass


class UDSWithdrawNotPermittedError(UDSError):
    """Raised when point withdrawal is attempted via UID or phone when not allowed."""
    pass


class UDSDiscountLimitExceedError(UDSError):
    """Raised when points / total ratio exceeds the maximum allowed percentage."""
    pass


class UDSParticipantBlockedError(UDSError):
    """Raised when the customer is blocked in this company."""
    pass


class UDSWebhookSignatureError(UDSError):
    """Raised when an incoming webhook X-Signature does not match."""
    pass


class UDSConnectionError(UDSError):
    """Raised when network, connection, or timeout fails."""
    pass


ERROR_CODE_MAP = {
    "invalidChecksum": UDSInvalidChecksumError,
    "insufficientFunds": UDSInsufficientFundsError,
    "withdrawNotPermitted": UDSWithdrawNotPermittedError,
    "discountLimitExceed": UDSDiscountLimitExceedError,
    "participantIsBlocked": UDSParticipantBlockedError,
    "badRequest": UDSValidationError,
    "notFound": UDSNotFoundError,
    "unauthorized": UDSAuthError,
    "forbidden": UDSAuthError,
}


def raise_for_uds_error(status_code: int, response_data: Any) -> None:
    """
    Parses an API response and raises the appropriate UDSError subclass.
    """
    if isinstance(response_data, dict):
        error_code = response_data.get("errorCode")
        message = response_data.get("message", f"UDS API Error: HTTP {status_code}")
        errors = response_data.get("errors", [])
    else:
        error_code = None
        message = str(response_data) if response_data else f"UDS API Error: HTTP {status_code}"
        errors = []

    exc_class = ERROR_CODE_MAP.get(error_code)

    if not exc_class:
        if status_code in (401, 403):
            exc_class = UDSAuthError
        elif status_code == 404:
            exc_class = UDSNotFoundError
        elif status_code == 400:
            exc_class = UDSValidationError
        else:
            exc_class = UDSError

    raise exc_class(
        message=message,
        error_code=error_code,
        status_code=status_code,
        raw_response=response_data if isinstance(response_data, dict) else {},
        errors=errors,
    )
