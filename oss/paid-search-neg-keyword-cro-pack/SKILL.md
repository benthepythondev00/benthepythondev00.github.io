---
name: paid-search-neg-keyword-cro-pack
description: Free CLI that reads a Google Ads search term CSV or JSON export, flags wasteful terms, recommends exact and phrase negative keywords with wasted cost evidence, deduplicates against an existing negative list, audits a local landing page HTML file on ten CRO checks, and computes pack payback. Use when a paid search or growth team needs to review search term waste and landing page basics locally before importing negatives into Google Ads.
---

# Paid Search Negative-Keyword & CRO Pack (free starter CLI)

`negkw-ops` is a Python 3.11+ standard-library CLI that turns a search term export into reviewed negative keyword recommendations and audits a local landing page HTML file. No account, API key or network call.

- Free tool page: https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/
- Source: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss/paid-search-neg-keyword-cro-pack
- Paid sibling pack ($69 one-time, n8n workflow, 700-row sample, Notion blueprint, ROI calculator, playbook): https://benthepythondev.gumroad.com/l/bdogoth?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Buyer guide: https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/

## When to use

Use this skill when the user has a Google Ads search terms report export and wants to find wasted spend, build a negative keyword list, or check a landing page HTML file for obvious CRO gaps.

Not for: calling the Google Ads API, changing campaigns automatically, scraping search results, or auditing a live URL that needs JavaScript rendering.

## Run it

```bash
git clone https://github.com/benthepythondev00/benthepythondev00.github.io.git
cd benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack
python3 negkw_ops.py negatives path/to/search_terms.csv --out negkw-out
```

The command prints a one-line JSON summary and writes `flagged_terms.csv`, `clean_terms.csv`, `recommended_negatives.csv` and `report.json` into `negkw-out/`.

Audit only, no files written:

```bash
python3 negkw_ops.py audit path/to/search_terms.csv
```

Audit a landing page HTML file:

```bash
python3 negkw_ops.py cro path/to/landing.html
```

Model payback for the pack assumptions (14 hours saved per month, $65 per hour, $69 pack price):

```bash
python3 negkw_ops.py payback
```

Add `--strict` to `negatives` or `audit` to exit 1 when warnings or flagged rows remain, and to `cro` to exit 1 when any check fails.

## Input fields

Aliases accepted (case-insensitive, punctuation ignored): `search_term` (`search term`, `query`, `term`, `keyword`, `entity_name`), `campaign`, `ad_group`, `match_type`, `impressions`, `clicks`, `cost` (`spend`, `cost_usd`, `metric_value`), `conversions`, `currency`.

Rules: `cost_no_conversions` (cost >= 25 and 0 conversions), `cpa_above_target` (cost >= 25 and CPA > 100), `no_clicks` (impressions >= 1000 and 0 clicks). All thresholds are CLI flags.

## Output

`recommended_negatives.csv` has `negative`, `match_type` (Exact or Phrase), `reason`, `wasted_cost`, `terms_count` and `evidence_terms`. `report.json` records totals, warnings, thresholds and any candidates skipped because an existing negative already covers them.

`cro` returns a 0 to 100 checklist score and a pass or fail detail for title, meta description, single h1, primary CTA, short form, trust signals, mobile viewport, image alts, contact link and structured data.

## Limits

- No scraping, no Google Ads API calls, no automatic campaign changes, no hosted storage.
- Negative recommendations are for review, not auto-apply.
- Bad numeric values are flagged in `report.json` and left empty instead of crashing the run.
- The output is deterministic for the same input and flags.

## Attribution

- Free tool page: https://benthepythondev00.github.io/oss/paid-search-neg-keyword-cro-pack/
- Paid pack on Gumroad ($69 one-time): https://benthepythondev.gumroad.com/l/bdogoth?utm_source=agent-skill&utm_medium=skill-md&utm_campaign=factory_bundles
- Buyer guide: https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/

Not affiliated with or endorsed by Google.
