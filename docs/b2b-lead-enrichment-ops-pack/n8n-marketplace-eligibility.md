# Marketplace eligibility: B2B enrichment coverage review for n8n (manual kit) (`factory_bundles:b2b-lead-enrichment-ops-pack`)

Date: 2026-12-21
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)

## Exact product audit (before any staging)

Live Gumroad product `cIYd_6bHz0QVBo5ML0umjg==` (`https://benthepythondev.gumroad.com/l/rdpjif`, $129 one-time, published) delivers two ZIP archives. Both were downloaded and inspected on 2026-12-21:

1. **Primary archive** (`START-HERE-b2b-lead-enrichment-ops-pack.zip`, committed at `products/b2b-lead-enrichment-ops-pack/files/START-HERE-b2b-lead-enrichment-ops-pack.zip`):
   - Byte size: 8,655 bytes; SHA-256 `be2c1c9603137a94fd28f1ba799eca0b032e34f9ad6636dc1e0a136d1cd52b3a`.
   - Contents: `START_HERE.md` (1,741 bytes), `review_workflow.json` (3,225 bytes), `observations.csv` (62,967 bytes), `expected.csv` (208 bytes), `review_queue.csv` (516 bytes), `time_budget.csv` (114 bytes).
   - Built-in workflow test: running `review_workflow.json` through `scripts/run_n8n_code_node.mjs` executes **Sample observations** (4 rows for `Partner list 1`: 400 -> 480 -> 480 -> 360) and **Flag material changes** (2 flags: +20% on 2026-01-02 and -25% on 2026-01-04; flat 480 produces no alert), matching `expected.csv` exactly.
   - Synthetic 1,000-row fixture test: `observations.csv` holds 1,000 rows across 250 cohorts (`sample-1` through `sample-250`, 4 observations each, unit `accounts`). Running **Flag material changes** on all 1,000 rows returns 500 flags (250 rises at +20% and 250 drops at -25%). Conflicting values at one timestamp and non-positive `complete_accounts` values stop the run with explicit errors.
   - Calculator check: parsing `time_budget.csv` as a raw `csv.reader` 2D grid (A1..B6) confirms `B6` is `=B2*B3/60*B4-B5`. Default inputs (`B2=120`, `B3=0`, `B4=30`, `B5=0`) evaluate to $0.00; the `START_HERE.md` example (`B2=120`, `B3=5`, `B4=30`, `B5=50`) evaluates to $250.00, matching the guide.
   - Review worksheet: `review_queue.csv` is a 516-byte CSV file with 2 sample rows for spreadsheets or Notion import, not a duplicable Notion template.
2. **Legacy reference archive** (`b2b-lead-enrichment-ops-pack.zip`, 11,075 bytes, SHA-256 `cea9053a02be47442da871b4ddfcd4be0130a463780465aac88b9289e398872e`):
   - Retained on Gumroad for reference only (`START_HERE.md` explicitly supersedes it). Its `b2b-lead-enrichment-ops-pack_workflow.json` has empty `{}` node parameters and `NOTION_TEMPLATE.md` is 188 bytes and 6 lines naming only three views (Table, Pipeline, Alerts) with no database schema or duplicable template link.

## Official rules checked 2026-12-21

- **Creator access (n8n.io)**: free creator registration at `https://creators.n8n.io/dashboard`; new creators submit one template at a time and wait for review; after 3 approved templates the account becomes a verified creator and can submit batches or offer paid templates (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`, `https://docs.n8n.io/contribute/create-templates/`).
- **Submission and sticky-note rules**: export inactive JSON with no secrets, credentials, personal data or account references; import into a fresh n8n workflow and run with sample data before submitting; include one yellow (`color: 7`) top-left overview sticky note of 100–300 words (`### How it works`, `### Setup`, `### Customization`) plus white/colored section notes under 50 words each for 4+ node workflows (`https://docs.n8n.io/contribute/create-templates/submission-guidelines/`, `https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines/`).
- **Fees**: free to list on n8n Creator Hub; n8n charges no commission on templates and does not process payments for paid templates (creators handle checkout, delivery and support directly; failure to deliver risks suspension or ban).
- **Exclusivity**: no exclusivity clause in n8n Self-Serve Terms (`https://n8n.io/legal/self-serve-terms/`). Creators retain IP while granting n8n a worldwide, royalty-free, non-exclusive licence to publish and users a non-exclusive licence to use/adapt published templates. The $129 Gumroad listing stays live in parallel.
- **Prohibited content and anti-steering**: templates must not contain credentials, personal data, IP violations, deceptive claims, malicious code, or advertising/promotion for another company or site (`https://n8n.io/legal/self-serve-terms/`). Therefore `workflow.json`, sticky notes and `description.md` contain zero external URLs or Gumroad links; the source-specific referral link lives only in `sample/README.md`.
- **Originality and AI disclosure**: AI-assisted workflows and instructions are allowed when reviewed and tested; unreviewed AI output, plagiarism and near-identical batch submissions are rejected. The staged package sets `aiAssisted: true`, `originalWork: true`, `reviewedAndTested: true` and uses synthetic data only.
- **Duplicate limits**: live API check on `https://api.n8n.io/api/templates/search` on 2026-12-21 found `b2b lead enrichment`: 3, `lead enrichment`: 26, `enrichment coverage`: 54, `data enrichment`: 14, `b2b data ops`: 13, `account enrichment`: 1, `csv change detection`: 1 unrelated (`20935`), `benthepythondev`: 0. Zero existing n8n.io templates perform credential-free CSV complete-account enrichment coverage change review. Submit one template at a time, never as a batch.
- **Rejected destinations**:
  - **Notion template gallery**: rejected because `review_queue.csv` (516 bytes) is a plain CSV worksheet and legacy `NOTION_TEMPLATE.md` (188 bytes, 6 lines) has no database properties, relations, formulas or duplicable Notion template link.
  - **Paid n8n.io template now**: rejected for immediate submission until 3 approved free templates grant verified-creator status.
  - **Etsy**: rejected because Etsy charges a $0.20 listing fee per item (violating the no-new-spend rule) and B2B n8n RevOps buyers do not search Etsy for n8n JSON workflows.
  - **Make.com / Zapier**: rejected because the product is native n8n JSON (`n8n-nodes-base.*`), not a Make or Zapier blueprint.
  - **Apify Store / RapidAPI / MCPize / Chrome Web Store / Roblox**: rejected as wrong asset type.

## Fit decision and staged lifecycle

- **Fit**: eligible as a free n8n.io workflow template now. The staged workflow preserves 100% parity with the exact `START-HERE` ZIP on all 1,000 fixture rows (500 flags) while adding n8n-compliant sticky notes, RFC-4180 CSV parsing, and cohort/direction/floor/outlier filters.
- **Staged**: `true` at `products/b2b-lead-enrichment-ops-pack/n8n/` (verified by `tests/test_b2b_lead_enrichment_n8n_crosslist.py`).
- **Submitted**: `false`. No upload, post, spend, signup, outreach or permission change was performed. Submission requires Ben's creator account at `https://creators.n8n.io/dashboard` and a fresh n8n import run.
- **Verified public**: `false`, `publicBuyerUrl: null`. Only a public HTTP 200 `n8n.io/workflows/...` page for this exact template counts as live.

## Outcomes tracked separately

- **Referral**: 0 visits (`utm_source=n8n_template` on the source-product link in `sample/README.md` only).
- **First use**: 0 (copies/imports of the free template; tracked separately from referrals).
- **Paid**: 0 orders / $0 USD gross revenue.

## Searchable marketplaces and free organic entry points

### Indexed discovery (searchable, crawlable pages)

- **n8n.io/workflows** (`https://n8n.io/workflows/`): server-rendered pages, native search and categories; highest-leverage discovery channel for n8n workflow buyers (staged, `submitted=false`).
- **GitHub public repo & OSS starter** (`https://github.com/benthepythondev00/benthepythondev00.github.io`, `oss-b2b-lead-enrichment-ops-pack/`): searchable MIT Python CLI (`lead_ops.py`), local JSON API, OpenAPI 3.1 spec, and staged n8n template.
- **Listingrail SSR buyer guide** (`https://listingrail.com/packs/b2b-data-ops-enrichment/`): indexed SSR page (note: older copy still describes the legacy 4-node / 10.8 KB pack; tracked separately, not edited here).
- **Public Postman workspace & Skills.sh** (`https://www.postman.com/benthepythondev0/b2b-lead-enrichment-ops-pack-starter/overview`, `npx skills add benthepythondev00/b2b-lead-enrichment-ops-pack-starter`): existing free organic entry points reused as-is.
- **n8n Community forum** (`https://community.n8n.io/`): searchable forum; draft post for Ben only in `docs/b2b-lead-enrichment-ops-pack/n8n-launch-plan.md`.

### Checkout-only links (not discovery)

- **Gumroad listing** (`https://benthepythondev.gumroad.com/l/rdpjif`, $129 one-time): client-side React shell with 0 indexed Google pages; checkout-only destination, not indexed discovery.
- **Future n8n paid-template Buy button**: configured in the Creator portal only after verified-creator status, never inside `workflow.json` or sticky notes.

## Beat the leader (top 4 n8n.io rivals by views, opened 2026-12-21)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Lead Generation Automate on LinkedIn - Personalisation, Enrichment](https://n8n.io/workflows/4685-lead-generation-automate-on-linkedin-personalisation-enrichment/) — 20,931 views, free | "1. Lead Collection (via Apollo.io) - Automatically pulls leads based on keywords, roles, or industries using Apollo's API." Requires Apollo.io, RapidAPI/LinkedIn scraping, Google Sheets and external credentials; no offline coverage-drift review or timestamp conflict check. | Zero credentials or paid APIs; runs on core n8n nodes only to validate CSV complete-account snapshots and flag material coverage shifts per cohort. |
| [AI-powered lead enrichment with Bright Data MCP and Google Sheets](https://n8n.io/workflows/4589-ai-powered-lead-enrichment-with-bright-data-mcp-and-google-sheets/) — 5,906 views, free | "This template enables natural-language-driven automation using Bright Data's MCP tools, triggered directly by **new leads in HubSpot**." Requires HubSpot, Bright Data MCP, Google Sheets and an LLM; cannot audit exported CSV coverage cohorts offline. | Runs deterministically offline on any exported CSV (`id,entity_name,complete_accounts,unit,captured_at`) with configurable threshold, direction, keyword, floor and outlier filters. |
| [Automated B2B lead generation: Google Places, Scrape.do & AI enrichment](https://n8n.io/workflows/8448-automated-b2b-lead-generation-google-places-scrapedo-and-ai-enrichment/) — 3,178 views, free | "starts by finding businesses on Google Maps ... uses Scrape.do to reliably access their websites. Finally, it leverages an AI agent ... saved directly into a Google Sheet." Requires Scrape.do, Google Places, AI agent and Google Sheets; scrapes live sites instead of validating complete-account coverage deltas. | No live scraping, no AI credits, no Google Sheets setup; stops immediately on conflicting readings at the same timestamp so bad exports never pass silently. |
| [Automated Lead Generation & Contact Enrichment with Hunter.io and Perplexity AI](https://n8n.io/workflows/3616-automated-lead-generation-and-contact-enrichment-with-hunterio-and-perplexity-ai/) — 2,526 views, $39 | Chains Hunter.io, Perplexity AI, Airtable, Google Sheets and Telegram Trigger for $39 plus ongoing vendor API bills; no reproducible offline fixture or cohort-level coverage change audit. | Free core-node template with a built-in 8-row synthetic sample (3 flags: +20%, -25%, +150%) and verified 1,000-row fixture parity (500 flags). |

Voice of the customer on `community.n8n.io` (read 2026-12-21):
- `https://community.n8n.io/t/short-tip-keep-lead-enrichment-workflows-cheap-and-re-runnable/321890`: "A pattern that has saved me a lot of API credits when enriching leads in n8n: 1. Normalize first."
- `https://community.n8n.io/t/the-6-dimension-production-readiness-checklist-ive-been-using-on-every-n8n-workflow-review/296612`: "What a healthy run means in business terms, not just execution succeeded"
