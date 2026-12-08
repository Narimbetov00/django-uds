"""
UDS Operations Service (POS Transactions, Discounts, Cashback, Refunds).
"""
import uuid
from typing import Any, Dict, List, Optional, Union
from .base import BaseService
from django_uds.schemas.common import round_half_up, round_down_points, CashierInfo
from django_uds.schemas.operations import (
    Operation,
    PurchaseCalcResponse,
    VoucherInfo,
    OperationItem,
)


class OperationsService(BaseService):
    def calc(
        self,
        total: float,
        code: Optional[str] = None,
        phone: Optional[str] = None,
        uid: Optional[str] = None,
        points: float = 0.0,
        skip_loyalty_total: float = 0.0,
        unredeemable_total: float = 0.0,
    ) -> PurchaseCalcResponse:
        """
        Calculate discount and cashback before payment.
        POST /operations/calc
        """
        payload: Dict[str, Any] = {
            "receipt": {
                "total": round_half_up(total),
                "points": round_down_points(points),
                "skipLoyaltyTotal": round_half_up(skip_loyalty_total),
                "unredeemableTotal": round_half_up(unredeemable_total),
            }
        }
        if code:
            payload["code"] = code
        elif phone:
            payload["participant"] = {"phone": phone}
        elif uid:
            payload["participant"] = {"uid": uid}

        data = self.client.post("/operations/calc", json=payload)
        return PurchaseCalcResponse.model_validate(data)

    def create(
        self,
        total: float,
        cash: float,
        points: float = 0.0,
        code: Optional[str] = None,
        phone: Optional[str] = None,
        uid: Optional[str] = None,
        skip_loyalty_total: float = 0.0,
        unredeemable_total: float = 0.0,
        cashier_id: Optional[int] = None,
        cashier_name: Optional[str] = None,
        cashier_external_id: Optional[str] = None,
        nonce: Optional[str] = None,
        tags: Optional[List[int]] = None,
        items: Optional[List[Union[OperationItem, Dict[str, Any]]]] = None,
    ) -> Operation:
        """
        Create a purchase operation (redeem points, accrue cashback, log transaction).
        POST /operations
        """
        payload: Dict[str, Any] = {
            "receipt": {
                "total": round_half_up(total),
                "cash": round_half_up(cash),
                "points": round_down_points(points),
                "skipLoyaltyTotal": round_half_up(skip_loyalty_total),
                "unredeemableTotal": round_half_up(unredeemable_total),
            },
            "nonce": nonce or str(uuid.uuid4()),
        }

        if code:
            payload["code"] = code
        elif phone:
            payload["participant"] = {"phone": phone}
        elif uid:
            payload["participant"] = {"uid": uid}

        if cashier_id or cashier_name or cashier_external_id:
            cashier_payload: Dict[str, Any] = {}
            if cashier_id:
                cashier_payload["id"] = cashier_id
            if cashier_name:
                cashier_payload["displayName"] = cashier_name
            if cashier_external_id:
                cashier_payload["externalId"] = cashier_external_id
            payload["cashier"] = cashier_payload

        if tags:
            payload["tags"] = tags

        if items:
            raw_items = []
            for item in items:
                if isinstance(item, OperationItem):
                    raw_items.append(item.model_dump(exclude_none=True))
                else:
                    raw_items.append(item)
            payload["items"] = raw_items

        data = self.client.post("/operations", json=payload)
        return Operation.model_validate(data)

    def list(
        self,
        max: int = 50,
        cursor: Optional[str] = None,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        cashier: Optional[int] = None,
        branch: Optional[int] = None,
    ) -> Dict[str, Any]:
        """
        List operations with cursor-based pagination.
        GET /operations
        """
        params: Dict[str, Any] = {"max": max}
        if cursor:
            params["cursor"] = cursor
        if date_from:
            params["dateFrom"] = date_from
        if date_to:
            params["dateTo"] = date_to
        if cashier:
            params["cashier"] = cashier
        if branch:
            params["branch"] = branch

        data = self.client.get("/operations", params=params)
        rows = [Operation.model_validate(op) for op in data.get("rows", [])]
        return {
            "rows": rows,
            "cursor": data.get("cursor"),
            "total": data.get("total", 0),
        }

    def get(self, operation_id: int) -> Operation:
        """
        Get operation by id.
        GET /operations/{id}
        """
        data = self.client.get(f"/operations/{operation_id}")
        return Operation.model_validate(data)

    def refund(
        self,
        operation_id: int,
        partial: bool = False,
        items: Optional[List[Dict[str, Any]]] = None,
    ) -> Operation:
        """
        Refund an operation (full or partial).
        POST /operations/{id}/refund
        """
        payload: Dict[str, Any] = {"partial": partial}
        if partial and items:
            payload["items"] = items
        data = self.client.post(f"/operations/{operation_id}/refund", json=payload)
        return Operation.model_validate(data)

    def create_voucher(
        self,
        total: float,
        points: float = 0.0,
        skip_loyalty_total: float = 0.0,
        cashier_id: Optional[int] = None,
        nonce: Optional[str] = None,
    ) -> VoucherInfo:
        """
        Create a voucher to print QR code on paper receipt for points accrual.
        POST /operations/voucher
        """
        payload: Dict[str, Any] = {
            "receipt": {
                "total": round_half_up(total),
                "points": round_down_points(points),
                "skipLoyaltyTotal": round_half_up(skip_loyalty_total),
            },
            "nonce": nonce or str(uuid.uuid4()),
        }
        if cashier_id:
            payload["cashier"] = {"id": cashier_id}

        data = self.client.post("/operations/voucher", json=payload)
        return VoucherInfo.model_validate(data)

    def reward(
        self,
        points: float,
        participant_uids: List[str],
        comment: Optional[str] = None,
        silent: bool = False,
    ) -> Dict[str, Any]:
        """
        Send bonus points to participants.
        POST /operations/reward
        """
        payload: Dict[str, Any] = {
            "points": round_down_points(points),
            "participants": participant_uids,
            "silent": silent,
        }
        if comment:
            payload["comment"] = comment

        return self.client.post("/operations/reward", json=payload)
