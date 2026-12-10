import csv
import io
import json
import sys
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import audit_proptech_deal_ops_pack as A  # noqa: E402

PACK_ZIP = ROOT / "products" / "proptech-deal-ops-pack" / "files" / "proptech-deal-ops-pack.zip"
SAMPLE = "proptech-deal-ops-pack_sample_500.csv"
CALC = "proptech-deal-ops-pack_calculator.csv"
WORKFLOW = "proptech-deal-ops-pack_workflow.json"


def product(**over):
    base = {
        "name": A.TITLE, "price": A.PRICE_CENTS, "short_url": A.LISTING_URL, "published": True,
        "tags": list(A.TAGS),
        "description": "<p><strong>PropTech Rental Deal &amp; Comps Ops Pack</strong> is a pack.</p>",
        "files": [{"name": "proptech-deal-ops-pack.zip", "size": len(PACK_ZIP.read_bytes())}],
    }
    base.update(over)
    return base


def rewrite(replacements: dict[str, bytes]) -> bytes:
    """The committed pack with some entries replaced, the way a broken deliverable would ship."""
    out = io.BytesIO()
    with zipfile.ZipFile(PACK_ZIP) as src, zipfile.ZipFile(out, "w") as dst:
        for name in src.namelist():
            dst.writestr(name, replacements.get(name, src.read(name)))
    return out.getvalue()


class AuditTest(unittest.TestCase):
    def test_the_committed_pack_passes(self):
        self.assertEqual(A.audit(product(), PACK_ZIP.read_bytes()), [])

    def test_price_and_title_mismatches_are_named(self):
        findings = A.audit(product(price=4900, name="Rental Pack"), PACK_ZIP.read_bytes())
        self.assertTrue(any("price" in f for f in findings), findings)
        self.assertTrue(any("title" in f for f in findings), findings)

    def test_a_truncated_tag_fails_the_audit(self):
        tags = ["proptech real"] + [t for t in A.TAGS if t != "proptech"][:4]
        findings = A.audit(product(tags=tags), PACK_ZIP.read_bytes())
        self.assertTrue(any("tag" in f.lower() for f in findings), findings)

    def test_the_old_placeholder_dataset_fails(self):
        """The exact class of bug this audit exists for: 500 invented rows behind a 'rental comps' listing."""
        header = "id,entity_name,metric_value,currency,captured_at\n"
        rows = "".join(
            f"proptech-deal-ops-pack-{i:04d},Proptech Real Estate Record {i},{50.0 + i / 4:.2f},USD,2026-12-01T09:15:00Z\n"
            for i in range(1, 501)
        )
        findings = A.audit(product(), rewrite({SAMPLE: (header + rows).encode()}))
        joined = " ".join(findings)
        self.assertIn("placeholder", joined)
        self.assertIn("header", joined)
        self.assertIn("markets", joined)

    def test_a_row_with_impossible_rent_math_fails(self):
        with zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())) as zf:
            rows = list(csv.DictReader(io.StringIO(zf.read(SAMPLE).decode())))
        rows[0]["rent_per_sqft"] = "9.99"  # no longer asking rent / square feet
        buf = io.StringIO()
        writer = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
        findings = A.audit(product(), rewrite({SAMPLE: buf.getvalue().encode()}))
        self.assertTrue(any("rent per sqft" in f for f in findings), findings)

    def test_a_pasted_number_in_the_calculator_fails(self):
        with zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())) as zf:
            calc = zf.read(CALC).decode()
        calc = calc.replace("Model,Cap rate,=C22/C7,share,", "Model,Cap rate,0.06,share,")
        findings = A.audit(product(), rewrite({CALC: calc.encode()}))
        self.assertTrue(any("pasted numbers" in f or "row 23" in f for f in findings), findings)

    def test_a_workflow_without_a_sheet_target_fails(self):
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())).read(WORKFLOW))
        for node in workflow["nodes"]:
            if node["name"] == "Append to Comps sheet":
                node["parameters"]["documentId"]["value"] = ""
        findings = A.audit(product(), rewrite({WORKFLOW: json.dumps(workflow).encode()}))
        self.assertTrue(any("documentId" in f for f in findings), findings)

    def test_a_workflow_omitting_a_comps_column_fails(self):
        workflow = json.loads(zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())).read(WORKFLOW))
        for node in workflow["nodes"]:
            if node["name"] == "Parse comps CSV":
                node["parameters"]["jsCode"] = node["parameters"]["jsCode"].replace("already_net:", "dropped_col:")
        findings = A.audit(product(), rewrite({WORKFLOW: json.dumps(workflow).encode()}))
        self.assertTrue(any("already_net" in f for f in findings), findings)

    def test_a_stale_playbook_count_fails(self):
        with zipfile.ZipFile(io.BytesIO(PACK_ZIP.read_bytes())) as zf:
            playbook = zf.read("PLAYBOOK.md").decode().replace("52 ZIP codes", "60 ZIP codes")
        findings = A.audit(product(), rewrite({"PLAYBOOK.md": playbook.encode()}))
        self.assertTrue(any("52 ZIP codes" in f for f in findings), findings)

    def test_a_page_that_lost_the_price_fails(self):
        findings = A.audit(product(), PACK_ZIP.read_bytes(), page_html="<html><body>PropTech Rental Deal & Comps Ops Pack n8n Comps</body></html>")
        self.assertTrue(any("$79" in f for f in findings), findings)


if __name__ == "__main__":
    unittest.main()
