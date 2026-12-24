# Listing research: Instant-Preview AI Pet Portrait Studio Ops Pack (Notion Marketplace)

Date: 2026-12-24
Store: Notion Marketplace Templates & Community AI Agents (`https://www.notion.com/templates`)
Target: `factory_bundles:instant-preview-ai-pet-portrait-studio-ops-pack` (engine product `prd_c1e85d2447db4d21`)
Checkout: `https://benthepythondev.gumroad.com/l/lnempj` ($79 one-time, live HTTP 200)

## Existing assets checked before building
- Live Gumroad product read through the seller API on 2026-12-24: `Instant-Preview AI Pet Portrait Studio Ops Pack`, 7900 cents, published true, 0 sales, original ZIP 6,602 bytes (`a50e7bf509621a829a1001c10e340ada9dfef0f94432884014a22bb01806c41a`, 5 files) and V2 ZIP 5,255 bytes (`51964923b4ae11b9290839de4628a3211db3c67ed8b966633f40b5f9e03a304c`, 6 files).
- The delivered V2 `NOTION_TEMPLATE.md` is 228 bytes and 6 lines (`d4abee919e85d2f4bc30e24b963d5810c841c8138ce479b1eea480b087fbfd1c`): a title, one Master Dashboard line and three view names (Print-Ready Queue, Undersized Orders, Manual Review). No database properties, formulas, sample rows, setup steps or duplicable Notion page URL existed.
- Existing owned content: the Listingrail buyer guide for this pack (`https://benthepythondev00.github.io/packs/print-ready-pet-portrait-resolution-check-workflow-template/`) returns HTTP 200. No Notion template, public Notion Site or Notion Community AI Agent existed.
- Account and asset search on 2026-12-24: no Notion token, cookie export or browser profile under `~/.secrets`, no `NOTION_*` environment variable, and no Notion key in the repo docs. Publishing therefore needs Ben's Notion login (one needs_ben secret step); the package was built and verified first.

## Current platform rules checked (live help pages, 2026-12-24)
- Selling on Marketplace (`https://www.notion.com/help/selling-on-marketplace`): create a creator profile at `https://app.notion.com/profile`; publish the template as a Notion Site with **Duplicate as template** on; submit at `https://app.notion.com/profile/templates` with name, link, category, language, screenshots/videos, descriptions, access locking and email requirement. Free templates need no Stripe; third-party payment sites are supported through the **Sell with** dropdown and URL (direct Notion checkout needs the paid-template waitlist plus Stripe onboarding, which this job does not use).
- Marketplace guidelines and terms (`https://www.notion.com/help/template-gallery-guidelines-and-terms`): original content or content we have rights to use; standalone pages, not database subpages; clear instructions in callouts or placeholder content; accurate descriptions and screenshots; spam-free (no multiple versions or flood of low-quality content, no advertisements or spam links in Your Work); respect privacy; accurate categorization and tags.
- Getting featured (`https://www.notion.com/help/getting-featured-in-the-template-gallery`): value, build quality with databases/example data/instructions, popularity, price, novelty, visual design, thumbnail and seasonality.
- Importer (`https://www.notion.com/help/import-data-into-notion`): Markdown and CSV files import directly from Settings -> Import or the `/` command on desktop and web; `.zip` is a listed supported import type.
- Duplicate and publishing (`https://www.notion.com/help/duplicate-public-pages`): public pages duplicate with the **Duplicate** button when **Duplicate as template** is on.
- Formula syntax (`https://www.notion.com/help/formula-syntax`): verified on the live page on 2026-12-24 that `prop("Name")`, `round(number, digits)`, `min`, `max`, `if`, `empty`, `!empty`, `==`, `and`, `or` and `not` are documented.

## Search terms (live Notion template search, 2026-12-24)
Totals read from `https://www.notion.com/templates/search?query=<term>` (server HTML `__NEXT_DATA__` on 2026-12-24):

- `benthepythondev`: 0 templates, 0 agents, 0 skills, 0 creators (no existing listing or creator profile under our handle).
- `instant preview ai pet portrait`: 0 templates, 0 agents, 0 skills.
- `pet portrait print readiness`: 0 templates, 0 agents, 0 skills.
- `pet portrait order tracker`: 0 templates, 0 agents, 0 skills.
- `pet portrait studio`: 0 templates, 0 agents, 0 skills.
- `pet portrait`: 1 template (Artist Commission Tracker, unrelated), 0 agents, 0 skills.
- `pet business`: 95 templates, 0 agents, 0 skills (pet care and business planners, none is a print-resolution triage queue).
- `print order`: 246 templates, 1 agent, 18 skills (print-on-demand order trackers and SOPs, none uses pixel dimensions and target PPI).
- `print resolution check`: 23 templates, 0 agents, 0 skills (print-on-demand SOPs, photo editor SOPs, book illustrator SOPs).
- `print ready orders`: 89 templates, 0 agents, 0 skills (print-on-demand business OS and order trackers).
- Marketplace page facts on 2026-12-24: homepage title "Choose from 30,000+ Notion templates"; search placeholder "Search 70,000+ templates"; 24,020 creators, 348 categories, 148 community AI agents and 2,110 template collections in the page data.

## Rivals opened (competitor-first visual study)
Four live category surfaces were captured at 1440x900 and inspected (files under `docs/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/competitors/`):

- [Crown & Paw](https://www.crownandpaw.com/): consumer pet portrait leader; white interior hero photograph with a person and dog portrait, navy utility bar, left white value card with a pink pill CTA, star review count in the card, free art preview and unlimited revisions promise, and under-24-hour digital portrait copy.
- [West & Willow](https://www.westandwillow.com/): consumer pet portrait leader; seasonal gifting hero with powdered blue pattern, deep burgundy serif headline "Gifting Made Personal", gift-basket product collage and one maroon pill CTA.
- [Printify](https://printify.com/): print-on-demand production platform; white ground with large industrial uppercase type, lime green accent and a product mockup collage behind the hero.
- [Notion Marketplace templates](https://www.notion.com/templates): dense gallery grid with category chips, template cards, creator rows and price tags; the live search for `pet portrait` returns one unrelated template (Artist Commission Tracker).

Observed gap: consumer pet portrait brands lead with emotional photography and preview or revision promises, while print-on-demand and Notion template categories offer generic trackers or SOP packs. None offers a free importable Notion database that turns explicit pixel dimensions and print size into a print_ready, insufficient_resolution or manual_review queue with a read-only Custom Agent brief. Our page keeps the host's flat print-ticket ledger language (paper, ink, signal yellow, 2px rules, square corners) and adds one live pixel-to-print checker beside the worked fixture tickets instead of copying consumer photography or the gallery grid.

## Applied
- Title: `Free Notion Pet Portrait Print-Readiness Template` (49 chars, format and category in the title).
- H1: `Print-ready pet portraits in Notion` (two lines at 1440 and 390).
- Description: 151-char meta description plus a 167-word direct answer in the first screen with the $79 price, 24 synthetic rows, rule, views, limits, agent note and checkout.
- Template title for Marketplace: `Pet Portrait Print-Readiness Triage Board`; category Work / Operations; language en-US; free listing; tags pet portrait studio, print resolution, order triage, print on demand, studio operations, print ready, Notion template.
- Why: the 228-byte delivered Notion stub cannot pass Notion Marketplace standards or be duplicated as a workspace template. The free kit delivers the promised three views as a real database with verified formulas and a Custom Agent brief, plus one clean attribution link to the live $79 pack.

## Feature baseline
Read on the live Notion Marketplace help pages, the live Gumroad listing and the delivered ZIP on 2026-12-24; checks are in `tests/test_notion_pet_portrait_template.py`:

- Duplicable Notion workspace template: baseline (all Notion Marketplace templates are duplicate-ready pages); ours: yes verified importable Markdown/CSV/ZIP kit and deterministic builder tests, live Notion Site publication pending Ben login.
- Structured database with example rows and clear instructions: baseline (Marketplace listing standards require clear instructions and example data); ours: yes, Print Order Triage database with 24 synthetic rows, 14 properties, setup steps and tested Notion formulas.
- Built-in formulas for derived fields: baseline (Notion database templates commonly use formulas); ours: yes, Effective PPI, Print Status and Reason formulas, parity-checked against the delivered n8n workflow on 3 fixture rows and all 450 sample rows.
- Community AI Agent instructions: differentiator (0 of 4 studied surfaces or the mapped Notion search results provide a read-only Notion Custom Agent brief for this rule); ours: yes, Print Triage Watch instruction page with output format, guardrails and a tested 3-row example.
- Free entry with clean attribution to a paid companion pack: differentiator (0 of 4 rivals offer a free Notion kit; our $79 pack is the paid automation layer); ours: yes, one attribution link in Start Here and visible links to the exact offer on the public preview page.
- AI image generator, print-fulfillment API or visual quality inspection: baseline for pet portrait and print-on-demand services; ours: missing deliberately, synthetic sample only, no generator, print API, visual quality model, live data, credentials or vendor integration.

## AI search (GEO/AEO)
- What is the free Notion template for pet portrait print readiness?: answered by the direct answer block, FAQ and `Start Here.md`.
- How does the template classify an order?: answered by the rule section, fixture tickets, formula block and formula rule (print_ready, insufficient_resolution, manual_review).
- Does the template generate pet portraits or connect to a print API?: answered in FAQ and limits: no, synthetic rows and your own authorized CSV only.
- What does the 24-row sample contain and what does the $79 pack add?: answered by the sample ledger, FAQ and paid pack panel (13/8/3 sample; 269/135/46 in the full 450-row sample; workflow, expected output, calculator, playbook).
- How do I set it up in Notion?: answered by the numbered import steps, property table, formula block and views table.
- How is the companion AI agent kept safe?: answered by the Print Triage Watch section (read-only, no web browsing, no invented values, approval before edits or sends).

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
