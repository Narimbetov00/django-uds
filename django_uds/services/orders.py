"""
UDS Goods Orders Service (Online Orders & Deliveries).
"""
from typing import Any, Dict, List, Optional
from .base import BaseService
from django_uds.schemas.orders import GoodsOrderDetailed, ExternalInfoUpdateModel


class OrdersService(BaseService):
    def get(self, order_id: int) -> GoodsOrderDetailed:
        """
        Get goods order detailed info by id.
        GET /goods-orders/{id}
        """
        data = self.client.get(f"/goods-orders/{order_id}")
        return GoodsOrderDetailed.model_validate(data)

    def update(
        self,
        order_id: int,
        delivery_case: Optional[Dict[str, Any]] = None,
        items: Optional[List[Dict[str, Any]]] = None,
    ) -> GoodsOrderDetailed:
        """
        Change goods order (items and/or delivery case).
        PUT /goods-orders/{id}
        """
        payload: Dict[str, Any] = {}
        if delivery_case is not None:
            payload["deliveryCase"] = delivery_case
        if items is not None:
            payload["items"] = items

        data = self.client.put(f"/goods-orders/{order_id}", json=payload)
        return GoodsOrderDetailed.model_validate(data)

    def change_status(self, order_id: int, status: str) -> GoodsOrderDetailed:
        """
        Change goods order status (e.g. 'NEW', 'COOKING', 'DELIVERING', 'COMPLETED', 'CANCELED').
        POST /goods-orders/{id}/change-status
        """
        payload = {"status": status}
        data = self.client.post(f"/goods-orders/{order_id}/change-status", json=payload)
        return GoodsOrderDetailed.model_validate(data)

    def complete(self, order_id: int) -> Any:
        """
        Completes the goods order.
        POST /goods-orders/{id}/complete
        """
        return self.client.post(f"/goods-orders/{order_id}/complete")

    def cancel(self, order_id: int) -> Any:
        """
        Cancels the goods order.
        POST /goods-orders/{id}/cancel
        """
        return self.client.post(f"/goods-orders/{order_id}/cancel")

    def generate_code(self, order_id: int) -> Dict[str, Any]:
        """
        Generates security code to complete order by customer.
        POST /goods-orders/{id}/code
        """
        return self.client.post(f"/goods-orders/{order_id}/code")

    def update_external_info(
        self,
        order_id: int,
        link: Optional[str] = None,
        external_order_id: Optional[str] = None,
    ) -> Any:
        """
        Change the goods order external store / delivery tracker info.
        POST /goods-orders/{id}/external-info
        """
        payload: Dict[str, Any] = {}
        if link:
            payload["link"] = link
        if external_order_id:
            payload["orderId"] = external_order_id
        return self.client.post(f"/goods-orders/{order_id}/external-info", json=payload)
