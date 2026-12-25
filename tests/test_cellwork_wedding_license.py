"""Unit tests for Cellwork Wedding Suite buyer license, cross-list copy, and ZIP packaging."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import package_cellwork_wedding_license as pkg  # noqa: E402
import update_gumroad_listing as listing  # noqa: E402

LICENSE_FILE = ROOT / "products" / "cellwork-wedding-suite" / "LICENSE"
CROSS_LIST_COPY = ROOT / "products" / "cellwork-wedding-suite" / "cross-list-copy.md"
BOOKS_TWIN = ROOT / "books" / "cellwork-wedding-suite.md"

FORBIDDEN_STEERING_DOMAINS = (
    "gumroad.com",
    "lemonsqueezy.com",
    "polar.sh",
    "payhip.com",
    "buy.stripe.com",
    "checkout.stripe.com",
    "paypal.me",
    "paddle.com",
    "etsy.com",
    "listingrail.com",
)


def _make_sample_suite_zip(dest: Path) -> Path:
    """Create a minimal valid Cellwork wedding ZIP with en/de manifests."""
    en_payload = b"en-workbook-bytes"
    de_payload = b"de-workbook-bytes"
    en_manifest = {
        "artifacts": [
            {
                "relative_path": "excel/cellwork-wedding-suite-en.xlsx",
                "sha256": hashlib.sha256(en_payload).hexdigest(),
                "size_bytes": len(en_payload),
            }
        ]
    }
    de_manifest = {
        "artifacts": [
            {
                "relative_path": "excel/cellwork-wedding-suite-de.xlsx",
                "sha256": hashlib.sha256(de_payload).hexdigest(),
                "size_bytes": len(de_payload),
            }
        ]
    }
    with zipfile.ZipFile(dest, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("wedding-suite/en/excel/cellwork-wedding-suite-en.xlsx", en_payload)
        zf.writestr("wedding-suite/en/manifest.json", json.dumps(en_manifest))
        zf.writestr("wedding-suite/de/excel/cellwork-wedding-suite-de.xlsx", de_payload)
        zf.writestr("wedding-suite/de/manifest.json", json.dumps(de_manifest))
    return dest


class TestCellworkWeddingLicense(unittest.TestCase):
    def test_license_file_contains_required_terms_and_no_dashes(self):
        self.assertTrue(LICENSE_FILE.is_file())
        text = LICENSE_FILE.read_text(encoding="utf-8")
        lower = text.lower()
        for phrase in (
            "one-time purchase",
            "personal and single-business use",
            "no resale or redistribution",
            "60-day money-back guarantee",
            "not legal, financial",
        ):
            self.assertIn(phrase, lower, f"missing phrase in LICENSE: {phrase}")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)

    def test_cross_list_copy_has_license_guarantee_and_no_steering(self):
        self.assertTrue(CROSS_LIST_COPY.is_file())
        text = CROSS_LIST_COPY.read_text(encoding="utf-8")
        lower = text.lower()
        for phrase in (
            "$39 one-time purchase",
            "personal and single-business use",
            "no resale or redistribution",
            "60-day money-back guarantee",
            "wedding-suite/license",
            "14 linked",
            "225 verified live formulas",
            "100-page printable a4",
            "english and german",
        ):
            self.assertIn(phrase, lower, f"missing phrase in cross-list copy: {phrase}")
        for domain in FORBIDDEN_STEERING_DOMAINS:
            self.assertNotIn(domain, lower, f"forbidden off-platform steering domain: {domain}")
        self.assertNotIn("\u2014", text)
        self.assertNotIn("\u2013", text)

    def test_books_markdown_twin_states_buyer_license(self):
        text = BOOKS_TWIN.read_text(encoding="utf-8").lower()
        self.assertIn("personal and single-business use", text)
        self.assertIn("no resale or redistribution", text)
        self.assertIn("license", text)
        self.assertIn("$39.00 one-time", text)
        self.assertIn("60 days", text)

    def test_gumroad_description_passes_verify_with_license(self):
        self.assertEqual(
            listing.verify(listing.WEDDING_DESCRIPTION, "wedding", listing.WEDDING_CENTS),
            [],
        )

    def test_build_licensed_zip_injects_license_deterministically_and_preserves_manifests(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            in_zip = _make_sample_suite_zip(root / "in.zip")
            out1 = root / "out1.zip"
            out2 = root / "out2.zip"

            res1 = pkg.build_licensed_zip(in_zip, out1, LICENSE_FILE)
            res2 = pkg.build_licensed_zip(in_zip, out2, LICENSE_FILE)

            self.assertEqual(res1["entries"], 5)
            self.assertEqual(res1["manifestArtifactsVerified"], 2)
            self.assertEqual(res1["manifestArtifactMismatches"], 0)
            self.assertEqual(res1["licenseEntry"], "wedding-suite/LICENSE")
            self.assertEqual(res1["licenseSha256"], pkg.sha256_file(LICENSE_FILE))
            self.assertEqual(res1["outputSha256"], res2["outputSha256"])

            # Re-running on an already-licensed ZIP is idempotent (no duplicate LICENSE entry)
            out3 = root / "out3.zip"
            res3 = pkg.build_licensed_zip(out1, out3, LICENSE_FILE)
            self.assertEqual(res3["entries"], 5)
            self.assertEqual(res3["outputSha256"], res1["outputSha256"])

            with zipfile.ZipFile(out1, "r") as zf:
                self.assertEqual(zf.read("wedding-suite/LICENSE"), LICENSE_FILE.read_bytes())

    def test_paid_zip_is_not_committed_in_public_repo(self):
        self.assertFalse((ROOT / "products" / "cellwork-wedding-suite" / "cellwork-wedding-suite.zip").exists())


if __name__ == "__main__":
    unittest.main()
