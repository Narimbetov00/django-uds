"""
Schemas for UDS Goods, Categories, Varying Items, and Image Uploads.
"""
from typing import Any, Dict, List, Optional, Union
from pydantic import Field
from .common import UDSBaseSchema


class GoodsOffer(UDSBaseSchema):
    offerPrice: Optional[float] = None
    skipLoyalty: bool = False


class GoodsInventory(UDSBaseSchema):
    inStock: Optional[float] = None


class GoodsItemType(UDSBaseSchema):
    type: str = "ITEM"
    sku: Optional[str] = None
    price: float = 0.0
    description: Optional[str] = None
    offer: Optional[GoodsOffer] = None
    inventory: Optional[GoodsInventory] = None
    photos: List[str] = Field(default_factory=list)
    measurement: Optional[str] = None  # e.g. "PIECE", "KILOGRAM", "LITRE", "METRE"
    minQuantity: Optional[float] = None
    increment: Optional[float] = None
    vatCode: Optional[str] = None
    paymentSubject: Optional[str] = None


class GoodsVariantType(UDSBaseSchema):
    name: str
    sku: Optional[str] = None
    price: float = 0.0
    offer: Optional[GoodsOffer] = None
    inventory: Optional[GoodsInventory] = None


class GoodsVaryingItemType(UDSBaseSchema):
    type: str = "VARYING_ITEM"
    variants: List[GoodsVariantType] = Field(default_factory=list)
    description: Optional[str] = None
    photos: List[str] = Field(default_factory=list)
    vatCode: Optional[str] = None
    paymentSubject: Optional[str] = None


class GoodsCategoryType(UDSBaseSchema):
    type: str = "CATEGORY"


class GoodsDetailed(UDSBaseSchema):
    id: Optional[int] = None
    name: str
    nodeId: Optional[int] = None
    externalId: Optional[str] = None
    dateCreated: Optional[str] = None
    data: Optional[Dict[str, Any]] = None
    hidden: bool = False
    blocked: bool = False
    imageUrls: List[str] = Field(default_factory=list)


class ImageUploadResponse(UDSBaseSchema):
    url: str
    method: str = "PUT"
    headers: Dict[str, str] = Field(default_factory=dict)
    imageId: str
