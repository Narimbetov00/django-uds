"""
UDS Company Tags Service (Customer Segmentation).
"""
from typing import List
from .base import BaseService
from django_uds.schemas.common import TagModel


class TagsService(BaseService):
    def list(self) -> List[TagModel]:
        """
        List all company-defined customer segmentation tags.
        GET /tags
        """
        data = self.client.get("/tags")
        rows = data if isinstance(data, list) else data.get("rows", [])
        return [TagModel.model_validate(t) for t in rows]
