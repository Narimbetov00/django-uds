import unittest
from django_uds.webhooks.verifier import (
    compute_webhook_signature,
    verify_webhook_signature,
)
from django_uds.exceptions import UDSWebhookSignatureError


class WebhooksTestCase(unittest.TestCase):
    def test_official_webhook_signature_vector(self):
        """
        Test against exact example from official UDS Partner API v2 specification:
        X-RequestId: bf7d19b0-8e3c-4d55-98ba-2783915957b3
        X-Timestamp: 2018-10-22T13:52:46,769Z
        Client-Id: 123456
        Api-Key: ZWY5ZmI4ZjQtNTgxMC00M2M3LWE2YTYtZGVhMDRmZTAwNzQxCg==
        Expected signature: dc8d4416d3e01a40fd10f1c7bf3f4754
        """
        request_id = "bf7d19b0-8e3c-4d55-98ba-2783915957b3"
        timestamp = "2018-10-22T13:52:46,769Z"
        company_id = "123456"
        api_key = "ZWY5ZmI4ZjQtNTgxMC00M2M3LWE2YTYtZGVhMDRmZTAwNzQxCg=="

        sig = compute_webhook_signature(
            request_id=request_id,
            timestamp=timestamp,
            company_id=company_id,
            api_key=api_key,
        )
        self.assertEqual(sig, "dc8d4416d3e01a40fd10f1c7bf3f4754")

        # Verify function returns True
        self.assertTrue(
            verify_webhook_signature(
                signature="dc8d4416d3e01a40fd10f1c7bf3f4754",
                request_id=request_id,
                timestamp=timestamp,
                company_id=company_id,
                api_key=api_key,
            )
        )

    def test_invalid_signature_raises_error(self):
        with self.assertRaises(UDSWebhookSignatureError):
            verify_webhook_signature(
                signature="wrong_signature",
                request_id="abc",
                timestamp="2026-01-01",
                company_id="123",
                api_key="key",
            )


if __name__ == "__main__":
    unittest.main()
