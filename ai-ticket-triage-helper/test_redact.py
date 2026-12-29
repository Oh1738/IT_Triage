"""Tests for redact(). Run with:  python -m unittest -v test_redact"""
import json
import unittest
from pathlib import Path

from triage import redact

SAMPLES_FILE = Path(__file__).with_name("sample_tickets.json")


class RedactTests(unittest.TestCase):
    def check(self, cases):
        """Each case is (input, expected output)."""
        for text, expected in cases:
            with self.subTest(text=text):
                self.assertEqual(redact(text), expected)

    def test_emails(self):
        self.check([
            ("Mail dana.levi@example.com today", "Mail [EMAIL] today"),
            ("I am a.b+it@mail.example.co.il.", "I am [EMAIL]."),
        ])

    def test_israeli_phone_formats(self):
        numbers = [
            "052-1234567", "052-123-4567", "0521234567", "052 123 4567",
            "03-1234567", "(03) 123-4567", "077-123-4567", "1-800-123-456",
            "+972-52-123-4567", "+972 (0)52 123 4567", "972521234567",
        ]
        self.check([(f"Call {n} now", "Call [PHONE] now") for n in numbers])

    def test_other_phone_formats(self):
        numbers = ["+1 (555) 123-4567", "+44 20 7946 0958", "555-123-4567"]
        self.check([(f"Call {n} now", "Call [PHONE] now") for n in numbers])

    def test_numbers_glued_to_hebrew_prefixes(self):
        self.check([
            ("תתקשרו ל0521234567", "תתקשרו ל[PHONE]"),
            ("הכתובת ה10.0.0.5", "הכתובת ה[IP]"),
        ])

    def test_ip_addresses(self):
        self.check([
            ("My IP is 192.168.1.50.", "My IP is [IP]."),
            ("Server 10.0.0.255 is down", "Server [IP] is down"),
            ("IPv6 fe80::1c2a:3b4c:5d6e:7f80 here", "IPv6 [IP] here"),
        ])

    def test_passwords(self):
        self.check([
            ("password: xyz", "password: [PASSWORD]"),
            ("Password=Abc123!", "Password=[PASSWORD]"),
            ("my password is Summer2026! ok", "my password is [PASSWORD] ok"),
            ("password is: hunter2", "password is: [PASSWORD]"),
            ('pwd: "two words here"', "pwd: [PASSWORD]"),
            ("password for the VPN is Qwerty99", "password for the VPN is [PASSWORD]"),
            ("my password is not!easy", "my password is [PASSWORD]"),
        ])

    def test_normal_text_is_not_changed(self):
        texts = [
            "My password is not working.",
            "The password is expired",
            "My password was reset yesterday",
            "Meeting at 10:30:00 on 2026-12-29",
            "Windows 10.0.19045, error 0x80070005",
            "Ticket INC0031234567 has 25 users",
        ]
        self.check([(t, t) for t in texts])

    def test_locked_account_sample_hides_everything_private(self):
        samples = json.loads(SAMPLES_FILE.read_text(encoding="utf-8"))
        locked = next(s["text"] for s in samples if s["id"] == "locked")
        cleaned = redact(locked)
        for secret in ("Summer2026!", "maya.katz@example.com", "555-0173"):
            self.assertNotIn(secret, cleaned)
        for tag in ("[PASSWORD]", "[EMAIL]", "[PHONE]"):
            self.assertIn(tag, cleaned)


if __name__ == "__main__":
    unittest.main()
