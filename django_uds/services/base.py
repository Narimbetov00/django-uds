"""
Base Service class for UDS API modules.
"""
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from django_uds.client import UDSClient


class BaseService:
    def __init__(self, client: "UDSClient"):
        self.client = client
