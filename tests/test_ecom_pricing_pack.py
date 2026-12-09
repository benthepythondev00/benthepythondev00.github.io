"""Truth checks for the E-Commerce Competitor Pricing & SKU Audit Pack.

The pack is a paid download, so the tests rebuild it from the committed sources and check the things
a buyer can verify: the columns and the arithmetic in the 750 rows, the workflow's real parameters,
the calculator's formulas, the Notion blueprint, the ZIP, and the landing page against the one
canonical config (price, row count, checkout URL, guarantee).
"""

from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
import os
import re
import sys
import tempfile
import unittest
import zipfile
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_ecom_pricing_pack as b  # noqa: E402
import update_ecom_pack_listing as listing  # noqa: E402

CONFIG = b.load_config()
PAGE = ROOT / "ecom-catalog-pricing-pack" / "index.html"
PREVIEW = ROOT / "data" / "ecom-catalog-pricing-pack" / "preview.csv"


def parse_numbers(rows: list[dict]) -> list[dict]:
    out = []
    for row in rows:
        out.append(
            {
                **row,
                "rival": float(row["competitor_price_usd"]),
                "our": float(row["our_price_usd"]),
                "cost": float(row["unit_cost_usd"]),
                "margin": float(row["gross_margin_usd"]),
                "margin_pct": float(row["margin_pct"]),
                "gap": float(row["price_gap_usd"]),
                "gap_pct": float(row["gap_pct"]),
                "map": float(row["map_price_usd"]),
            }
        )
    return out


class Dataset(unittest.TestCase):
    def setUp(self):
        self.rows = parse_numbers(b.audit_rows(CONFIG["datasetRows"]))

    def test_the_sample_has_the_row_count_the_page_sells(self):
        self.assertEqual(len(self.rows), CONFIG["datasetRows"])
        self.assertEqual(CONFIG["datasetRows"], 750)

    def test_columns_are_the_promised_audit_schema(self):
        header = b.rows_to_csv(b.audit_rows(750)).splitlines()[0].split(",")
        self.assertEqual(header, b.COLUMNS)
        for needed in ("sku", "competitor", "competitor_price_usd", "our_price_usd", "unit_cost_usd",
                       "gross_margin_usd", "margin_pct", "price_gap_usd", "gap_pct", "map_price_usd", "below_map"):
            self.assertIn(needed, header)

    def test_every_sku_is_unique_and_readable(self):
        skus = [row["sku"] for row in self.rows]
        self.assertEqual(len(set(skus)), len(skus))
        for sku in skus:
            self.assertRegex(sku, r"^[A-Z]{2}-\d{4}$")

    def test_the_margin_arithmetic_matches_the_columns(self):
        for row in self.rows:
            self.assertAlmostEqual(row["margin"], round(row["our"] - row["cost"], 2), places=2)
            self.assertAlmostEqual(row["margin_pct"], round(row["margin"] / row["our"] * 100, 1), places=1)

    def test_the_gap_arithmetic_uses_the_competitor_price_as_its_base(self):
        for row in self.rows:
            self.assertAlmostEqual(row["gap"], round(row["our"] - row["rival"], 2), places=2)
            self.assertAlmostEqual(row["gap_pct"], round(row["gap"] / row["rival"] * 100, 1), places=1)

    def test_the_below_map_flag_follows_the_prices(self):
        for row in self.rows:
            expected = "yes" if row["our"] < row["map"] - 0.005 else "no"
            self.assertEqual(row["below_map"], expected, row["sku"])

    def test_rows_are_not_placeholder_records(self):
        text = b.rows_to_csv(b.audit_rows(750))
        self.assertNotIn("Record ", text)
        self.assertNotIn("example", text.lower())
        self.assertNotIn("lorem", text.lower())
        for row in self.rows:
            self.assertGreater(row["our"], 0)
            self.assertGreater(row["cost"], 0)
            self.assertIn(row["stock_status"], {"in_stock", "low_stock", "out_of_stock"})
            self.assertIn(row["competitor"], b.COMPETITORS)

    def test_the_generation_is_reproducible(self):
        self.assertEqual(b.rows_to_csv(b.audit_rows(750)), b.rows_to_csv(b.audit_rows(750)))

    def test_the_sample_shows_every_stock_state_the_notion_view_filters(self):
        counts = {}
        for row in self.rows:
            counts[row["stock_status"]] = counts.get(row["stock_status"], 0) + 1
        self.assertEqual(set(counts), {"in_stock", "low_stock", "out_of_stock"})
        self.assertTrue(all(count > 0 for count in counts.values()), counts)

    def test_the_sample_fills_every_view_the_pack_ships(self):
        self.assertTrue(any(row["below_map"] == "yes" for row in self.rows), "Below MAP view is empty")
        self.assertTrue(any(row["margin_pct"] < 30 for row in self.rows), "Margin squeeze view is empty")
        self.assertTrue(any(row["gap"] > 0 for row in self.rows), "no SKU above a rival price")
        self.assertTrue(any(row["stock_status"] in {"low_stock", "out_of_stock"} for row in self.rows), "Watchlist view is empty")

    def test_captured_at_is_a_finished_past_week_not_future_dates(self):
        stamps = [datetime.strptime(row["captured_at"], "%Y-%m-%dT%H:%M:%SZ") for row in self.rows]
        self.assertEqual(stamps, sorted(stamps))
        self.assertLess(stamps[-1] - stamps[0], timedelta(days=7))
        self.assertLess(stamps[-1], datetime(2026, 12, 9), "a sample row is stamped after the pack was built")

    def test_the_committed_preview_is_the_first_rows_of_the_dataset(self):
        self.assertEqual(PREVIEW.read_text(encoding="utf-8"), b.rows_to_csv(b.audit_rows(750)[: CONFIG["previewRows"]]))
        self.assertEqual(len(list(csv.DictReader(io.StringIO(PREVIEW.read_text(encoding="utf-8"))))), CONFIG["previewRows"])


class Workflow(unittest.TestCase):
    def setUp(self):
        self.wf = b.workflow(CONFIG)
        self.nodes = {n["name"]: n for n in self.wf["nodes"]}
        self.functional = [n for n in self.wf["nodes"] if n["type"] != "n8n-nodes-base.stickyNote"]

    def test_it_imports_with_the_nodes_the_page_lists(self):
        self.assertFalse(self.wf["active"])
        self.assertEqual(len(self.functional), 5)
        self.assertEqual([n["type"] for n in self.functional], [
            "n8n-nodes-base.scheduleTrigger",
            "n8n-nodes-base.set",
            "n8n-nodes-base.httpRequest",
            "n8n-nodes-base.code",
            "n8n-nodes-base.googleSheets",
        ])

    def test_no_node_is_left_with_empty_parameters(self):
        for node in self.functional:
            self.assertTrue(node["parameters"], f"{node['name']} has no parameters")

    def test_the_schedule_actually_fires(self):
        rule = self.nodes["Daily run"]["parameters"]["rule"]["interval"]
        self.assertEqual(rule[0]["field"], "hours")
        self.assertGreaterEqual(int(rule[0]["hoursInterval"]), 1)

    def test_the_settings_node_carries_every_value_the_run_needs(self):
        values = {a["name"]: a["value"] for a in self.nodes["Audit settings"]["parameters"]["assignments"]["assignments"]}
        self.assertEqual(set(values), {"storeDomain", "sheetId", "sheetName", "currency"})
        self.assertTrue(values["storeDomain"])
        self.assertTrue(values["sheetId"])

    def test_the_fetch_uses_a_real_endpoint_and_a_credential_not_a_literal_token(self):
        params = self.nodes["Fetch catalog"]["parameters"]
        self.assertEqual(params["method"] if "method" in params else "GET", "GET")
        self.assertIn("/admin/api/", params["url"])
        self.assertIn("{{ $json.storeDomain }}", params["url"])
        self.assertEqual(params["authentication"], "genericCredentialType")
        self.assertEqual(params["genericAuthType"], "httpHeaderAuth")

    def test_the_code_node_computes_the_same_columns_as_the_sheet(self):
        code = self.nodes["Build audit rows"]["parameters"]["jsCode"]
        self.assertGreater(len(code), 300)
        for key in ("sku", "our_price_usd", "unit_cost_usd", "gross_margin_usd", "margin_pct", "competitor_price_usd", "captured_at"):
            self.assertIn(key, code)
        self.assertNotIn("competitor_price_usd: 0", code)

    def test_the_sheets_node_targets_the_settings_and_a_real_tab(self):
        params = self.nodes["Append to SKU audit"]["parameters"]
        self.assertEqual(params["operation"], "append")
        self.assertEqual(params["documentId"]["value"], "={{ $('Audit settings').first().json.sheetId }}")
        self.assertEqual(params["sheetName"]["value"], "={{ $('Audit settings').first().json.sheetName }}")
        self.assertEqual(params["columns"]["mappingMode"], "autoMapInputData")

    def test_every_functional_node_is_wired_in_one_chain(self):
        found = set()
        for source, edges in self.wf["connections"].items():
            self.assertIn(source, self.nodes)
            for branch in edges["main"][0]:
                self.assertIn(branch["node"], self.nodes)
                found.add(branch["node"])
        self.assertEqual(found, {n["name"] for n in self.functional[1:]})

    def test_no_secret_or_private_id_is_written_into_the_file(self):
        text = json.dumps(self.wf)
        for pattern in (r"shpat_[A-Za-z0-9]+", r"AIza[0-9A-Za-z_-]{20,}", r"Bearer\s+[A-Za-z0-9._-]{20,}", r"\b1[A-Za-z0-9]{20,}\b"):
            self.assertIsNone(re.search(pattern, text), pattern)

    def test_the_code_node_never_passes_a_list_price_off_as_the_unit_cost(self):
        code = self.nodes["Build audit rows"]["parameters"]["jsCode"]
        self.assertNotIn("v.compare_at_price", code)
        self.assertIn("const cost = Number(v.cost || 0)", code)
        self.assertIn("unit_cost_usd: cost || null", code)
        self.assertIn("const margin = price > 0 && cost > 0 ?", code)

    def test_the_setup_note_explains_the_credential_step(self):
        notes = [n for n in self.wf["nodes"] if n["type"] == "n8n-nodes-base.stickyNote"]
        self.assertEqual(len(notes), 1)
        self.assertIn("Header Auth", notes[0]["parameters"]["content"])
        self.assertIn("Audit settings", notes[0]["parameters"]["content"])


class Calculator(unittest.TestCase):
    def setUp(self):
        self.csv_text = b.calculator_csv(CONFIG)
        self.table = list(csv.reader(io.StringIO(self.csv_text)))
        self.header = self.table[0]
        self.value_col = chr(ord("A") + self.header.index("default_value"))
        self.grid = {
            f"{chr(ord('A') + col_index)}{row_index}": cell
            for row_index, row in enumerate(self.table, start=1)
            for col_index, cell in enumerate(row)
        }
        self.rows = list(csv.DictReader(io.StringIO(self.csv_text)))
        self.param_cells = {
            row["parameter"]: f"{self.value_col}{index + 2}"
            for index, row in enumerate(self.rows)
        }
        self.memo: dict[str, float] = {}

    def compute(self, expression: str, lookup) -> float:
        tree = ast.parse(expression.lstrip("="), mode="eval")

        def walk(node):
            if isinstance(node, ast.Expression):
                return walk(node.body)
            if isinstance(node, ast.BinOp):
                left, right = walk(node.left), walk(node.right)
                if isinstance(node.op, ast.Add):
                    return left + right
                if isinstance(node.op, ast.Sub):
                    return left - right
                if isinstance(node.op, ast.Mult):
                    return left * right
                if isinstance(node.op, ast.Div):
                    return left / right
            if isinstance(node, ast.UnaryOp) and isinstance(node.op, ast.USub):
                return -walk(node.operand)
            if isinstance(node, ast.Constant):
                return float(node.value)
            if isinstance(node, ast.Name):
                return lookup(node.id)
            raise AssertionError(f"unsupported formula: {node}")

        return walk(tree)

    def cell_value(self, cell: str, seen: tuple[str, ...] = ()) -> float:
        if cell in self.memo:
            return self.memo[cell]
        self.assertIn(cell, self.grid, f"formula references missing cell {cell}")
        raw = self.grid[cell]
        if not raw.startswith("="):
            try:
                value = float(raw)
            except ValueError as exc:
                raise AssertionError(
                    f"cell {cell} holds non-numeric text {raw!r} (#VALUE! in Excel/Sheets)"
                ) from exc
        else:
            self.assertNotIn(cell, seen, f"circular formula at {cell}")
            value = self.compute(raw, lambda ref: self.cell_value(ref, seen + (cell,)))
        self.memo[cell] = value
        return value

    def values(self) -> dict[str, float]:
        return {name: self.cell_value(cell) for name, cell in self.param_cells.items()}

    def test_the_cells_are_live_spreadsheet_formulas_referencing_the_real_value_column(self):
        self.assertEqual(self.header, ["section", "parameter", "default_value", "formula_or_notes"])
        self.assertEqual(self.value_col, "C")
        derived = [row for row in self.rows if row["section"] in {"Model", "Summary"}]
        self.assertEqual(len(derived), 6)
        for row in derived:
            value = row["default_value"]
            self.assertTrue(value.startswith("="), f"{row['parameter']} is a pasted number: {value}")
            refs = re.findall(r"\b([A-Z]+)(\d+)\b", value)
            self.assertTrue(refs, f"{row['parameter']} references no cell: {value}")
            for col, row_num in refs:
                self.assertEqual(
                    col,
                    self.value_col,
                    f"{row['parameter']} references column {col}{row_num} ({self.grid.get(f'{col}{row_num}')!r}) instead of {self.value_col}",
                )
                self.assertGreaterEqual(int(row_num), 2, f"{row['parameter']} references header row: {col}{row_num}")
        for row in self.rows:
            if row["section"] == "Inputs":
                float(row["default_value"])  # an input stays a number the buyer can overwrite

    def test_the_live_formulas_recompute_the_written_model(self):
        values = self.values()
        for row in self.rows:
            note = row["formula_or_notes"]
            if "=" not in note:
                continue
            written = self.compute(note.split("=", 1)[1].strip(), values.__getitem__)
            live = self.cell_value(self.param_cells[row["parameter"]])
            self.assertAlmostEqual(live, written, places=4, msg=row["parameter"])
            self.assertAlmostEqual(live, values[row["parameter"]], places=4, msg=row["parameter"])

    def test_the_model_starts_from_the_pack_prices_and_rows(self):
        values = self.values()
        self.assertEqual(values["skus_in_catalog"], CONFIG["datasetRows"])
        self.assertEqual(values["pack_price_usd"], CONFIG["priceUsd"])

    def test_the_roi_is_a_saving_not_a_rounding_trick(self):
        values = self.values()
        self.assertGreater(values["hours_saved_per_month"], 0)
        self.assertAlmostEqual(
            values["hours_saved_per_month"],
            values["manual_hours_per_month"] - values["assisted_hours_per_month"],
            places=2,
        )
        self.assertGreater(values["monthly_hours_value_usd"], CONFIG["priceUsd"])
        self.assertAlmostEqual(
            values["first_year_savings_usd"],
            values["monthly_hours_value_usd"] * 12 - CONFIG["priceUsd"],
            places=2,
        )
        self.assertAlmostEqual(values["payback_months"], CONFIG["priceUsd"] / values["monthly_hours_value_usd"], places=2)


class NotionBlueprint(unittest.TestCase):
    def setUp(self):
        self.text = b.notion_template(CONFIG)

    def test_it_defines_both_databases(self):
        self.assertIn("SKU audit (`sku_audit`)", self.text)
        self.assertIn("Audit runs (`audit_runs`)", self.text)

    def test_every_audit_column_has_a_property(self):
        for column in ("Competitor price", "Our price", "Unit cost", "Gross margin", "Margin %", "MAP price", "Below MAP"):
            self.assertIn(column, self.text)

    def test_the_formulas_are_written_out_and_match_the_csv(self):
        self.assertIn('round(prop("Our price") - prop("Unit cost"), 2)', self.text)
        self.assertIn('round(prop("Gross margin") / prop("Our price") * 100, 1)', self.text)
        self.assertIn('round(prop("Our price") - prop("Competitor price"), 2)', self.text)
        self.assertIn('if(prop("Our price") < prop("MAP price"), "yes", "no")', self.text)

    def test_the_three_views_have_a_filter_and_a_sort(self):
        for name in ("Below MAP", "Margin squeeze", "Watchlist"):
            self.assertIn(f"**{name}**", self.text)
        self.assertIn("filter `Below MAP` is `yes`", self.text)
        self.assertIn("group by `Category`", self.text)


class Zip(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="sku-pack-"))
        self.manifest = b.build(self.tmp, CONFIG)

    def tearDown(self):
        import shutil

        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_the_zip_holds_exactly_the_five_named_files(self):
        path = self.tmp / "files" / f"{CONFIG['slug']}.zip"
        with zipfile.ZipFile(path) as zf:
            names = sorted(zf.namelist())
            self.assertEqual(names, sorted(CONFIG["files"].values()))
            for name in names:
                self.assertGreater(zf.getinfo(name).file_size, 0)
                self.assertNotIn("..", name)

    def test_the_file_hashes_in_the_manifest_match_the_files(self):
        for name, digest in self.manifest["files"].items():
            self.assertEqual(hashlib.sha256((self.tmp / name).read_bytes()).hexdigest(), digest)

    def test_the_zip_is_reproducible(self):
        other = Path(tempfile.mkdtemp(prefix="sku-pack-b-"))
        try:
            again = b.build(other, CONFIG)
            self.assertEqual(again["zip"], self.manifest["zip"])
            self.assertEqual(again["files"], self.manifest["files"])
        finally:
            import shutil

            shutil.rmtree(other, ignore_errors=True)

    def test_the_pack_has_the_size_a_download_needs_to_be_useful(self):
        self.assertGreater(self.manifest["zipBytes"], 20_000)

    def test_the_zipped_calculator_uses_real_column_c_formulas(self):
        path = self.tmp / "files" / f"{CONFIG['slug']}.zip"
        with zipfile.ZipFile(path) as zf:
            text = zf.read(CONFIG["files"]["calculator"]).decode("utf-8")
        table = list(csv.reader(io.StringIO(text)))
        self.assertEqual(table[0], ["section", "parameter", "default_value", "formula_or_notes"])
        formulas = [row[2] for row in table[1:] if row[0] in {"Model", "Summary"}]
        self.assertEqual(len(formulas), 6)
        for formula in formulas:
            self.assertTrue(formula.startswith("="), formula)
            self.assertRegex(formula, r"\bC\d+\b", formula)
            self.assertNotRegex(formula, r"\bB\d+\b", formula)


class Listing(unittest.TestCase):
    def setUp(self):
        self.html = listing.description()
        self.plain = re.sub(r"<[^>]+>", " ", self.html)

    def test_the_copy_states_the_real_price_rows_and_guarantee(self):
        self.assertIn(f"${CONFIG['priceUsd']}", self.plain)
        self.assertIn(str(CONFIG["datasetRows"]), self.plain)
        self.assertIn(f"{CONFIG['guaranteeDays']} days", self.plain)
        self.assertIn(CONFIG["supportEmail"], self.plain)
        self.assertIn("one team", self.plain.lower())

    def test_the_sample_data_caveat_is_in_the_copy(self):
        self.assertIn("generated sample data", self.plain)
        self.assertIn("fictional", self.plain)

    def test_the_sales_copy_claims_nothing_the_pack_does_not_do(self):
        for claim in ("verified in code", "pre-wired", "real-time monitoring", "scrapes competitor", "live prices"):
            self.assertNotIn(claim, self.plain)

    def test_every_file_is_named_in_the_copy(self):
        for name in CONFIG["files"].values():
            self.assertIn(name, self.html)


class Page(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.plain = re.sub(r"<[^>]+>", " ", self.html)

    def test_the_price_row_count_and_checkout_come_from_the_canonical_config(self):
        self.assertIn(f"${CONFIG['priceUsd']}", self.plain)
        self.assertIn(str(CONFIG["datasetRows"]), self.plain)
        self.assertIn(CONFIG["checkoutUrl"], self.html)
        self.assertIn(f"{CONFIG['guaranteeDays']}-day money-back guarantee", self.plain)
        self.assertIn(CONFIG["supportEmail"], self.html)

    def test_the_structured_data_states_the_real_offer(self):
        block = re.search(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S).group(1)
        data = json.loads(block)
        product = next(item for item in data["@graph"] if item["@type"] == "Product")
        self.assertEqual(product["name"], CONFIG["name"])
        self.assertEqual(product["offers"]["price"], f"{CONFIG['priceUsd']}.00")
        self.assertEqual(product["offers"]["url"], CONFIG["checkoutUrl"])
        faq = next(item for item in data["@graph"] if item["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 4)

    def test_the_visible_sample_rows_are_the_committed_preview_rows(self):
        rows = list(csv.DictReader(io.StringIO(PREVIEW.read_text(encoding="utf-8"))))
        body = self.html[self.html.index("<tbody>"): self.html.index("</tbody>")]
        cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<td[^>]*>(.*?)</td>", body, re.S)]
        self.assertEqual(len(cells), 7 * 5)
        for index, row in enumerate(rows[:5]):
            shown = cells[index * 7: index * 7 + 7]
            self.assertEqual(shown, [
                row["sku"], row["competitor"], row["competitor_price_usd"], row["our_price_usd"],
                row["gap_pct"], row["margin_pct"], row["below_map"],
            ], row["sku"])

    def test_the_calculator_defaults_are_the_first_sample_row(self):
        row = next(csv.DictReader(io.StringIO(PREVIEW.read_text(encoding="utf-8"))))
        for element_id, column in (("our", "our_price_usd"), ("rival", "competitor_price_usd"), ("cost", "unit_cost_usd"), ("map", "map_price_usd")):
            match = re.search(rf'id="{element_id}"[^>]*value="([^"]+)"', self.html)
            self.assertIsNotNone(match, element_id)
            self.assertEqual(match.group(1), row[column])

    def test_the_data_layer_prices_are_the_canonical_price(self):
        self.assertEqual(re.findall(r"price:(\d+(?:\.\d+)?)", self.html), [str(CONFIG["priceUsd"])] * 2)

    def test_attribution_and_tagging_are_wired(self):
        self.assertIn("GTM-PQG7BMFT", self.html)
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, self.html)
        self.assertIn('"pricing_view"', self.html)
        self.assertIn('"checkout_start"', self.html)
        self.assertEqual(self.html.count("data-cta="), 3)

    def test_the_page_names_every_file_it_sells(self):
        for name in CONFIG["files"].values():
            self.assertIn(name, self.html)

    def test_no_false_claims_survive_the_rewrite(self):
        for claim in ("VERIFIED", "verified in code", "pre-wired", "real-time monitoring", "live market prices"):
            self.assertNotIn(claim, self.html)
        self.assertIn("Generated sample data for schema testing", self.plain)
        self.assertIn("Sample data inside is generated, not live market data", self.plain)

    def test_the_prices_on_the_page_sit_next_to_their_sources(self):
        for key in ("prisync", "priceva", "repricer"):
            self.assertIn(f'href="{CONFIG["sources"][key]}"', self.html)

    def test_every_local_asset_the_page_asks_for_exists(self):
        for link in re.findall(r'(?:href|src)="([^"#:]+)"', self.html):
            if link.startswith("/"):
                self.assertTrue((ROOT / link.lstrip("/")).exists(), link)
            else:
                self.assertTrue((PAGE.parent / link).exists(), link)


if __name__ == "__main__":
    unittest.main()
