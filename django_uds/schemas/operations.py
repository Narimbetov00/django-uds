"""
Schemas for UDS Operations, Calculations, Purchases, and Vouchers.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field
from .common import UDSBaseSchema, CashierInfo, BranchInfo
from .customers import Customer


class ReceiptCalc(UDSBaseSchema):
    total: float
    points: float = 0.0
    skipLoyaltyTotal: float = 0.0
    unredeemableTotal: float = 0.0


class PurchaseCalcRequest(UDSBaseSchema):
    code: Optional[str] = None
    participant: Optional[Dict[str, Any]] = None  # e.g. {"uid": "..."} or {"phone": "..."}
    receipt: ReceiptCalc


class PurchaseCalc(UDSBaseSchema):
    maxPoints: float = 0.0
    total: float = 0.0
    skipLoyaltyTotal: float = 0.0
    unredeemableTotal: float = 0.0
    discountAmount: float = 0.0
    discountPercent: float = 0.0
    points: float = 0.0
    pointsPercent: float = 0.0
    cash: float = 0.0
    cashPercent: float = 0.0
    cashbackAmount: float = 0.0
    cashbackPercent: float = 0.0
    maxScoresDiscount: Optional[float] = None
    certificatePoints: Optional[float] = None


class PurchaseCalcResponse(UDSBaseSchema):
    user: Optional[Customer] = None
    purchase: PurchaseCalc


class ReceiptCreate(UDSBaseSchema):
    total: float
    cash: float
    points: float = 0.0
    skipLoyaltyTotal: float = 0.0
    unredeemableTotal: float = 0.0


class OperationItem(UDSBaseSchema):
    itemId: Optional[int] = None
    itemCode: Optional[str] = None
    type: Optional[str] = None  # "ITEM"
    name: Optional[str] = None
    measure: Optional[str] = None
    vatCode: Optional[str] = None
    price: Optional[float] = None
    discountPrice: Optional[float] = None
    quantity: Optional[float] = 1.0
    total: Optional[float] = None
    sku: Optional[str] = None
    weight: Optional[float] = None


class CreateOperation(UDSBaseSchema):
    code: Optional[str] = None
    participant: Optional[Dict[str, Any]] = None
    nonce: Optional[str] = None
    cashier: Optional[CashierInfo] = None
    receipt: ReceiptCreate
    tags: List[int] = Field(default_factory=list)
    items: List[OperationItem] = Field(default_factory=list)


class Operation(UDSBaseSchema):
    id: int
    dateCreated: Optional[str] = None
    action: Optional[str] = None  # "PURCHASE", "REWARD", etc.
    state: Optional[str] = None   # "NORMAL", "REFUNDED"
    customer: Optional[Customer] = None
    cashier: Optional[CashierInfo] = None
    branch: Optional[BranchInfo] = None
    points: float = 0.0
    total: float = 0.0
    cash: float = 0.0
    certificatePoints: Optional[float] = None


class CreateVoucher(UDSBaseSchema):
    nonce: Optional[str] = None
    cashier: Optional[CashierInfo] = None
    receipt: ReceiptCalc


class VoucherInfo(UDSBaseSchema):
    code: str
    qrCodeText: Optional[str] = None
    qrCode128: Optional[str] = None
    qrCode256: Optional[str] = None
    expiresIn: Optional[int] = None
    points: float = 0.0
