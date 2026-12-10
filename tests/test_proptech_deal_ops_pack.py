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
import build_proptech_deal_ops_pack as B  # noqa: E402

PACK = ROOT / "products" / "proptech-deal-ops-pack"
SAMPLE = PACK / "proptech-deal-ops-pack_sample_500.csv"
ZIP_PATH = PACK / "files" / "proptech-deal-ops-pack.zip"
CALC = PACK / "proptech-deal-ops-pack_calculator.csv"
NOTION = PACK / "NOTION_TEMPLATE.md"
PLAYBOOK = PACK / "PLAYBOOK.md"
WORKFLOW = PACK / "proptech-deal-ops-pack_workflow.json"
HARNESS = ROOT / "scripts" / "run_n8n_code_node.mjs"


def sample_rows():
    return list(csv.DictReader(io.StringIO(SAMPLE.read_text(encoding="utf-8"))))


def calculator_values():
    rows = list(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))))
    values = {}
    for i, row in enumerate(rows, start=1):
        if i == 1 or len(row) < 3:
            continue
        cell = row[2].strip()
        if not cell.startswith("="):
            values[i] = float(cell)
            continue
        expr = cell[1:]
        for ref in sorted({int(m) for m in re.findall(r"C(\d+)", expr)}, reverse=True):
            expr = re.sub(rf"C{ref}(?!\d)", repr(values[ref]), expr)
        tree = ast.parse(expr.replace("^", "**"), mode="eval")
        allowed = (ast.Expression, ast.BinOp, ast.UnaryOp, ast.Constant, ast.Add, ast.Sub, ast.Mult,
                   ast.Div, ast.Pow, ast.USub, ast.UAdd, ast.Load)
        if any(not isinstance(n, allowed) for n in ast.walk(tree)):
            raise ValueError(f"row {i} is not plain arithmetic: {cell}")
        values[i] = float(eval(compile(tree, "<calc>", "eval")))  # noqa: S307 - arithmetic only
    return values


def notion_formulas() -> dict[str, str]:
    out = {}
    for line in NOTION.read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) >= 3 and cells[1].lower() == "formula":
            formula = re.search(r"`([^`]+)`", cells[2])
            if formula:
                out[cells[0]] = formula.group(1)
    return out


def evaluate_notion(formula: str, props: dict[str, float]) -> float:
    """Evaluate a Notion formula built from prop(), round(), max(), pow() and arithmetic."""
    def prop(match):
        name = match.group(1)
        if name in props and isinstance(props[name], (int, float)):
            return repr(float(props[name]))
        raise KeyError(name)

    expr = re.sub(r'prop\("([^"]+)"\)', prop, formula)
    tree = ast.parse(expr, mode="eval")
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and not isinstance(node.func, ast.Name):
            raise ValueError(f"unsupported call in {formula}")
    scope = {"round": round, "max": max, "min": min, "pow": pow, "abs": abs}
    return float(eval(compile(tree, "<notion>", "eval"), {"__builtins__": {}}, scope))  # noqa: S307


class PackBuildTest(unittest.TestCase):
    def test_committed_pack_is_current(self):
        r = subprocess.run([sys.executable, "scripts/build_proptech_deal_ops_pack.py", "--check"],
                           cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("committed pack is current", r.stdout)

    def test_sample_is_exactly_the_real_snapshot_selection(self):
        """Every delivered row traces to a committed Apartments.com snapshot row, not to an invented one."""
        expected = B.select()
        rows = sample_rows()
        self.assertEqual(len(rows), 500)
        self.assertEqual(len(expected), 500)
        for built, want in zip(rows, expected):
            for col in B.COLUMNS:
                self.assertEqual(built[col], want[col], f"{built['listing_id']} {col}")

    def test_sample_covers_five_markets_and_fifty_two_zips(self):
        rows = sample_rows()
        per_market = {}
        for row in rows:
            per_market[row["metro"]] = per_market.get(row["metro"], 0) + 1
        self.assertEqual(per_market, {
            "Charlotte, NC": 100, "Nashville, TN": 100, "Orlando, FL": 100,
            "Raleigh, NC": 100, "Tampa, FL": 100,
        })
        self.assertEqual(len({row["zip"] for row in rows}), 52)
        self.assertEqual(len({row["listing_id"] for row in rows}), 500)

    def test_every_row_carries_its_own_traceable_listing_and_dated_snapshot(self):
        for row in sample_rows():
            self.assertTrue(row["listing_url"].startswith("https://www.apartments.com/"))
            self.assertEqual(row["snapshot_date"], "2026-12-06")
            self.assertIn(row["concession_verified"], ("yes", "no"))
            self.assertNotRegex(row["property_name"], r"(?i)record|sample|lorem")

    def test_rent_per_sqft_and_net_effective_rent_agree_with_the_row(self):
        for row in sample_rows():
            asking, net, sqft = float(row["asking_rent"]), float(row["net_effective_rent"]), float(row["sqft"])
            self.assertLessEqual(abs(float(row["rent_per_sqft"]) - asking / sqft), 0.006, row["listing_id"])
            self.assertLessEqual(net, asking + 0.01, row["listing_id"])
            self.assertLessEqual(abs(float(row["monthly_concession_value_usd"]) - max(0.0, asking - net)), 0.01)
            if row["already_net"] == "yes":
                self.assertEqual(float(row["monthly_concession_value_usd"]), 0.0, row["listing_id"])

    def test_free_time_rows_use_the_published_net_effective_method(self):
        checked = 0
        for row in sample_rows():
            if row["concession_type"] != "free_time" or not row["free_weeks"] or row["already_net"] == "yes":
                continue
            asking, net, weeks = float(row["asking_rent"]), float(row["net_effective_rent"]), float(row["free_weeks"])
            self.assertLessEqual(abs(net - asking * (1 - weeks / 52)), 1.5, row["listing_id"])
            checked += 1
        self.assertGreater(checked, 100, "the sample should hold a real share of weeks-free comps")

    def test_zip_is_deterministic_and_holds_exactly_the_promised_files(self):
        first = B.build(write=False)
        second = B.build(write=False)
        self.assertEqual(first["zip"], second["zip"], "a rebuild must produce the same bytes")
        with zipfile.ZipFile(io.BytesIO(ZIP_PATH.read_bytes())) as zf:
            self.assertEqual(set(zf.namelist()), {
                "NOTION_TEMPLATE.md", "PLAYBOOK.md", "proptech-deal-ops-pack_calculator.csv",
                "proptech-deal-ops-pack_sample_500.csv", "proptech-deal-ops-pack_workflow.json",
            })
            self.assertEqual(zf.read("proptech-deal-ops-pack_sample_500.csv"), SAMPLE.read_bytes())
            for name in zf.namelist():
                self.assertGreater(len(zf.read(name)), 100, name)


class CalculatorTest(unittest.TestCase):
    def test_every_model_row_is_a_live_formula(self):
        rows = list(csv.reader(io.StringIO(CALC.read_text(encoding="utf-8"))))
        model = [row for row in rows[1:] if row and row[0] == "Model"]
        self.assertGreaterEqual(len(model), 15)
        for row in model:
            self.assertTrue(row[2].startswith("="), f"{row[1]} is a pasted number, not a formula")

    def test_values_a_buyer_works_out_by_hand(self):
        v = calculator_values()
        self.assertAlmostEqual(v[14], 72.0, places=6)       # 12 deals x 6 comps
        self.assertAlmostEqual(v[15], 10.8, places=6)       # 72 x 9 minutes
        self.assertAlmostEqual(v[16], 7.56, places=6)       # 70% automated
        self.assertAlmostEqual(v[17], 491.40, places=2)     # x $65/hour
        self.assertAlmostEqual(v[19], 1995.0, places=2)     # $2,100 x (1 - 5%)
        self.assertAlmostEqual(v[21], 1260.0, places=2)     # - 35% opex
        self.assertAlmostEqual(v[22], 15120.0, places=2)
        self.assertAlmostEqual(v[23], 0.06048, places=6)    # 6.05% cap rate on $250,000
        self.assertAlmostEqual(v[25], 1216.12, places=2)    # 30-year payment at 6.75%
        self.assertAlmostEqual(v[26], 43.88, places=2)
        self.assertAlmostEqual(v[29], 0.008425, places=6)   # 0.84% cash on cash
        self.assertAlmostEqual(v[30], 1.0361, places=4)     # 1.04 DSCR

    def test_notion_formulas_recompute_the_same_numbers_as_the_csv(self):
        v = calculator_values()
        props = {
            "Offer price": 250000.0, "Down payment %": 0.25, "Rate": 0.0675, "Term": 30.0,
            "Rent used": 2100.0, "Vacancy %": 0.05, "Opex %": 0.35,
        }
        formulas = notion_formulas()
        self.assertGreaterEqual(len(formulas), 5, formulas)
        props["NOI per month"] = evaluate_notion(formulas["NOI per month"], props)
        props["Monthly payment"] = evaluate_notion(formulas["Monthly payment"], props)
        self.assertAlmostEqual(props["NOI per month"], v[21], places=2)
        self.assertAlmostEqual(props["Monthly payment"], round(v[25], 2), places=2)
        self.assertAlmostEqual(evaluate_notion(formulas["Cap rate"], props), round(v[23] * 100, 2), places=2)
        self.assertAlmostEqual(evaluate_notion(formulas["Cash flow per month"], props), round(v[26], 2), places=2)
        self.assertAlmostEqual(evaluate_notion(formulas["DSCR"], props), round(v[30], 2), places=2)


class WorkflowTest(unittest.TestCase):
    def setUp(self):
        self.workflow = json.loads(WORKFLOW.read_text(encoding="utf-8"))
        self.by_name = {n["name"]: n for n in self.workflow["nodes"]}

    def test_importable_shell(self):
        self.assertFalse(self.workflow["active"], "a first import must not write to a buyer's sheet")
        self.assertEqual(self.workflow["pinData"], {})
        self.assertEqual(len({n["id"] for n in self.workflow["nodes"]}), len(self.workflow["nodes"]))
        self.assertEqual(len(self.by_name), len(self.workflow["nodes"]))
        for node in self.workflow["nodes"]:
            self.assertTrue(node["type"].startswith("n8n-nodes-base."))
            self.assertEqual(len(node["position"]), 2)
            self.assertIn("typeVersion", node)

    def test_every_node_is_wired_into_one_chain(self):
        conns = self.workflow["connections"]
        chain = ["Weekly schedule", "Fetch rent comps", "Parse comps CSV", "Append to Comps sheet"]
        for source, target in zip(chain, chain[1:]):
            self.assertEqual(conns[source]["main"][0][0]["node"], target)
        self.assertNotIn("Append to Comps sheet", conns)
        for node in self.workflow["nodes"]:
            if node["type"] != "n8n-nodes-base.stickyNote" and node["name"] != chain[-1]:
                self.assertIn(node["name"], conns, f"{node['name']} is not wired")

    def test_the_fetch_is_a_real_public_csv_not_an_empty_placeholder(self):
        url = self.by_name["Fetch rent comps"]["parameters"]["url"]
        self.assertRegex(url, r"^https://benthepythondev00\.github\.io/data/rent-drops/zips/samples/.+\.csv$")
        self.assertEqual(self.by_name["Fetch rent comps"]["parameters"]["options"]["response"]["response"]["responseFormat"], "text")

    def test_sheets_node_names_its_target(self):
        params = self.by_name["Append to Comps sheet"]["parameters"]
        self.assertEqual(params["operation"], "append")
        self.assertEqual(params["documentId"]["value"], "YOUR_SPREADSHEET_ID")
        self.assertEqual(params["sheetName"]["value"], "Comps")
        self.assertEqual(params["columns"]["mappingMode"], "autoMapInputData")

    def test_code_node_parses_the_real_csv_with_quoted_commas(self):
        if not shutil.which("node"):
            self.skipTest("node is not installed")
        source = (B.SAMPLES / "charlotte-nc__28203-south-end.csv").read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as td:
            rows = Path(td) / "rows.json"
            settings = Path(td) / "settings.json"
            rows.write_text(json.dumps([{"data": source}]), encoding="utf-8")
            settings.write_text("{}", encoding="utf-8")
            r = subprocess.run(["node", str(HARNESS), str(WORKFLOW), "Parse comps CSV", str(rows), str(settings)],
                               capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stderr)
        items = json.loads(r.stdout)
        expected = list(csv.DictReader(io.StringIO(source)))
        self.assertEqual(len(items), len(expected))
        first = items[0]["json"]
        self.assertEqual(list(first.keys()), B.COLUMNS, "Code node must emit all 17 Comps columns in order")
        self.assertEqual(first["metro"], "Charlotte, NC")
        self.assertEqual(first["listing_url"], expected[0]["listing_url"])
        self.assertEqual(first["asking_rent"], float(expected[0]["asking_rent"]))
        self.assertEqual(first["already_net"], expected[0]["already_net"])
        self.assertEqual(first["monthly_concession_value_usd"],
                         0.0 if expected[0]["already_net"] == "yes" else round(max(0.0, float(expected[0]["asking_rent"]) - float(expected[0]["net_effective_rent"])), 2))
        quoted = [i for i in items if "," in i["json"]["concession_text"]]
        self.assertTrue(quoted, "the fixture holds quoted comma fields and the parser must keep them whole")


class CopyTruthTest(unittest.TestCase):
    def test_playbook_names_every_pack_file_and_the_real_counts(self):
        text = PLAYBOOK.read_text(encoding="utf-8")
        for name in ("proptech-deal-ops-pack_sample_500.csv", "proptech-deal-ops-pack_workflow.json",
                     "NOTION_TEMPLATE.md", "proptech-deal-ops-pack_calculator.csv", "PLAYBOOK.md"):
            self.assertIn(name, text)
        for claim in ("500", "100 per market", "52 ZIP codes", "2026-12-06"):
            self.assertIn(claim, text)
        self.assertNotIn("Proptech Real Estate Record", text)

    def test_playbook_numbers_are_the_calculator_numbers(self):
        v = calculator_values()
        text = PLAYBOOK.read_text(encoding="utf-8")
        self.assertIn(f"${v[17]:.2f}", text)          # 491.40
        self.assertIn(f"${v[25]:,.2f}", text)         # 1,216.12
        self.assertIn(f"{v[23] * 100:.2f}%", text)    # 6.05%
        self.assertIn(f"{v[30]:.2f}", text)           # 1.04
        self.assertIn(f"${v[26]:.2f}", text)          # 43.88

    def test_notion_blueprint_names_the_three_promised_views_and_every_csv_field(self):
        text = NOTION.read_text(encoding="utf-8")
        for view in ("Active Comps Table", "Deal Underwriting", "Price-Drop Alerts"):
            self.assertIn(view, text)
        for label in ("Market", "ZIP", "Beds", "Sqft", "Asking rent", "Concession", "Free weeks",
                      "Net effective rent", "Rent per sqft", "Concession value", "Verified",
                      "Concession kind", "Listing", "Snapshot"):
            self.assertIn(label, text)
        self.assertIn("round(prop(\"Asking rent\") / prop(\"Sqft\"), 2)", text)
        self.assertIn("pow(1 + prop(\"Rate\") / 12", text)

    def test_the_pack_ships_no_placeholders_or_invented_numbers(self):
        for path in (SAMPLE, CALC, NOTION, PLAYBOOK, WORKFLOW):
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertNotRegex(text, r"(?i)lorem|placeholder row|acme|jane doe|99\.99")
        self.assertNotIn("YOUR_SPREADSHEET_ID", SAMPLE.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
