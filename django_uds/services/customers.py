"""
UDS Customers Service.
"""
from typing import Any, Dict, List, Optional
from .base import BaseService
from django_uds.schemas.customers import Customer, CustomerDetail
from django_uds.schemas.common import TagModel


class CustomersService(BaseService):
    def list(self, max: int = 50, offset: int = 0) -> Dict[str, Any]:
        """
        List customers with pagination.
        GET /customers
        """
        params = {"max": max, "offset": offset}
        data = self.client.get("/customers", params=params)
        rows = [Customer.model_validate(c) for c in data.get("rows", [])]
        return {
            "rows": rows,
            "total": data.get("total", len(rows))
        }

    def find(
        self,
        code: Optional[str] = None,
        phone: Optional[str] = None,
        uid: Optional[str] = None,
        exchange_code: bool = False,
    ) -> CustomerDetail:
        """
        Find customer by payment code, phone number, or UID.
        GET /customers/find
        """
        params = {}
        if code:
            params["code"] = code
        elif phone:
            params["phone"] = phone
        elif uid:
            params["uid"] = uid
        else:
            raise ValueError("Must provide either 'code', 'phone', or 'uid' to find customer.")

        if exchange_code:
            params["exchangeCode"] = "true"

        data = self.client.get("/customers/find", params=params)
        return CustomerDetail.model_validate(data)

    def get(self, customer_id: int) -> CustomerDetail:
        """
        Get customer details by id.
        GET /customers/{id}
        """
        data = self.client.get(f"/customers/{customer_id}")
        return CustomerDetail.model_validate(data)

    def get_tags(self, customer_id: int) -> List[TagModel]:
        """
        Get customer tags.
        GET /customers/{id}/tags
        """
        data = self.client.get(f"/customers/{customer_id}/tags")
        # Response is list or dict with tags
        tags_raw = data if isinstance(data, list) else data.get("tags", [])
        return [TagModel.model_validate(t) for t in tags_raw]

    def set_tags(self, customer_id: int, tag_ids: List[int]) -> List[TagModel]:
        """
        Assign tags to customer.
        POST /customers/{id}/tags
        """
        payload = {"tags": tag_ids}
        data = self.client.post(f"/customers/{customer_id}/tags", json=payload)
        tags_raw = data if isinstance(data, list) else data.get("tags", [])
        return [TagModel.model_validate(t) for t in tags_raw]
