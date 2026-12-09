"""The n8n workflow and the report must agree: the buyer runs the same arithmetic in both places.

This runs the workflow's own Code nodes through scripts/run_n8n_code_node.mjs (the local stand-in for
clicking "Test step") on the pack's sample CSV, then holds the output against the figures the report
page carries. A divergence between the delivered JS and the builder's Python is a bug either way: the
buyer's email would say one number and their report another.
"""
import csv
import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_agency_client_reporting_pack as B  # noqa: E402

PACK = ROOT / "products" / "agency-client-reporting-pack"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"
WORKFLOW = PACK / B.WORKFLOW
SAMPLE = PACK / B.SAMPLE
ALERTS = PACK / B.ALERTS
INDEX = PACK / B.REPORT / "index.html"


def page_payload() -> dict:
    import re
    html = INDEX.read_text(encoding="utf-8")
    return json.loads(re.search(r'<script type="application/json" id="kpi-data">(.*?)</script>', html, re.S).group(1))


def sample_items() -> list[dict]:
    rows = list(csv.DictReader(io.StringIO(SAMPLE.read_text(encoding="utf-8"))))
    for row in rows:
        for field in ("impressions", "clicks", "conversions"):
            row[field] = int(row[field])
        for field in ("cost_usd", "revenue_usd"):
            row[field] = float(row[field])
    return rows


def run_node(name: str, items: list[dict], settings: dict | None = None) -> list | dict:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        rows_path, settings_path = tmp / "rows.json", tmp / "settings.json"
        rows_path.write_text(json.dumps(items), encoding="utf-8")
        settings_path.write_text(json.dumps(settings if settings is not None else json.loads(ALERTS.read_text())),
                                 encoding="utf-8")
        out = subprocess.run(["node", str(HARNESS), str(WORKFLOW), name, str(rows_path), str(settings_path)],
                             capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        raise AssertionError(f"{name} failed in node: {out.stderr[-1500:]}")
    return json.loads(out.stdout)


class WorkflowMatchesReport(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = sample_items()
        cls.config = json.loads(ALERTS.read_text(encoding="utf-8"))
        cls.out = run_node("Parse KPI CSV", [{"data": SAMPLE.read_text(encoding="utf-8")}], cls.config)
        cls.computed = [item["json"] for item in run_node("Compute KPIs and alerts", cls.items, cls.config)]
        cls.page = page_payload()

    def test_the_parse_node_returns_one_item_per_channel_day(self):
        self.assertEqual(len(self.out), 300)
        self.assertEqual(self.out[0]["json"]["channel"], "Google Ads")
        self.assertIsInstance(self.out[0]["json"]["cost_usd"], float)

    def test_the_code_node_returns_one_item_per_client(self):
        self.assertEqual([item["client"] for item in self.computed],
                         [c["name"] for c in B.CLIENTS])

    def test_every_kpi_matches_the_report(self):
        for item in self.computed:
            page = self.page["views"][item["client"]]["totals"]
            for field in ("spend", "leads", "clicks", "impressions", "revenue"):
                self.assertAlmostEqual(float(item["kpis"][field]), float(page[field]), places=1,
                                       msg=f"{item['client']} {field}")
            for field in ("cpl", "roas", "ctr_pct", "budget_used_pct"):
                self.assertAlmostEqual(float(item["kpis"][field]), float(page[field]), places=2,
                                       msg=f"{item['client']} {field}")

    def test_the_same_alerts_fire_with_the_same_severity_and_size(self):
        page_alerts = {(a["client"], a["rule"]): a for a in self.page["alerts"]}
        fired = {}
        for item in self.computed:
            for alert in item["alerts"]:
                fired[(item["client"], alert["rule"])] = alert
        self.assertEqual(set(fired), set(page_alerts), "the workflow and the report disagree on what fired")
        for key, alert in fired.items():
            self.assertEqual(alert["severity"], page_alerts[key]["severity"], key)
            self.assertEqual(alert["headline"], page_alerts[key]["headline"], key)
            self.assertEqual(alert["detail"], page_alerts[key]["detail"], key)

    def test_a_data_change_moves_both_implementations_the_same_way(self):
        """Double one client's spend: the workflow must raise the same budget alert the report would."""
        changed = json.loads(json.dumps(self.items))
        for row in changed:
            if row["client"] == "Bluebird Bakery":
                row["cost_usd"] = round(row["cost_usd"] * 3, 2)
        fired = {a["rule"] for item in run_node("Compute KPIs and alerts", changed, self.config)
                 for a in item["json"]["alerts"] if item["json"]["client"] == "Bluebird Bakery"}
        self.assertIn("budget_over", fired)
        self.assertIn("cpl_over_target", fired)

    def test_zero_lead_days_in_workflow_sums_unequal_daily_spends(self):
        """The JS leadless() loop must accumulate daily spend and reset between runs."""
        gap = [r for r in self.items if r["client"] == "Northwind Dental" and r["date"] in (f"{B.MONTH}-18", f"{B.MONTH}-19")]
        expected = round(sum(float(r["cost_usd"]) for r in gap), 2)
        nw = next(item for item in self.computed if item["client"] == "Northwind Dental")
        nw_alert = next(a for a in nw["alerts"] if a["rule"] == "zero_lead_days")
        self.assertIn(f"${expected:,.2f}", nw_alert["detail"])

        changed = json.loads(json.dumps(self.items))
        overrides = {
            f"{B.MONTH}-02": (150.00, 0),
            f"{B.MONTH}-05": (111.11, 0),
            f"{B.MONTH}-06": (222.22, 0),
            f"{B.MONTH}-07": (333.33, 0),
        }
        for row in changed:
            if row["client"] != "Bluebird Bakery":
                continue
            if row["date"] in overrides:
                spend, leads = overrides[row["date"]]
                row["cost_usd"] = spend if row["channel"] == "Google Ads" else 0.0
                row["conversions"] = leads
                row["revenue_usd"] = 0.0
        bb = next(item["json"] for item in run_node("Compute KPIs and alerts", changed, self.config)
                  if item["json"]["client"] == "Bluebird Bakery")
        bb_alert = next(a for a in bb["alerts"] if a["rule"] == "zero_lead_days")
        self.assertEqual(bb_alert["headline"], "3 days with spend and no leads")
        self.assertIn("$666.66 of spend on 5, 6 and 7 November", bb_alert["detail"])


if __name__ == "__main__":
    unittest.main()
