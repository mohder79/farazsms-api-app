"""Mocked tests for the Faraz SMS web service client. No live calls."""

import unittest
from pathlib import Path
from unittest.mock import patch

import arazsms_api
from arazsms_api import FarazSms


ROOT = Path(__file__).resolve().parents[1]


class FakeResponse:
    def __init__(self, status_code, payload):
        self.status_code = status_code
        self._payload = payload

    def json(self):
        if isinstance(self._payload, Exception):
            raise self._payload
        return self._payload


class FarazSmsClientTests(unittest.TestCase):
    def setUp(self):
        self.client = FarazSms("test-key")

    def test_auth_header_and_base_url(self):
        self.assertEqual(self.client.base_url, "https://api.iranpayamak.com")
        self.assertEqual(self.client.headers["Api-Key"], "test-key")
        self.assertEqual(self.client.headers["Content-Type"], "application/json")
        self.assertNotIn("apikey", self.client.headers)

    @patch("arazsms_api.requests.request")
    def test_send_message_posts_simple_sms(self, request):
        request.return_value = FakeResponse(201, {"status": "success", "data": 407328, "messages": None})

        result = self.client.send_message(["+989121111111", "09122222222"], "Hello")

        self.assertEqual(result["data"], 407328)
        method, url = request.call_args.args[:2]
        self.assertEqual(method, "POST")
        self.assertEqual(url, "https://api.iranpayamak.com/ws/v1/sms/simple")
        payload = request.call_args.kwargs["json"]
        self.assertEqual(payload["text"], "Hello")
        self.assertEqual(payload["recipients"], ["09121111111", "09122222222"])
        self.assertEqual(payload["line_number"], "90008361")
        self.assertEqual(payload["number_format"], "english")
        self.assertNotIn("schedule", payload)
        self.assertEqual(request.call_args.kwargs["headers"]["Api-Key"], "test-key")

    @patch("arazsms_api.requests.request")
    def test_send_message_accepts_a_custom_line_and_schedule(self, request):
        request.return_value = FakeResponse(201, {"status": "success", "data": 1, "messages": None})

        self.client.send_message(
            "9120000000",
            "Later",
            line_number="2191307530",
            number_format="persian",
            schedule="2026-03-20T10:00:00Z",
        )

        payload = request.call_args.kwargs["json"]
        self.assertEqual(payload["recipients"], ["09120000000"])
        self.assertEqual(payload["line_number"], "2191307530")
        self.assertEqual(payload["number_format"], "persian")
        self.assertEqual(payload["schedule"], "2026-03-20T10:00:00Z")

    @patch("arazsms_api.requests.request")
    def test_send_pattern_posts_pattern_sms_and_keeps_warnings(self, request):
        body = {
            "status": "success",
            "data": 99,
            "messages": None,
            "warnings": [
                {
                    "code": "service_pattern_on_non_service_line",
                    "message": "Use a service line.",
                    "remedy": "Request service activation.",
                    "suggested_lines": ["3000505"],
                }
            ],
        }
        request.return_value = FakeResponse(201, body)

        result = self.client.send_pattern("SJ3FgPrE0C", "09120000000", {"code": "1234"})

        self.assertEqual(result, body)
        method, url = request.call_args.args[:2]
        self.assertEqual(method, "POST")
        self.assertEqual(url, "https://api.iranpayamak.com/ws/v1/sms/pattern")
        payload = request.call_args.kwargs["json"]
        self.assertEqual(
            payload,
            {
                "code": "SJ3FgPrE0C",
                "recipient": "09120000000",
                "attributes": {"code": "1234"},
                "line_number": "90008361",
                "number_format": "english",
            },
        )

    @patch("arazsms_api.requests.request")
    def test_credit_reads_account_balance(self, request):
        body = {
            "status": "success",
            "message": None,
            "data": {
                "balanceAmount": 5000,
                "balanceCount": 25,
                "details": [{"count": 25, "rate": 200, "amount": 5000}],
            },
        }
        request.return_value = FakeResponse(200, body)

        self.assertEqual(self.client.credit(), body)
        method, url = request.call_args.args[:2]
        self.assertEqual(method, "GET")
        self.assertEqual(url, "https://api.iranpayamak.com/ws/v1/account/balance")
        self.assertIsNone(request.call_args.kwargs["json"])

    @patch("arazsms_api.requests.request")
    def test_delivery_check_reads_send_request_items(self, request):
        body = {"status": "success", "data": {"items": []}, "messages": None}
        request.return_value = FakeResponse(200, body)

        result = self.client.Delivery_check(407328, status="delivered", page=2, limit=10)

        self.assertEqual(result, body)
        method, url = request.call_args.args[:2]
        self.assertEqual(method, "GET")
        self.assertEqual(url, "https://api.iranpayamak.com/ws/v1/send_request/407328/items")
        self.assertEqual(
            request.call_args.kwargs["params"],
            {"status": "delivered", "page": 2, "limit": 10},
        )

    @patch("arazsms_api.requests.request")
    def test_error_envelope_is_returned(self, request):
        request.return_value = FakeResponse(
            401, {"status": "error", "data": None, "message": "Unauthorized"}
        )

        result = self.client.credit()

        self.assertEqual(result["status"], "error")
        self.assertEqual(result["message"], "Unauthorized")

    @patch("arazsms_api.requests.request")
    def test_non_json_failure_returns_status_error(self, request):
        request.return_value = FakeResponse(502, ValueError("not json"))

        result = self.client.credit()

        self.assertEqual(result, {"error": "Request failed with status code 502"})

    def test_sources_do_not_name_the_previous_endpoint(self):
        for relative in ("arazsms_api.py", "README.md", "exe_app/main.py", "exe_app/README.md"):
            text = (ROOT / relative).read_text(encoding="utf-8").lower()
            self.assertNotIn("ip" + "panel", text, relative)

    def test_desktop_app_points_at_the_documented_paths(self):
        text = (ROOT / "exe_app" / "main.py").read_text(encoding="utf-8")
        self.assertIn("https://api.iranpayamak.com", text)
        self.assertIn("https://docs.farazsms.com", text)
        self.assertIn('"Api-Key"', text)
        self.assertIn("ws/v1/sms/simple", text)
        self.assertIn("ws/v1/sms/pattern", text)
        self.assertIn("ws/v1/account/balance", text)
        self.assertIn("ws/v1/send_request/", text)
        self.assertIn("balanceAmount", text)


class MobileNormalizationTests(unittest.TestCase):
    def test_documented_local_form_is_unchanged(self):
        self.assertEqual(arazsms_api._local_mobile("09120000000"), "09120000000")

    def test_country_prefix_is_rewritten(self):
        self.assertEqual(arazsms_api._local_mobile("+989120000000"), "09120000000")
        self.assertEqual(arazsms_api._local_mobile("00989120000000"), "09120000000")
        self.assertEqual(arazsms_api._local_mobile("9120000000"), "09120000000")


if __name__ == "__main__":
    unittest.main()
