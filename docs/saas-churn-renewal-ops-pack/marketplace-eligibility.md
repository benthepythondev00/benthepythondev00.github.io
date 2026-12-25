# Marketplace eligibility: SaaS renewal cohort review for n8n (manual kit) (`factory_bundles:saas-churn-renewal-ops-pack`)

Date: 2026-12-25
Source store: `factory_bundles` / Gumroad (`Uq8qFysh7IqIzUz7xpq7AQ==`)
Live checkout: https://benthepythondev.gumroad.com/l/pclgsc ($119 one-time)

Research only: no packaging, upload, post, spend, signup, outreach or permission change was performed. The manifest fields `storeIds`, `testCommand` and `deployCommand` were absent; they were not guessed. The manifest `repoPath` (`/opt/income-engine/data/factories/high_aov_bundle/saas-churn-renewal-ops-pack`) is absent on this remote worker (`vmi3761051`), so both live Gumroad attachments were downloaded via the Gumroad v2 API and inspected directly instead of inferring rights or quality from the checkout link.

## 1. Product verification (files, quality, rights, and existing placements)

### Live Gumroad attachments audited on 2026-12-25

The live Gumroad product (`Uq8qFysh7IqIzUz7xpq7AQ==`, published `true`, price `11900` cents USD, `sales_count: 0`, `sales_usd_cents: 0.0`) delivers two ZIP archives:

1. **Primary live archive (USE THIS):** `START-HERE-saas-churn-renewal-ops-pack.zip`
   - Byte size: **5,956 bytes**; SHA-256 `6c26e58569f8c83124ce893ae7202c6897445f94d69b6f7f7ce398f0c5ac68e0`.
   - Contents (6 files):
     - `START_HERE.md` (1,720 bytes): step-by-step setup guide; explicitly supersedes the older archive, states all 500 observations are synthetic, and discloses no live feeds, downloads, scheduling, or Google Sheets writes are configured.
     - `review_workflow.json` (3,206 bytes): working 3-node n8n workflow (`Run example` Manual Trigger -> `Sample observations` Code node -> `Flag material changes` Code node), `active: false`, zero credentials, zero external APIs. Groups rows by `(id, unit)`, sorts chronologically by `captured_at`, rejects invalid/non-positive `renewing_seats` or conflicting readings at the same timestamp, and flags consecutive changes where `Math.abs(change) >= 10`.
     - `observations.csv` (31,404 bytes): 500 synthetic rows across 125 distinct cohorts (`sample-1` through `sample-125`, 4 observations each, unit `seats`, timestamps `2026-01-01T09:00:00Z` to `2026-01-04T09:00:00Z`).
     - `expected.csv` (207 bytes): 2 expected flag rows for `sample-1` (`250 -> 300`, `+20%`; `300 -> 225`, `-25%`; flat `300 -> 300` emits no alert).
     - `review_queue.csv` (493 bytes): 2-row CSV worksheet for spreadsheets or Notion import (`status`, `source_revision`, `reviewer`, `decision`, `review_check`). Not a live duplicable Notion template.
     - `time_budget.csv` (114 bytes): 6-row CSV calculator with live formula `=B2*B3/60*B4-B5` in `B6`. Default inputs (`B2=120, B3=0, B4=30, B5=0`) evaluate to `$0.00`; the `START_HERE.md` example (`B2=120, B3=5, B4=30, B5=50`) evaluates to `$250.00`.
   - **Code-node execution check (Node.js, 2026-12-25):**
     - Built-in 4-row sample -> 2 flags (`+20%` and `-25%`), exact row-for-row match with `expected.csv`.
     - All 500 rows of `observations.csv` -> **250 flags** (125 rises at `+20%`, 125 drops at `-25%`), matching `START_HERE.md`.
     - Conflicting timestamp test -> throws `Conflicting observations at one time` as documented.

2. **Superseded legacy archive (DO NOT PACKAGE):** `saas-churn-renewal-ops-pack.zip`
   - Byte size: **6,611 bytes**; SHA-256 `5969f1ee062db2ef2abcf71981d3c27fe884776b1b31d170c315b2583ae73ee6`.
   - Retained on Gumroad for reference only (`START_HERE.md` supersedes it).
   - Quality defects: `saas-churn-renewal-ops-pack_workflow.json` (1,246 bytes) has empty `parameters: {}` on all 3 nodes (`scheduleTrigger`, `httpRequest`, `googleSheets`); `saas-churn-renewal-ops-pack_sample_500.csv` (44,873 bytes) holds generic placeholder rows (`B2B Saas Ops Record 1..500`); `NOTION_TEMPLATE.md` (164 bytes) is a 6-line outline with only 3 view names; `saas-churn-renewal-ops-pack_calculator.csv` (346 bytes) uses a non-cell-ref formula (`=hours_saved_per_month * hourly_analyst_rate_usd`).

### Rights, data lineage, and AI disclosure

- **Original authored assets & synthetic data:** All files in `START-HERE-saas-churn-renewal-ops-pack.zip` are original authored assets using 100% synthetic data (`sample-1`..`sample-125`, `Team plan cohort 1..125`). There is zero third-party scraped data or third-party portal IP risk.
- **Exclusivity:** Gumroad is non-exclusive; Whop is non-exclusive; n8n.io Self-Serve Terms grant n8n a non-exclusive license while the creator retains IP.
- **Buyer license gap:** Neither ZIP contains a standalone `LICENSE` file. Add a short buyer license file/clause before any future paid cross-listing or fulfillment update.
- **OSS starter license:** The separate open-source companion CLI (`oss-saas-churn-renewal-ops-pack/`, `churnops`, 19/19 unit tests passing) is MIT licensed (`oss-saas-churn-renewal-ops-pack/LICENSE`).
- **AI disclosure:** The live Gumroad description explicitly states *"Created with AI assistance."* On n8n.io (`aiAssisted: true`) and Etsy (mandatory AI disclosure; AI-generated functional instructions must be human-reviewed/tested), disclose accurately.

### Existing placements verified on 2026-12-25

| Placement | URL / ID | HTTP | Status & Notes |
| --- | --- | --- | --- |
| Gumroad product | https://benthepythondev.gumroad.com/l/pclgsc (`Uq8qFysh7IqIzUz7xpq7AQ==`) | 200 | Live, published, $119 one-time, 0 sales; delivers both `START-HERE` and legacy ZIPs. Checkout-only (JS React page). |
| **Whop product (ALREADY LISTED)** | https://whop.com/content-rewards-45f2/saas-renewal-cohort-review-for-n8n-manual-kit/ (`prod_lxNOvaZLkSXCZ`, `plan_yY2kP6xDFyoNm`) | 200 | **Already live** on `biz_9yjg9N1XyXntvc` (created `2026-12-24T23:56:19Z`, $119.00 one-time, `visibility: visible`, `member_count: 0`). **Quality defect:** headline and description are bare stub text `"SaaS renewal cohort review for n8n (manual kit) (factory_bundles)"`. Do NOT create a duplicate listing; enrich in place instead. |
| GitHub OSS starter (`churnops`) | https://benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack/ | 200 | Live MIT Python CLI + docs + `SKILL.md` (`name: saas-churn-renewal-ops`), 19/19 tests pass. Host is `noindex` in Google; `SKILL.md` is not yet registered in `skills.sh.json`. |
| GitHub Pages buyer guide | https://benthepythondev00.github.io/packs/best-saas-churn-renewal-ops-n8n-workflow-template/ | 200 | Built in git (`job_677d2098bf7f4aa5`), but served on `noindex` GitHub Pages host. |
| Listingrail SSR buyer guide | https://listingrail.com/packs/best-saas-churn-renewal-ops-n8n-workflow-template/ | 404 | **Not deployed yet** — returns HTTP 404 on 2026-12-25; needs `scripts/deploy_packs_to_listingrail.py --apply` after PR #196 merges. |
| n8n.io workflow library | `api.n8n.io/api/templates/search` | 200 | 0 matching `benthepythondev` or `saas-churn-renewal-ops-pack` workflows; `saas churn` returns 1 workflow, `saas renewal` returns 5. |
| Etsy shop | `etsy.com` | N/A | No Etsy OAuth credentials in `~/.secrets` on this host. |

## 2. Destination-by-destination eligibility matrix

### Indexed searchable marketplaces & free organic entry points

| Destination | Verdict | Buyer discovery | Official eligibility & rules (verified 2026-12-25) | Costs | Blocker & next safe action |
| --- | --- | --- | --- | --- | --- |
| **n8n.io Workflow Library** (`creators.n8n.io`) | **ELIGIBLE #1 (Free companion template)** | Native search, categories, and AI-answer citations (`n8n.io/workflows/*` cited in 5/5 Gemini answers in engine memory). Live API search on 2026-12-25: `saas churn` = 1 workflow, `saas renewal` = 5, `churn risk` = 12, `benthepythondev` = 0. | Free creator account at `creators.n8n.io/dashboard`; new creators submit 1 template at a time (review ~1 week); 3 approved templates unlock verified creator badge and paid templates. Requires top-left yellow overview sticky note (`color: 7`, 100–300 words, `### How it works` / `### Setup`), section notes for 4+ nodes, synthetic sample data, fresh n8n import test, and zero promotional/Gumroad links inside workflow JSON or description (`n8n.io/legal/self-serve-terms/`). | $0 listing fee; $0 commission on free templates. | **Blockers:** (1) `review_workflow.json` lacks n8n's required sticky notes; (2) must be imported and run once in a fresh n8n instance before submission; (3) no `n8n` creator credentials exist in `~/.secrets` on this host. **Next safe action:** Queue a follow-up staging job to add compliant sticky notes + optional CSV reader/threshold node, run fresh n8n import test, and submit 1 free template. |
| **Listingrail `/packs/` SSR Hub** (`listingrail.com/packs/`) | **ELIGIBLE #2 (Owned indexed discovery + AEO)** | Server-rendered, Google-indexed hub; page already exists in git (`packs/best-saas-churn-renewal-ops-n8n-workflow-template/index.html`) but live URL returns HTTP 404. | Owned property; already built with attributed sources, JSON-LD, and Gumroad checkout link. | $0 | **Blocker:** Not yet deployed to Listingrail; `scripts/build_packs_hub.py` registration waits on PR #196. **Next safe action:** Deploy via `scripts/deploy_packs_to_listingrail.py --apply` and register in `EXTRA_GUIDES` after PR #196 merges. |
| **Skills.sh Directory** (`skills.sh`) | **ELIGIBLE #3 (Free developer/agent discovery)** | Native skill search & install picker for AI coding agents. `oss-saas-churn-renewal-ops-pack/SKILL.md` already exists and passes tests, but root `skills.sh.json` only lists `./oss-ecom-returns-margin-recovery-pack`. | Open-source MIT skill in public GitHub repo; zero credentials or approval fees. | $0 | **Blocker:** None (out of scope for research-only job). **Next safe action:** Queue a tiny follow-up PR adding `./oss-saas-churn-renewal-ops-pack` to `skills.sh.json`. |
| **Whop Marketplace** (`whop.com`) | **ALREADY LISTED (Do NOT duplicate; enrich in place)** | Public indexable product page is ALREADY live at `https://whop.com/content-rewards-45f2/saas-renewal-cohort-review-for-n8n-manual-kit/` (HTTP 200, `prod_lxNOvaZLkSXCZ`, `plan_yY2kP6xDFyoNm`, $119.00, 0 members). | Account `biz_9yjg9N1XyXntvc` has 96 products including this exact listing. Anti-steering rules forbid Gumroad/external checkout links; must not market as a scraper or "lifetime access". | $0 listing fee; 2.7% + $0.30 domestic card (+1.5% intl, +1% FX). | **Blocker:** Creating a new listing would be a duplicate. Current listing has stub copy (`"(factory_bundles)"`) and needs fulfillment check of the `START-HERE` ZIP. **Next safe action:** Queue an in-place Whop listing copy + file-fulfillment audit/update job on `prod_lxNOvaZLkSXCZ`. |
| **Etsy Digital Downloads** (`etsy.com`) | **ELIGIBLE — BLOCKED (account + $0.20 spend + AI review)** | Buyer search for "SaaS churn spreadsheet" / "renewal tracker" / "n8n workflow template". | Instant downloads allow up to 5 files, max 20 MB each (`.zip` supported; `START-HERE` ZIP is 5.9 KB). Bulgaria eligible for Etsy Payments. Must disclose AI assistance; AI-generated functional instructions must be authored/verified by seller. | $0.20 USD listing fee (new spend), 6.5% transaction fee, 4% + EUR 0.30 processing (Bulgaria), plus variable shop setup fee. | **Blockers:** (1) No Etsy OAuth credentials in `~/.secrets` on this host; (2) $0.20 listing fee + shop setup fee = new spend; (3) buyer license file should be added first. **Next safe action:** Defer until Ben connects Etsy OAuth and approves $0.20 spend. |
| **Notion Marketplace** (`notion.com/marketplace`) | **NOT READY (asset gap)** | Native Notion template search and categories. | Requires a live duplicable Notion workspace template, creator profile, and paid-template waitlist + Stripe onboarding (or free listing). | 8% + $0.40 (+1% FX non-US) for paid native checkout; $0 free. | **Blocker:** `review_queue.csv` (2-row CSV) and legacy `NOTION_TEMPLATE.md` (6-line stub) are NOT a live duplicable Notion workspace template. **Next safe action:** Only eligible if a future job builds and publishes a real duplicable Notion template first. |
| **Payhip** (`payhip.com`) | **BLOCKED (signup + $50 sales Marketplace gate)** | Storefront is indexable, but Payhip Marketplace discovery requires >= $50 USD in prior real sales + accounts team review. | Digital products up to 5 GB; EU/UK VAT handled; manual dashboard creation required (public API has no product create endpoint). | Free Forever: $0/mo + 5% + processor fees. | **Blocker:** No Payhip account; manual creation; no native marketplace discovery at $0 sales. **Next safe action:** Defer behind n8n.io, Listingrail `/packs/`, and Whop enrichment. |
| **Ko-fi** (`ko-fi.com`) | **REJECT / DEFER (no marketplace discovery)** | Link-in-bio shop only; no searchable buyer marketplace. | Digital products allowed; direct Stripe/PayPal payouts. | 5% service fee + processor fees. | **Blocker:** No account; checkout-only with no passive discovery. |
| **Creative Fabrica** | **REJECT (business model mismatch)** | Subscription craft/design marketplace. | Subscription-only since 2026-06-01; no one-time $119 checkout. | Subscription download pool only. | **Blocker:** Cannot sell a $119 one-time B2B ops kit; wrong buyer audience. |
| **Creative Market** | **REJECT (category & margin mismatch)** | Design asset marketplace. | Portfolio review required; ~50% default commission. | ~50% commission + buyer platform fee. | **Blocker:** Wrong category (n8n/CSV ops kit) and 50% cut. |
| **Lemon Squeezy** | **REJECT (platform shutting down)** | Checkout/MoR only; no marketplace discovery. | Stopped accepting new signups 2026-11-16; stops processing transactions **2027-03-31** (`docs.lemonsqueezy.com/migration`). | 5% + $0.50 (sunsetting). | **Blocker:** Platform winding down; never add new listings. |
| **Amazon KDP** | **REJECT (wrong file format)** | Amazon book search. | Accepts eBooks/print books only; cannot deliver `.zip`, `.json`, or `.csv` files. | N/A | **Blocker:** Incompatible format. |
| **Apify / RapidAPI / MCPize / Chrome Web Store / Roblox** | **REJECT (wrong asset type)** | Hosted actor/API/MCP/extension/game stores. | Require hosted runnable software/extensions/games, not an offline n8n JSON + CSV manual kit. | Varies | **Blocker:** Asset type mismatch. |

### Checkout-only links (separated from indexed discovery)

- **Gumroad (`https://benthepythondev.gumroad.com/l/pclgsc`)**: existing live checkout ($119 one-time, 0 sales, 10% + $0.50 direct / 30% Discover). Client-side React page; checkout destination, not an indexed search surface.
- **Payhip (pre-$50) / Ko-fi / Stripe Payment Links**: checkout-only without native discovery.

## 3. Beat the leader

### Category SaaS & workflow leaders (verified live 2026-12-25)

| Competitor (URL) | Users / Views | Price | Rating | Top complaints / verified limits | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [ChartMogul](https://chartmogul.com/pricing/) | SaaS subscription analytics leader | Free up to $10k MRR; Starter $57/mo annual ($69/mo monthly); Pro $99/mo annual ($119/mo monthly) | No aggregate rating on pricing page | ARR-tiered recurring subscription that scales upward as MRR grows; Starter limits to 1 billing system + 2 custom sources and 3 team members; overkill for teams that just want an offline renewal-seat delta check. | $119 one-time manual kit (plus free MIT `churnops` CLI and planned free n8n.io companion template); runs locally on any exported seat CSV with zero recurring subscription or billing-system lock-in. |
| [Baremetrics](https://baremetrics.com/pricing) ([HN user feedback](https://news.ycombinator.com/item?id=28839681)) | SaaS subscription analytics & recovery platform | Launch $49/mo, Growth $189/mo, Scale $749/mo; Recover add-on $129/mo, Cancellation Insights $129/mo | No aggregate rating on pricing page | Recurring subscription plus $129/mo modular add-ons; HN user on Baremetrics pricing notes *"or rather it offers too many features I don't use."* | Focused single-purpose renewal-cohort seat review in n8n + review queue worksheet + time-budget calculator; zero ongoing SaaS fee or unused dashboard bloat. |
| [n8n #11469 — Automate B2B SaaS renewal risk management](https://n8n.io/workflows/11469-automate-b2b-saas-renewal-risk-management-with-crm-support-and-usage-data/) | 1,259 views | Free | Site-wide aggregate only (no per-template rating) | 18 nodes requiring Salesforce/HubSpot, Pipedrive, Postgres, Analytics API, Zendesk, Slack, and Jira/Trello credentials before it can run. | 3 core n8n nodes (`manualTrigger`, `code`, `code`), zero external credentials, runs immediately on built-in synthetic data, and deterministically flags >=10% seat changes while halting on conflicting timestamps. |

### Additional n8n.io library rivals opened on 2026-12-25

- [n8n #17552 — Score customer churn risk and send save-play emails with Claude and Gmail](https://n8n.io/workflows/17552-score-customer-churn-risk-and-send-save-play-emails-with-claude-and-gmail/) — 268 views, free, 10 nodes; requires Anthropic Claude API + Gmail + Webhook and uses LLM scoring rather than deterministic seat-cohort math.
- [n8n #15498 — Send multi-stage SaaS renewal alerts from Google Sheets to Slack](https://n8n.io/workflows/15498-send-multi-stage-saas-renewal-alerts-from-google-sheets-to-slack/) — 34 views, free, 7 nodes; tracks contract expiration dates in Google Sheets + Slack rather than consecutive renewing-seat percentage changes.
- [Silent Account Risk Detector (GitHub)](https://github.com/nkatsia/silent-account-risk-detector) — free OSS n8n workflow requiring Google Sheets API + OpenAI API + Slack API; author notes *"Built to catch the churn signal that shows up weeks before a customer ever says something's wrong: usage quietly declining, a champion who's gone quiet, tickets piling up unresolved, while a renewal-date-only tracker or a static health score stays green."*

## 4. Separate lifecycle & outcome status

- **Research:** Complete (2026-12-25).
- **Staged destination package:** `false` (research-only job; no destination packaging performed).
- **Submitted:** `false`.
- **Verified public new listing:** `false` (`publicBuyerUrl: null`; existing Gumroad `/l/pclgsc` and existing Whop `prod_lxNOvaZLkSXCZ` pre-date this job).
- **Outcomes:** Referral `0`, First use `0`, Paid `0` ($0.00 across Gumroad 0 sales and Whop 0 members).

## 5. Official sources checked 2026-12-25

- n8n creator hub FAQ: https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help (HTTP 200)
- n8n Self-Serve Terms: https://n8n.io/legal/self-serve-terms/ (HTTP 200)
- Whop fees & pricing: https://docs.whop.com/fees (HTTP 200), https://whop.com/pricing/ (HTTP 200)
- Whop prohibited businesses: https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md (HTTP 200)
- Payhip Marketplace eligibility: https://help.payhip.com/article/307-marketplace (HTTP 200)
- Lemon Squeezy shutdown notice: https://docs.lemonsqueezy.com/migration (HTTP 200)
- Gumroad pricing: https://gumroad.com/pricing (HTTP 200)
- Notion Marketplace: https://www.notion.com/marketplace (HTTP 200)
- ChartMogul pricing: https://chartmogul.com/pricing/ (HTTP 200)
- Baremetrics pricing: https://baremetrics.com/pricing (HTTP 200)
- HN user feedback on Baremetrics pricing: https://news.ycombinator.com/item?id=28839681 (HTTP 200)
- Silent Account Risk Detector README: https://github.com/nkatsia/silent-account-risk-detector (HTTP 200)
