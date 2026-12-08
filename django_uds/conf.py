"""
Configuration helper for django_uds.
Supports both Django settings and environment variables (os.environ).
"""
import os
from typing import Any, Dict, Optional

try:
    from django.conf import settings as django_settings
except ImportError:
    django_settings = None


class UDSSettings:
    """
    Lazy settings reader with Django and os.environ fallbacks.
    """

    DEFAULT_BASE_URL = "https://api.uds.app/partner/v2"
    DEFAULT_TIMEOUT = 15.0

    @classmethod
    def get_setting(cls, name: str, default: Any = None) -> Any:
        # 1. Check Django settings if configured
        if django_settings is not None and getattr(django_settings, "configured", False):
            uds_config = getattr(django_settings, "UDS_CONFIG", {})
            if isinstance(uds_config, dict) and name in uds_config:
                return uds_config[name]

            # 2. Check direct Django setting (e.g. settings.UDS_COMPANY_ID)
            direct_name = f"UDS_{name}"
            if hasattr(django_settings, direct_name):
                return getattr(django_settings, direct_name)

        # 3. Check os.environ
        env_name = f"UDS_{name}"
        if env_name in os.environ:
            val = os.environ[env_name]
            # Convert types if needed
            if isinstance(default, bool):
                return val.lower() in ("true", "1", "yes")
            if isinstance(default, int):
                try:
                    return int(val)
                except ValueError:
                    return default
            if isinstance(default, float):
                try:
                    return float(val)
                except ValueError:
                    return default
            return val

        return default

    @property
    def COMPANY_ID(self) -> Optional[str]:
        val = self.get_setting("COMPANY_ID")
        return str(val) if val is not None else None

    @property
    def API_KEY(self) -> Optional[str]:
        val = self.get_setting("API_KEY")
        return str(val) if val is not None else None

    @property
    def BASE_URL(self) -> str:
        return self.get_setting("BASE_URL", self.DEFAULT_BASE_URL)

    @property
    def TIMEOUT(self) -> float:
        return float(self.get_setting("TIMEOUT", self.DEFAULT_TIMEOUT))

    @property
    def WEBHOOK_URL_PREFIX(self) -> str:
        return self.get_setting("WEBHOOK_URL_PREFIX", "uds/webhooks/")


uds_settings = UDSSettings()
