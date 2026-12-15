---
name: creator-ugc-sponsorship-ops
description: Free CLI that builds UGC sponsorship rate-card quotes, audits campaign and deliverable CSVs or JSON exports, and calculates campaign ROI. Use when a brand-side creator partnerships team or UGC agency needs an itemized quote with usage rights and exclusivity, a cleaned sponsorship tracker with duplicate and bad-value flags, or ROAS and break-even numbers.
---

# Creator UGC Sponsorship & Rate-Card Ops Pack (free starter CLI)

`ugc-rate-ops` is a Python 3.9+ standard-library CLI for UGC sponsorship operations. No account, API key or network call.

- Free CLI and docs: https://benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-creator-ugc-sponsorship-ops-pack
- Paid sibling pack ($59 one-time, n8n workflow, 350-row sample CSV, Notion blueprint, ROI spreadsheet, playbook): https://benthepythondev.gumroad.com/l/scekld?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles

## When to use

Use this skill when the user has a UGC sponsorship or creator campaign export and needs one clean normalized file, a per-currency fee and outstanding summary, an itemized rate-card quote, or campaign ROI math. It supports the 5-column schema from the paid pack (`id, entity_name, metric_value, currency, captured_at`) through header aliases.

Not for: discovering creators, scraping social networks, sending outreach, moving money, or replacing an influencer CRM.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack
python3 ugc_rate_ops.py audit path/to/campaigns.csv --out audit-out
python3 ugc_rate_ops.py quote --deliverable video=2 --deliverable story=3 --usage-days 60 --exclusivity-days 30 --rush --out quote-out
python3 ugc_rate_ops.py roi --spend 1200 --revenue 4800 --margin 0.6 --views 250000 --conversions 40
python3 ugc_rate_ops.py payback
```

`audit --out` prints `{"accepted": 20, "duplicates": 2, "out": "audit-out", "rows_read": 22, "warnings_count": 11}` on the committed sample and writes `campaigns.jsonl`, `notion.csv`, `duplicates.csv` and `report.json`. Add `--strict` to exit 1 when there are duplicates or warnings.

## Input schema

Aliases accepted (case-insensitive, spaces, hyphens and underscores ignored): `campaign_id` (`id`, `deal_id`), `creator_name` (`entity_name`, `creator`, `name`, `handle`), `platform`, `deliverable` (`deliverable_type`), `followers`, `avg_views` (`views`), `engagement_rate` (`er`), `fee` (`quoted_fee`, `rate`, `metric_value`, `amount`), `currency`, `status` (`stage`), `due_date` (`due`, `deadline`, `captured_at`), `paid_amount` (`paid`).

Statuses map to: `quoted`, `negotiating`, `contracted`, `in_production`, `delivered`, `posted`, `paid`, `declined`, `canceled`; unknown values become `unknown` and keep the original text in `status_raw`.

## Rate-card rules

Base video fee is `--base-fee`, or `--avg-views` (default 10000) times `--cpm` (default 25), which gives $250. Deliverables multiply the base: video 1.00, story 0.25, photo 0.40, carousel 0.60, blog 0.80. Paid usage and exclusivity each add 25% of the deliverables total per started 30-day block, capped at 100%. Rush adds 20% of the subtotal. Discount applies to the subtotal, then agency markup applies to the post-rush, post-discount amount. Deposit defaults to 50% of the total.

## Output

`campaigns.jsonl` has one normalized record per line with `campaign_id`, `creator_name`, `platform`, `deliverable`, `followers`, `avg_views`, `engagement_rate`, `fee`, `currency`, `status`, `status_raw`, `due_date`, `paid_amount` and `fee_per_1k_views`. `notion.csv` uses the headers `Campaign ID, Creator, Platform, Deliverable, Fee, Currency, Status, Due Date, Paid Amount, Fee per 1k views`. `report.json` holds status, platform and currency counts, per-currency fee/paid/outstanding totals and every warning with its row number.

## Limits

- No scraping, no API calls, no email sending, no hosted storage, no currency conversion.
- Invalid numeric, currency, date and engagement values are flagged instead of crashing. A repeated campaign id or the same creator, platform, deliverable and due date is dropped into `duplicates.csv`.
- Output is deterministic for the same input.

## Attribution

- Free tool page: https://benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack/
- Paid pack on Gumroad ($59 one-time): https://benthepythondev.gumroad.com/l/scekld?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Buyer guide: https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/
