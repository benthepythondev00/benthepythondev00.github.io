# Marketplace eligibility: Multi-portal rental comps review for n8n (manual kit) (`factory_bundles:multi-portal-rental-comps-yield-kit`)

Date: 2026-12-25
Source store: factory_bundles / Gumroad (`GJNY1p4cg_bNvk79ic0a2A==`)
Live checkout: https://benthepythondev.gumroad.com/l/yphvuz ($99 one-time)

Research only: no packaging, upload, post, spend, signup, outreach or permission change was performed. The manifest fields `storeIds`, `testCommand` and `deployCommand` were absent; they were not guessed. Note also that `/opt/income-engine/data/factories/high_aov_bundle/multi-portal-rental-comps-yield-kit` is not present on this remote worker host; the live delivered ZIPs were downloaded directly from the Gumroad API (`GET /v2/products/GJNY1p4cg_bNvk79ic0a2A==`) and verified file-by-file.

## 1. Product verification (files, quality, rights, and existing placements)

### Critical dual-archive finding on Gumroad

The live Gumroad product (`GJNY1p4cg_bNvk79ic0a2A==`, published `true`, `$99.00 USD`, `0` sales, `$0.00` revenue) attaches **two** ZIP archives:

- **Legacy placeholder archive (DO NOT CROSS-LIST OR PACKAGE):** `multi-portal-rental-comps-yield-kit.zip` — **8,263 bytes**, SHA-256 `f723e4edb60360100302a571f006450bdfbb651bfab81ba35f7d721019d791a1`. Contains the broken placeholder pack:
  - `multi-portal-rental-comps-yield-kit_workflow.json` (1,262 bytes): 3 nodes (`Schedule Trigger`, `Fetch Data`, `Upsert Sheet`), **all with empty `parameters: {}`**.
  - `multi-portal-rental-comps-yield-kit_sample_650.csv` (68,759 bytes): 650 generic placeholder rows (`Proptech Real Estate Record 1, 52.75, USD`).
  - `NOTION_TEMPLATE.md` (180 bytes): 5-line stub.
  - `multi-portal-rental-comps-yield-kit_calculator.csv` (346 bytes): 5-line stub with non-working text formula `=hours_saved_per_month * hourly_analyst_rate_usd`.
  - `PLAYBOOK.md` (643 bytes): generic boilerplate.
- **Superseding manual kit archive (WORKING — USE THIS ONLY):** `START-HERE-multi-portal-rental-comps-yield-kit.zip` — **7,163 bytes**, SHA-256 `85bbdb44a8a9d2f76e14773796f70f40e8d651afea5f537c64f6b2c18a98700d`. Verified file-by-file and executed in Node.js on 2026-12-25:
  1. `START_HERE.md` (1,732 bytes): clear 5-step setup guide, synthetic data notice, explicit no-live-feed/no-scraper limits, and instructions for `review_queue.csv` and `time_budget.csv`.
  2. `review_workflow.json` (3,222 bytes): working 3-node n8n workflow (`Run example` `manualTrigger` -> `Sample observations` `code` -> `Flag material changes` `code`), `active: false`, `pinData: {}`, zero credentials required. Executing both Code nodes in Node.js on 2026-12-25 returned the exact **2 flags** (`+20%` and `-25%`) matching `expected.csv`, and feeding all 650 rows of `observations.csv` into `Flag material changes` returned the exact **325 flags** claimed in `START_HERE.md`.
  3. `observations.csv` (44,031 bytes): **650 100% synthetic rows** (`id,entity_name,median_rent,unit,captured_at`, `sample-1` through `sample-163`, `Riverside two bedrooms 1..163`). Zero third-party scraped portal rows.
  4. `expected.csv` (216 bytes): 2 expected flag rows for the 4 built-in observations (`2200 -> 2640 (+20%)`, `2640 -> 1980 (-25%)`).
  5. `review_queue.csv` (508 bytes): 2-row CSV review worksheet (`status`, `source_revision`, `reviewer`, `decision`, `review_check`) importable into spreadsheets or Notion. Note: this is a **CSV worksheet**, not a live duplicable Notion workspace URL.
  6. `time_budget.csv` (114 bytes): 6-line spreadsheet calculator with working formula `=B2*B3/60*B4-B5`.

### Other quality and metadata findings

- **No committed canonical ZIP in repo:** Unlike `products/proptech-deal-ops-pack/`, there is no committed generator or canonical ZIP under `products/multi-portal-rental-comps-yield-kit/` in `benthepythondev00.github.io`.
- **Gumroad tag truncation:** Live Gumroad tags include `"proptech real"` (truncated at Gumroad's 20-character tag cap).
- **Free OSS starter verified:** `oss-multi-portal-rental-comps-yield-kit/` (MIT, zero-dependency Python 3.9+ CLI + local JSON API + OpenAPI 3.1 + Postman collection) passed **41 of 41 unit tests** locally in 2.67s on 2026-12-25.

### Rights, data lineage, and AI disclosure

- **Original authored assets & clean synthetic data:** Every file in `START-HERE-multi-portal-rental-comps-yield-kit.zip` is original work authored by Ben using **100% synthetic** observations (`Riverside two bedrooms 1..163`). There are **no** scraped third-party listing rows (no Apartments.com, Zillow, Craigslist, or Zumper rows) in the paid ZIP or the MIT OSS starter. Gumroad is non-exclusive.
- **Buyer license gap:** Neither ZIP contains a standalone `LICENSE` file, and `START_HERE.md` does not include an explicit buyer license / no-resale clause. Add a clear `LICENSE.txt` or license section before packaging for any new paid marketplace.
- **AI disclosure:** The live Gumroad description explicitly states *"Created with AI assistance."* Disclose AI assistance accurately on n8n.io (`aiAssisted: true`) and Etsy (mandatory AI disclosure; verify human-authored/code-tested instructions, as Etsy prohibits AI-generated functional instructions).

### Existing placements verified on 2026-12-25

| Placement | URL | HTTP | Status & Notes |
| --- | --- | --- | --- |
| Gumroad product | https://benthepythondev.gumroad.com/l/yphvuz | 200 | Live, published, $99 one-time, 0 sales, attaches both `START-HERE` (working) and legacy placeholder ZIP |
| Whop product (`prod_hMcUmMNG1eE41`) | https://whop.com/content-rewards-45f2/multi-portal-rental-comps-review-for-n8n-manual-kit/ | 200 | **ALREADY LISTED** (created 2026-12-24, `plan_1noXq97xWRb6A` at $99 one-time, `visibility: visible`, 0 members). Headline & description are both the bare placeholder `"Multi-portal rental comps review for n8n (manual kit) (factory_bundles)"`; company `biz_9yjg9N1XyXntvc` has `verified: false`. |
| GitHub OSS starter (MIT) | https://github.com/benthepythondev00/oss-multi-portal-rental-comps-yield-kit | 200 | Live public MIT CLI + local JSON API (41/41 tests pass) |
| Skills.sh directory | https://www.skills.sh/benthepythondev00/benthepythondev00.github.io/multi-portal-rental-comps-yield-kit | 200 | Live (`oss-multi-portal-rental-comps-yield-kit` skill page also HTTP 200) |
| Postman public workspace | https://www.postman.com/benthepythondev0/multi-portal-rental-comps-yield-kit-starter/overview | 200 | Live public workspace for the OSS starter local JSON API |
| GitHub Pages i18n docs | https://benthepythondev00.github.io/i18n-multi-portal-rental-comps-yield-kit/landing/en.md | 200 | Live 7-locale docs (`en, de, es, fr, pt-BR, ja, ko`); host is `noindex` |
| GitHub Pages pack page | https://benthepythondev00.github.io/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/ | 200 | Live (`noindex` host), **stale** copy (cites Yieldzo/10xbnb/MonsterOne, does not match live 650-row manual n8n kit) |
| Listingrail SSR pack page | https://listingrail.com/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/ | 404 | **Missing** (`/packs/multi-portal-rental-comps-yield-kit/` also 404) |
| n8n.io workflow library | `api.n8n.io/api/templates/search` | 200 | 0 matching Ben templates; `rental comps` returns only 1 workflow total (`#15472`) |
| Etsy shop | `etsy.com` | N/A | Disconnected (`etsy-token.json`, `etsy-keystring.txt`, `etsy-shared-secret.txt` absent on host) |

## 2. Destination-by-destination eligibility matrix

### Indexed searchable marketplaces & free organic entry points

| Destination | Verdict | Buyer discovery | Official eligibility & rules (verified 2026-12-25) | Costs | Blocker & next safe action |
| --- | --- | --- | --- | --- | --- |
| **n8n.io Workflow Library** (`creators.n8n.io`) | **ELIGIBLE #1 (Free companion template)** | Native search + categories + AI citations (`n8n.io/workflows/*` cited in 5/5 Gemini answers in engine memory). Live queries on 2026-12-25: `rental comps` = 1 workflow (`#15472`), `apartments` = 2, `rental yield` = 8, `rent` = 26, `real estate` = 94. | Free creator signup; new creators submit 1 template at a time (review ~1 week); verified creator badge + paid templates unlock after 3 approved templates. Requires sticky notes (`### How it works` / `### Setup`), synthetic example data (already met by `review_workflow.json`), fresh n8n import test, no secrets or promotional links inside JSON, and `aiAssisted: true` disclosure. | $0 listing fee; $0 commission on free templates. | **Blockers:** (1) `review_workflow.json` lacks required n8n sticky notes and needs fresh n8n instance import-and-execute verification; (2) Creator Portal submission requires manual/browser creator session (`creators-n8n-io-password.txt` not on this remote worker). **Next safe action:** Queue a follow-up staging job to add sticky notes to `review_workflow.json`, test import in a fresh n8n instance, and submit 1 free template via Creator Hub. |
| **Listingrail `/packs/` SSR Hub** (`listingrail.com/packs/`) | **ELIGIBLE #2 (Owned indexed discovery + AEO)** | Server-rendered, Google-indexed, cited by Gemini; bridges Gumroad's JS-only unindexed `/l/yphvuz` checkout page. Currently 404 for both `/packs/best-multi-portal-rental-comps-yield-spreadsheet-template/` and `/packs/multi-portal-rental-comps-yield-kit/`. | Owned property; requires accurate copy matching the live `START-HERE` ZIP (650 synthetic observations, 10% threshold, 2/325 flags, explicit no-live-scan limits) and a working browser demo. | $0 | **Blocker:** Existing `packs/best-multi-portal-rental-comps-yield-spreadsheet-template/index.html` is stale (references Yieldzo/10xbnb/MonsterOne) and not yet deployed to `listingrail.com/packs/`. **Next safe action:** Queue a follow-up SSR buyer guide refresh job matching the verified `START-HERE` ZIP facts and publish on `listingrail.com/packs/`. |
| **Whop Marketplace** (`whop.com`) | **ALREADY LISTED — DO NOT DUPLICATE (`prod_hMcUmMNG1eE41`)** | Public page `https://whop.com/content-rewards-45f2/multi-portal-rental-comps-review-for-n8n-manual-kit/` returns HTTP 200 (`plan_1noXq97xWRb6A`, $99 one-time, 0 members). | Account `biz_9yjg9N1XyXntvc` already hosts `prod_hMcUmMNG1eE41` (`visibility: visible`, company `verified: false`). Must NOT market as a data-scraping tool or "lifetime access", and must NOT include Gumroad/external checkout links (anti-steering). | $0 listing fee; 2.7% + $0.30 domestic card (+1.5% intl, +1% FX); optional +2% Whop tax remittance. | **Blockers:** (1) Listing is already live — do not create a duplicate; (2) live headline/description is the bare internal placeholder `"Multi-portal rental comps review for n8n (manual kit) (factory_bundles)"`; (3) must verify delivered file is `START-HERE-multi-portal-rental-comps-yield-kit.zip` (never the legacy placeholder ZIP) and add buyer license text. **Next safe action:** Queue an in-place Whop listing QA/enrichment job on `prod_hMcUmMNG1eE41`. |
| **Etsy Digital Downloads** (`etsy.com`) | **ELIGIBLE — BLOCKED (account + $0.20 spend + AI disclosure)** | High-intent buyer search for "rental property spreadsheet" / "rental comps worksheet" / "real estate calculator". | Instant downloads allow up to 5 files, max 20 MB each (`.zip` supported; `START-HERE` ZIP is 7.2 KB and 100% synthetic — zero third-party portal IP risk). Bulgaria eligible for Etsy Payments. Mandatory AI disclosure; AI-generated functional instructions prohibited. | $0.20 USD listing fee (new spend), 6.5% transaction fee, 4% + EUR 0.30 payment processing (Bulgaria), plus variable one-time shop setup fee. | **Blockers:** (1) No Etsy OAuth credentials on host (`etsy-token.json`, `etsy-keystring.txt`, `etsy-shared-secret.txt` absent); (2) `$0.20` listing fee + shop setup fee = new spend; (3) must package only `START-HERE` ZIP + explicit buyer license (never the legacy placeholder ZIP). **Next safe action:** Defer until Ben connects Etsy OAuth and approves `$0.20` spend. |
| **Notion Marketplace** (`notion.com/marketplace`) | **NOT READY (asset gap + waitlist)** | Native Notion template search and categories. | Requires a live duplicable Notion workspace template, creator profile, paid-template waitlist approval + Stripe onboarding (or free listing). | 8% + $0.40 (+1% FX non-US) for paid native checkout; $0 for free templates. | **Blocker:** `review_queue.csv` is a 2-row CSV worksheet and legacy `NOTION_TEMPLATE.md` is a 180-byte stub — no live duplicable Notion page URL exists. **Next safe action:** Do not submit until a real duplicable Notion workspace template is built and tested. |
| **Payhip** (`payhip.com`) | **BLOCKED (signup + $50 sales Marketplace gate)** | Storefront is indexable, but Payhip Marketplace discovery requires >= $50 USD in prior real sales + accounts team review (~10 days). | Digital products up to 5 GB; EU/UK VAT handled. Public API covers coupons/licenses only (manual product creation). | Free Forever: $0/mo + 5% + processor fees. | **Blocker:** No Payhip account; manual dashboard setup; no native marketplace discovery at $0 sales. **Next safe action:** Defer behind n8n.io and Whop enrichment. |
| **Ko-fi** (`ko-fi.com`) | **REJECT / DEFER (no marketplace discovery)** | Link-in-bio shop only; no searchable buyer marketplace. | Digital products allowed; direct PayPal/Stripe payouts. | 5% service fee + processor fees. | **Blocker:** No account; checkout-only with no native discovery. |
| **Creative Fabrica** | **REJECT (business model mismatch)** | Subscription craft/design marketplace. | Subscription-only since 2026-06-01; no individual one-time checkout; portfolio review required. | Subscription download pool only. | **Blocker:** Cannot sell a $99 one-time ops bundle; wrong buyer audience. |
| **Creative Market** | **REJECT (category & margin mismatch)** | Design asset marketplace (fonts, graphics, themes). | Human shop application with design portfolio; ~50% default commission. | ~50% commission + buyer platform fee. | **Blocker:** Wrong category (n8n/CSV ops kit) and 50% cut. |
| **Lemon Squeezy** | **REJECT (platform shutting down)** | Checkout/MoR only; no marketplace discovery. | Stopped accepting new signups 2026-11-16; stops processing transactions **2027-03-31** (`docs.lemonsqueezy.com/migration`). | 5% + $0.50 (sunsetting). | **Blocker:** Platform winding down; never add new listings. |
| **Amazon KDP** | **REJECT (wrong file format)** | Amazon book search. | Accepts eBooks/print books only; cannot deliver `.zip`, `.json`, or `.csv` files. | N/A | **Blocker:** Incompatible format. |

### Checkout-only & already-live developer discovery surfaces

- **Gumroad (`https://benthepythondev.gumroad.com/l/yphvuz`):** existing live checkout ($99, 10% + $0.50 direct / 30% Discover). Treat as checkout, not search discovery.
- **GitHub OSS starter + Skills.sh + Postman workspace:** already live and returning HTTP 200; no duplicate listing needed.

## 3. Beat the leader

### Category SaaS leaders (verified 2026-12-25)

| Competitor (URL) | Users | Price | Rating | Top complaints / verified limits | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [DealCheck](https://dealcheck.io/pricing/) ([App Store](https://apps.apple.com/us/app/dealcheck-analyze-real-estate/id1001869134)) | 350,000+ real estate investors & agents | $0 Starter (5 comps), $10/mo Plus, $20/mo Pro | 4.8 / 5 (App Store) | Free tier caps at 5 comps; recurring subscription required for higher comp limits and team/export workflows; no importable n8n change-flagging workflow. | Ships a deterministic n8n change-review workflow (`>=10%` flags), 650 synthetic test observations, expected-output verification CSV, review worksheet, and time-budget calculator for $99 one-time, plus a free MIT CLI (`rental_comps_ops.py`) with syndicated dedupe. |
| [RentCast](https://www.rentcast.io/pricing) ([BNBCalc 2026 review](https://www.bnbcalc.com/reviews/rentcast-review-2026)) | 150M+ property records claimed | $0 Free (5 comps), $12/mo annual ($19/mo monthly); separate API $0–$449/mo | No aggregate rating on pricing page | Separate bill for web app vs API: BNBCalc review states *"a web app subscription doesn't include API calls, so the API is a second subscription with its own bill"*. | Single $99 one-time download; zero API keys or recurring SaaS/API double-billing; runs offline in n8n or via the free MIT local JSON API on your own CSV exports. |
| [HelloData](https://www.hellodata.ai/pricing) | 38,000+ multifamily professionals | $300/mo per user (Standard); Portfolio custom | No public star rating on pricing page | $300/mo/user entry price with saved market surveys capped and financial analysis / report scheduling sold as add-ons. | Built for solo investors and lean ops teams who cannot justify $300/mo/seat: $99 one-time manual n8n change-review kit + review worksheet + free MIT CLI. |

### n8n.io workflow library rivals (verified via `api.n8n.io` + HTTP 200 on 2026-12-25)

| Competitor (URL) | Views (search API) | Price | Top gaps / requirements | What ours does about it |
| --- | --- | --- | --- | --- |
| [Compare rental estimates from Zillow, HUD FMR and Rentometer with GPT-4.1](https://n8n.io/workflows/15472/) | 0 | Free | Only `rental comps` match on n8n.io; requires OpenAI GPT-4.1 + Rentometer + Zillow/HUD APIs; estimates only, no consecutive change-review audit trail. | Deterministic core-node n8n workflow (`manualTrigger` + 2 `code` nodes); zero LLM/API token cost; built-in synthetic test data with verified 2-flag and 325-flag outputs. |
| [Send monthly rent and sales market updates to Slack with Rentcast and Supabase](https://n8n.io/workflows/16914/) | 1 | Free | Requires paid RentCast API + Supabase + Slack; ZIP-level aggregates only, no unit-level consecutive change review or syndicated dedupe guidance. | Unit-level consecutive rent change review (`id` + `unit`) with conflict detection on same-timestamp discrepancies and zero paid third-party credentials. |
| [Extract real estate listings with Snapshot Site, OpenAI, and Google Sheets](https://n8n.io/workflows/17246/) | 16 | Free | Requires paid Snapshot Site + OpenAI API keys and scrapes rendered HTML. | Zero scraping, zero API keys, 100% synthetic sample data; complies cleanly with n8n.io submission guidelines. |

## 4. Separate lifecycle & outcome status

- **Research:** Complete (2026-12-25).
- **Staged destination package:** `false` (research-only job; no destination packaging performed).
- **Submitted:** `false`.
- **Verified public new listing:** `false` (`publicBuyerUrl: null`; existing Whop `prod_hMcUmMNG1eE41` was created prior to this job on 2026-12-24).
- **Outcomes:** Referral `0`, First use `0`, Paid `0` ($0.00; source Gumroad remains live at $99 with 0 sales; existing Whop has 0 members).

## 5. Official sources checked 2026-12-25

- n8n creator hub FAQ: https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help (HTTP 200)
- n8n Self-Serve Terms: https://n8n.io/legal/self-serve-terms/ (HTTP 200)
- Whop fees: https://docs.whop.com/fees (HTTP 200)
- Whop prohibited businesses: https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md (HTTP 200)
- Etsy eligibility & AI rules: https://help.etsy.com/hc/en-us/articles/360024112614-What-Can-I-Sell-on-Etsy (HTTP 200)
- Etsy digital listing rules: https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings (HTTP 200)
- Etsy fees: https://help.etsy.com/hc/en-us/articles/360035902374-Etsy-Fee-Basics (HTTP 200)
- Payhip Marketplace eligibility: https://help.payhip.com/article/307-marketplace (HTTP 200)
- Lemon Squeezy shutdown notice: https://docs.lemonsqueezy.com/migration (HTTP 200)
- Gumroad pricing: https://gumroad.com/pricing (HTTP 200)
- Notion Marketplace: https://www.notion.com/marketplace (HTTP 200)
