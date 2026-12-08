"""
Schemas for UDS Goods Orders (Marketplace and Online Delivery).
"""
from typing import Any, Dict, List, Optional
from pydantic import Field
from .common import UDSBaseSchema
from .customers import Customer


class GoodsOrderItem(UDSBaseSchema):
    id: Optional[int] = None
    externalId: Optional[str] = None
    name: Optional[str] = None
    variantName: Optional[str] = None
    sku: Optional[str] = None
    type: Optional[str] = None
    qty: float = 1.0
    price: float = 0.0
    offerPrice: Optional[float] = None
    skipLoyalty: bool = False


class ReceiverInfo(UDSBaseSchema):
    receiverName: Optional[str] = None
    receiverPhone: Optional[str] = None
    userComment: Optional[str] = None


class DeliveryCase(UDSBaseSchema):
    name: Optional[str] = None
    value: Optional[float] = None


class GoodsOrderDetailed(UDSBaseSchema):
    id: int
    dateCreated: Optional[str] = None
    comment: Optional[str] = None
    state: Optional[str] = None
    orderStatus: Optional[str] = None  # NEW, COOKING, DELIVERING, COMPLETED, CANCELED
    cash: float = 0.0
    points: float = 0.0
    total: float = 0.0
    customer: Optional[Customer] = None
    items: List[GoodsOrderItem] = Field(default_factory=list)
    receiver: Optional[ReceiverInfo] = None
    deliveryCase: Optional[DeliveryCase] = None


class ExternalInfoUpdateModel(UDSBaseSchema):
    link: Optional[str] = None
    orderId: Optional[str] = None
