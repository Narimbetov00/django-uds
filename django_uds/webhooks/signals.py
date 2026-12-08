"""
Django Signals for UDS Webhook Events.
Other Django applications (e.g. Regos, CRM, Warehouse) can connect via @receiver.
"""
try:
    from django.dispatch import Signal

    # Sent when a purchase/reward/refund operation is created in UDS
    uds_operation_created = Signal()  # providing_args=["operation", "raw_payload"]

    # Sent when a new customer registers in the company
    uds_participant_created = Signal()  # providing_args=["customer", "raw_payload"]

    # Sent when a new goods order is placed in the UDS marketplace
    uds_goods_order_created = Signal()  # providing_args=["order", "raw_payload"]

except ImportError:
    # Standalone Python without Django
    uds_operation_created = None
    uds_participant_created = None
    uds_goods_order_created = None
