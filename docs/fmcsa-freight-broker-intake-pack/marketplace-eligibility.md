# Marketplace eligibility: FMCSA Freight Broker Intake & Carrier Vetting Ops Pack (`factory_bundles:fmcsa-freight-broker-intake-pack`)

Date: 2026-12-25
Source store: factory_bundles / Gumroad (`iI_kgxryP2lcjV7uaH6yhA==`)
Live checkout: https://benthepythondev.gumroad.com/l/wycmc ($99 one-time)

Research only: no packaging, upload, post, spend, signup, outreach, or permission change was performed. The manifest fields `storeIds`, `testCommand`, and `deployCommand` were absent; they were not guessed.

## 1. Product verification (files, quality, rights, and existing placements)

### Canonical archive and live Gumroad verification (2026-12-25)

- **Repo canonical archive:** `products/fmcsa-freight-broker-intake-pack/files/fmcsa-freight-broker-intake-pack.zip` (built deterministically by `scripts/build_fmcsa_freight_broker_pack.py`) — **25,724 bytes**, SHA-256 `20162ac4d38d8ea73d57ab805f3b4e17faf1201b8f8328344934d9f58821719d`.
- **Freshness check:** `python3 scripts/build_fmcsa_freight_broker_pack.py --check` returned `PASS committed pack is current`.
- **Live Gumroad seller API + ZIP audit:** `python3 scripts/audit_fmcsa_freight_broker_pack.py --json` downloaded the live Gumroad attachment (`fmcsa-freight-broker-intake-pack.zip`, 25,724 bytes, SHA-256 `20162ac4d38d8ea73d57ab805f3b4e17faf1201b8f8328344934d9f58821719d`) and passed every check (`"ok": true`, `"findings": []`, published `true`, price `9900` cents / `$99`, `sales_count: 0`, `sales_usd_cents: 0.0`, 8 tags: `notion template`, `freight broker`, `n8n workflow`, `csv dataset`, `fmcsa compliance`, `carrier vetting`, `carrier onboarding`, `trucking ops`, 2000x2000 PNG cover attached).
- **Unit test suite:** `python3 -m unittest discover -s tests -p 'test_*fmcsa*.py' -v` passed **33/33** tests in 1.868s.
- **Note on `/opt/income-engine` path:** `/opt/income-engine/data/factories/high_aov_bundle/fmcsa-freight-broker-intake-pack` and `/home/paseo/.cache/income-engine/factories/high_aov_bundle/fmcsa-freight-broker-intake-pack` are not mounted on this worker host; the canonical deterministic source and committed ZIP live in this repository and match the live Gumroad download byte-for-byte.

### File-by-file quality audit (canonical 25,724-byte ZIP)

1. `fmcsa-freight-broker-intake-pack_workflow.json` (7,788 bytes): working 7-node n8n workflow (`Daily Intake Sync` -> `Vetting Rules` -> `Read Carrier Intake` -> `Score & Decide` -> `Is Hold?` -> `Append Hold Queue` / `Append Vetting Log`). Starts `active: false`, `pinData: {}`, uses core `n8n-nodes-base.*` nodes only, `YOUR_SPREADSHEET_ID` placeholder, zero embedded credentials. Executing `Score & Decide` via Node (`scripts/run_n8n_code_node.mjs`) on all 600 rows matches Python `evaluate()` 100% (`239 PASS`, `201 REVIEW`, `160 HOLD`). Note for n8n.io Creator Hub: the workflow currently has **0 sticky notes** and reads Google Sheets (`YOUR_SPREADSHEET_ID`) rather than a self-contained synthetic trigger node.
2. `fmcsa-freight-broker-intake-pack_sample_600.csv` (98,656 bytes): 600 synthetic carrier intake rows across 17 columns (`intake_id`, `carrier_legal_name`, `mc_number`, `dot_number`, `state`, `fleet_size`, `authority_status`, `authority_granted_date`, `insurance_on_file`, `insurance_limit_usd`, `insurance_expiry`, `commodity`, `intake_source`, `last_verified_at`, `vetting_decision`, `risk_score`, `hold_reason`). Exercises all 9 hard/soft vetting rules with zero placeholder stubs and zero real carrier PII.
3. `fmcsa-freight-broker-intake-pack_calculator.csv` (1,022 bytes): 6 `Input` rows and 6 live-formula `Model` rows (`=B2*(B4-B5)/60` = 100.00 h/mo; `=B7*B3` = $3,200.00/mo labor; `=B8+B6` = $3,700.00/mo total value; `=B10/(B9/30)` = 0.80 days payback; `=B9*12-B10` = $44,301.00/yr net; `=B2*12` = 7,200 rows/yr). Note: row 6 cites Descartes MyCarrierPortal's old $500/mo starting price; live check on 2026-12-25 shows Descartes MyCarrierPortal now starts at **$650/month** (`https://www.mycarrierportal.com/features/pricing/`).
4. `NOTION_TEMPLATE.md` (4,874 bytes): detailed 3-database Markdown blueprint (`Carrier Intake Pipeline`, `Vetting Log`, `Insurance & Authority Follow-Ups`), 6 saved views, and Notion formula syntax (`dateBetween`, `dateAdd`). However, it is a **Markdown specification**, not a live duplicable Notion page URL.
5. `PLAYBOOK.md` (6,550 bytes): 15-minute quickstart, rule breakdown, column dictionary, FMCSA QCMobile connection guide, explicit synthetic-data and not-legal-advice disclaimers, 60-day money-back guarantee, support email, and license clause.

### Rights, data lineage, and compliance

- **Original authored assets:** All 5 files in the ZIP are deterministically generated original works authored in this repository. Gumroad is non-exclusive.
- **Zero third-party scraping or PII risk:** Every carrier legal name, MC number, and DOT number in the 600-row CSV is deterministically generated synthetic test data (`ADJECTIVES` + `NOUNS` + `SUFFIXES`). No live FMCSA carrier records or third-party portal rows are bundled.
- **FMCSA data terms:** Underlying U.S. federal FMCSA safety/authority records are public-domain federal records; the pack does not bundle an FMCSA QCMobile `webKey` and instructs buyers to supply their own Login.gov-issued `webKey` or verify directly on official FMCSA SAFER / QCMobile sources before tendering loads.
- **Buyer license gap:** `PLAYBOOK.md` states *"License: one team, unlimited internal carriers; resale or redistribution of the files is not allowed"*, and `config/fmcsa-freight-broker-intake-pack.json` records the same license, but there is no standalone `LICENSE` file inside the ZIP.
- **No legal advice / no false claims:** `PLAYBOOK.md` explicitly states the pack is not legal advice, not a hosted SaaS portal, and not live FMCSA carrier leads.

### Existing placements verified live on 2026-12-25

| Placement | URL / ID | HTTP | Live State & Critical Findings |
| --- | --- | --- | --- |
| **Gumroad product** | https://benthepythondev.gumroad.com/l/wycmc (`iI_kgxryP2lcjV7uaH6yhA==`) | 200 | Live, published, $99 one-time, 0 sales, 25,724-byte canonical ZIP verified byte-for-byte |
| **Whop product (EXISTING STUB!)** | https://whop.com/content-rewards-45f2/fmcsa-freight-broker-intake-carrier-vetting-ops-pack/ (`prod_vvohedvUuLjK6`, `plan_AWF6ieK9xweFu`) | 200 | **ALREADY EXISTS** on `biz_9yjg9N1XyXntvc` (created `2026-12-24T23:56:12Z`, $99 one-time, 0 members), **NOT buyer-ready**: `headline` & `description` are raw stub `"FMCSA Freight Broker Intake & Carrier Vetting Ops Pack (factory_bundles)"`, `experiences: []` (zero files/ZIP attached!), `logo_url: null`, `marketplace_status: "not_available"`. **Do NOT create a duplicate Whop product.** |
| **GitHub Pages pack buyer guide** | https://benthepythondev00.github.io/packs/fmcsa-freight-broker-intake-pack/ | 200 | Live static page (`noindex` host; canonical points to Listingrail) |
| **GitHub Pages SEO comparison guide** | https://benthepythondev00.github.io/packs/best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa/ | 200 | Live static page (`noindex` host) |
| **Listingrail SSR pack page** | https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/ | **404** | **Not deployed live** on the indexed Listingrail domain yet |
| **n8n.io workflow library** | `https://api.n8n.io/api/templates/search` | 200 | 0 matching `benthepythondev` workflows; `fmcsa` returns only **1** workflow total (`#22715`) |
| **Etsy shop** | `etsy.com` | N/A | Disconnected (`etsy-token.json`, `etsy-keystring.txt`, `etsy-shared-secret.txt` absent in `~/.secrets`) |

## 2. Destination-by-destination eligibility matrix

### Indexed searchable marketplaces & free organic entry points

| Destination | Verdict | Buyer discovery | Official eligibility & rules (verified 2026-12-25) | Costs | Blocker & next safe action |
| --- | --- | --- | --- | --- | --- |
| **n8n.io Workflow Library** (`creators.n8n.io`) | **ELIGIBLE #1 (Free companion template)** | Native search, categories, and top AI-answer citations (`n8n.io/workflows/*`). Live API queries on 2026-12-25: `fmcsa` = **1** workflow (`#22715`), `trucking` = **2**, `carrier vetting` = **3**, `carrier onboarding` = **3**, `freight broker` = **6** — zero do deterministic FMCSA PASS/REVIEW/HOLD carrier vetting. | Free creator account; new creators submit 1 template at a time (~1 week review); verified creator badge + paid templates unlock after 3 approved templates. Requires sticky notes (yellow overview `### How it works` / `### Setup` + section notes for 4+ nodes), synthetic sample data, fresh n8n import test, no secrets or promotional/Gumroad links in JSON or description. Non-exclusive (`n8n.io/legal/self-serve-terms/`). | $0 listing fee; $0 commission on free templates. | **Blockers:** (1) Current `workflow.json` has 0 sticky notes and relies on a Google Sheet (`YOUR_SPREADSHEET_ID`) instead of a runnable synthetic sample trigger; (2) must be imported and executed once in a fresh n8n instance before submission; (3) no n8n creator credentials in `~/.secrets` (requires Ben's creator login at `creators.n8n.io`). **Next safe action:** Queue a follow-up staging job to add compliant sticky notes and a self-contained synthetic sample input node (preserving 100% parity with `Score & Decide`), then import-test and submit 1 free template. |
| **Whop Marketplace** (`whop.com`, existing `prod_vvohedvUuLjK6`) | **ELIGIBLE #2 — IN-PLACE COMPLETION ONLY (do not duplicate)** | Public indexable Whop pages + Whop Marketplace catalog once `marketplace_status` is enabled and product is verified. | Existing product `prod_vvohedvUuLjK6` already exists on verified account `biz_9yjg9N1XyXntvc` (`$99.00` one-time, `plan_AWF6ieK9xweFu`). Non-exclusive. Must NOT include Gumroad/off-platform checkout links (anti-steering), data-scraping claims, or "lifetime access" claims (`docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md`). | $0 listing fee; 2.7% + $0.30 domestic card (+1.5% intl, +1% FX); optional +2% Whop tax remittance (`docs.whop.com/fees`). | **Blockers:** Existing live stub `prod_vvohedvUuLjK6` has `experiences: []` (no ZIP delivery attached!), raw `(factory_bundles)` stub copy, `logo_url: null`, and `marketplace_status: "not_available"`. **Next safe action:** Queue a follow-up in-place Whop completion job to update `prod_vvohedvUuLjK6` with clean non-steering copy, 2000x2000 cover, canonical 25,724-byte ZIP fulfillment experience, and Marketplace visibility — never create a second Whop product. |
| **Listingrail `/packs/` SSR Hub** (`listingrail.com/packs/`) | **ELIGIBLE #3 (Owned indexed discovery + AEO)** | Server-rendered, Google-indexed hub that bridges Gumroad's JS-only checkout page. Source HTML already exists in repo (`packs/fmcsa-freight-broker-intake-pack/index.html` and `packs/best-fmcsa-freight-broker-intake-carrier-ops-n8n-workflow-templa/index.html`) and passes 33/33 unit tests, but live URL returns **404**. | Owned domain; no third-party approval needed. | $0 | **Blocker:** `https://listingrail.com/packs/fmcsa-freight-broker-intake-pack/` returns HTTP 404 (not synced/deployed to Listingrail Nginx/SSR hub yet; also update MyCarrierPortal comparison price from $500/mo to $650/mo when synced). **Next safe action:** Queue a deploy/sync follow-up to publish the existing `packs/fmcsa-freight-broker-intake-pack/` page on `listingrail.com/packs/`. |
| **GitHub OSS Starter + Skills.sh** | **ELIGIBLE #4 (Free developer/ops discovery)** | GitHub search, `llms.txt`, and `skills.sh` directory. | Free MIT Python CLI implementing the deterministic PASS/REVIEW/HOLD carrier vetting rules on synthetic CSV rows, linking to the $99 pack with `utm_source=github_oss`. | $0 | **Blocker:** None; out of scope for research-only job. **Next safe action:** Optional follow-up OSS starter job (zero spend, zero third-party data risk). |
| **Etsy Digital Downloads** (`etsy.com`) | **BLOCKED (account + $0.20 spend + AI disclosure)** | High-intent buyer search for "freight broker spreadsheet", "carrier onboarding template", "trucking compliance tracker". | Instant downloads support up to 5 files, max 20 MB each (`.zip` supported; ours is 25.7 KB). Seller-designed digital files allowed; mandatory AI disclosure; AI-generated functional instructions prohibited. Zero third-party data risk since CSV is 100% synthetic. | $0.20 USD listing fee (new spend), 6.5% transaction fee, payment processing (4% + EUR 0.30 Bulgaria), plus variable shop setup fee. | **Blockers:** (1) No Etsy OAuth credentials in `~/.secrets`; (2) $0.20 listing fee + shop setup fee = new spend. **Next safe action:** Defer until Ben connects Etsy OAuth and approves the $0.20 listing fee. |
| **Notion Marketplace** (`notion.com/marketplace`) | **BLOCKED (asset gap + waitlist)** | Native Notion template search and categories. | Requires a live duplicable Notion workspace URL, creator profile, and paid-template waitlist + Stripe onboarding (or free listing). | $0 for free templates; 8% + $0.40 (+1% FX non-US) for native paid checkout. | **Blocker:** `NOTION_TEMPLATE.md` is a Markdown build specification, NOT a live duplicable Notion page URL. **Next safe action:** Do not submit unless a future job builds and publishes a real duplicable Notion workspace first. |
| **Payhip** (`payhip.com`) | **BLOCKED (signup + $50 sales gate)** | Storefront is indexable, but Payhip Marketplace discovery requires >= $50 USD in prior real sales + accounts team review (`help.payhip.com/article/307-marketplace`). | Digital downloads up to 5 GB; EU/UK VAT handled. No public product-creation API (manual dashboard). | Free Forever: $0/mo + 5% + processor fees. | **Blocker:** No Payhip account; manual setup; zero native marketplace discovery at $0 sales. **Next safe action:** Defer behind n8n.io and Whop. |
| **Lemon Squeezy** | **REJECT (platform shutting down)** | Checkout/MoR only; no marketplace discovery. | Stopped accepting new signups 2026-11-16; stops processing transactions **2027-03-31** (`docs.lemonsqueezy.com/migration`). | 5% + $0.50 (sunsetting). | **Blocker:** Platform winding down; never add new listings. |
| **Creative Fabrica / Creative Market / Amazon KDP** | **REJECT (format & model mismatch)** | Craft/design subscription pool, design-asset marketplace (50% cut), or books-only store. | Incompatible with a $99 one-time n8n/CSV B2B freight ops ZIP bundle. | N/A | **Blocker:** Category, format, or business-model mismatch. |

### Checkout-only links (separated from indexed discovery)

- **Gumroad (`https://benthepythondev.gumroad.com/l/wycmc`)**: live $99 one-time checkout (10% + $0.50 direct / 30% Discover; `gumroad.com/pricing`). JS-rendered checkout destination rather than an indexed search discovery surface.
- **Whop bare checkout (`https://whop.com/checkout/plan_AWF6ieK9xweFu`)**: checkout link only until `prod_vvohedvUuLjK6` is completed with fulfillment files, copy, cover, and Marketplace discovery enabled.

## 3. Beat the leader

### Category SaaS & workflow leaders (opened & verified HTTP 200 on 2026-12-25)

| Competitor (URL) | Users / Views | Price | Rating | Top complaints / verified limits | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [Descartes MyCarrierPortal](https://www.mycarrierportal.com/features/pricing/) | Enterprise broker/3PL base | **Starting: $650 / month** (live check 2026-12-25; up from $500/mo) | No public star rating on pricing page | High recurring floor ($7,800+/year) and hosted portal lock-in; overkill for solo brokers or small brokerages vetting carriers in Sheets/Notion. | One-time $99 download with self-owned n8n workflow, editable rules node, 600-row test dataset, and Notion blueprint — $0/mo software fee. |
| [Truckstop Carrier Hub](https://truckstop.com/product/carrier-hub/) | Truckstop broker network | **Starting at $99 / month** (Carrier Hub Basic; higher tiers quote-based) | No public star rating on product page | Page notes *"Brokers spend real time bouncing between FMCSA, insurance certificates, internal spreadsheets, and a half dozen carrier portals."* Recurring monthly fee tied to Truckstop's hosted ecosystem. | Same $99 price **one-time** instead of every month; automates PASS / REVIEW / HOLD scoring directly on your own Google Sheet and Notion workspace with zero vendor lock-in. |
| [n8n.io #22715: Log new FMCSA trucking carriers daily with Apify and Google Sheets](https://n8n.io/workflows/22715-log-new-fmcsa-trucking-carriers-daily-with-apify-and-google-sheets/) | 19 views (only `fmcsa` workflow on n8n.io) | Free template (requires paid Apify actor usage) | No per-template star rating on n8n.io | Only fetches/appends new Texas carriers via `dedicated_crest/fmcsa-trucking-carrier-leads` Apify actor ("limits results to 500"); no carrier vetting rules, no insurance expiry or limit check, no PASS/REVIEW/HOLD routing or risk score. | Provides deterministic 9-rule PASS / REVIEW / HOLD scoring (0–100 risk score), Hold Queue vs Vetting Log branching, 600-row synthetic test fixture, ROI calculator, and Notion blueprint — zero third-party actor required to test and run. |

Additional n8n.io freight/carrier workflows verified on 2026-12-25:
- [n8n.io #20910: Score new US trucking carrier leads from Apify with OpenAI, Sheets and Slack](https://n8n.io/workflows/20910-score-new-us-trucking-carrier-leads-from-apify-with-openai-sheets-and-slack/) (2 views, free; requires Apify + OpenAI + Sheets + Slack; outbound lead scoring, not broker compliance intake vetting).
- [n8n.io #16876: Send ranked freight quote PDFs with GPT-4o, Google Sheets, Gmail and PDFShift](https://n8n.io/workflows/16876-send-ranked-freight-quote-pdfs-with-gpt-4o-google-sheets-gmail-and-pdfshift/) (77 views, free; requires OpenAI GPT-4o + PDFShift + Gmail; freight quoting, not carrier compliance vetting).
- [n8n.io #4757: CO2 emissions of freight shipments with Carbon Interface API and GPT-4o](https://n8n.io/workflows/4757-co2-emissions-of-freight-shipments-with-carbon-interface-api-and-gpt-4o/) (405 views, free; carbon emissions calculation, not carrier onboarding).

### Voice of the customer (verified HTTP 200 quotes on 2026-12-25)

- **n8n Community freight ops builder** ([topic 339909](https://community.n8n.io/t/built-a-freight-carrier-pdf-invoice-auditor-in-n8n-ai-extraction-deterministic-js-rate-card-math/339909)): *"Sharing a production workflow we built at Anee Flow for freight brokers and 3PL finance teams who manually check hundreds of carrier PDF invoices against contracted rate cards every week."* (Highlights why freight broker teams prefer **deterministic JS rule math** in n8n over pure LLM guessing.)
- **Truckstop Carrier Hub problem statement** ([truckstop.com/product/carrier-hub/](https://truckstop.com/product/carrier-hub/)): *"Brokers spend real time bouncing between FMCSA, insurance certificates, internal spreadsheets, and a half dozen carrier portals."*

## 4. Separate lifecycle & outcome status

- **Research:** Complete (2026-12-25).
- **Staged destination package:** `false` (research-only job; no packaging performed).
- **Submitted:** `false`.
- **Verified public new listing:** `false` (`publicBuyerUrl: null`; existing Whop stub `prod_vvohedvUuLjK6` is not buyer-ready and not counted as a completed cross-listing).
- **New spend:** `$0.00`.
- **Outcomes:** Referral `0`, First use `0`, Paid `0` ($0.00; source Gumroad remains live at $99 with 0 sales).

## 5. Official sources checked 2026-12-25

- n8n creator hub FAQ: https://support.n8n.io/article/becoming-an-n8n-template-creator-and-getting-help (HTTP 200)
- n8n Self-Serve Terms: https://n8n.io/legal/self-serve-terms/ (HTTP 200)
- Whop fees: https://docs.whop.com/fees (HTTP 200)
- Whop prohibited businesses: https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md (HTTP 200)
- Payhip Marketplace eligibility: https://help.payhip.com/article/307-marketplace (HTTP 200)
- Lemon Squeezy shutdown notice: https://docs.lemonsqueezy.com/migration (HTTP 200)
- Gumroad pricing: https://gumroad.com/pricing (HTTP 200)
- Notion Marketplace: https://www.notion.com/marketplace (HTTP 200)
- Descartes MyCarrierPortal pricing: https://www.mycarrierportal.com/features/pricing/ (HTTP 200)
- Truckstop Carrier Hub: https://truckstop.com/product/carrier-hub/ (HTTP 200)
- n8n.io workflow #22715: https://n8n.io/workflows/22715-log-new-fmcsa-trucking-carriers-daily-with-apify-and-google-sheets/ (HTTP 200)
- n8n.io workflow #20910: https://n8n.io/workflows/20910-score-new-us-trucking-carrier-leads-from-apify-with-openai-sheets-and-slack/ (HTTP 200)
- n8n.io workflow #16876: https://n8n.io/workflows/16876-send-ranked-freight-quote-pdfs-with-gpt-4o-google-sheets-gmail-and-pdfshift/ (HTTP 200)
- n8n Community freight ops thread: https://community.n8n.io/t/built-a-freight-carrier-pdf-invoice-auditor-in-n8n-ai-extraction-deterministic-js-rate-card-math/339909 (HTTP 200)
