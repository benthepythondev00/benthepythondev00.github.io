# Marketplace eligibility: PropTech Rental Deal & Comps Ops Pack (`factory_bundles:proptech-deal-ops-pack`)

Date: 2026-12-21
Source store: factory_bundles / Gumroad (`1RdSuUWPNCkAMQO-Q6BhcA==`)
Live checkout: https://benthepythondev.gumroad.com/l/pulrzq ($79 one-time)

Research only: no packaging, upload, post, spend, signup, outreach or permission change was performed. The manifest fields `storeIds`, `testCommand` and `deployCommand` were absent; they were not guessed.

## 1. Product verification (files, quality, rights, and existing placements)

### Critical source-archive discrepancy (repo vs cache)

Two different ZIP archives exist on disk for `proptech-deal-ops-pack`:

- **Stale cache archive (DO NOT USE):** `/home/paseo/.cache/income-engine/factories/high_aov_bundle/proptech-deal-ops-pack/files/proptech-deal-ops-pack.zip` — 6,625 bytes, SHA-256 `f0f318b0b791f6a5ccf9761acaaa391f99c681c33d2a86e8d41d6917ae1c7b99` (dated 2026-12-08). Contains the old placeholder pack (`Proptech Real Estate Record 1` rows, empty workflow parameters, 180-byte Notion stub, static calculator).
- **Canonical rebuilt archive (USE THIS):** `products/proptech-deal-ops-pack/files/proptech-deal-ops-pack.zip` (built deterministically by `scripts/build_proptech_deal_ops_pack.py`, shipped in PR #112 on 2026-12-10) — **32,457 bytes**, SHA-256 `e62ca257d21cd98278a09c7790093d26477a3883e0c556a45b182d30ceeaa5a4`.
- **Live Gumroad verification (2026-12-21):** `python3 scripts/audit_proptech_deal_ops_pack.py --json` downloaded the live Gumroad attachment (`proptech-deal-ops-pack.zip`, 32,457 bytes) and passed all checks (`"ok": true`, `"findings": []`, price 7900 cents, published `true`, 0 sales, `$0.00` revenue, tags `["real estate", "proptech", "n8n workflow", "csv dataset", "rental comps"]`).

### File-by-file quality audit (canonical 32,457-byte ZIP)

All 29 unit tests in `tests/test_proptech_deal_ops_pack.py` and `tests/test_audit_proptech_deal_ops_pack.py` pass locally (0.206s):

1. `proptech-deal-ops-pack_sample_500.csv` (88,931 bytes): 500 real property-level rental comp rows, 100 per market across 5 US metros (Charlotte NC, Nashville TN, Orlando FL, Raleigh NC, Tampa FL) and 52 ZIP codes, snapshot date `2026-12-06`, 17 columns (`metro`, `zip`, `property_name`, `beds`, `sqft`, `asking_rent`, `concession_text`, `free_weeks`, `net_effective_rent`, `rent_per_sqft`, `monthly_concession_value_usd`, `snapshot_date`, `concession_verified`, `concession_type`, `already_net`, `listing_id`, `listing_url`). Every row carries a traceable `https://www.apartments.com/...` URL and verified concession math.
2. `proptech-deal-ops-pack_workflow.json` (6,932 bytes): working 4-node n8n workflow (`Weekly schedule` -> `Fetch rent comps` -> `Parse comps CSV` -> `Append to Comps sheet`) plus 2 sticky notes (`How this workflow runs`, `Where the data comes from`). Starts `active: false`, `pinData: {}`, uses `YOUR_SPREADSHEET_ID` placeholder, no embedded credentials. The Code node parses quoted-comma CSV rows and emits all 17 columns (verified via Node harness `scripts/run_n8n_code_node.mjs`).
3. `proptech-deal-ops-pack_calculator.csv` (1,613 bytes): 12 editable `Inputs` rows and 17 live-formula `Model` rows (comp hours saved = 7.56 h/mo = $491.40/mo; sample $250k deal = $1,260/mo NOI, 6.05% cap rate, $1,216.12/mo loan payment, $43.88/mo cash flow, 0.84% CoC, 1.04 DSCR). Zero static pasted model numbers.
4. `NOTION_TEMPLATE.md` (4,554 bytes): complete two-database specification (`Comps` + `Deals` with relation, rollup, and 5 Notion formulas matching the CSV calculator) and 3 views (`Active Comps Table`, `Deal Underwriting`, `Price-Drop Alerts`). Note: this is a **Markdown build blueprint**, not a live duplicable Notion page URL.
5. `PLAYBOOK.md` (6,739 bytes): setup steps, 17-column data dictionary, net-effective rent method, limits, and buyer usage rule.

### Rights, data lineage, and AI disclosure

- **Original authored assets:** The n8n workflow JSON, calculator CSV formulas, Notion schema blueprint, setup playbook, and 2000x2000 cover (`covers/proptech-deal-ops-pack.png`) are original works authored by Ben. Gumroad is non-exclusive.
- **Buyer license gap:** There is no standalone `LICENSE` file in the ZIP, though `PLAYBOOK.md` states: *"Use the pack for your own deals and your clients' deals. Do not resell it or republish the rows as your own data product."*
- **Third-party data lineage risk (Apartments.com):** The 500-row CSV is sampled from `data/rent-drops/zips/samples/*.csv`, which holds publicly advertised asking rents, concessions, and `https://www.apartments.com/...` listing URLs collected on `2026-12-06`. `https://www.apartments.com/about/terms-of-service/` returned HTTP 403 (Akamai edge block) from this host on 2026-12-21, so its exact wording could not be fetched directly. Because third-party listing portals commonly restrict bulk resale/redistribution of listing databases, any third-party marketplace packaging must check IP/data rules:
  - On **n8n.io**, the workflow should use a small **synthetic** example CSV (or inline synthetic sample node) rather than hardcoding or bundling third-party portal rows, matching n8n's submission guideline: *"If the workflow needs example input, include synthetic data that demonstrates the expected structure."*
  - On **Whop**, `what-is-not-allowed-on-whop.md` bans *"data-scraping tools"* and *"Infringing or Counterfeit Goods"*. This pack is **not** a scraping tool (the workflow reads a public CSV URL into Google Sheets), and copy must frame it accurately as a workflow, calculator, and dated public-snapshot ops pack — never as a scraper or "lifetime access" offer.
- **AI disclosure:** `metadata.json` states *"Designed by us with the help of AI tools and verified in code."* On **n8n.io** (`aiAssisted: true`) and **Etsy** (mandatory AI disclosure; *"AI-generated functional instructions"* prohibited), disclose accurately and verify human-authored/code-tested instructions before any submission.

### Existing placements verified on 2026-12-21

| Placement | URL | HTTP | Status & Notes |
| --- | --- | --- | --- |
| Gumroad product | https://benthepythondev.gumroad.com/l/pulrzq | 200 | Live, published, $79 one-time, 0 sales, 32,457-byte ZIP verified |
| GitHub Pages source data | https://benthepythondev00.github.io/rent-drops/ | 200 | Public rent-drops benchmark; host is `noindex` in Google (0 indexed pages) |
| GitHub Pages sample CSV | https://benthepythondev00.github.io/data/rent-drops/zips/samples/charlotte-nc__28202-uptown.csv | 200 | Live CSV fetched by `Fetch rent comps` node in the workflow |
| GitHub Pages pack README | https://benthepythondev00.github.io/products/proptech-deal-ops-pack/README.md | 200 | Public raw/rendered repo doc (`noindex` host) |
| Listingrail SSR pack page | https://listingrail.com/packs/proptech-deal-ops-pack/ | 404 | **Missing** — no SSR buyer guide on the indexed Listingrail `/packs/` hub yet |
| Whop company catalog | `biz_9yjg9N1XyXntvc` (11 products) | 200 | Active verified account; 0 PropTech/rental-comps products listed |
| n8n.io workflow library | `api.n8n.io/api/templates/search` | 200 | 0 matching Ben templates; `rental comps` returns only 1 workflow total |
| Etsy shop | `etsy.com` | N/A | Disconnected (`etsy-token.json`, `etsy-keystring.txt`, `etsy-shared-secret.txt` absent) |

## 2. Destination-by-destination eligibility matrix

### Indexed searchable marketplaces & free organic entry points

| Destination | Verdict | Buyer discovery | Official eligibility & rules (verified 2026-12-21) | Costs | Blocker & next safe action |
| --- | --- | --- | --- | --- | --- |
| **n8n.io Workflow Library** (`creators.n8n.io`) | **ELIGIBLE #1 (Free companion template)** | Native search + categories + AI citations (`n8n.io/workflows/*` cited in 5/5 Gemini answers in engine memory). Queries on 2026-12-21: `rental comps` = 1 workflow, `apartments` = 2, `proptech` = 9, `rent` = 26, `real estate` = 94. | Free creator signup; new creators submit 1 template at a time (review ~1 week); verified creator badge + paid templates unlock after 3 approved templates. Requires original reviewed workflow, sticky notes (`### How it works` / `### Setup`), synthetic example data, fresh n8n import test, no secrets or promotional links inside JSON. | $0 listing fee; $0 commission on free templates. | **Blockers:** (1) Current workflow fetches a live Apartments.com snapshot URL instead of synthetic sample data; (2) must import and execute once in a fresh n8n instance before submission; (3) creator portal submission uses `~/.secrets/creators-n8n-io-password.txt` (not exercised in research-only job). **Next safe action:** Follow-up staging job to build a clean synthetic-sample n8n.io companion workflow JSON + submission brief, test in fresh n8n, then submit 1 free template. |
| **Whop Marketplace** (`whop.com`) | **ELIGIBLE #2 (Paid $79 one-time)** | Public indexable product pages (`whop.com/<account>/<product>/`) and catalog API (`GET /api/v1/products?query=real%20estate` returned 20 products on 2026-12-21). Passive discovery is sufficient for a free listing. | Verified active account `biz_9yjg9N1XyXntvc` (`required_actions: []`, 11 existing products, 0 PropTech duplicates). Non-exclusive. Must NOT market as a data-scraping tool or "lifetime access", and must NOT include Gumroad/external checkout links (anti-steering). | $0 listing fee; 2.7% + $0.30 domestic card (+1.5% intl, +1% FX); optional +2% Whop tax remittance; payout fees vary. | **Blocker:** None for account/spend; needs a separate packaging/publish job using the canonical 32,457-byte ZIP (never the stale cache ZIP), adding explicit buyer license terms, and verifying Whop API write scope + public HTTP 200 page. **Next safe action:** Approve follow-up Whop packaging job at $79 one-time. |
| **Listingrail `/packs/` SSR Hub** (`listingrail.com/packs/`) | **ELIGIBLE #3 (Owned indexed discovery + AEO)** | Server-rendered, Google-indexed, already cited by Gemini; bridges Gumroad's JS-only unindexed `/l/pulrzq` checkout page. Currently 404 for `proptech-deal-ops-pack`. | Owned property; requires working browser demo or transparent sample preview, raw-grid calculator check, and explicit snapshot/no-live-scan limits. | $0 | **Blocker:** `packs/` build scripts (`scripts/build_packs_hub.py`, `packs/packs.css`) are currently owned by open PR #196. **Next safe action:** Queue a follow-up SSR buyer guide job after PR #196 merges. |
| **GitHub OSS Starter + Skills.sh** | **ELIGIBLE #4 (Free developer/analyst discovery)** | GitHub search, `llms.txt`, and `skills.sh` directory; zero-dependency MIT Python CLI + sample CSV + calculator formula check linking to the paid pack. | Open-source MIT starter using synthetic sample rows (no third-party scraped rows in the MIT starter). | $0 | **Blocker:** None; out of scope for research-only job. **Next safe action:** Optional follow-up OSS starter job (same pattern as `oss-multi-portal-rental-comps-yield-kit`). |
| **Etsy** (`etsy.com`, digital downloads) | **ELIGIBLE — BLOCKED (account + $0.20 spend + data/AI review)** | High-intent buyer search for "rental property spreadsheet" / "real estate calculator" / "deal analyzer". | Instant downloads allow up to 5 files, max 20 MB each (`.zip` supported; our ZIP is 32 KB). Bulgaria eligible for Etsy Payments. Must be seller-designed; must disclose AI use; AI-generated functional instructions are prohibited; IP infringement prohibited (review Apartments.com rows before uploading). | $0.20 USD listing fee (new spend), 6.5% transaction fee, 4% + EUR 0.30 payment processing (Bulgaria), plus variable one-time shop setup fee. | **Blockers:** (1) No Etsy OAuth credentials (`etsy-token.json`, `etsy-keystring.txt`, `etsy-shared-secret.txt` missing; `web-etsy-com-state.json` exists but engine OAuth is disconnected); (2) $0.20 listing fee + shop setup fee = new spend; (3) verify whether the bundled Apartments.com CSV should be replaced with synthetic rows for Etsy IP safety. **Next safe action:** Defer until Ben connects Etsy OAuth and approves the $0.20 fee. |
| **Notion Marketplace** (`notion.com/marketplace`) | **NOT READY (asset gap + waitlist)** | Native Notion template search and categories. | Requires a live duplicable Notion workspace template, creator profile, paid-template waitlist approval + Stripe onboarding (or free listing linking out). | 8% + $0.40 (+1% FX non-US) for native paid checkout; $0 for free templates. | **Blocker:** `NOTION_TEMPLATE.md` is a Markdown build blueprint, NOT a live duplicable Notion page URL. **Next safe action:** Only eligible if a future job builds and publishes a real duplicable Notion template first. |
| **Payhip** (`payhip.com`) | **BLOCKED (signup + $50 sales Marketplace gate)** | Storefront is indexable, but Payhip Marketplace discovery requires >= $50 USD in prior real sales + accounts team review (~10 days). | Digital products up to 5 GB; EU/UK VAT handled. Public API covers coupons/licenses only (manual product creation). | Free Forever: $0/mo + 5% + processor fees. | **Blocker:** No Payhip account; manual dashboard setup; no native marketplace discovery at $0 sales. **Next safe action:** Defer behind n8n.io and Whop. |
| **Ko-fi** (`ko-fi.com`) | **REJECT / DEFER (no marketplace discovery)** | Link-in-bio shop only; no searchable buyer marketplace. | Digital products allowed; direct PayPal/Stripe payouts. | 5% service fee + processor fees. | **Blocker:** No account; checkout-only with no native discovery. |
| **Creative Fabrica** | **REJECT (business model mismatch)** | Subscription craft/design marketplace. | Subscription-only since 2026-06-01; no individual one-time checkout; portfolio review required. | Subscription download pool only. | **Blocker:** Cannot sell a $79 one-time ops bundle; wrong buyer audience. |
| **Creative Market** | **REJECT (category & margin mismatch)** | Design asset marketplace (fonts, graphics, themes). | Human shop application with design portfolio; ~50% default commission. | ~50% commission + buyer platform fee. | **Blocker:** Wrong category (n8n/CSV ops pack) and 50% cut. |
| **Lemon Squeezy** | **REJECT (platform shutting down)** | Checkout/MoR only; no marketplace discovery. | Stopped accepting new signups 2026-11-16; stops processing transactions **2027-03-31** (`docs.lemonsqueezy.com/migration`). | 5% + $0.50 (sunsetting). | **Blocker:** Platform winding down; never add new listings. |
| **Amazon KDP** | **REJECT (wrong file format)** | Amazon book search. | Accepts eBooks/print books only; cannot deliver `.zip`, `.json`, or `.csv` files. | N/A | **Blocker:** Incompatible format. |

### Checkout-only links (separated from indexed discovery)

- **Gumroad (`https://benthepythondev.gumroad.com/l/pulrzq`)**: existing live checkout ($79, 10% + $0.50 direct / 30% Discover). Raw HTTP GET returns JS-only HTML and `site:benthepythondev.gumroad.com` has 0 indexed pages in engine memory — treat as checkout, not search discovery.
- **Stripe Payment Links / Polar / Payhip (pre-$50) / Ko-fi**: checkout-only surfaces requiring external traffic; do not substitute for indexed marketplaces.

## 3. Beat the leader

### Category SaaS leaders (opened 2026-12-21)

| Competitor (URL) | Users | Price | Rating | Top complaints / verified limits | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [DealCheck](https://dealcheck.io/pricing/) ([App Store](https://apps.apple.com/us/app/dealcheck-analyze-real-estate/id1001869134)) | 350,000+ investors & agents | $0 Starter (5 comps), $10/mo Plus (10 comps), $20/mo Pro | 4.8 / 5 (1.8K App Store ratings) | Free tier caps at 5 comps; App Store reviewer P.Pash notes *"No free resources for Gross Rent or ARV on BRRRRs"* and *"still be UP TO YOU to do due diligence"*; reviewer JimE. asks for portfolio/P&L/rent-roll export. | Delivers 500 editable property-level rental comps rows + open CSV deal calculator + Notion pipeline + n8n sync for $79 one-time, no per-seat subscription or comp cap. |
| [RentCast](https://www.rentcast.io/pricing) ([BNBCalc 2026 review](https://www.bnbcalc.com/reviews/rentcast-review-2026)) | 150M+ property records claimed | $0 Free (5 comps), $12/mo annual ($19/mo monthly, 20 comps); separate API $0–$449/mo | No public aggregate rating on pricing page | Separate bill for web app vs API: BNBCalc review states *"a web app subscription doesn't include API calls, so the API is a second subscription with its own bill"* and warns MCP calls count toward billing. No concession net-effective math. | Single $79 one-time download; includes asking vs net-effective rent and advertised concession math, plus a zero-API-key n8n Google Sheets sync workflow. |
| [HelloData](https://www.hellodata.ai/pricing) | 38,000+ multifamily professionals | $300/mo per user (Standard); Portfolio custom | No public star rating on pricing page | $300/mo/user entry price, limited to 5 saved market surveys on Standard, with Financial Analysis, Query Builder, and Email Report Scheduling billed as add-ons. | Built for solo investors and small acquisitions teams who cannot justify $300/mo/seat: one-time $79 pack with net-effective rent math, calculator, Notion blueprint, and n8n workflow. |

### n8n.io workflow library rivals (opened via `api.n8n.io` + HTTP 200 verified 2026-12-21)

| Competitor (URL) | Views | Price | Top gaps / requirements | What ours does about it |
| --- | --- | --- | --- | --- |
| [Extract real estate listings with Snapshot Site, OpenAI, and Google Sheets](https://n8n.io/workflows/17246/) | 350 | Free | Requires paid Snapshot Site + OpenAI API keys and scrapes rendered HTML; no net-effective rent or concession math. | Core n8n nodes only (`scheduleTrigger`, `httpRequest`, `code`, `googleSheets`); zero paid API keys; outputs 17 structured comp + concession columns. |
| [Send monthly rent and sales market updates to Slack with Rentcast and Supabase](https://n8n.io/workflows/16914/) | 39 | Free | Requires paid RentCast API + Supabase + Slack; ZIP-level aggregates only, no property-level comps or underwriting calculator. | Property-level comp rows synced directly to Google Sheets, paired with a Notion pipeline blueprint and live-formula deal calculator. |
| [Compare rental estimates from Zillow, HUD FMR and Rentometer with GPT-4.1](https://n8n.io/workflows/15472/) | 37 | Free | Only `rental comps` match on n8n.io; requires OpenAI GPT-4.1 + Rentometer + Zillow/HUD APIs; estimates only, no move-in concession adjustment. | Deterministic CSV parser with explicit asking-to-net-effective concession math and zero LLM/API token cost per run. |

## 4. Separate lifecycle & outcome status

- **Research:** Complete (2026-12-21).
- **Staged destination package:** `false` (research-only job; no destination packaging performed).
- **Submitted:** `false`.
- **Verified public new listing:** `false` (`publicBuyerUrl: null`).
- **Outcomes:** Referral `0`, First use `0`, Paid `0` ($0.00; source Gumroad remains live at $79 with 0 sales).

## 5. Official sources checked 2026-12-21

- n8n submission guidelines: https://docs.n8n.io/contribute/create-templates/submission-guidelines/
- n8n creator hub FAQ: https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help
- n8n Self-Serve Terms: https://n8n.io/legal/self-serve-terms/
- Whop fees: https://docs.whop.com/fees and https://whop.com/pricing/
- Whop prohibited businesses: https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md
- Etsy eligibility & AI rules: https://help.etsy.com/hc/en-us/articles/360024112614-What-Can-I-Sell-on-Etsy
- Etsy digital listing rules: https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings
- Etsy fees: https://help.etsy.com/hc/en-us/articles/360035902374-Etsy-Fee-Basics
- Payhip Marketplace eligibility: https://help.payhip.com/article/307-marketplace
- Lemon Squeezy shutdown notice: https://docs.lemonsqueezy.com/migration
- Gumroad pricing: https://gumroad.com/pricing
- Notion Marketplace: https://www.notion.com/marketplace
