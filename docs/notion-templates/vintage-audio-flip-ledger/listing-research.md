# Listing research: Vintage Audio Flip Ledger & Parts-Bin Cost Sheet (Notion Marketplace)

Date: 2026-12-24
Store: Notion Marketplace Templates & Community AI Agents (`https://www.notion.com/templates`)
Target: `books:vintage-audio-flip-ledger` (engine product `prd_f94af6e4bf774a09`)
Checkout: `https://benthepythondev.gumroad.com/l/hhxapg` ($9 one-time, live HTTP 200)

## Existing assets checked before building
- Live Gumroad product read through the seller API on 2026-12-24: `Vintage Audio Flip Ledger & Parts-Bin Cost Sheet`, 900 cents, published true, 0 sales, one 20,832-byte XLSX file `Vintage-Audio-Flip-Ledger-Parts-Bin-Cost-Sheet.xlsx` (SHA-256 `e2e00a04eb2a3f255f6bcec052a1448c03e74a5f1fb99fd9d6c28f7700e81bcd`).
- Delivered workbook inspected on 2026-12-24. It has five sheets: Start Here, Flip Ledger (25 rows), Parts-Bin Cost (9 presets), Inspection Log (12 checks and 5 hidden-fault reserves), Fee & Shipping Ref (4 channels, USPS 2026 Priority Mail and Ground Advantage tables, nonstandard fees, sources).
- Delivered Flip Ledger formulas are circular as shipped: Q (Expected max buy) subtracts R (Worst-case max buy); R subtracts Q and S (Actual paid); U (Net profit) references itself; V (Effective $/hr) references U. Row 2 also multiplies bench rate by hidden-fault reserve (N2*O2) instead of bench hours. The Notion kit ships clean non-circular formulas that follow the Start Here verdict rules and documents the discrepancy.
- The free calculator URL in the Gumroad description (`https://maxbuy.heldandtold.com/`) was checked on 2026-12-24. TLS verification fails because the certificate is for `income.146-59-68-85.nip.io`, and with verification bypassed the page returns an unrelated app titled `autopost`. The public page therefore does not link that URL and keeps the arithmetic offline.
- Repo search and git history on 2026-12-24: no Notion template, public Notion Site, Notion Custom Agent, `notion-templates/` entry or `vintage-audio` page existed on main.
- Account/assets search on 2026-12-24: no Notion token, cookie export or browser profile under `~/.secrets`, no Notion keys in the engine env or repo docs. Publishing therefore needs Ben's Notion login (one needs_ben secret step); the package was built and verified first.

## Current platform rules checked (live help pages, 2026-12-24)
- Selling on Marketplace (`https://www.notion.com/help/selling-on-marketplace`): create a creator profile at `https://app.notion.com/profile`; publish the template as a Notion Site with **Duplicate as template** on; submit at `https://app.notion.com/profile/templates` with name, link, category, language, screenshots/videos, descriptions, access locking and email requirement. Free templates need no Stripe; third-party payment sites are supported through the **Sell with** dropdown and URL.
- Marketplace guidelines & terms (`https://www.notion.com/help/template-gallery-guidelines-and-terms`): original content or content we have rights to use; standalone pages, not database subpages; clear instructions in callouts or placeholder content; accurate descriptions and screenshots; spam-free (no multiple versions or flood of low-quality content, no advertisements or spam links); respect privacy; accurate categorization and tags.
- Getting featured (`https://www.notion.com/help/getting-featured-in-the-template-gallery`): value, build quality with databases/example data/instructions, popularity, price, novelty, visual design, thumbnail and seasonality.
- Importer (`https://www.notion.com/help/import-data-into-notion`): Markdown and CSV files import directly from Settings -> Import or `/` command; `.zip` is a listed supported import type.
- Duplicate and publishing (`https://www.notion.com/help/duplicate-public-pages`): public pages duplicate with the **Duplicate** button when **Duplicate as template** is on.
- Formula syntax (`https://www.notion.com/help/formula-syntax`): `prop(name)`, `round(number, decimals)`, `if(condition, true, false)`, `empty(value)`, `and`, comparisons and arithmetic are documented.

## Search terms (live Notion template search, 2026-12-24)
Totals read from `https://www.notion.com/templates/search?query=<term>` (server HTML `__NEXT_DATA__`):

- `vintage audio flip ledger`: 0 templates, 0 agents, 0 skills.
- `vintage audio`: 1 template (Dark Academia Study OS, unrelated), 0 agents, 0 skills.
- `guitar amp`: 0 templates, 0 agents, 0 skills.
- `benthepythondev`: 0 templates, 0 agents, 0 skills, 0 creators.
- `amplifier flip`: 1 template (Priority Flow, unrelated), 0 agents.
- `flip ledger`: 4 templates (Collectors Vault, Momentum Lab, Campus Club Manager, Real Estate OS; none is a vintage audio flip calculator), 0 agents.
- `parts bin cost`: 2 templates (car shop parts manager, mechanical keyboard inventory), 1 skill, 0 agents.
- `audio repair`: 22 templates, 7 skills, 0 agents; none is a receiver or guitar amp flip ledger with max-buy math.
- `guitar amp` and `vintage audio flip ledger`: no match.
- Marketplace totals on the templates page: 30,000+ templates, 24,019 creators, 148 community AI agents (live 2026-12-24).

## Rivals opened (competitor-first visual study)
Three live category leaders were captured at 1440x900 and inspected (files under `docs/notion-templates/vintage-audio-flip-ledger/competitors/`):

- [Tiller](https://www.tillerhq.com/): spreadsheet-automation finance brand; clean light hero with spreadsheet product imagery, deep forest green primary action and a compact nav; pricing $99/year after a 30-day trial as listed in the role notebook.
- [Notion Marketplace](https://www.notion.com/templates): dense template gallery grid with category filters, creator cards and price tags; the browse surface where our free template competes on title, cover thumbnail, tags and category.
- [Reverb Sell](https://reverb.com/sell): marketplace seller landing page with real instrument photography, a dark utility header and a prominent "Sell" action; the live marketplace where our buyers actually list flips.

Observed gap: the categories these three own are workflow SaaS, template browsing and gear selling. None offers a free Notion flip ledger that carries a 25-row max-buy ledger, parts-bin stock values, inspection deal-breakers and USPS 2026 rate rows in one importable kit. Our page keeps the repo's flat ledger visual language (paper/ink/signal tokens, 2px rules, square corners) and adds one live max-buy worksheet beside the worked receiver example, instead of copying the SaaS green hero or the dense gallery grid.

## Applied
- Title: `Free Notion Vintage Audio Flip Ledger & Parts-Bin Template` (58 chars, format and category in the title).
- H1: `Free Notion template for vintage audio flip ledgers and parts bins`.
- Description: 158-char meta description plus a 165-word direct answer with the $9 price, 25 rows, rule, limits and live checkout.
- Template title for Marketplace: `Vintage Audio Flip Ledger & Parts-Bin Cost Sheet`; category Work / Operations; language en-US; free listing; tags vintage audio, flip ledger, guitar amp, amplifier repair, parts inventory, resale calculator, Notion template.
- Why: the $9 workbook ships no importable Notion template; the free kit delivers the same five-sheet workflow as six Notion databases with tested formulas, sample data and a read-only Custom Agent brief, plus one clean attribution link to the live $9 checkout.

## Feature baseline
Read on the live Gumroad listing, the delivered XLSX and live Notion help pages on 2026-12-24; checks are in `tests/test_notion_vintage_audio_flip_ledger.py` and `tests/test_notion_vintage_audio_flip_ledger.mjs`:

- Duplicable Notion workspace template: baseline (Marketplace requires duplicate-ready pages with instructions); ours: yes, nine-file importable kit with deterministic builder and tests, live Notion Site publication pending Ben login.
- Structured database with example rows: baseline (Marketplace requires example data); ours: yes, Flip Ledger with 25 synthetic rows and 25 properties, Parts-Bin Cost (9 presets), Inspection Log (12 checks), Hidden-Fault Reserves (5), Channel Fees (4), USPS 2026 Retail Rates (140 rows).
- Built-in formulas for derived fields: baseline (spreadsheet and tracker templates use formulas); ours: yes, five Flip Ledger formulas, Stock value and Applied reserve $, with Python and browser parity on all 25 rows and boundaries.
- Community AI Agent instructions: differentiator (0 of 3 studied surfaces gives buyers a read-only Notion Custom Agent brief for this rule); ours: yes, Bench Watch page with output format, guardrails and tested 3-row example.
- Free entry with clean attribution to a paid companion: differentiator (the categories studied have no free Notion kit for this niche); ours: yes, one attribution link in Start Here and on the public preview page to https://benthepythondev.gumroad.com/l/hhxapg.
- Live marketplace integration, repricer or automated listing: baseline for some rivals; ours: missing deliberately, synthetic sample rows and manually edited presets only, no scraping, credentials or vendor integration.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
