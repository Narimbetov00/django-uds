"""
Common data models, types, and rounding utilities for UDS API.
"""
from decimal import Decimal, ROUND_HALF_UP, ROUND_DOWN
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


def round_half_up(value: float, decimals: int = 2) -> float:
    """
    Rounds a number using 'round half up' method to specified decimals (default 2).
    Required by UDS Partner API for currency amounts.
    """
    d = Decimal(str(value))
    target = Decimal("10") ** -decimals
    return float(d.quantize(target, rounding=ROUND_HALF_UP))


def round_down_points(points: float) -> float:
    """
    Points in UDS can ONLY be rounded down.
    """
    d = Decimal(str(points))
    target = Decimal("0.01")
    return float(d.quantize(target, rounding=ROUND_DOWN))


class UDSBaseSchema(BaseModel):
    """Base schema for all UDS Pydantic models with extra attributes allowed."""
    model_config = ConfigDict(extra="ignore", populate_by_name=True)


class CashierInfo(UDSBaseSchema):
    id: Optional[int] = None
    displayName: Optional[str] = None
    externalId: Optional[str] = None


class BranchInfo(UDSBaseSchema):
    id: Optional[int] = None
    displayName: Optional[str] = None


class TagModel(UDSBaseSchema):
    id: int
    name: str


class Reference(UDSBaseSchema):
    id: Optional[int] = None
    displayName: Optional[str] = None
