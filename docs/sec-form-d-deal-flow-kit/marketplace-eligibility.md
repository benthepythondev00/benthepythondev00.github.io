# Marketplace eligibility: SEC Form D Outbound Deal-Flow Kit (`factory_bundles:sec-form-d-deal-flow-kit`)

Date: 2026-12-24
Destination assessed: n8n.io workflow library (`https://creators.n8n.io/dashboard`)
Source listing: `https://benthepythondev.gumroad.com/l/nzumh` ("SEC Form D amendment review for n8n (manual kit)", $149 one-time, HTTP 200, 0 sales)

## Exact product audit (before any staging)

The live Gumroad product attaches two archives. Both were downloaded via the Gumroad v2 API on 2026-12-24 and inspected before staging:

1. **Primary live archive** — `products/sec-form-d-deal-flow-kit/files/START-HERE-sec-form-d-deal-flow-kit.zip`:
   - Byte size: 8,052 bytes; SHA-256 `34fb1239afc94d628ff7f77fb8132d231be1f31033d5182ced7ab0ec40253b37`.
   - Contents: `START_HERE.md` (1,742 bytes), `review_workflow.json` (3,178 bytes), `observations.csv` (48,781 bytes), `expected.csv` (206 bytes), `review_queue.csv` (530 bytes), `time_budget.csv` (114 bytes).
   - Built-in sample run: executing `Sample observations` -> `Flag material changes` from the exact ZIP via `scripts/run_n8n_code_node.mjs` (Node v22.23.4) returns 4 synthetic rows for `sample-1` (750,000 -> 900,000 -> 900,000 -> 675,000 USD) and emits exactly 2 flags (+20% and -25%), matching `expected.csv` row for row. Flat readings emit no alert.
   - Synthetic 800-row fixture: `observations.csv` contains 800 rows across 200 distinct `id` values (4 observations each, unit `USD`). Running the exact ZIP's `Flag material changes` Code node on all 800 rows emits 400 flags (200 rises at +20% and 200 drops at -25%). Conflicting readings at the same timestamp and non-positive `amount_sold` values stop the run with explicit errors.
   - Calculator (`time_budget.csv`): parsing the raw `csv.reader` 2D grid (`A1:B6`) confirms `B6` is `=B2*B3/60*B4-B5`. Default inputs (`B2=120`, `B3=0`, `B4=30`, `B5=0`) evaluate to `$0.00`. The `START_HERE.md` example (`B2=120`, `B3=5`, `B4=30`, `B5=50`) evaluates to `$250.00`, matching the documentation.
   - Worksheet (`review_queue.csv`): 530-byte, 2-row CSV for spreadsheets or Notion import. It is not a duplicable Notion template.
2. **Superseded reference archive** — `sec-form-d-deal-flow-kit.zip` (9,365 bytes; SHA-256 `9a0a37b7ede1f98766f60d3f2f004d5df8324a5973270ef7d8de2753126fe0d4`):
   - Retained on Gumroad for reference only; `START_HERE.md` explicitly supersedes it. Its `sec-form-d-deal-flow-kit_workflow.json` has empty node parameters (`{}`) and its `NOTION_TEMPLATE.md` is a 172-byte, 6-line outline with only a title, dashboard heading and three view names (Table, Pipeline, Alerts).

## n8n.io official rules checked 2026-12-24

- **Creator access**: anyone can register a free creator account at `https://creators.n8n.io/dashboard`; new creators submit one template at a time and wait for approval; after 3 approved templates the account becomes a verified creator, gets a badge, can submit batches of up to 4 and can list paid templates. Review usually completes within a week (`https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help`, HTTP 200 on 2026-12-24).
- **Submission process**: export workflow JSON, strip secrets, personal data and private account references, import into a fresh n8n workflow to verify setup and output, then submit via the Creator portal (`https://docs.n8n.io/contribute/create-templates/`, `https://docs.n8n.io/contribute/create-templates/submission-guidelines/`). Note: direct automated fetches to `docs.n8n.io` returned a Cloudflare 403 challenge on 2026-12-24, so rules from the prior verified read on 2026-12-17 plus the live HTTP 200 Support article and Self-Serve Terms were cross-checked.
- **Sticky notes**: one yellow overview note (`color: 7`) in the top-left corner (100–300 words with `### How it works`, `### Setup`, optional `### Customization`); workflows with 4+ nodes also need white section notes under 50 words each (`https://docs.n8n.io/contribute/create-templates/sticky-note-guidelines/`).
- **Fees**: listing free templates on the Creator Hub has no fee. Paid templates (unlocked only after 3 approvals) do not route payment through n8n; creators handle checkout, delivery and support directly.
- **Exclusivity**: no exclusivity clause in `https://n8n.io/legal/self-serve-terms/` (HTTP 200 on 2026-12-24). Creators retain IP in Community Materials while granting n8n a worldwide, royalty-free, non-exclusive license to host/distribute templates and users a non-exclusive license to adapt them. The $149 Gumroad listing remains live in parallel.
- **Prohibited content and promotion**: `https://n8n.io/legal/self-serve-terms/` forbids personal data, credentials, confidential material, deceptive claims, IP infringement, malicious code, and advertising or promotion for another company or site inside published templates. Therefore, `workflow.json`, sticky notes and `description.md` contain zero Gumroad links or external checkout URLs.
- **Originality and AI disclosure**: AI-assisted workflows are allowed when reviewed and tested; unreviewed AI output, copied templates and near-identical batches are rejected. `listing.json` explicitly records `aiAssisted: true`, `reviewedAndTested: true`, and `originalWork: true`.
- **Duplicate limits**: search the library first and fill a real gap; do not submit near-identical templates in batches. Live API search (`GET https://api.n8n.io/api/templates/search`) on 2026-12-24 returned:
  - `search=sec form d`: 6 workflows (`#12851`, `#23118`, `#23400`, `#20906`, etc.) — all pull live feeds from SEC EDGAR or Apify; `#20906` explicitly "skips amendments and pooled funds"; none compare consecutive `amount_sold` CSV readings across Form D/A amendments offline.
  - `search=sec-form-d-deal-flow-kit`: 0 results.
  - `search=benthepythondev`: 0 results.
  - `search=deal flow`: 2 results (`#2464` pitch deck AI vision/Qdrant, `#25732` Apify+OpenAI scorer).
  - `search=startup funding`: 2 results (`#3107` Claude+Perplexity+Airtable, `#20030` Webz.io+GPT-4.1-mini).
  - Repo note: other staged (unsubmitted) n8n CSV change-review templates exist in this repo (e.g. Expired Domains, Tech Stack Detector). Because new creators submit one template at a time and n8n rejects near-identical batches, submit one template at a time and keep this SEC Form D amendment workflow differentiated (`amount_sold`, `unit`, `directionFilter`, `minAmountSold` floor).

## Fit decision and staged lifecycle

- **Fit**: eligible as a free n8n.io template now. The exact START-HERE ZIP has a working 3-node workflow, 800-row fixture and working calculator. The staged template adds n8n-compliant sticky notes, a built-in CSV parser/validator, `directionFilter` (`both`/`increases`/`decreases`), and `minAmountSold` floor while preserving 100% parity on all 800 fixture rows (400 flags: 200 at +20%, 200 at -25%).
- **Rejected destinations**:
  - **Notion template gallery**: rejected — `review_queue.csv` is a 2-row CSV and legacy `NOTION_TEMPLATE.md` is a 172-byte 6-line outline with no duplicable Notion template.
  - **Paid n8n.io template now**: rejected for immediate action — requires verified-creator status (3 approved templates first).
  - **Apify Store, RapidAPI, MCPize, Chrome Web Store, Roblox**: wrong asset type (offline workflow/CSV kit, not an actor, hosted API, MCP server, extension or game).
- **Staged**: `true` at `products/sec-form-d-deal-flow-kit/n8n/` (`workflow.json`, `description.md`, `listing.json`, `status.json`, `sample/`), verified by `tests/test_sec_form_d_n8n_crosslist.py`.
- **Submitted**: `false`. No upload, post, spend, signup, outreach or permission change was performed.
- **Verified public**: `false`, `publicBuyerUrl: null`. Only a public HTTP 200 `n8n.io/workflows/...` page for this exact template counts as live.

## Outcomes tracked separately

- **Referral**: 0 visits; source-specific link `https://benthepythondev.gumroad.com/l/nzumh?utm_source=n8n_template` is placed in `sample/README.md` only (never in `workflow.json` or `description.md`).
- **First use**: 0; copies/imports of the free n8n template (recorded separately from page views and paid orders).
- **Paid**: 0 orders / $0.00 gross revenue.

## Searchable marketplaces and free organic entry points for this buyer task

### Indexed discovery (searchable, crawlable pages)

- **n8n.io/workflows free template** (`https://n8n.io/workflows/`): server-rendered pages, native category/keyword search, and top-cited source for n8n workflow queries. Status: staged, not submitted.
- **Public GitHub repository** (`benthepythondev00/benthepythondev00.github.io`): searchable on GitHub; holds the exact START-HERE ZIP, staged n8n package, sample CSV and tests.
- **n8n Community forum** (`https://community.n8n.io/`): active Form D / EDGAR threads (e.g. topics `329617` and `337035`); searchable organic entry point via a future "Built with n8n" draft for Ben only (no automated posting).
- **Owned buyer guide source in repo**: `packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/index.html` exists in git, but `https://listingrail.com/packs/best-sec-form-d-outbound-deal-flow-spreadsheet-template/` returned HTTP 404 on 2026-12-24, so it is NOT counted as live indexed discovery yet.

### Checkout-only links (not discovery)

- **Gumroad product page** (`https://benthepythondev.gumroad.com/l/nzumh`, $149 one-time): HTTP 200 checkout page, 0 sales; checkout destination rather than an indexed discovery channel.
- **Future paid n8n.io Buy button**: only available in the Creator portal after 3 approved templates; never embedded in workflow JSON.

## Beat the leader (top 3 n8n.io rivals by views, opened 2026-12-24)

| Competitor (URL, views, price) | Top gaps / quoted page limits | What ours does about it |
| --- | --- | --- |
| [Scale deal flow with a Pitch Deck AI vision, chatbot and QDrant vector store](https://n8n.io/workflows/2464-scale-deal-flow-with-a-pitch-deck-ai-vision-chatbot-and-qdrant-vector-store/) — 7,997 views, free | "This template depends on the availability of the Airtable" and requires OpenAI, Qdrant vector store and Airtable credentials; parses PDF pitch decks rather than SEC Form D amendment `amount_sold` series. | Zero credentials or external services; parses any exported SEC Form D CSV offline using built-in n8n nodes only and flags consecutive `amount_sold` changes. |
| [Startup Funding Research Automation with Claude, Perplexity AI, and Airtable](https://n8n.io/workflows/3107-startup-funding-research-automation-with-claude-perplexity-ai-and-airtable/) — 7,294 views, free | "Set up your AI service credentials (Claude and Perplexity or jina which has generous free tier)" and "Connect your Airtable account"; scrapes TechCrunch/VentureBeat press articles, not SEC Form D filings or amendment deltas. | Deterministic math on exported Form D filings instead of LLM news scraping; catches follow-on closes and downward revisions across Form D/A amendments with exact percentages. |
| [Automated SEC Form D Filings Tracker with Google Sheets Integration](https://n8n.io/workflows/6755-automated-sec-form-d-filings-tracker-with-google-sheets-integration/) — 968 views, free | Fetches live EDGAR XML every 10 minutes and saves new filings to Google Sheets ("saving new filings to Google Sheets for analysis and tracking"); requires Google Sheets credentials and does not compute amendment-over-amendment `amount_sold` percentage changes or stop on timestamp conflicts. | Validates CSV schema, groups by `(id, unit)`, sorts chronologically, flags material `amount_sold` changes (+20% / -25% in default sample), supports `directionFilter` and `minAmountSold` floor, and halts on conflicting timestamps. |

Direct SEC Form D neighbours also opened on 2026-12-24:
- [Track SEC Form D filings and send issuer and investor data to Google Sheets](https://n8n.io/workflows/12851-track-sec-form-d-filings-and-send-issuer-and-investor-data-to-google-sheets/) (183 views, free; polls EDGAR every 10 minutes and writes to Google Sheets; no offline CSV amendment comparison).
- [Monitor SEC Form D raises with Apify, qualify leads via OpenAI, Slack and Sheets](https://n8n.io/workflows/20906-monitor-sec-form-d-raises-with-apify-qualify-leads-via-openai-slack-and-sheets/) (32 views, free; explicitly "skips amendments and pooled funds" and requires Apify, OpenAI, Slack and Google Sheets credentials).
- [Send daily SEC Form D funding digests with Apify, Google Sheets and Gmail](https://n8n.io/workflows/23400-send-daily-sec-form-d-funding-digests-with-apify-google-sheets-and-gmail/) (0 views, free; requires Apify API token, Google Sheets and Gmail and only logs new filings).

No per-template star ratings or install counts are published on n8n.io; view counts above are the API's `totalViews` values read on 2026-12-24.
