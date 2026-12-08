"""
Django URLs for UDS Webhooks.
Configure your endpoint URL in UDS Admin -> Integration settings.
"""
try:
    from django.urls import path
    from .views import (
        OperationWebhookView,
        ParticipantWebhookView,
        GoodsOrderWebhookView,
    )

    urlpatterns = [
        path("operation/", OperationWebhookView.as_view(), name="uds_webhook_operation"),
        path("participant/", ParticipantWebhookView.as_view(), name="uds_webhook_participant"),
        path("goods-order/", GoodsOrderWebhookView.as_view(), name="uds_webhook_goods_order"),
    ]
except ImportError:
    urlpatterns = []
