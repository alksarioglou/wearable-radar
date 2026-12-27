"""Contract tests for the researcher's handoff to the comparison tool."""
import unittest
from pathlib import Path

from radar import index, read, report

ROOT = Path(__file__).parent
BASE = read(ROOT / "baseline.json")
ROW = next(iter(BASE.values()))


class RadarTests(unittest.TestCase):
    def compare(self, **updates):
        return report(index([ROW]), index([ROW | updates]))

    def test_demo(self):
        output = report(BASE, read(ROOT / "current.json"))
        self.assertIn("USD 129", output)
        self.assertIn("shipping · Paired phone required", output)
        self.assertIn("## Coverage gaps", output)
        self.assertNotIn("GB / Voice reminders", output)

    def test_refresh_is_silent(self):
        output = self.compare(observed="2026-04-02", source="https://example.org/new")
        self.assertIn("No material changes.", output)

    def test_missing_is_not_withdrawn(self):
        output = report(BASE, {})
        self.assertIn("Coverage gaps", output)
        self.assertNotIn("withdrawn", output)

    def test_explicit_withdrawal(self):
        self.assertIn("withdrawn", self.compare(status="withdrawn"))

    def test_new_market_is_independent(self):
        output = self.compare(market="DE")
        self.assertIn("first observed", output)
        self.assertNotIn("→", output)

    def test_input_order_is_irrelevant(self):
        self.assertEqual(report({}, BASE), report({}, index(list(reversed(BASE.values())))))

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate"):
            index([ROW, ROW])

    def test_stale_evidence_rejected(self):
        with self.assertRaisesRegex(ValueError, "predates"):
            self.compare(observed="2025-01-01")

    def test_invalid_claims(self):
        for bad in ({"source": "http://example.org"}, {"source": "https://a/>"},
                    {"status": "rumor"}, {"value": ""}, {"observed": "yesterday"},
                    {"market": None}, {"unexpected": True}):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                index([ROW | bad])

    def test_markdown_is_escaped(self):
        self.assertIn(r"\[free\]", self.compare(value="[free](link)"))


if __name__ == "__main__":
    unittest.main()
