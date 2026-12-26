# Listing research: SaaS Onboarding & Billing Ops Pack (Notion Marketplace)

Date: 2026-12-24
Store: Notion Marketplace Templates & Community AI Agents (`https://www.notion.com/templates`)
Target: `factory_bundles:saas-onboarding-billing-ops-pack` (engine product `prd_3ac192472717461e`)
Checkout: `https://benthepythondev.gumroad.com/l/iaftw` ($89 one-time, live HTTP 200)

## Existing assets checked before building
- Live Gumroad product read through the seller API on 2026-12-24: `SaaS onboarding and billing review for n8n (manual kit)` (`id=7ulwvZyREkiKaJZPURVBHg==`), 8900 cents USD ($89 one-time), published true, 0 sales, URL `https://benthepythondev.gumroad.com/l/iaftw`, tags `n8n workflow, csv dataset, automation kit, data template, b2b ops pack, b2b saas ops`.
- The live Gumroad description explicitly states: "Manual n8n change review for first invoices paid. Includes 450 synthetic observations. Bring your own data. Compare consecutive readings by ID and unit. The workflow flags changes of 10% or more in either direction. Self-serve signups 1 starts at 100 invoices, rises to 120 (+20%), stays flat, then falls to 90 (-25%)... The kit includes a review worksheet for spreadsheets or Notion, a time budget calculator and a setup guide... No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included."
- Existing free MIT CLI starter (`oss-saas-onboarding-billing-ops-pack/billingops.py`) and example fixtures (`sample_observations.csv`, `pack_schema_sample.csv`, `onboarding_worksheet.csv`) live in this repo and passed all 14 existing tests on 2026-12-24.
- No standalone import-ready Notion template kit, Formula 2.0 setup, Custom Agent brief or public Notion Site existed yet for this product.
- Account and credential search on 2026-12-24: checked `/home/paseo/.secrets`, `/home/paseo/.secrets/browser-profiles` and environment variables (`NOTION_*`). No Notion token, cookie export or saved browser profile exists. Publishing therefore requires Ben's Notion login (one concise `needs_ben` cookie step); the complete verified kit and preview page were built and tested first.

## Current platform rules checked (live help pages, 2026-12-24)
- Selling on Marketplace (`https://www.notion.com/help/selling-on-marketplace`, HTTP 200): create a creator profile at `https://app.notion.com/profile`; publish the template as a Notion Site with **Duplicate as template** on; submit at `https://app.notion.com/profile/templates` with name, link, category, language, screenshots, descriptions, access locking and email requirement. Free templates require no Stripe onboarding.
- Marketplace guidelines and terms (`https://www.notion.com/help/template-gallery-guidelines-and-terms`, HTTP 200): original content with clear rights, standalone page (not a database subpage), clear setup instructions, accurate descriptions and screenshots, spam-free with no advertisements, accurate tags and categories.
- Import data (`https://www.notion.com/help/import-data-into-notion`, HTTP 200): Markdown, CSV and `.zip` files import directly via Settings -> Import -> Markdown & CSV.
- Duplicate public pages (`https://www.notion.com/help/duplicate-public-pages`, HTTP 200): public Notion Sites duplicate cleanly when **Duplicate as template** is toggled on.
- Formula syntax (`https://www.notion.com/help/formula-syntax`, HTTP 200): verified on 2026-12-24 that `round(number, 2)` (two-argument decimal rounding), `abs()`, `empty()`, `!empty()`, `if()`, `prop("Name")`, `and`, `or`, `==`, `>=`, `<=`, `>`, `<` are officially documented.

## Search terms (live Notion template search, 2026-12-24)
Totals read from `https://www.notion.com/templates/search?query=<term>` (`__NEXT_DATA__` on 2026-12-24):

- `benthepythondev`: 0 templates, 0 agents, 0 skills, 0 creators (no existing listing or creator profile).
- `saas billing reconciliation`: 0 templates, 0 agents, 0 skills.
- `saas onboarding billing review`: 6 templates, 0 agents, 0 skills (generic OS and SLA trackers; 0 matching).
- `saas onboarding billing`: 13 templates, 0 agents, 0 skills (e.g., AI SaaS Business OS, SaaS System Automation Map, Client Onboarding Portal, Subscription Business OS; 0 matching).
- `saas onboarding invoice`: 19 templates, 0 agents, 0 skills (freelance/agency portals; 0 matching).
- `billing reconciliation`: 39 templates, 0 agents, 0 skills (courier/medical/coworking/bookkeeping trackers; 0 matching).
- `n8n saas`: 3 templates, 0 agents, 0 skills (Startup HQ, 5k+ High Quality N8N Workflows, IncidentOS; 0 matching).
- `saas onboarding`: 115 templates, 0 agents, 0 skills (generic checklists and mini-OS trackers).
- `invoice reconciliation`: 95 templates, 0 agents, 1 skill (generic invoice trackers and bookkeeping kits).
- `first invoices paid`: 309 templates, 1 agent (`Invoice Chaser`), 2 skills (freelance CRM/invoice kits; none implements cohort change-review thresholds).

## Rivals opened (competitor-first visual study, 1440x900)
Five live category surfaces were captured at 1440x900 and visually inspected under `docs/notion-templates/saas-onboarding-billing-ops-pack/competitors/`:

- [Stripe Billing](https://stripe.com/billing) (`stripe-billing-1440.png`): editorial black/slate headline over a diagonal violet/orange mesh backdrop and interactive pricing-card UI frame. We deliberately reject the violet gradient mesh.
- [Chargebee](https://www.chargebee.com/) (`chargebee-1440.png`): left-aligned deep ink headline over subtle horizontal telemetry bars, punchy primary CTA paired with outlined secondary CTA, and concrete billing-finding proof tiles below the fold.
- [Paddle](https://www.paddle.com/) (`paddle-1440.png`): warm off-white paper ground (`#f8f7f2`), deep black ink, restrained top navigation, and a single crisp yellow accent on the announcement tag and CTA arrow box.
- [Notion Marketplace](https://www.notion.com/templates) (`notion-templates-1440.png`) and [Notion search: saas onboarding billing](https://www.notion.com/templates/search?query=saas%20onboarding%20billing) (`notion-search-saas-onboarding-billing-1440.png`): clean catalog grid with 13 generic SaaS OS/portal templates and zero AI Agents for SaaS onboarding billing review.

Observed gap: enterprise billing platforms lead with platform demo funnels while Notion Marketplace offers broad SaaS OS hubs and freelance invoice trackers. None ships a free two-database Notion kit that implements the 10% inclusive consecutive first-invoices-paid change rule plus currency-separated onboarding invoice reconciliation (`EUR` separate from `USD`) alongside a read-only Custom Agent brief.

## Applied
- Page title: `Free Notion SaaS Onboarding & Billing Review Template` (53 chars).
- H1: `Review SaaS billing changes in Notion` (2 lines at 1440 and 390).
- Meta description: 136 chars, non-templated (`metadata_template.py` risk `low`), plus a 152-word self-contained GEO direct answer in the first screen.
- Marketplace template title: `SaaS Onboarding & Billing Review Board`; category Work / Operations; language `en-US`; free listing; tags `saas onboarding`, `billing review`, `invoice reconciliation`, `revops`, `saas operations`, `first invoices paid`, `Notion template`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
