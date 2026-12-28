import unittest

from main import create_table, escape_markdown, format_lookup_response, validate_public_ip


class TestIPLookupBot(unittest.TestCase):
    def test_valid_public_ipv4(self) -> None:
        ok, ip = validate_public_ip("8.8.8.8")
        self.assertTrue(ok)
        self.assertEqual(ip, "8.8.8.8")

    def test_rejects_private_and_loopback_ips(self) -> None:
        for ip in ("127.0.0.1", "10.0.0.1", "192.168.1.1"):
            ok, msg = validate_public_ip(ip)
            self.assertFalse(ok)
            self.assertIn("public", msg.lower())

    def test_rejects_invalid_ip(self) -> None:
        ok, msg = validate_public_ip("not-an-ip")
        self.assertFalse(ok)
        self.assertIn("invalid", msg.lower())

    def test_create_table_skips_empty_dict(self) -> None:
        self.assertEqual(create_table("EMPTY", {"A": None, "B": ""}), "")

    def test_format_lookup_response_contains_fields_and_map(self) -> None:
        report = format_lookup_response(
            "8.8.8.8",
            {
                "IP Address": "8.8.8.8",
                "Organization": "Google LLC",
                "City": "Mountain View",
                "Country": "United States",
                "Latitude": 37.386,
                "Longitude": -122.0838,
            },
        )
        self.assertIn("Google LLC", report)
        self.assertIn("Mountain View", report)
        self.assertIn("maps.google.com/?q=37.386,-122.0838", report)

    def test_escape_markdown(self) -> None:
        self.assertEqual(escape_markdown("a_b*c"), r"a\_b\*c")


if __name__ == "__main__":
    unittest.main()
