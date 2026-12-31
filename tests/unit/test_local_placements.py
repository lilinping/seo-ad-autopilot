"""Exercise the stand-alone placement review without importing the web app."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "apps/api/seo_ad_autopilot/skills/ad_slot_auditor.py"
EXAMPLE = ROOT / "examples/placements.json"


class LocalPlacementTests(unittest.TestCase):
    def review(self, pages):
        with tempfile.TemporaryDirectory() as cwd:
            source = Path(cwd, "input.json")
            source.write_text(json.dumps(pages), encoding="utf-8")
            result = subprocess.run(
                [sys.executable, "-BES", str(SCRIPT), str(source)],
                check=False,
                capture_output=True,
                text=True,
                cwd=cwd,
                timeout=10,
            )
            self.assertEqual([source], list(Path(cwd).iterdir()))
            return result

    def test_article_and_purchase_flow(self):
        pages = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        result = self.review(pages)
        self.assertEqual(0, result.returncode, result.stderr)
        report = result.stdout
        self.assertIn("article  proceed", report)
        self.assertIn("review   .post-content  0.725", report)
        self.assertIn("exclude  .sidebar  User-specified exclusion", report)
        self.assertIn("exclude  .signup-form  Lead generation form", report)
        self.assertIn("checkout  no_ads", report)
        self.assertIn("exclude  .checkout-cta  Primary purchase CTA", report)
        self.assertIn("exclude  .payment-form  Checkout / payment flow", report)
        self.assertEqual(1, report.count("review   "))
        self.assertNotIn("All 0 candidates", report)

        pages["article"]["exclude_selectors"].append(".post-content")
        changed = self.review(pages)
        self.assertEqual(0, changed.returncode, changed.stderr)
        self.assertIn("article  no_ads", changed.stdout)
        self.assertNotIn("review   ", changed.stdout)

    def test_missing_evidence_cannot_recommend_an_excluded_position(self):
        for missing in ({}, {"dom_snapshot": {"elements": []}}):
            with self.subTest(missing=missing):
                result = self.review(
                    {
                        "unknown": {
                            "url": "https://example.invalid",
                            "exclude_selectors": [".sidebar"],
                            **missing,
                        }
                    }
                )
                self.assertEqual(2, result.returncode)
                self.assertIn("dom_snapshot.elements", result.stderr)
                self.assertEqual("", result.stdout)

    def test_no_partial_report_for_an_unidentifiable_block(self):
        pages = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        pages["checkout"]["dom_snapshot"]["elements"][0]["selector"] = " "
        result = self.review(pages)
        self.assertEqual(2, result.returncode)
        self.assertIn("nonempty selector", result.stderr)
        self.assertEqual("", result.stdout)

    def test_below_threshold_differs_from_excluded(self):
        block = {
            "tag": "div",
            "selector": ".content",
            "text_density": 0.8,
            "has_interactive": True,
        }
        result = self.review({"dense": {"dom_snapshot": {"elements": [block]}}})
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("no_ads", result.stdout)
        self.assertIn("No candidate reached the threshold (0.6).", result.stdout)
        self.assertNotIn("exclude", result.stdout)
