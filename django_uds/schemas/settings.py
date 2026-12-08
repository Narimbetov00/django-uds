"""
Schemas for UDS Company and Loyalty Program Settings.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field
from .common import UDSBaseSchema


class MembershipTier(UDSBaseSchema):
    uid: Optional[str] = None
    name: Optional[str] = None
    rate: float = 0.0
    maxScoresDiscount: Optional[float] = None
    conditions: Optional[Dict[str, Any]] = None


class LoyaltyProgramSettings(UDSBaseSchema):
    baseMembershipTier: Optional[MembershipTier] = None
    membershipTiers: List[MembershipTier] = Field(default_factory=list)
    referralCashbackRates: List[float] = Field(default_factory=list)
    cashierAward: Optional[float] = None
    referralReward: Optional[float] = None
    receiptLimit: Optional[float] = None
    deferPointsForDays: Optional[int] = None
    firstPurchasePoints: Optional[float] = None


class CompanySettings(UDSBaseSchema):
    id: int
    name: str
    promoCode: Optional[str] = None
    currency: Optional[str] = None
    baseDiscountPolicy: Optional[str] = None  # e.g. "CHARGE_SCORES" or "DISCOUNT"
    loyaltyProgramSettings: Optional[LoyaltyProgramSettings] = None
    purchaseByPhone: bool = False
    usePointsByPhone: bool = False
    writeScoresUnconfirmedByPhone: bool = False
