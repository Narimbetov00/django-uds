"""
UDS Goods, Categories, and Price-List Service.
"""
from typing import Any, Dict, List, Optional, Union
import requests
from .base import BaseService
from django_uds.schemas.goods import (
    GoodsDetailed,
    GoodsItemType,
    GoodsCategoryType,
    GoodsVaryingItemType,
    ImageUploadResponse,
)


class GoodsService(BaseService):
    def list(self, node_id: Optional[int] = None) -> List[GoodsDetailed]:
        """
        List goods and categories. If node_id is provided, returns items in that category.
        GET /goods
        """
        params = {}
        if node_id is not None:
            params["nodeId"] = node_id
        data = self.client.get("/goods", params=params)
        rows_raw = data.get("rows", []) if isinstance(data, dict) else data
        return [GoodsDetailed.model_validate(item) for item in rows_raw]

    def get(self, goods_id: int) -> GoodsDetailed:
        """
        Get goods or category by internal UDS ID.
        GET /goods/{id}
        """
        data = self.client.get(f"/goods/{goods_id}")
        return GoodsDetailed.model_validate(data)

    def get_by_external_id(self, external_id: str) -> GoodsDetailed:
        """
        Get goods or category by external ERP/POS ID (e.g. 1C or Regos ID).
        GET /goods/external/{externalId}
        """
        data = self.client.get(f"/goods/external/{external_id}")
        return GoodsDetailed.model_validate(data)

    def create(
        self,
        name: str,
        data: Union[GoodsItemType, GoodsCategoryType, GoodsVaryingItemType, Dict[str, Any]],
        node_id: Optional[int] = None,
        external_id: Optional[str] = None,
        hidden: bool = False,
        blocked: bool = False,
    ) -> GoodsDetailed:
        """
        Create a new product or category in UDS.
        POST /goods
        """
        payload: Dict[str, Any] = {
            "name": name,
            "hidden": hidden,
            "blocked": blocked,
        }
        if node_id is not None:
            payload["nodeId"] = node_id
        if external_id is not None:
            payload["externalId"] = external_id

        if isinstance(data, (GoodsItemType, GoodsCategoryType, GoodsVaryingItemType)):
            payload["data"] = data.model_dump(exclude_none=True)
        else:
            payload["data"] = data

        res = self.client.post("/goods", json=payload)
        return GoodsDetailed.model_validate(res)

    def update(
        self,
        goods_id: int,
        name: Optional[str] = None,
        data: Optional[Union[GoodsItemType, GoodsCategoryType, GoodsVaryingItemType, Dict[str, Any]]] = None,
        node_id: Optional[int] = None,
        external_id: Optional[str] = None,
        hidden: Optional[bool] = None,
        blocked: Optional[bool] = None,
    ) -> GoodsDetailed:
        """
        Update goods or category by internal UDS ID.
        PUT /goods/{id}
        """
        payload: Dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if hidden is not None:
            payload["hidden"] = hidden
        if blocked is not None:
            payload["blocked"] = blocked
        if node_id is not None:
            payload["nodeId"] = node_id
        if external_id is not None:
            payload["externalId"] = external_id

        if data is not None:
            if isinstance(data, (GoodsItemType, GoodsCategoryType, GoodsVaryingItemType)):
                payload["data"] = data.model_dump(exclude_none=True)
            else:
                payload["data"] = data

        res = self.client.put(f"/goods/{goods_id}", json=payload)
        return GoodsDetailed.model_validate(res)

    def update_by_external_id(
        self,
        external_id: str,
        name: Optional[str] = None,
        data: Optional[Union[GoodsItemType, GoodsCategoryType, GoodsVaryingItemType, Dict[str, Any]]] = None,
        node_id: Optional[int] = None,
        hidden: Optional[bool] = None,
        blocked: Optional[bool] = None,
    ) -> GoodsDetailed:
        """
        Update goods or category by external ID.
        PUT /goods/external/{externalId}
        """
        payload: Dict[str, Any] = {}
        if name is not None:
            payload["name"] = name
        if hidden is not None:
            payload["hidden"] = hidden
        if blocked is not None:
            payload["blocked"] = blocked
        if node_id is not None:
            payload["nodeId"] = node_id

        if data is not None:
            if isinstance(data, (GoodsItemType, GoodsCategoryType, GoodsVaryingItemType)):
                payload["data"] = data.model_dump(exclude_none=True)
            else:
                payload["data"] = data

        res = self.client.put(f"/goods/external/{external_id}", json=payload)
        return GoodsDetailed.model_validate(res)

    def delete(self, goods_id: int) -> None:
        """
        Delete goods or category by internal UDS ID.
        DELETE /goods/{id}
        """
        self.client.delete(f"/goods/{goods_id}")

    def delete_by_external_id(self, external_id: str) -> None:
        """
        Delete goods or category by external ID.
        DELETE /goods/external/{externalId}
        """
        self.client.delete(f"/goods/external/{external_id}")

    def get_image_upload_url(self, category: str = "GOODS") -> ImageUploadResponse:
        """
        Generate S3 presigned URL for image upload.
        POST /image-upload-url
        """
        res = self.client.post("/image-upload-url", json={"category": category})
        return ImageUploadResponse.model_validate(res)

    def upload_image(self, image_data: bytes, content_type: str = "image/jpeg") -> str:
        """
        High-level helper: Generates presigned URL, uploads image bytes, and returns imageId.
        """
        presigned = self.get_image_upload_url()
        headers = dict(presigned.headers)
        headers["Content-Type"] = content_type

        upload_res = requests.request(
            method=presigned.method,
            url=presigned.url,
            headers=headers,
            data=image_data,
            timeout=30.0,
        )
        upload_res.raise_for_status()
        return presigned.imageId
