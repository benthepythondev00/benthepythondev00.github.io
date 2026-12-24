# Notion Marketplace package: SaaS Onboarding & Billing Ops Pack

Staged distribution package for the Notion Marketplace Templates & Community AI Agents channel
(product `prd_3ac192472717461e`, target asset `saas-onboarding-billing-ops-pack`, live checkout https://benthepythondev.gumroad.com/l/iaftw).

## Why this package exists
The live $89 Gumroad listing (SaaS onboarding and billing review for n8n (manual kit)) includes a review worksheet for spreadsheets or Notion, but no standalone, import-ready Notion database kit, Formula 2.0 setup or Community AI Agent brief existed for Notion Marketplace discovery. This package ships a complete free two-database Notion template kit, a read-only Custom Agent brief and an indexable public preview/install page on GitHub Pages.

## Files
- `template/Start Here.md`: standalone Notion page with setup steps, property tables, 5 Formula 2.0 expressions, 5 view definitions, tested fixtures, limits and one clean attribution link.
- `template/First-Invoices Change Review.csv`: 18 synthetic cohort observations across 5 series (5 baselines, 8 `material_change` flags: 4 increases, 4 decreases; 5 `within_threshold`).
- `template/Onboarding Invoice Queue.csv`: 5 fictional multi-currency onboarding invoices (open invoice checks separated as EUR 1,180 and USD 4,200; OB-1042 USD 2,850 in Provisioning).
- `template/Custom Agent - Billing Review Watch.md`: read-only Notion Custom Agent brief covering both databases.
- `notion-template.zip`: deterministic ZIP of the four import files for Notion Settings -> Import -> Markdown & CSV.
- `listing.json`: complete Notion creator dashboard submission fields and live duplicate-check evidence.
- `status.json`: staged/submitted/verified lifecycle and outcome counters.

Public preview and download page:
https://benthepythondev00.github.io/notion-templates/saas-onboarding-billing-ops-pack/
Files are published there on merge (GitHub Pages).

## Verified facts (2026-12-24)
- Live Gumroad listing read through the Gumroad API: `SaaS onboarding and billing review for n8n (manual kit)`, $89 one-time (8900 cents USD), published true, 0 sales, URL `https://benthepythondev.gumroad.com/l/iaftw`.
- Verified 100% parity against `oss-saas-onboarding-billing-ops-pack/billingops.py` (`review` and `reconcile`) on all 18 change-review rows and all 5 onboarding invoice rows, including the inclusive 10% threshold boundary (`partner-reseller-1`: 50 -> 55 = +10.00% `material_change`).
- Live Notion Marketplace search (`__NEXT_DATA__`) confirmed 0 templates/agents/creators under `benthepythondev` and 0 templates for `saas billing reconciliation`.

## Publish steps (requires Ben's Notion login)
1. Log in to Notion once in the engine's live browser (session `web_notion_com`).
2. In Notion, create a standalone page `SaaS Onboarding & Billing Review Board`, import the four files from `notion-template.zip` via Settings -> Import -> Markdown & CSV, convert the 5 formula columns and add the 5 views from `Start Here.md`.
3. Share -> Publish as a Notion Site, then toggle **Duplicate as template** on.
4. Open https://app.notion.com/profile (create the creator profile if needed), then https://app.notion.com/profile/templates -> **Start a New Template** and submit the fields in `listing.json` (free template, en-US, Work / Operations, tags, descriptions and screenshots captured from the published page).
5. Read back the public `https://www.notion.com/templates/<slug>` URL, confirm HTTP 200 and visible attribution link to `https://benthepythondev.gumroad.com/l/iaftw`, then call the engine `record_route` callback with that URL.

## Lifecycle and outcomes
- Staged: true (this package and the GitHub Pages page).
- Submitted: false. Blocked on Ben's Notion login (one `needs_ben` cookie step; no Notion credential or saved browser session exists in the engine).
- Verified public Notion listing: false, `publicBuyerUrl`: null.
- Referral: 0. First use: 0 measured before live. Paid conversion: 0 (Gumroad listing live at $89).
