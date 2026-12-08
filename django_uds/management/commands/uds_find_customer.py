"""
Django management command to find customer in UDS.
Usage:
    python manage.py uds_find_customer --code 123456
    python manage.py uds_find_customer --phone +998901234567
"""
from django.core.management.base import BaseCommand
from django_uds.client import UDSClient
from django_uds.exceptions import UDSError


class Command(BaseCommand):
    help = "Find customer by code or phone in UDS."

    def add_arguments(self, parser):
        parser.add_argument("--code", type=str, help="Payment promo code (QR)")
        parser.add_argument("--phone", type=str, help="Customer phone number (e.g. +998901234567)")
        parser.add_argument("--uid", type=str, help="Customer UID")

    def handle(self, *args, **options):
        code = options.get("code")
        phone = options.get("phone")
        uid = options.get("uid")

        if not any([code, phone, uid]):
            self.stdout.write(self.style.ERROR("Please provide at least one of --code, --phone, or --uid."))
            return

        client = UDSClient()
        try:
            cust = client.customers.find(code=code, phone=phone, uid=uid)
            self.stdout.write(self.style.SUCCESS(f"Found customer: {cust.displayName}"))
            self.stdout.write(f" - UID: {cust.uid}")
            self.stdout.write(f" - Phone: {cust.phone}")
            if cust.participant:
                p = cust.participant
                self.stdout.write(f" - Points Balance: {p.points}")
                self.stdout.write(f" - Cashback Rate: {p.cashbackRate}%")
                self.stdout.write(f" - Discount Rate: {p.discountRate}%")
                self.stdout.write(f" - Cash Spent: {p.cashSpent}")
                if p.membershipTier:
                    self.stdout.write(f" - Tier: {p.membershipTier.name}")
        except UDSError as e:
            self.stdout.write(self.style.ERROR(f"Error finding customer: {e}"))
