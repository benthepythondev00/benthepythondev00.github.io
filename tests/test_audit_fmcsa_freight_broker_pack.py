import csv
import html
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_fmcsa_freight_broker_pack as A  # noqa: E402

PACK_ZIP = ROOT / "products" / "fmcsa-freight-broker-intake-pack" / "files" / "fmcsa-freight-broker-intake-pack.zip"
SAMPLE = "fmcsa-freight-broker-intake-pack_sample_600.csv"
WORKFLOW = "fmcsa-freight-broker-intake-pack_workflow.json"
PLAYBOOK = "PLAYBOOK.md"


def product(**over):
    base = {
        "id": A.L.PRODUCT_ID,
        "name": A.L.TITLE,
        "price": A.L.PRICE_CENTS,
        "currency": "usd",
        "published": True,
        "short_url": A.L.LISTING_URL,
        "tags": list(A.L.TAGS),
        "description": A.L.description_html(),
        "custom_summary": None,
        "files": [{"name": A.L.FILE_NAME, "size": len(PACK_ZIP.read_bytes()),
                   "url": "https://files.gumroad.com/attachments/demo"}],
    }
    base.update(over)
    return base


def public_page(prod=None, **over):
    p = prod or product()
    public = {
        "id": p["id"], "long_url": A.L.LISTING_URL, "is_published": True, "name": p["name"],
        "price_cents": p["price"], "currency_code": "usd", "native_type": "digital",
        "description_html": p["description"], "summary": p.get("custom_summary"),
        "file_summaries": {"product": {"count": len(p["files"]),
                                        "total_size": sum(f["size"] for f in p["files"])}},
        "covers": [{"type": "image", "url": "https://public-files.gumroad.com/cover",
                    "width": 670, "height": 670}],
    }
    public.update(over)
    return f'<div data-page="{html.escape(json.dumps({"props": {"product": public}}))}"></div>'


def rewrite(replacements: dict[str, bytes]) -> bytes:
    out = io.BytesIO()
    with zipfile.ZipFile(PACK_ZIP) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            dst.writestr(name, replacements.get(name, src.read(name)))
    return out.getvalue()


class AuditTest(unittest.TestCase):
    def test_the_committed_pack_passes(self):
        self.assertEqual(A.audit(product(), PACK_ZIP.read_bytes(), public_page()), [])

    def test_price_title_and_tag_mismatches_are_named(self):
        tags = ["broken tag over 19 chars"] + [t for t in A.L.TAGS if t != "freight broker"]
        findings = A.audit(product(price=8900, name="Wrong Pack", tags=tags), PACK_ZIP.read_bytes())
        joined = " ".join(findings)
        self.assertIn("price", joined)
        self.assertIn("title", joined)
        self.assertIn("tag", joined.lower())

    def test_the_old_placeholder_dataset_fails(self):
        header = "id,entity_name,metric_value,currency,captured_at\n"
        rows = "".join(f"sample-{i},Freight Logistics Record {i},{100 + i},USD,2026-12-01T09:00:00Z\n"
                       for i in range(1, 601))
        findings = A.audit(product(), rewrite({SAMPLE: (header + rows).encode()}))
        joined = " ".join(findings)
        self.assertIn("placeholder", joined)
        self.assertIn("header", joined)
        self.assertIn("not the current deterministic build", joined)

    def test_a_tampered_decision_fails_the_sample_check(self):
        with zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())) as zf:
            rows = list(csv.DictReader(io.StringIO(zf.read(SAMPLE).decode())))
        rows[3]["vetting_decision"] = "HOLD" if rows[3]["vetting_decision"] == "PASS" else "PASS"
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        findings = A.audit(product(), rewrite({SAMPLE: buf.getvalue().encode()}))
        self.assertTrue(any("vetting_decision" in f for f in findings), findings)

    def test_a_tampered_rule_threshold_and_code_node_fail(self):
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())).read(WORKFLOW))
        for node in workflow["nodes"]:
            if node["name"] == "Vetting Rules":
                node["parameters"]["assignments"]["assignments"][1]["value"] = 500000
            if node["name"] == "Score & Decide":
                node["parameters"]["jsCode"] = node["parameters"]["jsCode"].replace(
                    "const decision = hard.length ? 'HOLD' : (soft.length ? 'REVIEW' : 'PASS');",
                    "const decision = 'PASS';")
        findings = A.audit(product(), rewrite({WORKFLOW: json.dumps(workflow).encode()}))
        joined = " ".join(findings)
        self.assertIn("Vetting Rules node values", joined)
        self.assertIn("n8n Code node disagrees", joined)

    def test_a_workflow_without_a_sheet_target_fails(self):
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())).read(WORKFLOW))
        for node in workflow["nodes"]:
            if node["name"] == "Append Hold Queue":
                node["parameters"]["sheetName"]["value"] = ""
        findings = A.audit(product(), rewrite({WORKFLOW: json.dumps(workflow).encode()}))
        self.assertTrue(any("Append Hold Queue" in f for f in findings), findings)

    def test_a_stale_zip_byte_and_playbook_claim_fail(self):
        with zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())) as zf:
            playbook = zf.read(PLAYBOOK).decode().replace("$99", "$89")
        findings = A.audit(product(), rewrite({PLAYBOOK: playbook.encode()}))
        joined = " ".join(findings)
        self.assertIn("not the current deterministic build", joined)
        self.assertIn("$99", joined)

    def test_public_page_mismatch_and_missing_cover_fail(self):
        findings = A.audit(product(), PACK_ZIP.read_bytes(),
                           public_page(product(), name="Other Title", covers=[]))
        joined = " ".join(findings)
        self.assertIn("public page name", joined)
        self.assertIn("cover", joined)

    def test_seller_zip_requires_one_named_zip(self):
        self.assertEqual(A.seller_zip(product())[0], A.L.FILE_NAME)
        with self.assertRaises(ValueError):
            A.seller_zip(product(files=[]))
        with self.assertRaises(ValueError):
            A.seller_zip(product(files=[{"name": "other.zip", "size": 10, "url": "https://files.gumroad.com/a"}]))

    def test_download_seller_zip_uses_bearer_and_falls_back(self):
        calls = []

        def opener(url, headers=None):
            calls.append((url, dict(headers or {})))
            if len(calls) == 1:
                raise RuntimeError("bearer rejected")
            return b"zip-bytes"

        with mock.patch.object(A, "token", return_value="test-token"):
            self.assertEqual(A.download_seller_zip(product(), opener=opener), b"zip-bytes")
        self.assertEqual(calls[0][1].get("Authorization"), "Bearer test-token")
        self.assertEqual(len(calls), 2)


if __name__ == "__main__":
    unittest.main()
