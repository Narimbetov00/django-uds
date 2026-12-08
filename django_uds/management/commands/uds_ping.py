"""
Django management command to test UDS credentials and connectivity.
Usage:
    python manage.py uds_ping
"""
from django.core.management.base import BaseCommand
from django_uds.client import UDSClient
from django_uds.exceptions import UDSError


class Command(BaseCommand):
    help = "Test connection to UDS Partner API and print company loyalty configuration."

    def add_arguments(self, parser):
        parser.add_argument("--company-id", type=str, help="Override company ID")
        parser.add_argument("--api-key", type=str, help="Override API key")

    def handle(self, *args, **options):
        company_id = options.get("company_id")
        api_key = options.get("api_key")

        self.stdout.write("Testing UDS API connection...")
        client = UDSClient(company_id=company_id, api_key=api_key)

        try:
            settings = client.settings.get()
            self.stdout.write(self.style.SUCCESS("Successfully connected to UDS Partner API!"))
            self.stdout.write(f" - Company ID: {settings.id}")
            self.stdout.write(f" - Company Name: {settings.name}")
            self.stdout.write(f" - Currency: {settings.currency}")
            self.stdout.write(f" - Promo Code: {settings.promoCode}")
            self.stdout.write(f" - Discount Policy: {settings.baseDiscountPolicy}")
            self.stdout.write(f" - Purchase by Phone: {settings.purchaseByPhone}")
            self.stdout.write(f" - Use Points by Phone: {settings.usePointsByPhone}")

            if settings.loyaltyProgramSettings:
                lp = settings.loyaltyProgramSettings
                self.stdout.write(f" - Base Tier Rate: {lp.baseMembershipTier.rate if lp.baseMembershipTier else 'N/A'}%")
                self.stdout.write(f" - Total Membership Tiers: {len(lp.membershipTiers)}")
        except UDSError as e:
            self.stdout.write(self.style.ERROR(f"UDS Connection Error: {e}"))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"Unexpected error: {e}"))
