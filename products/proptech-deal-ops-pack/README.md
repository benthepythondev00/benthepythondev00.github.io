# PropTech Rental Deal & Comps Ops Pack

The downloadable pack sold at https://benthepythondev.gumroad.com/l/pulrzq ($79 one-time): 500 real
apartment comps rows, an n8n sync workflow, a Notion dashboard blueprint and a deal calculator.

This folder is the source of truth for what buyers get. It is built offline from the site's own public
rent-drop snapshots, so a clean clone reproduces the delivered ZIP byte for byte.

## Files

| Path | What |
| --- | --- |
| `proptech-deal-ops-pack_sample_500.csv` | generated: 100 rows per market from `data/rent-drops/zips/samples/*.csv` |
| `proptech-deal-ops-pack_workflow.json` | authored: the importable n8n workflow |
| `NOTION_TEMPLATE.md` | authored: the two databases and the three views, field by field |
| `proptech-deal-ops-pack_calculator.csv` | authored: deal model with live formulas |
| `PLAYBOOK.md` | authored: setup, data dictionary, method, limits |
| `files/proptech-deal-ops-pack.zip` | generated: the five files the buyer downloads |

## Commands

```bash
python3 scripts/build_proptech_deal_ops_pack.py --check      # is the committed pack current?
python3 scripts/build_proptech_deal_ops_pack.py              # rebuild the CSV and the ZIP
python3 scripts/build_proptech_deal_ops_pack_cover.py --render --verify   # 2000x2000 store cover
python3 scripts/audit_proptech_deal_ops_pack.py --json       # audit the live listing and the ZIP it serves
python3 scripts/update_proptech_deal_ops_pack.py             # dry run of the live write
python3 scripts/update_proptech_deal_ops_pack.py --execute   # upload the ZIP, set tags and cover
python3 scripts/update_proptech_deal_ops_pack.py --check     # read-only: does the live product match?
```

Tests: `tests/test_proptech_deal_ops_pack.py` (build, data truth, calculator, workflow, copy) and
`tests/test_audit_proptech_deal_ops_pack.py` (the audit catches the old placeholder pack, a pasted
calculator, a missing sheet target and a stale count).

## Data lineage

Rows come from `data/rent-drops/zips/samples/<metro>__<zip-slug>.csv`, the per-property Apartments.com
snapshot committed by the weekly rent-drops workflow. The builder keeps rows with a published square
footage, asking rent, net-effective rent and rent per square foot, sorts each market by ZIP, bedrooms
and size, and takes every second or third row until it has 100 per market. Prices and concessions are
what the listings advertised on 2026-12-06; the listings' URLs are in every row.

Method, from the published rent-drop snapshot: net-effective rent is asking rent times
(1 - free months / 12) for weeks or months free, asking rent minus the dollar-off amount divided by 12,
asking rent times (1 - percent x months / 12) for percent-off, and unchanged for waived fees. A listing
whose rate already reflects the special is never discounted twice (`already_net`).

## Live listing facts

- Product id `1RdSuUWPNCkAMQO-Q6BhcA==`, price 7900 cents, one ZIP file.
- Tags: proptech, real estate, rental comps, n8n workflow, csv dataset.
- The cover is `covers/proptech-deal-ops-pack.png`, served by GitHub Pages and attached by public URL.
- The title, description and price are not written by any script here; the quality audit rebuilt the
  pack to match the copy, it did not rewrite the copy.
