#!/usr/bin/env python3
"""Build the E-Commerce Competitor Pricing & SKU Audit Pack from one canonical config.

The pack is a paid digital download on Gumroad, so the artefacts are generated from committed
sources instead of being edited by hand: the 750-row sample dataset, the importable n8n workflow,
the Notion blueprint, the ROI calculator and the setup playbook. The same run writes the free
preview CSV the landing page renders, and a manifest with the SHA-256 of every file and the ZIP.

    python scripts/build_ecom_pricing_pack.py --out .scratch/pack
    python scripts/build_ecom_pricing_pack.py --preview-out data/ecom-catalog-pricing-pack/preview.csv
    python scripts/build_ecom_pricing_pack.py --check      # rebuild and compare committed preview
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import random
import shutil
import sys
import zipfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "ecom-catalog-pricing-pack.json"
PREVIEW_PATH = ROOT / "data" / "ecom-catalog-pricing-pack" / "preview.csv"

SEED = 20261209
COLUMNS = [
    "sku",
    "product_name",
    "category",
    "brand",
    "competitor",
    "competitor_price_usd",
    "our_price_usd",
    "unit_cost_usd",
    "gross_margin_usd",
    "margin_pct",
    "price_gap_usd",
    "gap_pct",
    "map_price_usd",
    "below_map",
    "stock_status",
    "captured_at",
]

PRODUCTS = [
    ("Home & Kitchen", "HK", "Stoneware Mug Set", 18.40),
    ("Home & Kitchen", "HK", "Linen Tea Towel Pair", 6.10),
    ("Home & Kitchen", "HK", "Olive Wood Board", 24.00),
    ("Pet Supplies", "PS", "Rope Tug Toy", 5.20),
    ("Pet Supplies", "PS", "Ceramic Slow Feeder", 7.90),
    ("Pet Supplies", "PS", "Reflective Lead", 9.60),
    ("Beauty", "BE", "Cedar Body Brush", 6.80),
    ("Beauty", "BE", "Whipped Shea Jar", 8.30),
    ("Beauty", "BE", "Linen Wash Bag", 4.40),
    ("Sports & Outdoors", "SO", "Trail Bottle 750 ml", 11.20),
    ("Sports & Outdoors", "SO", "Waxed Canvas Pouch", 13.50),
    ("Sports & Outdoors", "SO", "Cork Yoga Block", 8.10),
    ("Electronics", "EL", "Braided USB-C Cable 2 m", 6.30),
    ("Electronics", "EL", "Desk Lamp Shade", 15.80),
    ("Electronics", "EL", "Travel Charger 45 W", 19.40),
    ("Office", "OF", "A5 Dot Grid Notebook", 5.70),
    ("Office", "OF", "Brass Clip Set", 3.90),
    ("Office", "OF", "Felt Desk Mat", 17.60),
    ("Garden", "GD", "Terracotta Herb Pot", 7.10),
    ("Garden", "GD", "Beeswax Wrap Roll", 6.60),
    ("Garden", "GD", "Copper Plant Marker Set", 9.90),
    ("Baby", "BB", "Muslin Swaddle", 10.80),
    ("Baby", "BB", "Silicone Bib", 4.70),
    ("Baby", "BB", "Cotton Sleep Sack", 14.20),
    ("Kitchen Tools", "KT", "Beech Spatula", 4.10),
]
BRANDS = ["Northline", "Copperpine", "Harborwick", "Fernhill", "Slatepark"]
VARIANTS = ["Sand", "Moss", "Ink", "Chalk", "Clay", "Olive", "Rust", "Oat"]
COMPETITORS = [
    "Rivergate Supply",
    "Bluecrest Goods",
    "Fieldnote Market",
    "Juniper Row",
    "Anchor and Oak",
    "Marrow Lane",
    "Tinhouse Store",
    "Saltmarsh Co.",
]
STOCK = ["in_stock"] * 6 + ["low_stock"] * 3 + ["out_of_stock"]
BASE_CAPTURED = datetime(2026, 12, 1, 6, 0, tzinfo=timezone.utc)


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def _money(value: float) -> str:
    return f"{value:.2f}"


def audit_rows(row_count: int) -> list[dict]:
    """The sample dataset: deterministic, schema-complete, and priced with arithmetic that checks out."""
    rng = random.Random(SEED)
    rows: list[dict] = []
    for i in range(1, row_count + 1):
        category, code, base_name, base_cost = PRODUCTS[(i * 7) % len(PRODUCTS)]
        variant = VARIANTS[(i * 3) % len(VARIANTS)]
        cost = round(base_cost * rng.uniform(0.86, 1.16), 2)
        target_margin = rng.uniform(0.34, 0.56)
        # The pack ships a "Margin squeeze" view (margin under 30%), so the sample has to have rows
        # that trigger it; the first five rows keep the values the page renders.
        if i > 5 and i % 13 == 0:
            target_margin = 0.18 + (i % 4) * 0.02
        our_price = round(cost / (1 - target_margin), 2)
        rival_gap = round(rng.uniform(-0.18, 0.12), 4)
        competitor_price = round(our_price / (1 + rival_gap), 2)
        margin = round(our_price - cost, 2)
        gap = round(our_price - competitor_price, 2)
        map_price = round(our_price * rng.uniform(0.94, 1.03), 2)
        rows.append(
            {
                "sku": f"{code}-{1000 + i}",
                "product_name": f"{base_name}, {variant}",
                "category": category,
                "brand": BRANDS[(i * 5) % len(BRANDS)],
                "competitor": COMPETITORS[(i * 3) % len(COMPETITORS)],
                "competitor_price_usd": _money(competitor_price),
                "our_price_usd": _money(our_price),
                "unit_cost_usd": _money(cost),
                "gross_margin_usd": _money(margin),
                "margin_pct": f"{margin / our_price * 100:.1f}",
                "price_gap_usd": _money(gap),
                "gap_pct": f"{gap / competitor_price * 100:.1f}",
                "map_price_usd": _money(map_price),
                "below_map": "yes" if our_price < map_price - 0.005 else "no",
                "stock_status": STOCK[(i * 3) % len(STOCK)],
                "captured_at": (BASE_CAPTURED + timedelta(minutes=10 * i)).strftime("%Y-%m-%dT%H:%M:%SZ"),
            }
        )
    return rows


def rows_to_csv(rows: list[dict]) -> str:
    buf = io.StringIO(newline="")
    writer = csv.DictWriter(buf, fieldnames=COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def workflow(config: dict) -> dict:
    """A real, importable n8n workflow: every node carries the parameters it needs to run."""
    code = """// Build one audit row per variant of the store catalog fetched above.
// Competitor prices stay blank until you fill them in the sheet or point the
// optional feed node at your data source; nothing here is invented.
const rows = [];
for (const product of $input.all()) {
  const items = product.json.products || product.json;
  for (const p of Array.isArray(items) ? items : []) {
    for (const v of p.variants || []) {
      const price = Number(v.price);
      // The Shopify Products API returns no landed cost, and compare_at_price is a list price,
      // not a cost. Leave cost blank until the buyer pastes theirs; never fabricate a margin.
      const cost = Number(v.cost || 0);
      const margin = price > 0 && cost > 0 ? Number((price - cost).toFixed(2)) : null;
      rows.push({
        json: {
          sku: v.sku || String(v.id),
          product_name: p.title,
          our_price_usd: price ? Number(price.toFixed(2)) : null,
          unit_cost_usd: cost || null,
          gross_margin_usd: margin,
          margin_pct: margin !== null && price > 0 ? Number(((margin / price) * 100).toFixed(1)) : null,
          competitor_price_usd: null,
          price_gap_usd: null,
          gap_pct: null,
          below_map: null,
          captured_at: new Date().toISOString(),
        },
      });
    }
  }
}
if (rows.length === 0) throw new Error('No products returned. Check the store domain and the Shopify token.');
return rows;"""
    nodes = [
        {
            "parameters": {"rule": {"interval": [{"field": "hours", "hoursInterval": 24}]}},
            "id": "a1b2c3d4-0000-4000-8000-000000000001",
            "name": "Daily run",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [0, 260],
        },
        {
            "parameters": {
                "assignments": {
                    "assignments": [
                        {"id": "storeDomain", "name": "storeDomain", "type": "string", "value": "your-store.myshopify.com"},
                        {"id": "sheetId", "name": "sheetId", "type": "string", "value": "YOUR_GOOGLE_SHEET_ID"},
                        {"id": "sheetName", "name": "sheetName", "type": "string", "value": "SKU audit"},
                        {"id": "currency", "name": "currency", "type": "string", "value": "USD"},
                    ]
                },
                "options": {},
            },
            "id": "a1b2c3d4-0000-4000-8000-000000000002",
            "name": "Audit settings",
            "type": "n8n-nodes-base.set",
            "typeVersion": 3.4,
            "position": [220, 260],
        },
        {
            "parameters": {
                "url": "=https://{{ $json.storeDomain }}/admin/api/2024-10/products.json?limit=250&fields=id,title,variants",
                "authentication": "genericCredentialType",
                "genericAuthType": "httpHeaderAuth",
                "options": {},
            },
            "id": "a1b2c3d4-0000-4000-8000-000000000003",
            "name": "Fetch catalog",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [460, 260],
        },
        {
            "parameters": {"jsCode": code},
            "id": "a1b2c3d4-0000-4000-8000-000000000004",
            "name": "Build audit rows",
            "type": "n8n-nodes-base.code",
            "typeVersion": 2,
            "position": [700, 260],
        },
        {
            "parameters": {
                "operation": "append",
                "documentId": {
                    "__rl": True,
                    "mode": "id",
                    "value": "={{ $('Audit settings').first().json.sheetId }}",
                },
                "sheetName": {
                    "__rl": True,
                    "mode": "name",
                    "value": "={{ $('Audit settings').first().json.sheetName }}",
                },
                "columns": {"mappingMode": "autoMapInputData", "value": {}},
                "options": {},
            },
            "id": "a1b2c3d4-0000-4000-8000-000000000005",
            "name": "Append to SKU audit",
            "type": "n8n-nodes-base.googleSheets",
            "typeVersion": 4.5,
            "position": [940, 260],
        },
        {
            "parameters": {
                "content": (
                    "## SKU price audit sync\n"
                    "1. Open **Audit settings** and set the store domain, the Google Sheet id and the tab name.\n"
                    "2. Create a **Header Auth** credential named `X-Shopify-Access-Token` and pick it in **Fetch catalog**.\n"
                    "3. Run once with **Execute workflow**, then turn the workflow on. It appends one row per variant daily.\n"
                    "Competitor prices stay blank until you fill them in, either by pasting them next to each SKU or by adding "
                    "a competitor feed node in front of **Build audit rows**. Landed cost also stays blank unless your store "
                    "export carries it (the Shopify product API does not return cost); paste your cost and the margin computes."
                ),
                "height": 300,
                "width": 460,
                "color": 4,
            },
            "id": "a1b2c3d4-0000-4000-8000-000000000006",
            "name": "Setup notes",
            "type": "n8n-nodes-base.stickyNote",
            "typeVersion": 1,
            "position": [-20, -180],
        },
    ]
    names = [n["name"] for n in nodes if n["type"] != "n8n-nodes-base.stickyNote"]
    connections = {
        names[i]: {"main": [[{"node": names[i + 1], "type": "main", "index": 0}]]} for i in range(len(names) - 1)
    }
    return {
        "name": f"{config['name']}: daily SKU price audit",
        "active": False,
        "nodes": nodes,
        "connections": connections,
        "settings": {"executionOrder": "v1"},
        "meta": {"templateCredsSetupCompleted": False, "instanceId": "sku-audit-pack"},
        "tags": [],
    }


def notion_template(config: dict) -> str:
    cols = list(COLUMNS)
    return f"""# {config['name']}: Notion workspace blueprint

Two databases, the formulas and the three views to build. Property names match the CSV columns so a
copy-paste import keeps working.

## Database 1: SKU audit (`sku_audit`)

| Property | Type | Notes |
| --- | --- | --- |
| SKU | Title | the store SKU, one row per SKU and competitor |
| Product | Text | product name |
| Category | Select | one option per category in the sample file |
| Brand | Select | house brand |
| Competitor | Select | who you are comparing against |
| Competitor price | Number (USD, 2 dp) | fill from the competitor page or a feed |
| Our price | Number (USD, 2 dp) | from the store export |
| Unit cost | Number (USD, 2 dp) | landed cost, not retail |
| Gross margin | Formula | `round(prop("Our price") - prop("Unit cost"), 2)` |
| Margin % | Formula | `round(prop("Gross margin") / prop("Our price") * 100, 1)` |
| Price gap | Formula | `round(prop("Our price") - prop("Competitor price"), 2)` |
| Gap % | Formula | `round(prop("Price gap") / prop("Competitor price") * 100, 1)` |
| MAP price | Number (USD, 2 dp) | the minimum advertised price you agreed to |
| Below MAP | Formula | `if(prop("Our price") < prop("MAP price"), "yes", "no")` |
| Stock | Select | `in_stock`, `low_stock`, `out_of_stock` |
| Captured | Date | when the row was collected |

## Database 2: Audit runs (`audit_runs`)

| Property | Type | Notes |
| --- | --- | --- |
| Run | Title | date and scope, for example `2026-12-01 all SKUs` |
| SKUs checked | Number | how many rows the run covered |
| Gaps found | Rollup | count of `sku_audit` rows where `Below MAP` is `yes` for this run |
| Hours spent | Number | manual review time for this run |
| Notes | Text | what changed and who owns the fix |

## Views

1. **Below MAP** (Table): filter `Below MAP` is `yes`, sort by `Gap %` ascending, group by `Competitor`.
2. **Margin squeeze** (Table): filter `Margin %` is less than 30, sort by `Margin %` ascending, show `SKU`,
   `Product`, `Our price`, `Unit cost`, `Margin %`.
3. **Watchlist** (Board): group by `Category`, show rows where `Stock` is `low_stock` or `out_of_stock`,
   card preview `Product`, `Our price`, `Price gap`.

## Weekly routine

1. Paste the week's `sku_audit` rows into Database 1, or let the n8n workflow append them.
2. Open **Below MAP**; every row is a legal or channel conflict, not only a pricing question.
3. Open **Margin squeeze**; raise price, renegotiate cost, or stop reordering.
4. Add one `audit_runs` row with the SKU count, the gaps found and the time it took.
"""


def calculator_csv(config: dict) -> str:
    price = int(config["priceUsd"])
    skus = int(config["datasetRows"])
    manual_minutes = 5.0
    monthly_reviews = 120
    rate = 65.0
    # Live spreadsheet formulas: the buyer types their numbers into the input rows and every model
    # and summary row recalculates. C is the value column (A=section, B=parameter, C=default_value,
    # D=formula_or_notes); the CSV header is spreadsheet row 1.
    rows = [
        ("Inputs", "skus_in_catalog", str(skus), "Rows in the sample file. Replace with your catalog count."),
        ("Inputs", "sku_reviews_per_month", str(monthly_reviews), "How many SKU prices you actually re-check in a month."),
        ("Inputs", "minutes_per_manual_check", f"{manual_minutes:.1f}", "Open the competitor page, read the price, update the sheet."),
        ("Inputs", "blended_hourly_rate_usd", f"{rate:.2f}", "What an hour of the person doing this costs you."),
        ("Inputs", "pack_price_usd", str(price), "One-time price of this pack."),
        ("Model", "manual_hours_per_month", "=C3*C4/60", "manual_hours_per_month = sku_reviews_per_month*minutes_per_manual_check/60"),
        ("Model", "assisted_hours_per_month", "=C7*0.25", "assisted_hours_per_month = manual_hours_per_month*0.25"),
        ("Model", "hours_saved_per_month", "=C7-C8", "hours_saved_per_month = manual_hours_per_month-assisted_hours_per_month"),
        ("Model", "monthly_hours_value_usd", "=C9*C5", "monthly_hours_value_usd = hours_saved_per_month*blended_hourly_rate_usd"),
        ("Summary", "payback_months", "=C6/C10", "payback_months = pack_price_usd/monthly_hours_value_usd"),
        ("Summary", "first_year_savings_usd", "=C10*12-C6", "first_year_savings_usd = monthly_hours_value_usd*12-pack_price_usd"),
    ]
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(["section", "parameter", "default_value", "formula_or_notes"])
    writer.writerows(rows)
    return buf.getvalue()


def playbook(config: dict) -> str:
    files = config["files"]
    return f"""# {config['name']}: setup playbook

One-time purchase, instant download, {config['guaranteeDays']}-day money-back guarantee. Support: {config['supportEmail']}.

## What is in the ZIP

- `{files['workflow']}`: importable n8n workflow that appends one row per store variant to a Google Sheet.
- `{files['dataset']}`: {config['datasetRows']} sample audit rows with the full audit schema.
- `{files['notion']}`: two Notion databases, the formulas and three views, as a build sheet.
- `{files['calculator']}`: ROI model with every formula written out in the last column.
- `{files['playbook']}`: this file.

## Sample data, stated plainly

{config['datasetNote']}

Use the sample to check the column mapping and the formulas. Replace it with your own export before
you make a pricing decision.

## Ten-minute setup

1. Unzip the pack. Open `{files['calculator']}` in a spreadsheet and replace `sku_reviews_per_month`
   and `blended_hourly_rate_usd` with your own numbers. The summary rows update from the formulas.
2. Create the Google Sheet `SKU audit` with the tab `SKU audit` and paste the header row from
   `{files['dataset']}` into row 1.
3. In n8n, choose **Workflows > Import from File** and pick `{files['workflow']}`.
4. Open **Audit settings** and set `storeDomain`, `sheetId` and `sheetName`.
5. Create a Shopify admin API token with `read_products`, then create a **Header Auth** credential in
   n8n with the name `X-Shopify-Access-Token` and the token as the value. Pick it in **Fetch catalog**.
6. Press **Execute workflow** once. The sheet fills with one row per variant: price filled, competitor prices
   blank, and landed cost blank unless your store export carries it (the Shopify product API does not return
   cost). Paste your landed cost and the margin computes.
7. Add competitor prices: paste them next to each SKU, or point the `competitor_price_usd` column at a
   feed you already own. The workflow never guesses a competitor price.
8. Turn the workflow on. It runs once a day from the moment you activate it and appends a new row per variant.

## How to read the columns

- `gross_margin_usd` = `our_price_usd` - `unit_cost_usd`. `margin_pct` divides that by the selling price.
- `price_gap_usd` = `our_price_usd` - `competitor_price_usd`; a negative number means you are cheaper.
- `gap_pct` puts that gap on the competitor price, so a $3 gap on a $12 item outranks a $3 gap on a $90 item.
- `below_map = yes` means your selling price is under the MAP price you recorded for that SKU. Treat it as
  a channel conflict, not a discount.

## Notion

Follow `{files['notion']}`. Import the CSV as a database, rename the properties to match the table, then
create the formulas and the three views. The blueprint lists every formula with its exact expression.

## Limits

- The workflow reads your catalog. It does not scrape competitor sites; supply those prices yourself or
  through a feed you have the right to use.
- Sample rows are generated for schema testing, so their prices and competitors are fictional.
- Google Sheets append mode expects a header row and a tab that already exists.
- The pack is a spreadsheet and automation kit. It is not a hosted service and nothing runs in the cloud
  for you.

## Guarantee

If the pack does not do what this page says, write to {config['supportEmail']} within
{config['guaranteeDays']} days of purchase with your Gumroad receipt and I refund the full amount.

## License

{config['license']}
"""


def build(out_dir: Path, config: dict) -> dict:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    (out_dir / "files").mkdir(parents=True)
    rows = audit_rows(int(config["datasetRows"]))
    dataset_csv = rows_to_csv(rows)
    files = config["files"]
    payloads = {
        files["dataset"]: dataset_csv,
        files["workflow"]: json.dumps(workflow(config), indent=2, ensure_ascii=False) + "\n",
        files["notion"]: notion_template(config),
        files["calculator"]: calculator_csv(config),
        files["playbook"]: playbook(config),
    }
    for name, text in payloads.items():
        (out_dir / name).write_text(text, encoding="utf-8", newline="")
    zip_path = out_dir / "files" / f"{config['slug']}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for name in files.values():
            info = zipfile.ZipInfo(name, date_time=(2026, 12, 9, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, payloads[name])
    preview = rows_to_csv(rows[: int(config["previewRows"])])
    manifest = {
        "slug": config["slug"],
        "name": config["name"],
        "priceUsd": config["priceUsd"],
        "rows": len(rows),
        "files": {name: hashlib.sha256(text.encode("utf-8")).hexdigest() for name, text in payloads.items()},
        "zip": hashlib.sha256(zip_path.read_bytes()).hexdigest(),
        "zipBytes": zip_path.stat().st_size,
        "preview": hashlib.sha256(preview.encode("utf-8")).hexdigest(),
    }
    (out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (out_dir / "preview.csv").write_text(preview, encoding="utf-8", newline="")
    return manifest


def write_preview(path: Path, config: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    rows = audit_rows(int(config["datasetRows"]))[: int(config["previewRows"])]
    path.write_text(rows_to_csv(rows), encoding="utf-8", newline="")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=ROOT / ".scratch" / "pack")
    parser.add_argument("--preview-out", type=Path, default=PREVIEW_PATH)
    parser.add_argument("--check", action="store_true", help="rebuild the preview and compare the committed file")
    args = parser.parse_args(argv)
    config = load_config()
    if args.check:
        want = rows_to_csv(audit_rows(int(config["datasetRows"]))[: int(config["previewRows"])])
        have = args.preview_out.read_text(encoding="utf-8") if args.preview_out.exists() else ""
        if have != want:
            print(f"preview differs from the generator: {args.preview_out}", file=sys.stderr)
            return 1
        print(f"preview matches: {args.preview_out}")
        return 0
    manifest = build(args.out, config)
    write_preview(args.preview_out, config)
    print(json.dumps(manifest, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
