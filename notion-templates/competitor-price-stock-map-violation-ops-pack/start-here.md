# Competitor MAP Violation & Stockout Tracker

> Free Notion workspace template for e-commerce and pricing teams. Companion to the Competitor Price, Stock & MAP Violation Ops Pack on Gumroad ($99 one-time).

## What this template includes
- One database, **Rival Price Watch**, seeded with 24 synthetic sample rows (12 `map_violation`, 6 `rival_out_of_stock_opportunity`, 6 `compliant_in_stock`).
- Two formula properties for the gap and the signal.
- Three views to add: **MAP Violations Queue**, **Rival Stockout Openings** and **Compliant SKU Matrix**.
- One companion page, **Custom Agent - MAP Watch**, with read-only instructions for a Notion Custom Agent.

## Import and setup (about 5 minutes)
1. In Notion (desktop or web), open **Settings -> Import -> Markdown & CSV** and import the files from the template zip: `Start Here.md`, `Custom Agent - MAP Watch.md` and `Rival Price Watch.csv`. Notion creates this page, the agent page and a database page from the CSV.
2. Drag the **Rival Price Watch** database into this page.
3. Set the property types from the table below. The imported CSV already contains computed `MAP Gap (USD)` and `Signal` values so the queues work immediately.
4. Replace the two computed columns with live formulas: change **MAP Gap (USD)** and **Signal** to Formula properties and paste the expressions from the Formulas section. Notion then calculates new rows automatically.
5. Add the three views with the filters and sorts in the Views section.
6. Optional: open **Custom Agent - MAP Watch** and paste its instructions into a Notion Custom Agent connected to this page and the Rival Price Watch database.

## Properties
| Property | Type | Notes |
| --- | --- | --- |
| SKU | Title | Stable SKU or row key from your authorized pricing export. |
| Competitor | Select | Rival name; the 24 sample rows use RivalMart, DirectGear, ShopCraft and RetailPeak. |
| MAP Floor (USD) | Number | Per-unit MAP floor in the row currency. Must be greater than 0. |
| Rival Price (USD) | Number | Per-unit observed rival price in the row currency. Must be greater than 0. |
| Rival In Stock | Checkbox | Checked when the rival has stock. |
| Currency | Select | ISO code per row (for example USD, EUR, GBP). No conversion is applied. |
| MAP Gap (USD) | Formula | round(prop("Rival Price (USD)") - prop("MAP Floor (USD)"), 2) |
| Signal | Formula | if(prop("Rival In Stock"), if(prop("MAP Gap (USD)") < 0, "map_violation", "compliant_in_stock"), "rival_out_of_stock_opportunity") |
| Review Status | Select | To review, In progress, Resolved. |
| Owner | Text | Person or team responsible for the follow-up. |
| Notes | Text | Short evidence note, MAP policy reference or next action. |

## Formulas
Paste these expressions into Notion Formula properties:

```
MAP Gap (USD) = round(prop("Rival Price (USD)") - prop("MAP Floor (USD)"), 2)
Signal = if(prop("Rival In Stock"), if(prop("MAP Gap (USD)") < 0, "map_violation", "compliant_in_stock"), "rival_out_of_stock_opportunity")
```

The formula rule is `gap = round(price - floor, 2); signal = "rival_out_of_stock_opportunity" if not in_stock else ("map_violation" if gap < 0 else "compliant_in_stock")`.

## Views
| View | Filter | Sort | Purpose |
| --- | --- | --- | --- |
| MAP Violations Queue | Signal is map_violation | MAP Gap (USD) ascending (most negative first) | In-stock rival prices below the MAP floor, worst gap first. |
| Rival Stockout Openings | Signal is rival_out_of_stock_opportunity | SKU ascending | Rivals currently out of stock, for margin recovery or outreach review. |
| Compliant SKU Matrix | Signal is compliant_in_stock | SKU ascending | In-stock rivals at or above the MAP floor. |

## How the rule works
1. `map_gap_usd = round(rival_price_usd - map_floor_usd, 2)`.
2. An out-of-stock rival becomes `rival_out_of_stock_opportunity` regardless of price gap.
3. An in-stock rival below its MAP floor (negative gap) becomes `map_violation`.
4. Every other row is `compliant_in_stock`. A price exactly at the floor is compliant.

## Built-in test rows
| SKU | Competitor | MAP Floor (USD) | Rival Price (USD) | Rival In Stock | Currency | MAP Gap (USD) | Signal |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SKU-8841 | RivalMart | 89 | 79.5 | true | USD | -9.5 | map_violation |
| SKU-8842 | DirectGear | 68 | 68 | false | USD | 0 | rival_out_of_stock_opportunity |
| SKU-8843 | ShopCraft | 52 | 54 | true | USD | 2 | compliant_in_stock |

These three rows match `expected_output.json` in the $99 pack.

## Use your own authorized export
Map your CSV export to these columns: `sku, competitor, map_floor_usd, rival_price_usd, rival_in_stock, currency`. Keep one row per SKU and competitor. Use an authorized export or manual observations; do not scrape sites that forbid it. Amounts are per-unit values in the row currency, and `currency` is trimmed and uppercased with no conversion. A row missing `sku`, `competitor` or `currency`, or with a zero or negative price, should be fixed before import; the companion n8n workflow stops with: `Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd`.

## Limits and disclosure
- The 24 sample rows are synthetic and fictional. The paid pack ships the full 600-row synthetic sample.
- No live web scraping, automated repricer, live data feed, credentials or vendor integration is included.
- MAP rules and reseller agreements vary. This template is an operational tracker, not legal advice.
- Designed with the help of AI tools and verified in code.

## Attribution and full pack
The companion $99 one-time pack includes the offline 3-node n8n workflow, the 600-row synthetic CSV, 3 expected output items, the Notion blueprint, the ROI calculator CSV and `PLAYBOOK.md`: [Competitor Price, Stock & MAP Violation Ops Pack on Gumroad](https://benthepythondev.gumroad.com/l/kiqny)

Template version 1.0, checked 2026-12-24.
