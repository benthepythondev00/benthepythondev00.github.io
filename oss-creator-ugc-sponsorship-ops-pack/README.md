# ugc-rate-ops: free UGC sponsorship rate-card and campaign ops CLI

`ugc-rate-ops` is a free, MIT-licensed Python command line tool for brand-side creator partnerships teams, UGC agencies and talent managers. It builds itemized sponsorship quotes, audits campaign or deliverable CSV and JSON exports, and calculates campaign ROI. Python 3.9 or newer, standard library only, no account and no API key. It never calls the network.

It is the free open-source starter for the [Creator UGC Sponsorship & Rate-Card Ops Pack](https://benthepythondev.gumroad.com/l/scekld?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles) ($59 one-time). The paid pack adds the importable 3-node n8n workflow, the 350-row schema-check CSV, the Notion dashboard blueprint, the ROI spreadsheet calculator and the setup playbook.

- Live docs page: https://benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-creator-ugc-sponsorship-ops-pack
- Buyer guide: https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/
- License: MIT
- Version: 1.0.0 (2026-12-15)

## Quick start

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss-creator-ugc-sponsorship-ops-pack
python3 ugc_rate_ops.py audit examples/sample_campaigns.csv --out audit-out
python3 ugc_rate_ops.py quote --deliverable video=2 --deliverable story=3 --usage-days 60 --exclusivity-days 30 --rush --discount-pct 10 --agency-markup-pct 15 --out quote-out
python3 ugc_rate_ops.py roi --spend 1200 --revenue 4800 --margin 0.6 --views 250000 --conversions 40
python3 ugc_rate_ops.py payback
```

The sample audit prints a one-line JSON summary and writes four files to `audit-out/`:

```json
{"accepted": 20, "duplicates": 2, "out": "audit-out", "rows_read": 22, "warnings_count": 11}
```

## Commands

| Command | What it does |
| --- | --- |
| `audit INPUT [--out DIR] [--strict]` | Normalize a campaign or sponsorship export, map status aliases, flag bad values, drop duplicates and compute per-currency fee and outstanding totals. With `--out`, writes `campaigns.jsonl`, `notion.csv`, `duplicates.csv` and `report.json`. |
| `quote [--deliverable TYPE=QTY ...] [--out DIR]` | Build an itemized quote from a base video fee or `--avg-views` and `--cpm`, then add usage rights, exclusivity, rush, discount, agency markup and deposit. With `--out`, writes `quote.json` and `rate-card.md`. |
| `roi --spend N --revenue N [--margin 0.6] [--views N] [--conversions N] [--out DIR]` | Calculate gross profit, net profit, ROAS, ROI, break-even revenue, CPM and CPA. With `--out`, writes `roi.json` and `roi.md`. |
| `payback [--hours-saved-weekly N] [--hourly-rate N] [--saas-monthly N] [--pack-price N]` | Model monthly value, payback weeks and first-year net using the same defaults as the pack's browser calculator. |
| `scaffold DIR [--force]` | Write starter `campaigns.csv` and `quote.json` files. |
| `--version` | Print the CLI version. |

`INPUT` is a `.csv` or `.json` file, or `-` to read stdin. JSON can be a list of objects or an object with a `rows`, `campaigns`, `items` or `data` array.

## Audit input columns

Header names are matched case-insensitively, with spaces, hyphens and underscores ignored. Common aliases map onto these canonical fields:

| Canonical field | Accepted headers | Notes |
| --- | --- | --- |
| `campaign_id` | `campaign_id`, `id`, `deal_id`, `order_id` | Missing ids become `ROW-0001`, `ROW-0002`. |
| `creator_name` | `creator_name`, `entity_name`, `creator`, `name`, `handle` | Empty values raise `missing_creator`. |
| `platform` | `platform`, `channel`, `network` | Lowercased, defaults to `unspecified`. |
| `deliverable` | `deliverable`, `deliverable_type`, `format` | Lowercased, defaults to `video`. |
| `followers` | `followers`, `follower_count` | Non-negative integer. |
| `avg_views` | `avg_views`, `average_views`, `views` | Non-negative integer, used for `fee_per_1k_views`. |
| `engagement_rate` | `engagement_rate`, `er`, `engagement` | Percent between 0 and 100. |
| `fee` | `fee`, `quoted_fee`, `rate`, `metric_value`, `amount` | Non-negative decimal. |
| `currency` | `currency`, `curr` | 3-letter code, uppercased, defaults to `USD`. |
| `status` | `status`, `stage`, `deliverable_status`, `state` | Mapped to the status list below, defaults to `quoted`. |
| `due_date` | `due_date`, `due`, `deadline`, `captured_at`, `post_date` | ISO 8601 date or datetime; timezone-aware values are converted to UTC with a `Z` suffix. |
| `paid_amount` | `paid_amount`, `paid`, `amount_paid`, `invoice_paid` | Non-negative decimal. |

The 5-column schema used by the Creator UGC Sponsorship & Rate-Card Ops Pack (`id, entity_name, metric_value, currency, captured_at`) maps directly: `id` to `campaign_id`, `entity_name` to `creator_name`, `metric_value` to `fee`, `captured_at` to `due_date`. See `examples/pack_schema_sample.csv`.

## Status rules

| Canonical status | Accepted aliases |
| --- | --- |
| `quoted` | quoted, quote, prospecting, lead, pitch, pitched, pending, draft, new |
| `negotiating` | negotiating, negotiation, in_talks, talks, review |
| `contracted` | contracted, confirmed, approved, signed, booked, accepted |
| `in_production` | in_production, production, filming, editing, in_progress, working |
| `delivered` | delivered, submitted, sent, awaiting_approval |
| `posted` | posted, live, published, went_live |
| `paid` | paid, completed, closed, settled |
| `declined` | declined, rejected, passed, lost |
| `canceled` | canceled, cancelled, withdrawn, terminated |
| `unknown` | anything else, kept and flagged with the original text in `status_raw` |

`fee_total`, `paid_total` and `outstanding_total` are reported per currency. Rows with status `declined` or `canceled` count in `fee_total` and `paid_total` but not in `outstanding_total`. No currency conversion is attempted.

## Duplicate handling

- A repeated `campaign_id` (case-insensitive) is dropped and written to `duplicates.csv` with `reason=campaign_id`.
- When ids differ, two rows with the same creator, platform, deliverable and due date are treated as duplicates with `reason=creator_platform_deliverable_due`. The first row wins.
- Duplicate rows are excluded from `campaigns.jsonl`, `notion.csv` and `report.json` totals, and counted in the `duplicates` field.

## Quote rules

Base video fee: pass `--base-fee`, or derive it from `--avg-views` (default 10,000) multiplied by `--cpm` (default $25), which gives $250. Deliverable amounts are the base fee times a fixed multiplier:

| Deliverable | Multiplier |
| --- | --- |
| `video` (aliases reel, tiktok, short) | 1.00 |
| `story` | 0.25 |
| `photo` (aliases image, post) | 0.40 |
| `carousel` | 0.60 |
| `blog` | 0.80 |

Add-ons apply in this order:

1. **Paid usage**: 25% of the deliverables total for each started 30-day block, capped at 100%. `--usage-days 0` adds nothing.
2. **Exclusivity**: 25% of the deliverables total for each started 30-day block, capped at 100%.
3. **Subtotal**: deliverables plus usage plus exclusivity.
4. **Rush**: 20% of the subtotal when `--rush` is set.
5. **Discount**: `--discount-pct` of the subtotal.
6. **Agency markup**: `--agency-markup-pct` of the post-rush, post-discount amount.
7. **Deposit**: `--deposit-pct` of the total, default 50%; the balance is the rest.

Every amount is rounded half-up to 2 decimal places at each line. `examples/sample_quote.json` and `examples/sample-rate-card.md` show the documented sample run: $250 base, 2 videos, 3 stories, 60 usage days, 30 exclusivity days, rush, 10% discount and 15% agency markup. Total: $1,521.97.

## ROI rules

- `gross_profit = revenue * margin` (`--margin` defaults to 1).
- `net_profit = gross_profit - spend`.
- `roas = revenue / spend`.
- `roi_pct = net_profit / spend * 100`.
- `breakeven_revenue = spend / margin`.
- `cpm = spend / (views / 1000)` when `--views` is above 0.
- `cpa = spend / conversions` when `--conversions` is above 0.

## Payback defaults

`python3 ugc_rate_ops.py payback` uses the pack page defaults: 4.0 hours saved per week, $70 blended hourly rate, $199 monthly replaced SaaS cost, $59 one-time pack price and 4.33 weeks per month.

| Metric | Default output |
| --- | --- |
| Monthly time value | $1,212.40 |
| Monthly value (time plus SaaS) | $1,411.40 |
| Payback | 0.18 weeks (under one week) |
| First-year net after pack price | $16,877.80 |

## What the free CLI does not do

- It does not discover creators, scrape social networks or call any API.
- It does not store data or send anything over the network. Every command reads local files and writes only to the directory you pass with `--out`.
- It does not move money, create invoices or file tax forms.
- It does not bundle the paid pack's n8n workflow, 350-row sample CSV, Notion blueprint or ROI spreadsheet.

## Tests

From this directory:

```bash
python3 -m unittest discover -s tests
```

From the repository root:

```bash
python3 -m unittest tests.test_creator_ugc_oss_starter
python3 -m unittest discover -s oss-creator-ugc-sponsorship-ops-pack/tests
```

## Paid pack

If you want the importable 3-node n8n workflow, the 350-row schema-check CSV, the Notion dashboard blueprint, the ROI spreadsheet calculator and the setup playbook, the one-time $59 pack is on Gumroad:

- [Creator UGC Sponsorship & Rate-Card Ops Pack, $59 one-time](https://benthepythondev.gumroad.com/l/scekld?utm_source=oss_starter&utm_medium=readme&utm_campaign=factory_bundles)
- Buyer guide with sample previews: https://listingrail.com/packs/creator-ugc-sponsorship-rate-card/

The free CLI is MIT-licensed and stays free whether or not you buy the pack.

## License

MIT. See `LICENSE`.
