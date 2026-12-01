import importlib.util
import unittest
from datetime import date
from unittest.mock import patch
from urllib.error import HTTPError
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "scripts" / "search_notices.py"
SPEC = importlib.util.spec_from_file_location("search_notices", SCRIPT)
search_notices = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(search_notices)


class SearchNoticesTests(unittest.TestCase):
    def setUp(self):
        self.payload = search_notices.build_payload(
            "2026-10-01", "2026-10-30", "节能评估", "", 10, 1
        )

    def test_default_window_uses_inclusive_30_days(self):
        self.assertEqual(
            search_notices.default_window(date(2026, 10, 30)),
            (date(2026, 10, 1), date(2026, 10, 30)),
        )

    def test_successful_empty_page_is_not_an_error(self):
        response = {
            "code": 200,
            "subCode": "0000000000",
            "data": {"pageId": 1, "pageNumber": 10, "hasNext": False,
                     "total": 0, "data": []},
        }
        result = search_notices.parse_response(response, 1, 10)
        self.assertEqual(result["returnedCount"], 0)
        self.assertFalse(result["hasNext"])

    def test_business_failure_is_not_reported_as_empty(self):
        with self.assertRaises(search_notices.QueryError):
            search_notices.parse_response({"code": 200, "subCode": "denied"}, 1, 10)

    def test_malformed_list_is_not_reported_as_empty(self):
        response = {"code": 200, "subCode": "0000000000", "data": {"pageId": 1, "hasNext": False}}
        with self.assertRaises(search_notices.QueryError):
            search_notices.parse_response(response, 1, 10)

    def test_rejects_unverified_server_hosts(self):
        with self.assertRaises(search_notices.QueryError):
            search_notices.validate_server_url("https://example.com")

    def test_payload_requests_only_a_small_first_page(self):
        self.assertEqual(self.payload["pageId"], 1)
        self.assertEqual(self.payload["pageNumber"], 10)
        self.assertEqual(self.payload["className"], "招标信息,采购意向")

    def test_zero_page_size_echo_does_not_block_manual_continuation(self):
        response = {
            "code": 200,
            "subCode": "0000000000",
            "data": {"pageId": 1, "pageNumber": 0, "hasNext": True,
                     "total": 21, "data": [{"id": 7, "publishTime": "2026-10-20 10:00:00"}]},
        }
        result = search_notices.parse_response(response, 1, 10)
        self.assertTrue(result["manual_continuation_available"])
        self.assertEqual(result["next_page"], 2)
        self.assertFalse(result["continuation_verified"])

    def test_http_error_does_not_leak_api_key_or_url(self):
        secret = "test-secret-value"
        error = HTTPError(
            "https://gate.gov-bid.com/path?key=" + secret,
            403,
            "Forbidden",
            hdrs=None,
            fp=None,
        )
        with patch.object(search_notices, "build_opener") as opener_factory:
            opener_factory.return_value.open.side_effect = error
            with self.assertRaises(search_notices.QueryError) as caught:
                search_notices.fetch_page(self.payload, secret, "https://gate.gov-bid.com")
        self.assertNotIn(secret, str(caught.exception))
        self.assertNotIn("gate.gov-bid.com", str(caught.exception))


if __name__ == "__main__":
    unittest.main()
