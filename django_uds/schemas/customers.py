"""
Schemas for UDS Customers and Participants.
"""
from typing import Any, Dict, List, Optional
from pydantic import Field
from .common import UDSBaseSchema, TagModel
from .settings import MembershipTier


class Participant(UDSBaseSchema):
    id: Optional[int] = None
    inviterId: Optional[int] = None
    points: float = 0.0
    discountRate: float = 0.0
    cashbackRate: float = 0.0
    cashSpent: Optional[float] = 0.0
    savedFunds: Optional[float] = 0.0
    invitedCount: Optional[int] = 0
    effectiveInvitedCount: Optional[int] = 0
    operationsCount: Optional[int] = 0
    fullRefundsCount: Optional[int] = 0
    membershipTier: Optional[MembershipTier] = None
    tags: List[TagModel] = Field(default_factory=list)
    note: Optional[str] = None
    pointsExpireIn: Optional[int] = None


class Customer(UDSBaseSchema):
    uid: str
    avatar: Optional[str] = None
    displayName: Optional[str] = None
    gender: Optional[str] = None
    phone: Optional[str] = None
    birthDate: Optional[str] = None
    participant: Optional[Participant] = None
    channelName: Optional[str] = None


class CustomerDetail(Customer):
    code: Optional[str] = None
    exchangeCode: Optional[str] = None
    unredeemableTotal: Optional[float] = None
    maxScoresDiscount: Optional[float] = None
