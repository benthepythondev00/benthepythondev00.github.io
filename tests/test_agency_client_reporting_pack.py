"""The pack a buyer downloads has to be true: numbers that add up, a workflow that runs, a report that
shows what the CSV says. These tests recompute the figures from the CSV with their own arithmetic, so a
bug in the builder cannot hide behind the builder's own maths.
"""
import ast
import csv
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_agency_client_reporting_pack as B  # noqa: E402

PACK = ROOT / "products" / "agency-client-reporting-pack"
REPORT = PACK / "report"
SAMPLE = PACK / B.SAMPLE
WORKFLOW = PACK / B.WORKFLOW
CALC = PACK / B.CALC
ALERTS = PACK / B.ALERTS
ZIP_PATH = PACK / "files" / B.ZIP_NAME
INDEX = REPORT / "index.html"
MONTH = B.MONTH


def rows() -> list[dict[str, str]]:
    return list(csv.DictReader(io.StringIO(SAMPLE.read_text(encoding="utf-8"))))


def payload() -> dict:
    html = INDEX.read_text(encoding="utf-8")
    match = re.search(r'<script type="application/json" id="kpi-data">(.*?)</script>', html, re.S)
    assert match, "the report has no kpi-data payload"
    return json.loads(match.group(1))


def calculator_values() -> dict[int, float]:
    """Evaluate column C the way a spreadsheet would: numbers or =C<row> arithmetic."""
    values: dict[int, float] = {}
    for i, row in enumerate(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))), start=1):
        if i == 1 or len(row) < 3:
            continue
        cell = row[2].strip()
        if not cell.startswith("="):
            values[i] = float(cell)
            continue
        expr = cell[1:]
        for ref in sorted({int(m) for m in re.findall(r"C(\d+)", expr)}, reverse=True):
            if ref not in values:
                raise ValueError(f"row {i} refers to C{ref} before it is computed")
            expr = re.sub(rf"C{ref}(?!\d)", repr(values[ref]), expr)
        tree = ast.parse(expr, mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub,
                   ast.Mult, ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


class SampleData(unittest.TestCase):
    def test_header_and_columns_are_the_pipeline_contract(self):
        first = SAMPLE.read_text(encoding="utf-8").splitlines()[0]
        self.assertEqual(first.split(","), B.SAMPLE_COLUMNS)

    def test_300_rows_over_five_clients_two_channels_and_30_days(self):
        data = rows()
        self.assertEqual(len(data), 300)
        self.assertEqual(len({r["client"] for r in data}), 5)
        self.assertEqual({r["channel"] for r in data}, {"Google Ads", "Meta Ads"})
        self.assertEqual({r["date"] for r in data}, set(B.days()))
        keys = [(r["date"], r["client"], r["channel"]) for r in data]
        self.assertEqual(len(keys), len(set(keys)), "a channel-day is duplicated")

    def test_no_placeholder_rows_and_every_number_parses(self):
        text = SAMPLE.read_text(encoding="utf-8")
        for junk in ("Dev Data Record", "Record 1", "metric_value", "entity_name", "lorem", "TBD"):
            self.assertNotIn(junk, text)
        for r in rows():
            self.assertGreater(int(r["impressions"]), 0)
            self.assertGreater(int(r["clicks"]), 0)
            self.assertGreater(float(r["cost_usd"]), 0)
            self.assertGreaterEqual(int(r["conversions"]), 0)
            self.assertGreaterEqual(float(r["revenue_usd"]), 0)
            self.assertLessEqual(int(r["clicks"]), int(r["impressions"]))

    def test_revenue_is_leads_times_that_client_order_value(self):
        aov = {c["name"]: float(c["aov"]) for c in B.CLIENTS}
        for r in rows():
            self.assertAlmostEqual(float(r["revenue_usd"]), int(r["conversions"]) * aov[r["client"]], places=2)

    def test_the_two_planted_faults_are_in_the_data(self):
        gap = [r for r in rows() if r["client"] == "Northwind Dental" and r["date"] in (f"{MONTH}-18", f"{MONTH}-19")]
        self.assertTrue(gap)
        self.assertEqual({int(r["conversions"]) for r in gap}, {0}, "the tracking gap lost its zero-lead days")
        meta_last_week = [r for r in rows() if r["client"] == "Halcyon Fitness" and r["channel"] == "Meta Ads"
                          and r["date"] >= f"{MONTH}-24"]
        meta_before = [r for r in rows() if r["client"] == "Halcyon Fitness" and r["channel"] == "Meta Ads"
                       and r["date"] < f"{MONTH}-24"]
        cpl = lambda rs: sum(float(r["cost_usd"]) for r in rs) / max(1, sum(int(r["conversions"]) for r in rs))  # noqa: E731
        self.assertGreater(cpl(meta_last_week), cpl(meta_before) * 1.25, "the cost-per-lead spike is gone")


class ReportFigures(unittest.TestCase):
    """What the screen shows, against a value worked out by hand from the seeded data."""

    def setUp(self):
        self.data = rows()
        self.page = payload()

    def test_month_totals_match_a_hand_sum(self):
        spend = round(sum(float(r["cost_usd"]) for r in self.data), 2)
        leads = sum(int(r["conversions"]) for r in self.data)
        revenue = round(sum(float(r["revenue_usd"]) for r in self.data), 2)
        kpis = self.page["views"]["all"]["kpis"]
        self.assertEqual(kpis[0]["value"], f"${spend:,.2f}")
        self.assertEqual(kpis[1]["value"], f"{leads:,}")
        self.assertEqual(kpis[2]["value"], f"${round(spend / leads, 2):,.2f}")
        self.assertEqual(kpis[3]["value"], f"${revenue:,.2f}")

    def test_each_client_row_matches_its_own_hand_sum(self):
        for row in self.page["clients"]:
            mine = [r for r in self.data if r["client"] == row["name"]]
            spend = sum(float(r["cost_usd"]) for r in mine)
            leads = sum(int(r["conversions"]) for r in mine)
            self.assertEqual(row["spend"], f"${spend:,.2f}")
            self.assertEqual(row["leads"], f"{leads:,}")
            self.assertEqual(row["cpl"], f"${round(spend / leads, 2):,.2f}")
            target = float(next(c["target_cpl"] for c in B.CLIENTS if c["name"] == row["name"]))
            variance = round(spend / leads - target, 2)
            signed = ("+" if variance > 0 else "-") + f"${abs(variance):,.2f}"
            self.assertEqual(row["variance"], signed)

    def test_channel_split_matches_a_hand_sum(self):
        for channel in ("Google Ads", "Meta Ads"):
            mine = [r for r in self.data if r["channel"] == channel]
            spend = sum(float(r["cost_usd"]) for r in mine)
            leads = sum(int(r["conversions"]) for r in mine)
            clicks = sum(int(r["clicks"]) for r in mine)
            impressions = sum(int(r["impressions"]) for r in mine)
            shown = next(c for c in self.page["views"]["all"]["channels"] if c["channel"] == channel)
            self.assertEqual(shown["spend_label"], f"${spend:,.2f}")
            self.assertEqual(shown["leads"], f"{leads:,}")
            self.assertEqual(shown["cpl_label"], f"${round(spend / leads, 2):,.2f}")
            self.assertEqual(shown["ctr_label"], f"{100 * clicks / impressions:.2f}%")

    def test_every_bar_sits_where_its_own_daily_cost_per_lead_puts_it(self):
        view = self.page["views"]["all"]
        axis = view["axis_top"]
        for day in view["daily"]:
            mine = [r for r in self.data if r["date"] == day["date"]]
            spend = sum(float(r["cost_usd"]) for r in mine)
            leads = sum(int(r["conversions"]) for r in mine)
            if leads == 0:
                self.assertIsNone(day["cpl"])
                continue
            self.assertAlmostEqual(day["cpl"], round(spend / leads, 2), places=2)
            self.assertAlmostEqual(day["height_pct"], round(100 * day["cpl"] / axis, 1), places=1)

    def test_the_last_seven_days_are_the_ones_marked_current(self):
        view = self.page["views"]["all"]
        current = [d["date"] for d in view["daily"] if d["current"]]
        self.assertEqual(current, B.days()[-7:])

    def test_the_chart_names_its_baseline_and_the_bars_never_leave_the_plot(self):
        for name, view in self.page["views"].items():
            self.assertIn("dashed line:", view["chart_caption"], name)
            self.assertIn("target", view["ref_label"], name)
            self.assertGreater(view["ref_pct"], 0.0, f"{name} target line below plot")
            self.assertLessEqual(view["ref_pct"], 100.0, f"{name} target line overflows the plot")
            for day in view["daily"]:
                self.assertLessEqual(day["height_pct"], 100.0, f"{name} {day['date']} overflows the plot")
            self.assertLessEqual(view["axis_top"], 1000)

    def test_the_finding_names_the_client_the_alert_belongs_to(self):
        self.assertIn("Halcyon Fitness", self.page["views"]["all"]["finding"])
        northwind = self.page["views"]["Northwind Dental"]["finding"]
        self.assertIn("Northwind Dental", northwind)
        self.assertIn("2 days with spend and no leads", northwind)

    def test_client_facing_report_has_no_raw_filenames_or_code_tags(self):
        visible = re.sub(r'<script[^>]*>.*?</script>', '', INDEX.read_text(encoding="utf-8"), flags=re.S)
        self.assertNotIn("<code>", visible)
        self.assertIsNone(re.search(r"[a-z0-9_-]+\.(csv|json)\b", visible), "raw filename leaked into client report")
        self.assertNotIn("agency-client-reporting-pack_", visible)

    def test_playbook_rule_defaults_match_alerts_config(self):
        playbook = (PACK / "PLAYBOOK.md").read_text(encoding="utf-8")
        config = json.loads(ALERTS.read_text(encoding="utf-8"))
        zero = next(r for r in config["rules"] if r["id"] == "zero_lead_days")
        want_days = int(zero["threshold"])
        want_spend = int(zero["min_spend_per_day"])
        self.assertIn(f"{want_days} days, ${want_spend}", playbook)
        self.assertIn(f"spend over ${want_spend} and no leads", playbook)


class Alerts(unittest.TestCase):
    def setUp(self):
        self.rows = rows()
        self.config = json.loads(ALERTS.read_text(encoding="utf-8"))
        self.alerts = B.evaluate_alerts(self.rows, self.config)

    def test_the_sample_raises_exactly_the_five_intended_alerts(self):
        got = {(a["client"], a["rule"]) for a in self.alerts}
        self.assertEqual(got, {
            ("Halcyon Fitness", "cpl_over_target"),
            ("Halcyon Fitness", "cpl_week_spike"),
            ("Northwind Dental", "zero_lead_days"),
            ("Marlow & Finch", "ctr_below_floor"),
            ("Verde Landscaping", "budget_under"),
        })
        self.assertFalse([a for a in self.alerts if a["client"] == "Bluebird Bakery"])

    def test_high_severity_is_sorted_first(self):
        severities = [a["severity"] for a in self.alerts]
        self.assertEqual(severities, sorted(severities, key=lambda s: {"high": 0, "medium": 1}[s]))

    def test_each_rule_fires_only_because_its_condition_holds(self):
        """Loosen every threshold and no alert may survive: nothing is hardcoded to the sample."""
        loose = json.loads(json.dumps(self.config))
        for rule in loose["rules"]:
            if rule["id"] == "cpl_over_target":
                rule["margin"] = 100.0
            elif rule["id"] == "budget_over":
                rule["threshold"] = 1000.0
            elif rule["id"] == "budget_under":
                rule["threshold"] = 0.0
            elif rule["id"] == "ctr_below_floor":
                rule["threshold_by_channel"] = {"Google Ads": 0.0, "Meta Ads": 0.0}
            elif rule["id"] == "zero_lead_days":
                rule["threshold"] = 999
            elif rule["id"] == "cpl_week_spike":
                rule["threshold"] = 1000.0
        self.assertEqual(B.evaluate_alerts(self.rows, loose), [])

    def test_each_alert_names_the_numbers_that_made_it_fire(self):
        for alert in self.alerts:
            self.assertRegex(alert["headline"], r"\d", alert["id"])
            self.assertRegex(alert["detail"], r"\d", alert["id"])
            self.assertIn(alert["severity"], {"high", "medium"})
            self.assertNotIn("None", alert["headline"] + alert["detail"])

    def test_the_page_and_the_alert_evaluation_agree(self):
        page = payload()
        self.assertEqual([(a["client"], a["rule"]) for a in page["alerts"]],
                         [(a["client"], a["rule"]) for a in self.alerts])
        self.assertEqual(page["views"]["all"]["alert_counts"],
                         {"all": 5, "high": 2})

    def test_the_page_shows_one_alert_row_per_alert(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertEqual(html.count('<li class="alert"'), len(self.alerts))

    def test_zero_lead_days_sums_unequal_daily_spends(self):
        """A multi-day zero-lead run must sum every day's spend, not multiply the last day's spend."""
        gap = [r for r in self.rows if r["client"] == "Northwind Dental" and r["date"] in (f"{MONTH}-18", f"{MONTH}-19")]
        expected = round(sum(float(r["cost_usd"]) for r in gap), 2)
        alert = next(a for a in self.alerts if a["client"] == "Northwind Dental" and a["rule"] == "zero_lead_days")
        self.assertIn(f"${expected:,.2f}", alert["detail"])

        synthetic = [
            {"date": f"{MONTH}-02", "cost_usd": 150.00, "conversions": 0},
            {"date": f"{MONTH}-03", "cost_usd": 180.00, "conversions": 2},
            {"date": f"{MONTH}-05", "cost_usd": 120.50, "conversions": 0},
            {"date": f"{MONTH}-06", "cost_usd": 345.25, "conversions": 0},
            {"date": f"{MONTH}-07", "cost_usd": 110.00, "conversions": 0},
        ]
        got = B.leadless_run(synthetic, 100.0)
        self.assertEqual(got["days"], 3)
        self.assertEqual(got["dates"], [f"{MONTH}-05", f"{MONTH}-06", f"{MONTH}-07"])
        self.assertEqual(got["spend"], 575.75)


class Workflow(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.nodes = {n["name"]: n for n in self.workflow["nodes"]}

    def test_every_node_carries_the_parameters_its_job_needs(self):
        """The old workflow's nodes were `parameters: {}`; each node now names its own required fields."""
        required = {
            "Monthly schedule": ["rule"],
            "Targets and thresholds": ["jsCode"],
            "Fetch KPI rows": ["url", "options"],
            "Parse KPI CSV": ["jsCode"],
            "Compute KPIs and alerts": ["jsCode"],
            "Any alerts?": ["conditions"],
            "Email the digest": ["fromEmail", "toEmail", "subject", "html"],
            "Append alert log": ["operation", "documentId", "sheetName", "columns"],
        }
        for name, keys in required.items():
            params = self.nodes[name]["parameters"]
            for key in keys:
                self.assertIn(key, params, f"{name} has no {key}")
                self.assertNotIn(params[key], ({}, [], ""), f"{name}.{key} is empty")

    def test_the_nodes_that_send_start_disabled(self):
        for name in ("Email the digest", "Append alert log"):
            self.assertTrue(self.nodes[name].get("disabled"), f"{name} would fire without credentials")

    def test_connections_only_reference_nodes_that_exist_and_none_is_orphaned(self):
        wired = set()
        for source, outputs in self.workflow["connections"].items():
            self.assertIn(source, self.nodes)
            wired.add(source)
            for branch in outputs["main"]:
                for link in branch:
                    self.assertIn(link["node"], self.nodes, f"{source} points at a missing node")
                    wired.add(link["node"])
        for name, node in self.nodes.items():
            if node["type"] == "n8n-nodes-base.stickyNote":
                continue
            self.assertIn(name, wired, f"{name} is not wired to anything")

    def test_the_fetch_node_reads_the_committed_sample(self):
        node = self.nodes["Fetch KPI rows"]
        self.assertTrue(node["parameters"]["url"].endswith("/" + B.SAMPLE))
        self.assertIn("/products/agency-client-reporting-pack/", node["parameters"]["url"])

    def test_the_thresholds_are_the_same_list_as_the_alerts_file(self):
        code = self.nodes["Targets and thresholds"]["parameters"]["jsCode"]
        embedded = json.loads(re.search(r"json: (\{.*\}) \}\]", code, re.S).group(1))
        self.assertEqual(embedded, json.loads(ALERTS.read_text(encoding="utf-8")))

    def test_the_code_node_holds_the_shared_core_between_its_markers(self):
        code = self.nodes["Compute KPIs and alerts"]["parameters"]["jsCode"]
        self.assertIn("// <core>", code)
        self.assertIn("// </core>", code)
        self.assertIn("function summarise", code)


class Calculator(unittest.TestCase):
    def test_every_model_and_summary_row_is_a_formula(self):
        rows_ = list(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))))
        static = [r[1] for r in rows_[1:] if r[0] in ("Model", "Summary") and not r[2].startswith("=")]
        self.assertEqual(static, [], "a calculator row is a pasted number, not a formula")

    def test_the_sample_numbers_recompute_by_hand(self):
        values = calculator_values()
        # 6 clients x 1 report = 6; 6 x 3.5 h = 21; 6 x 25 min = 2.5 h; 21 - 2.5 = 18.5
        self.assertAlmostEqual(values[7], 6.0)
        self.assertAlmostEqual(values[8], 21.0)
        self.assertAlmostEqual(values[9], 2.5)
        self.assertAlmostEqual(values[10], 18.5)
        self.assertAlmostEqual(values[11], 18.5 * 65)
        self.assertAlmostEqual(values[12], 18.5 * 65 * 12)
        self.assertAlmostEqual(values[14], 49 / (18.5 * 65))
        self.assertAlmostEqual(values[15], 49 / (18.5 * 65) * 30)
        self.assertAlmostEqual(values[16], (18.5 * 65 * 12) / 49)


class Docs(unittest.TestCase):
    def test_notion_blueprint_defines_the_two_databases_and_three_views(self):
        text = (PACK / "NOTION_TEMPLATE.md").read_text(encoding="utf-8")
        for needle in ("`Client KPI`", "`Alert log`", "`Clients this month`", "`Open alerts`",
                       "`Month summary`", "CPL", "Variance", "Status", "Severity", "Rule"):
            self.assertIn(needle, text)
        self.assertGreaterEqual(text.count("| Formula |"), 3, "the blueprint has no formula properties")

    def test_playbook_names_every_file_and_every_rule(self):
        text = (PACK / "PLAYBOOK.md").read_text(encoding="utf-8")
        for name in B.PACK_FILES:
            self.assertIn(name.split("/")[-1], text, f"the playbook does not list {name}")
        for rule in B.RULES:
            self.assertIn(rule["id"], text, f"the playbook does not document {rule['id']}")

    def test_the_prose_carries_no_em_dashes(self):
        for name in ("README.md", "PLAYBOOK.md", "NOTION_TEMPLATE.md"):
            text = (PACK / name).read_text(encoding="utf-8")
            self.assertNotIn("\u2014", text, f"{name} has an em dash")
            self.assertNotIn("\u2013", text, f"{name} has an en dash")


class PackFiles(unittest.TestCase):
    def test_the_zip_holds_every_promised_file_and_nothing_else(self):
        with zipfile.ZipFile(ZIP_PATH) as zf:
            self.assertEqual(sorted(zf.namelist()), sorted(B.PACK_FILES))
            for name in B.PACK_FILES:
                self.assertGreater(len(zf.read(name)), 100, f"{name} is empty")
            self.assertEqual(zf.read(B.SAMPLE), SAMPLE.read_bytes())
            self.assertEqual(zf.read(f"{B.REPORT}/index.html"), INDEX.read_bytes())

    def test_the_page_needs_no_network(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertNotRegex(html, r'(src|href)="https?://', "the report loads something from the network")
        for name in ("app.css", "app.js"):
            self.assertFalse(re.search(rf'url\(\s*["\']?https?://', (REPORT / name).read_text(encoding="utf-8")))

    def test_the_page_has_one_title_and_one_heading_per_section(self):
        html = INDEX.read_text(encoding="utf-8")
        self.assertEqual(html.count("<h1"), 1)
        for heading in ("Cost per lead per day", "Channel split", "Alerts", "Clients", "What raises an alert"):
            self.assertIn(heading, html)

    def test_a_rebuild_from_the_template_reproduces_the_committed_pack(self):
        """Guards the class of bug this audit exists for: a hand-edited artifact that no longer builds."""
        with tempfile.TemporaryDirectory() as tmp:
            fresh = Path(tmp)
            for name in ("README.md", "PLAYBOOK.md", "NOTION_TEMPLATE.md", f"{B.REPORT}/template.html",
                         f"{B.REPORT}/app.css", f"{B.REPORT}/app.js"):
                (fresh / name).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(PACK / name, fresh / name)
            B.build(fresh)
            for name in [*B.PACK_FILES, f"files/{B.ZIP_NAME}"]:
                self.assertEqual((PACK / name).read_bytes(), (fresh / name).read_bytes(), f"{name} has drifted")


if __name__ == "__main__":
    unittest.main()
