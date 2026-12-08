"""
UDS Company Settings Service.
"""
from typing import Optional
from .base import BaseService
from django_uds.schemas.settings import CompanySettings


class SettingsService(BaseService):
    def get(self) -> CompanySettings:
        """
        Retrieves company loyalty program configuration.
        GET /settings
        """
        data = self.client.get("/settings")
        return CompanySettings.model_validate(data)
