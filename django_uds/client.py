"""
Core UDS API Client.
Handles authentication, request transport, headers, error conversion, and service mounting.
"""
import base64
import logging
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional
import requests

from django_uds.conf import uds_settings
from django_uds.exceptions import (
    UDSAuthError,
    UDSConnectionError,
    raise_for_uds_error,
)
from django_uds.services.settings import SettingsService
from django_uds.services.customers import CustomersService
from django_uds.services.operations import OperationsService
from django_uds.services.goods import GoodsService
from django_uds.services.orders import OrdersService
from django_uds.services.tags import TagsService

logger = logging.getLogger("django_uds")


class UDSClient:
    """
    Client for interacting with UDS Partner API v2.
    """

    def __init__(
        self,
        company_id: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[float] = None,
        session: Optional[requests.Session] = None,
    ):
        self.company_id = company_id or uds_settings.COMPANY_ID
        self.api_key = api_key or uds_settings.API_KEY
        self.base_url = (base_url or uds_settings.BASE_URL).rstrip("/")
        self.timeout = timeout or uds_settings.TIMEOUT
        self.session = session or requests.Session()

        if not self.company_id or not self.api_key:
            logger.warning(
                "UDSClient initialized without company_id or api_key. "
                "Ensure UDS_COMPANY_ID and UDS_API_KEY are configured in settings or environment."
            )

        # Service mounts
        self.settings = SettingsService(self)
        self.customers = CustomersService(self)
        self.operations = OperationsService(self)
        self.goods = GoodsService(self)
        self.orders = OrdersService(self)
        self.tags = TagsService(self)

    @property
    def auth_header(self) -> str:
        """Computes HTTP Basic Auth header: Basic base64(company_id:api_key)"""
        if not self.company_id or not self.api_key:
            raise UDSAuthError("Cannot generate auth header: company_id or api_key is missing.")
        raw_token = f"{self.company_id}:{self.api_key}".encode("utf-8")
        encoded_token = base64.b64encode(raw_token).decode("utf-8")
        return f"Basic {encoded_token}"

    def build_headers(self, custom_headers: Optional[Dict[str, str]] = None) -> Dict[str, str]:
        """
        Builds standard transport headers required by UDS Partner API:
        - Authorization: Basic ...
        - Accept: application/json
        - Accept-Charset: utf-8
        - Content-Type: application/json
        - X-Origin-Request-Id: UUID4
        - X-Timestamp: ISO 8601 UTC
        """
        now_utc = datetime.now(timezone.utc).isoformat()
        headers = {
            "Authorization": self.auth_header,
            "Accept": "application/json",
            "Accept-Charset": "utf-8",
            "Content-Type": "application/json",
            "X-Origin-Request-Id": str(uuid.uuid4()),
            "X-Timestamp": now_utc,
        }
        if custom_headers:
            headers.update(custom_headers)
        return headers

    def request(
        self,
        method: str,
        path: str,
        params: Optional[Dict[str, Any]] = None,
        json: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> Any:
        """
        Sends an HTTP request to UDS Partner API and returns the parsed JSON response.
        Raises UDSError subclasses on failures.
        """
        url = f"{self.base_url}/{path.lstrip('/')}"
        req_headers = self.build_headers(headers)

        logger.debug("UDS Request: %s %s | Params: %s", method, url, params)

        try:
            response = self.session.request(
                method=method.upper(),
                url=url,
                params=params,
                json=json,
                headers=req_headers,
                timeout=self.timeout,
            )
        except requests.RequestException as e:
            logger.error("UDS Connection Error: %s", str(e))
            raise UDSConnectionError(f"Connection to UDS failed: {e}") from e

        # Handle successful response with no content (204)
        if response.status_code == 204:
            return None

        # Parse JSON
        try:
            response_data = response.json() if response.text else {}
        except ValueError:
            response_data = {"raw_text": response.text}

        if not response.ok:
            logger.warning(
                "UDS API Error: HTTP %d | Response: %s",
                response.status_code,
                response_data,
            )
            raise_for_uds_error(response.status_code, response_data)

        return response_data

    def get(self, path: str, params: Optional[Dict[str, Any]] = None, **kwargs) -> Any:
        return self.request("GET", path, params=params, **kwargs)

    def post(self, path: str, json: Optional[Any] = None, **kwargs) -> Any:
        return self.request("POST", path, json=json, **kwargs)

    def put(self, path: str, json: Optional[Any] = None, **kwargs) -> Any:
        return self.request("PUT", path, json=json, **kwargs)

    def delete(self, path: str, **kwargs) -> Any:
        return self.request("DELETE", path, **kwargs)
