"""
Schemas for UDS Webhook Event Payloads.
"""
from typing import Any, Dict, Optional
from .common import UDSBaseSchema
from .operations import Operation
from .customers import Customer
from .orders import GoodsOrderDetailed


class WebhookOperationEvent(UDSBaseSchema):
    """Payload sent to /api/v2/events/operation"""
    operation: Operation


class WebhookParticipantEvent(UDSBaseSchema):
    """Payload sent to /api/v2/events/participant"""
    customer: Customer


class WebhookGoodsOrderEvent(UDSBaseSchema):
    """Payload sent to /api/v2/events/goods-order"""
    order: GoodsOrderDetailed
