"""
Django Webhook Views for UDS Partner API events.
Verifies X-Signature, parses payload, and dispatches Django signals.
"""
import json
import logging
from typing import Any, Dict

try:
    from django.http import HttpResponse, JsonResponse
    from django.utils.decorators import method_decorator
    from django.views import View
    from django.views.decorators.csrf import csrf_exempt
except ImportError:
    View = object
    csrf_exempt = lambda f: f

from django_uds.exceptions import UDSWebhookSignatureError
from django_uds.schemas.operations import Operation
from django_uds.schemas.customers import Customer
from django_uds.schemas.orders import GoodsOrderDetailed
from .verifier import verify_webhook_signature
from .signals import (
    uds_operation_created,
    uds_participant_created,
    uds_goods_order_created,
)

logger = logging.getLogger("django_uds.webhooks")


class BaseUDSWebhookView(View):
    """
    Base view for UDS webhooks with signature verification and error handling.
    """

    @method_decorator(csrf_exempt)
    def dispatch(self, request, *args, **kwargs):
        return super().dispatch(request, *args, **kwargs)

    def verify_request(self, request) -> bool:
        signature = request.headers.get("X-Signature") or request.META.get("HTTP_X_SIGNATURE")
        request_id = request.headers.get("X-RequestId") or request.META.get("HTTP_X_REQUESTID")
        timestamp = request.headers.get("X-Timestamp") or request.META.get("HTTP_X_TIMESTAMP")

        try:
            return verify_webhook_signature(
                signature=signature,
                request_id=request_id,
                timestamp=timestamp,
            )
        except UDSWebhookSignatureError as e:
            logger.error("Webhook signature check failed: %s", str(e))
            return False

    def parse_payload(self, request) -> Dict[str, Any]:
        try:
            body = request.body.decode("utf-8")
            return json.loads(body) if body else {}
        except Exception as e:
            logger.error("Failed to parse webhook JSON body: %s", str(e))
            return {}


class OperationWebhookView(BaseUDSWebhookView):
    """
    Receives 'operation created' webhook (/api/v2/events/operation).
    """

    def post(self, request, *args, **kwargs):
        if not self.verify_request(request):
            return JsonResponse({"error": "Invalid signature"}, status=403)

        payload = self.parse_payload(request)
        try:
            # Payload contains operation object
            operation = Operation.model_validate(payload)
            if uds_operation_created:
                uds_operation_created.send(
                    sender=self.__class__,
                    operation=operation,
                    raw_payload=payload,
                )
        except Exception as e:
            logger.exception("Error processing UDS operation webhook: %s", e)

        # UDS expects 200 OK within 5 seconds to avoid retries
        return HttpResponse("OK", status=200)


class ParticipantWebhookView(BaseUDSWebhookView):
    """
    Receives 'new participant' webhook (/api/v2/events/participant).
    """

    def post(self, request, *args, **kwargs):
        if not self.verify_request(request):
            return JsonResponse({"error": "Invalid signature"}, status=403)

        payload = self.parse_payload(request)
        try:
            customer = Customer.model_validate(payload)
            if uds_participant_created:
                uds_participant_created.send(
                    sender=self.__class__,
                    customer=customer,
                    raw_payload=payload,
                )
        except Exception as e:
            logger.exception("Error processing UDS participant webhook: %s", e)

        return HttpResponse("OK", status=200)


class GoodsOrderWebhookView(BaseUDSWebhookView):
    """
    Receives 'new goods order' webhook (/api/v2/events/goods-order).
    """

    def post(self, request, *args, **kwargs):
        if not self.verify_request(request):
            return JsonResponse({"error": "Invalid signature"}, status=403)

        payload = self.parse_payload(request)
        try:
            order = GoodsOrderDetailed.model_validate(payload)
            if uds_goods_order_created:
                uds_goods_order_created.send(
                    sender=self.__class__,
                    order=order,
                    raw_payload=payload,
                )
        except Exception as e:
            logger.exception("Error processing UDS goods order webhook: %s", e)

        return HttpResponse("OK", status=200)
