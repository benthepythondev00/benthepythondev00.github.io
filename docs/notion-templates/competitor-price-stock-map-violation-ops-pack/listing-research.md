# Listing research: Competitor Price, Stock & MAP Violation Ops Pack (Notion Marketplace)

Date: 2026-12-24
Store: Notion Marketplace Templates & Community AI Agents (`https://www.notion.com/templates`)
Target: `factory_bundles:competitor-price-stock-map-violation-ops-pack` (engine product `prd_6d57c0231ab049d3`)
Checkout: `https://benthepythondev.gumroad.com/l/kiqny` ($99 one-time, live HTTP 200)

## Existing assets checked before building
- Live Gumroad product read through the seller API on 2026-12-24: `Competitor Price, Stock & MAP Violation Ops Pack`, 9900 cents, published true, 0 sales, 0 ratings, one 5,181-byte ZIP (`4012a3b39f55948dfd6f687444a430d58d7c39d4c105b283726e9e6ffc9c061b`), six files.
- The delivered `NOTION_TEMPLATE.md` is 246 bytes and 6 lines: a title, one "Master Dashboard" line and three view names (MAP Violations Queue, Rival Stockout Openings, Compliant SKU Matrix). No database properties, formulas, sample rows, setup steps or duplicable Notion page URL existed. Prior marketplace eligibility notes (for other packs) correctly rejected a Markdown-only blueprint for Notion Marketplace.
- Existing owned content: `https://benthepythondev00.github.io/packs/best-competitor-price-stock-map-violation-ops-n8n-workflow-templ/` (200, n8n buyer guide) and its Listingrail candidate URL (404 live on 2026-12-24). No Notion template, public Notion Site or Notion Community AI Agent existed.
- Account/assets search on 2026-12-24: no Notion token, cookie export or browser profile under `~/.secrets`, no Notion keys in the engine env or repo docs. Publishing therefore needs Ben's Notion login (one needs_ben secret step); the package was built and verified first.

## Current platform rules checked (live help pages, 2026-12-24)
- Selling on Marketplace (`https://www.notion.com/help/selling-on-marketplace`): create a creator profile at `https://app.notion.com/profile`; publish the template as a Notion Site with **Duplicate as template** on; submit at `https://app.notion.com/profile/templates` with name, link, category, language, screenshots/videos, descriptions, access locking and email requirement. Free templates need no Stripe; third-party payment sites are supported through the **Sell with** dropdown and URL (direct Notion checkout needs the paid-template waitlist plus Stripe onboarding, which this job does not use).
- Marketplace guidelines & terms (`https://www.notion.com/help/template-gallery-guidelines-and-terms`): original content or content we have rights to use; standalone pages, not database subpages; clear instructions in callouts or placeholder content; accurate descriptions and screenshots; spam-free (no multiple versions or flood of low-quality content, no advertisements or spam links in Your Work); respect privacy; accurate categorization and tags.
- Getting featured (`https://www.notion.com/help/getting-featured-in-the-template-gallery`): value, build quality with databases/example data/instructions, popularity, price, novelty, visual design, thumbnail and seasonality.
- Importer (`https://www.notion.com/help/import-data-into-notion`): Markdown and CSV files import directly from Settings -> Import or `/` command on desktop and web; `.zip` is a listed supported import type.
- Duplicate and publishing (`https://www.notion.com/help/duplicate-public-pages`): public pages duplicate with the **Duplicate** button when **Duplicate as template** is on.
- Formula syntax (`https://www.notion.com/help/formula-syntax`): `prop("Name")`, `if(condition, value_if_true, value_if_false)`, `round(number, digits)`, `and`, `or` and `not` are documented.

## Search terms (live Notion template search, 2026-12-24)
Totals read from `https://www.notion.com/templates/search?query=<term>` (server HTML `__NEXT_DATA__` on 2026-12-24):

- `benthepythondev`: 0 templates, 0 agents, 0 creators (no existing listing or creator profile under our handle).
- `competitor price stock map`: 0 templates, 0 agents.
- `map violation ops pack`: 0 templates, 0 agents.
- `map violation`: 5 templates, 0 agents, none matching (results were an escrow ledger, language planner, IT playbook, value chain map and real estate tracker).
- `competitor price tracker`: 26 templates, 0 agents (strategy and research trackers, no MAP-floor breach plus stockout queue).
- `price monitoring`: 76 templates, 0 agents (bills, expense, crypto and visibility trackers).
- `stockout`: 529 templates, 2 agents (inventory and reorder trackers, no MAP violation classifier).
- `sku pricing`: 14 templates, 0 agents (catalogs and inventory reviews).
- `repricing`: 7 templates, 0 agents.
- `inventory tracker`: 983 templates, 3 agents.
- Marketplace totals on the templates page: 30,000+ templates, 24,019 creators, 148 community AI agents (live 2026-12-24, slightly above the brief's 23,892 creators and 145 agents).

## Rivals opened (competitor-first visual study)
Four live category leaders in competitor price and MAP monitoring were captured at 1440x900 and inspected (files under `docs/notion-templates/competitor-price-stock-map-violation-ops-pack/competitors/`):

- [Prisync](https://prisync.com/): centered big headline "Competitor Price Tracking & Monitoring Software", single cobalt blue accent, flat white hero, email-first trial form, no dashboard imagery above the fold.
- [Price2Spy](https://www.price2spy.com/): bold red single accent on white, left headline beside a real collage of product and pricing screens, dense utility proof strip.
- [Competera](https://competera.ai/): dark high-contrast enterprise hero with large product dashboard screenshot and restrained type, modal consent removed before capture.
- [Repricer.com](https://www.repricer.com/): direct Amazon repricer positioning, high-contrast hero with product UI and a tight navigation bar.

Observed gap: these SaaS pages sell live monitoring subscriptions with no free Notion workspace file, while Notion Marketplace searches for MAP violation and stockout operations return unrelated trackers or nothing. Our page avoids the category habit (centered hero, blue/red action gradient, feature icon cards) and uses the host's flat architectural ledger style with a real working row classifier and the tested 24-row ledger.

## Applied
- Title: `Free Notion MAP Violation & Stockout Tracker Template` (53 chars, category and format in the title).
- H1: `Free Notion template for MAP violations and stockout openings`.
- Description: 158-char meta description plus a 155-word direct answer in the first screen with the $99 price, 24 synthetic rows, rule, views, limits and live checkout.
- Template title for Marketplace: `Competitor MAP Violation & Stockout Tracker`; category Work / Operations; language en-US; free listing; tags MAP violation, competitor price tracker, price monitoring, stockout tracker, ecommerce operations, pricing, Notion template.
- Why: the 246-byte delivered Notion stub cannot pass Notion Marketplace standards or be duplicated as a workspace template. The free kit delivers the promised three views as a real database with verified formulas and a Custom Agent brief, plus one clean attribution link to the live $99 pack.

## Feature baseline
Read on the live Notion Marketplace help pages, the live Gumroad listing and the delivered ZIP on 2026-12-24; checks are in `tests/test_notion_map_violation_template.py`:

- Duplicable Notion workspace template: baseline (all Notion Marketplace templates are duplicate-ready pages); ours: yes verified importable Markdown/CSV/ZIP kit and deterministic builder tests, live Notion Site publication pending Ben login.
- Structured database with example rows and clear instructions: baseline (Marketplace listing standards require clear instructions and example data); ours: yes, Rival Price Watch database with 24 synthetic rows, 11 properties, setup steps and tested formula expressions.
- Built-in formulas for derived fields: baseline (Notion database templates commonly use formulas); ours: yes, MAP Gap (USD) and Signal formulas, parity-checked against the delivered n8n workflow on 3 fixture rows and 600 sample rows.
- Community AI Agent instructions: differentiator (0 of 4 studied price-monitoring SaaS sites or the mapped Notion results provide a read-only Notion Custom Agent brief for this rule); ours: yes, MAP Watch instruction page with output format, guardrails and a tested 3-row example.
- Free entry with clean attribution to a paid companion pack: differentiator (0 of 4 rivals offer a free Notion kit; our $99 pack is the paid automation layer); ours: yes, one attribution link in Start Here and on the public preview page.
- Live scraping or automated repricer integration: baseline for the SaaS rivals (3 of 4 promote live monitoring); ours: missing deliberately, synthetic sample only, no live scraping, repricer, feed, credentials or vendor integration.

## AI search (GEO/AEO)
- What is the free Notion template for MAP violations and stockout openings?: answered by the direct answer block and FAQ on the preview page and `Start Here.md`.
- How does the template classify a row?: answered by the rule table, tested boundary table and Formula section (`map_violation`, `rival_out_of_stock_opportunity`, `compliant_in_stock`).
- Does the template or pack scrape competitor prices?: answered in FAQ and limits: no, synthetic rows and your own authorized CSV only.
- What does the 24-row sample contain and what does the $99 pack add?: answered by the sample ledger, FAQ and paid pack panel (12/6/6 sample; 300/150/150 in the full 600 row sample; workflow, expected output, calculator, playbook).
- How do I set it up in Notion?: answered by the numbered import steps, property table, formula blocks and view table.
- How is the companion AI agent kept safe?: answered by the MAP Watch section (read-only, no web browsing, no invented values, approval before edits or sends).

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
