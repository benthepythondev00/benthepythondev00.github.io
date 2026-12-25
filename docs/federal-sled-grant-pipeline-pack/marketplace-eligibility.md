# Cross-List Marketplace Eligibility Research: Federal and SLED grant revision review for n8n (manual kit)

Date: 2026-12-25
Product Slug: `federal-sled-grant-pipeline-pack`
Gumroad Product ID: `OtFANfDvJ9tRHDkY1Bl6IQ==` (`cjbfx`)
Live Checkout URL: https://benthepythondev.gumroad.com/l/cjbfx
Scope: Research only. No packaging, upload, post, spend, signup, outreach, or permission change was performed.
Manifest fields missing and not guessed: `storeIds`, `testCommand`, `deployCommand`. Also verified that manifest `repoPath` (`/opt/income-engine/data/factories/high_aov_bundle/federal-sled-grant-pipeline-pack`) does not exist on disk.

## 1. Verified Product Files, Quality, and Rights

Verified directly by downloading both live ZIP attachments from the Gumroad v2 API on 2026-12-25 and executing the n8n workflow nodes locally with `node scripts/run_n8n_code_node.mjs`.

### 1.1 Primary Deliverable: `START-HERE-federal-sled-grant-pipeline-pack.zip`
- Size: `6,506` bytes
- SHA-256: `e11f4604858b776e3134ffe5bda555feec5fd62828d3fef0c37c2e5057729566`
- Archive integrity (`zipfile.testzip()`): `None` (clean)
- Contents (6 files):
  - `START_HERE.md` (1,763 bytes, 22 lines): step-by-step manual instructions, 10% inclusive threshold explanation, explicit no-live-feed disclosure.
  - `review_workflow.json` (3,245 bytes): 3-node inactive (`"active": false`) n8n workflow (`Run example` manualTrigger, `Sample observations` code node with 4 built-in observations for `sample-1`, `Flag material changes` code node).
  - `observations.csv` (34,683 bytes, 500 synthetic rows + header `id,entity_name,award_ceiling,unit,captured_at`).
  - `expected.csv` (224 bytes, 2 expected flags + header).
  - `review_queue.csv` (550 bytes, 2 rows + header; plain CSV worksheet, not a Notion workspace).
  - `time_budget.csv` (114 bytes, 6 lines; working formula `=B2*B3/60*B4-B5`).
- Live execution verification (`node scripts/run_n8n_code_node.mjs`):
  - Built-in 4 observations (`sample-1`, Library equipment grant 1: 50,000 -> 60,000 -> 60,000 -> 45,000 USD): produces 2 flags (`+20%` and `-25%`, flat repeat suppressed), matching `expected.csv` exactly.
  - Full 500 synthetic rows (`observations.csv`): produces `250` flags cleanly without credentials.

### 1.2 Legacy Reference Archive: `federal-sled-grant-pipeline-pack.zip`
- Size: `6,676` bytes
- SHA-256: `354c727d05281b5c63229f653252482d17d6f836c8f942f78f043aa4cc28de53`
- Archive integrity (`zipfile.testzip()`): `None` (clean)
- Contents (5 legacy files): `federal-sled-grant-pipeline-pack_workflow.json` (1,260 bytes, empty `parameters: {}` on all 3 nodes), `federal-sled-grant-pipeline-pack_sample_500.csv` (48,373 bytes, generic `metric_value` column), `NOTION_TEMPLATE.md` (182 bytes, 6 bullet lines; not a duplicable Notion template), `federal-sled-grant-pipeline-pack_calculator.csv` (346 bytes), `PLAYBOOK.md` (629 bytes).
- Note: Both the Gumroad description and `START_HERE.md` explicitly direct buyers to use `START-HERE` and leave the legacy archive disabled.

### 1.3 Free MIT Starter Repo
- Repository: https://github.com/benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter (HTTP 200)
- License: `MIT` (`LICENSE` file verified)
- Quality: Cloned shallow on 2026-12-25; `python3 -m unittest discover -s tests -v` passed `19/19` tests in `0.563s`.
- Discovery gap: `topics: []` (zero GitHub topics configured) and 0 stars.

### 1.4 Rights, Licensing, and Quality Gaps
- **Distribution rights:** Original code, synthetic data, and documentation authored by Ben (`benthepythondev00`). Gumroad is non-exclusive; Ben holds full rights to cross-list on other marketplaces.
- **Rights gap in paid ZIPs:** Neither paid ZIP includes a `LICENSE` file, and the Gumroad description states no buyer license terms (personal vs commercial use, no resale). A future packaging job should add a clear `LICENSE.txt` inside the ZIP before uploading to any paid store.
- **n8n Creator Hub quality gap:** `review_workflow.json` contains no `n8n-nodes-base.stickyNote` nodes. n8n Creator Hub guidelines require descriptive sticky notes and step-by-step setup documentation.
- **AI disclosure:** Gumroad states `"Created with AI assistance."` Keep this disclosure on every destination (mandatory on itch.io; verified-by-author policy on n8n Creator Hub).

## 2. Existing Placements Checked Live (2026-12-25)

| Surface | URL / ID | Live Status | Verified Finding |
| --- | --- | --- | --- |
| Gumroad | https://benthepythondev.gumroad.com/l/cjbfx (`OtFANfDvJ9tRHDkY1Bl6IQ==`) | HTTP 200 | Live, published, $89 one-time, 0 sales, 6 tags. Gumroad Discover locked until $100 genuine non-self sales. |
| Whop | https://whop.com/content-rewards-45f2/federal-and-sled-grant-revision-review-for-n8n-manual-kit/ (`prod_WIBrEI30TdJq9`, `plan_FVl1MIIN3XzaT`) | HTTP 200 (ALREADY EXISTS - STUB) | Created 2026-12-24T23:56:41Z under `biz_9yjg9N1XyXntvc`. Live $89 checkout (`https://whop.com/checkout/plan_FVl1MIIN3XzaT`) with `experiences: []` (zero files attached), placeholder description `(factory_bundles)`, `logo_url: null`, and `marketplace_status: "not_available"`. Do NOT create a duplicate listing. |
| Listingrail Packs Hub | https://listingrail.com/packs/ | HTTP 200 (hub) / **HTTP 404 (3 pack pages)** | All three pack URLs (`/packs/best-federal-sled-grant-pipeline-ops-n8n-workflow-template/`, `/packs/federal-sled-grant-pipeline/`, `/packs/federal-sled-grant-pipeline.md`) returned HTTP 404 on 2026-12-25 (previously HTTP 200 on 2026-12-20). |
| GitHub Pages OSS Landing | https://benthepythondev00.github.io/federal-sled-grant-pipeline-ops-pack/ | HTTP 200 | Live (`noindex,follow`), links free MIT CLI and $89 Gumroad pack. |
| GitHub Free Starter Repo | https://github.com/benthepythondev00/federal-sled-grant-pipeline-ops-pack-starter | HTTP 200 | Live, MIT, 19/19 tests pass, `topics: []`. |
| Public Postman Workspace | https://www.postman.com/benthepythondev0/federal-and-sled-grant-pipeline-starter/overview | HTTP 200 | Live public workspace for the free starter local JSON API. |
| NLWeb / Schema.org MCP | https://factory-bundles-nlweb.netlify.app/llms.txt | HTTP 200 | Live agent-discovery index. |

## 3. Destination-by-Destination Eligibility Matrix (Bulgaria / EU Seller, $0 New Spend)

| Destination | Buyer Discovery | Official Eligibility & Seller Rules | Costs / Fees | Existing Listing / Duplicate Check | Manual Steps / Blockers | Next Safe Action |
| --- | --- | --- | --- | --- | --- | --- |
| **Whop Marketplace** (`whop.com`, Discover) | Native Whop Discover search + categories + direct checkout. | Open to EU/Bulgaria sellers; verified API key (`whop-api-key.txt`) and company (`biz_9yjg9N1XyXntvc`) already exist. Keep checkout native (no Gumroad links in Whop copy). | $0/mo; 2.7% + $0.30 domestic cards (+1.5% international, +1% FX) per https://docs.whop.com/fees and https://whop.com/network/pricing/. | **ALREADY EXISTS** (`prod_WIBrEI30TdJq9`, created 2026-12-24) as an incomplete stub with `experiences: []` and `marketplace_status: "not_available"`. | No new signup needed; Whop Discover verification requires real description, logo, and attached digital file experience. | **REPAIR EXISTING (`prod_WIBrEI30TdJq9`)**: queue a follow-up job to attach `START-HERE` ZIP + `LICENSE.txt`, replace placeholder description/logo, and request Discover listing. Never create a duplicate. |
| **n8n Creator Hub (Free Template)** (`n8n.io/workflows/`) | High-intent native n8n library search, in-app install picker, and strong AI-answer citations (`grant`: 12 workflows, `grants.gov`: 2, `tender`: 29). | Free creator account at https://n8n.io/creators/ (`creators.n8n.io/dashboard`). New creators submit 1 template at a time. Requires descriptive node names, sticky notes, step-by-step docs, zero hardcoded secrets, and full test pass. AI assistance allowed if verified. | $0 listing fee, $0 platform fee. | Not listed on n8n.io (checked `api.n8n.io/api/templates/search` for `grant` and `grants.gov`). | (1) No n8n creator credentials/session in `~/.secrets` (checked); Ben must sign in once at `https://creators.n8n.io/dashboard`. (2) Add sticky notes and fresh n8n import check in a staging follow-up. | **ELIGIBLE #1 NEW MARKETPLACE**: queue a follow-up job to stage a sticky-noted free n8n template package (MIT/free companion) and request one creator login/submission. |
| **n8n Creator Hub (Paid Template)** (`n8n.io/workflows/`) | Same native n8n library + AI citations (paid templates supported after verification). | Requires **Verified Creator** status (3 approved free templates first) per https://n8n.io/creators/. Creator self-manages payment and delivery. | $0 to list (payment processor fees on creator checkout). | Not listed. | Blocked until 3 free templates are approved on Ben's n8n Creator account. | **DEFER**: unlock via 3 approved free n8n templates across eligible factory bundles first. |
| **GitHub Search + Releases** (`github.com`) | Native GitHub Search, topic pages, and release feeds. | Open, non-exclusive; existing MIT repo `federal-sled-grant-pipeline-ops-pack-starter` already live. | $0. | Repo live, but `topics: []` and no tagged release. | None (existing GitHub access). | **ELIGIBLE FREE DISCOVERY**: add relevant topics (`n8n`, `n8n-workflow`, `grants-gov`, `federal-grants`, `sled`, `grant-management`, `python-cli`) and a `v1.0.0` release in a follow-up. |
| **itch.io** (`itch.io`, Tools / Developer Assets) | Indexed tag/category browse and search (primarily indie/dev tools; lower B2B grant-ops density). | Open globally (Bulgaria/EU supported; itch.io-collected payouts handle EU VAT). Mandatory Generative AI disclosure required or asset is excluded from browse indexing. | $0 listing; open revenue share (0% to 10% default) + ~2.9% + $0.30 processing. | Not listed; no itch.io session in `~/.secrets`. | Manual creator account signup and payout setup required. | **DEFER (SECONDARY)**: only consider after n8n.io free template and Whop repair are live. |
| **Notion Marketplace** (`app.notion.com/marketplace`) | Native Notion template gallery search and categories. | Requires a real, duplicable Notion workspace template, creator profile waitlist approval, and Stripe onboarding (8% + $0.40 native fee). | $0 to list free; 8% + $0.40 on paid native sales (+1% FX). | Not listed. | **Format blocker**: `NOTION_TEMPLATE.md` is 182 bytes (6 bullet lines) and `review_queue.csv` is a plain CSV. No duplicable Notion template exists. | **REJECT FOR CURRENT FILES**: ineligible unless a real duplicable Notion workspace is built first. |
| **Etsy** (`etsy.com`) | Native Etsy search and categories (weak B2B n8n JSON buyer fit). | Etsy Creativity Standards require original human-designed digital items; EU/Bulgaria seller supported. | $0.20 listing fee per 4 months + one-time shop setup fee + 6.5% transaction fee + processing. | Not listed; no Etsy shop/OAuth in `~/.secrets`. | Violates **no new spend** rule ($0.20 listing + setup fee) and requires manual shop signup/KYC. | **REJECT NOW**: upfront fee violates $0 spend gate and poor buyer-task fit. |
| **Make.com / Zapier Templates** | Native Make / Zapier galleries. | Requires native Make blueprints or Zapier Zaps. | N/A | Not listed. | **Format blocker**: deliverable is an n8n-specific JavaScript Code node workflow. | **REJECT**: platform-incompatible format. |
| **Payhip / Ko-fi / Lemon Squeezy / Polar.sh** | Checkout/MoR links only; no meaningful cold-buyer marketplace discovery for n8n kits. | Checkout platforms (Lemon Squeezy also sunsetting/restricted). | 0% to 5% + payment processing. | Not listed. | No native buyer discovery; checkout-only duplicates Gumroad without new organic reach. | **REJECT AS MARKETPLACE**: not an indexed discovery destination. |
| **CodeCanyon (Envato) & Amazon KDP** | Envato Market / Amazon book store. | CodeCanyon new author onboarding is invite-only with 50% flat fee; Amazon KDP (https://kdp.amazon.com/en_US/help/topic/G200672390) is books/ebooks only. | 50% (CodeCanyon) / N/A (KDP). | Not listed. | Hard policy/format ineligibility. | **REJECT**: ineligible. |
