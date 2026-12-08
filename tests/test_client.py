import unittest
from django_uds.client import UDSClient
from django_uds.exceptions import (
    UDSAuthError,
    UDSInvalidChecksumError,
    UDSInsufficientFundsError,
    UDSValidationError,
    raise_for_uds_error,
)
from django_uds.schemas.common import round_half_up, round_down_points


class ClientTestCase(unittest.TestCase):
    def test_client_auth_header(self):
        client = UDSClient(company_id="1234", api_key="token")
        self.assertEqual(client.auth_header, "Basic MTIzNDp0b2tlbg==")

    def test_build_headers(self):
        client = UDSClient(company_id="1234", api_key="token")
        headers = client.build_headers()
        self.assertEqual(headers["Authorization"], "Basic MTIzNDp0b2tlbg==")
        self.assertEqual(headers["Accept"], "application/json")
        self.assertIn("X-Origin-Request-Id", headers)
        self.assertIn("X-Timestamp", headers)

    def test_rounding_rules(self):
        self.assertEqual(round_half_up(100.555), 100.56)
        self.assertEqual(round_half_up(100.554), 100.55)
        self.assertEqual(round_half_up(10.0), 10.0)

        self.assertEqual(round_down_points(99.999), 99.99)
        self.assertEqual(round_down_points(100.00), 100.00)
        self.assertEqual(round_down_points(50.456), 50.45)

    def test_error_code_mapping(self):
        with self.assertRaises(UDSInvalidChecksumError):
            raise_for_uds_error(400, {"errorCode": "invalidChecksum", "message": "Checksum mismatch"})

        with self.assertRaises(UDSInsufficientFundsError):
            raise_for_uds_error(400, {"errorCode": "insufficientFunds", "message": "Not enough points"})

        with self.assertRaises(UDSValidationError):
            raise_for_uds_error(400, {"errorCode": "badRequest", "message": "Invalid field"})

        with self.assertRaises(UDSAuthError):
            raise_for_uds_error(401, {"errorCode": "unauthorized", "message": "Unauthorized"})


if __name__ == "__main__":
    unittest.main()
