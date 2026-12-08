import unittest
from unittest.mock import MagicMock
from django_uds.client import UDSClient
from django_uds.schemas.settings import CompanySettings
from django_uds.schemas.customers import CustomerDetail
from django_uds.schemas.operations import PurchaseCalcResponse, Operation
from django_uds.schemas.goods import GoodsDetailed
from django_uds.schemas.orders import GoodsOrderDetailed
from django_uds.schemas.common import TagModel


class ServicesTestCase(unittest.TestCase):
    def setUp(self):
        self.client = UDSClient(company_id="123", api_key="abc")

    def test_settings_service_mock(self):
        self.client.get = MagicMock(return_value={
            "id": 123,
            "name": "Test Company",
            "currency": "UZS",
            "promoCode": "TEST1234",
            "baseDiscountPolicy": "CHARGE_SCORES",
            "loyaltyProgramSettings": {
                "membershipTiers": [],
                "referralCashbackRates": [0.05, 0.03, 0.01]
            },
            "purchaseByPhone": True,
            "usePointsByPhone": False
        })

        settings = self.client.settings.get()
        self.assertIsInstance(settings, CompanySettings)
        self.assertEqual(settings.id, 123)
        self.assertEqual(settings.name, "Test Company")
        self.assertEqual(settings.currency, "UZS")
        self.assertTrue(settings.purchaseByPhone)

    def test_customer_find_mock(self):
        self.client.get = MagicMock(return_value={
            "uid": "cust_12345",
            "displayName": "Alisher Navoiy",
            "phone": "+998901234567",
            "participant": {
                "id": 1001,
                "points": 50000.0,
                "discountRate": 0.05,
                "cashbackRate": 0.05,
            }
        })

        cust = self.client.customers.find(code="123456")
        self.assertIsInstance(cust, CustomerDetail)
        self.assertEqual(cust.displayName, "Alisher Navoiy")
        self.assertEqual(cust.participant.points, 50000.0)

    def test_operations_calc_mock(self):
        self.client.post = MagicMock(return_value={
            "user": {
                "uid": "cust_12345",
                "displayName": "Alisher Navoiy"
            },
            "purchase": {
                "maxPoints": 15000.0,
                "total": 100000.0,
                "skipLoyaltyTotal": 0.0,
                "points": 15000.0,
                "cash": 85000.0,
                "cashbackAmount": 4250.0
            }
        })

        calc = self.client.operations.calc(code="123456", total=100000.0, points=15000.0)
        self.assertIsInstance(calc, PurchaseCalcResponse)
        self.assertEqual(calc.purchase.cash, 85000.0)
        self.assertEqual(calc.purchase.cashbackAmount, 4250.0)

    def test_operations_create_mock(self):
        self.client.post = MagicMock(return_value={
            "id": 99999,
            "dateCreated": "2026-10-14T11:00:00Z",
            "action": "PURCHASE",
            "state": "NORMAL",
            "points": 15000.0,
            "total": 100000.0,
            "cash": 85000.0
        })

        op = self.client.operations.create(
            code="123456",
            total=100000.0,
            cash=85000.0,
            points=15000.0
        )
        self.assertIsInstance(op, Operation)
        self.assertEqual(op.id, 99999)
        self.assertEqual(op.total, 100000.0)
        self.assertEqual(op.cash, 85000.0)

    def test_goods_service_mock(self):
        self.client.get = MagicMock(return_value={
            "id": 555,
            "name": "Coca-Cola 1.5L",
            "externalId": "REGOS_12345",
            "data": {
                "type": "ITEM",
                "price": 14000.0,
                "sku": "CC-15"
            }
        })

        item = self.client.goods.get_by_external_id("REGOS_12345")
        self.assertIsInstance(item, GoodsDetailed)
        self.assertEqual(item.name, "Coca-Cola 1.5L")
        self.assertEqual(item.externalId, "REGOS_12345")

    def test_orders_service_mock(self):
        self.client.get = MagicMock(return_value={
            "id": 777,
            "dateCreated": "2026-10-14T11:00:00Z",
            "orderStatus": "NEW",
            "total": 50000.0,
            "cash": 45000.0,
            "points": 5000.0,
            "items": []
        })

        order = self.client.orders.get(777)
        self.assertIsInstance(order, GoodsOrderDetailed)
        self.assertEqual(order.id, 777)
        self.assertEqual(order.orderStatus, "NEW")

    def test_tags_service_mock(self):
        self.client.get = MagicMock(return_value=[
            {"id": 1, "name": "VIP"},
            {"id": 2, "name": "Wholesale"}
        ])

        tags = self.client.tags.list()
        self.assertEqual(len(tags), 2)
        self.assertIsInstance(tags[0], TagModel)
        self.assertEqual(tags[0].name, "VIP")


if __name__ == "__main__":
    unittest.main()
