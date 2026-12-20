# Marketplace eligibility: Cellwork Complete 3-Suite Collection (`gumroad:O9DywgJVvQH1q8aaanp02A==`)

Date: 2026-12-20
Source store: books / Gumroad
Live checkout: https://benthepythondev.gumroad.com/l/cellwork-all-three-suite

Research only: no packaging, upload, post, spend, signup, outreach or permission change was performed. The manifest fields `storeIds`, `testCommand` and `deployCommand` were absent; they were not guessed.

## 1. Product verification (before any cross-listing)

- **Live file:** Gumroad API v2 `products/O9DywgJVvQH1q8aaanp02A==` returned one attached file, `cellwork-all-three-suite.zip`, size 729,235 bytes, type zip, `stream_only: false`. Downloaded directly from the signed Gumroad file URL on 2026-12-20 for audit.
- **SHA-256:** `ec425f36085ecf1c270f2cce8e152db84fbca27b5c369db4b1cc2f35634dd3cd`.
- **ZIP contents:** 110 entries: 6 `manifest.json` files, 104 manifest-listed artifacts verified with zero hash or size mismatches, 12 `.xlsx` files (6 unique workbooks, each copied identically into the `google-sheets` folder), 74 CSV files, 6 import guides, and 6 printable PDFs.
- **Tabs and formulas:** 37 tabs per edition (wedding 14, trade bookkeeping 11, debt snowball 12). Formula counts per suite are 406 debt, 256 trade and 225 wedding, 887 formulas per language edition. No macros and no external links were found in any workbook.
- **PDFs:** 6 PDFs, one per suite per language, each 100 pages, A4 (595.276 x 841.89 pts). The listing's "300 A4 pages" matches the three English PDFs; the ZIP also carries the three German PDFs, so the archive contains 600 PDF pages in total.
- **Languages:** English and German editions present in every suite. English and German Google Sheets files match their Excel twins byte for byte.
- **Price model:** $79 one-time; the three suites bought separately cost $97 ($39 wedding + $29 trade + $29 debt), saving $18. Sales count on Gumroad is 0 on 2026-12-20.
- **Rights:** The workbooks, PDFs, CSV files and cover are original Cellwork assets generated for this product (PDF metadata names "Cellwork Deterministic Bundle Generator"). No third-party stock art, third-party data or trademarked assets were found in the ZIP. Gumroad is non-exclusive.
- **Rights gap:** There is no `LICENSE` file in the ZIP and the Gumroad description does not state buyer license terms. Before cross-listing, add explicit personal or small-business use terms (no resale or redistribution) and keep the "not financial, tax or legal advice" disclaimer.
- **AI disclosure:** No generative AI art or AI-generated functional instructions were found in the ZIP. Etsy requires disclosure if a seller-prompted AI tool was used to create the item; confirm authoring history and disclose accurately if any generative AI contributed.

### Existing placements checked 2026-12-20

| Placement | URL | Status | Notes |
| --- | --- | --- | --- |
| Gumroad product | https://benthepythondev.gumroad.com/l/cellwork-all-three-suite | 200 | Published, $79 USD, 0 sales, 7 tags |
| Gumroad profile | https://benthepythondev.gumroad.com/ | 200 | Storefront live |
| Listingrail SSR page | https://listingrail.com/packs/cellwork-all-three-suite/ | 200 | Product, Offer, FAQPage, BreadcrumbList, SoftwareApplication JSON-LD; canonical verified |
| Listingrail guide | https://listingrail.com/packs/cellwork-all-three-suite/guide/ | 200 | Setup guide live |
| Books markdown twin | https://benthepythondev00.github.io/books/cellwork-complete-3-suite.md | 200 | Markdown twin live |
| Books catalog and agent files | https://benthepythondev00.github.io/books/ | 200 | catalog.json, index.md, llms.txt, NLWeb twin live |
| Free calculators | https://benthepythondev00.github.io/cellwork/calculators/wedding-budget/ | 200 | Wedding, trade profit and debt snowball pages return 200 |
| Pinterest Rich Pin catalog | https://listingrail.com/packs/cellwork-all-three-suite/pinterest-catalog.json | 200 | 3 pins staged; live Zernio publishing not verified in this job |
| Whop account products | https://whop.com/content-rewards-45f2/clearledger-2027-standard-core-budget-debt-spreadsheet/ | 200 | Existing account `biz_9yjg9N1XyXntvc` has 11 products, including ClearLedger 2027 Standard Core ($29) and Complete Bundle ($43); no Cellwork product |

## 2. Destination matrix

| Destination | Status | Buyer discovery | Eligibility and rules | Costs | Blocker and next safe action |
| --- | --- | --- | --- | --- | --- |
| **Whop** | **Eligible now, recommended first** | Public searchable catalog via API and canonical product pages `whop.com/<account>/<product>/`; query "budget spreadsheet" returned 20 products, mostly $5 to $27 | Account active, individual verification approved, no required actions, payout active; digital products allowed; existing key reads account and product data | 2.7% + $0.30 domestic card; +1.5% international; +1% FX; payout fees vary; no setup or monthly fee | No Ben blocker. Follow-up job can create and publish one $79 product, upload the ZIP and cover, verify page and checkout. Write scope was not exercised here because uploads are out of scope |
| **Etsy** | **Eligible, blocked on account and spend** | Etsy marketplace search and categories; search blocked from this host (403), so rank was not measured | Digital instant downloads must be seller-designed; up to 5 files, max 20 MB each; no variations; AI use must be disclosed; reselling and AI-generated functional instructions prohibited; Etsy remits buyer VAT on digital items | $0.20 listing fee; 6.5% transaction; 4% + EUR 0.30 processing (Bulgaria/Germany); possible one-time shop setup fee varies by country | No Etsy shop, OAuth keys or token, or browser session in `~/.secrets`; $0.20 listing fee is new spend. Ben must open or connect the shop and approve the fee before a follow-up listing job |
| **Payhip** | **Eligible, blocked on signup; low discovery** | Indexable storefront; Payhip Marketplace requires at least $50 USD in total sales and accounts team review | Digital products up to 5 GB; EU/UK VAT handled; prohibited list includes debt or loan-related content such as debt settlement services, credit repair and insurance | Free Forever $0/mo, 5% + processor; Plus $29/mo, 2%; Pro $99/mo, 0%; no listing fee | No Payhip account; signup and PayPal or Stripe connection are Ben steps; product creation is manual because public API covers coupons and license keys only. Frame Debt Snowball as a household budget template, not settlement or credit repair |
| **Ko-fi** | **Eligible, low priority, blocked on account** | Link-in-bio creator shop; documentation describes sharing a product link, not a searchable marketplace | Digital and physical products allowed; payments go directly to creator PayPal or Stripe; store owners set terms and handle refunds | 5% service fee on Shop sales on Free and Standard plans plus processor fees (about 3% + $0.30); no listing fee | No Ko-fi account or payment connection; lacks native discovery. Defer until Whop and Etsy are handled |
| **Creative Fabrica** | **Reject for this SKU** | Large subscription craft/design marketplace; designers report over 1 million monthly users | Subscription-only marketplace since 2026-06-01; no individual purchases with store credit; store application requires portfolio and identity verification; AI designs need AI category; own licensing files disallowed | Subscription download earnings; no $79 one-time checkout | Business model mismatch for a $79 one-time bundle; no account or portfolio. Only reconsider if Ben splits out low-ticket printable PDFs as a separate product |
| **Creative Market** | **Reject** | Design asset marketplace for fonts, graphics and templates; spreadsheet trackers are not a standalone category | Shop request requires online portfolio, existing store links and visible ownership proof; human review | Default 50% commission of list price; rates vary; buyer platform fee per order | 50% cut and portfolio gate make it poor fit for this bundle |
| **Lemon Squeezy** | **Reject** | Checkout and merchant of record only; no marketplace discovery | Winding down; new signups stopped 2026-11-16; processing stops 2027-03-31; existing store has Listingrail plans only | 5% + $0.50 per transaction | Closing platform; do not add a new listing |
| **Amazon KDP** | **Reject for this cross-list** | Amazon book search | KDP publishes ebooks and print books, not `.xlsx` digital spreadsheet bundles | Not assessed | Wrong format; a paperback would be a separate print-edition project |
| **Gumroad** | **Existing placement, live** | Direct URL, profile and external SSR pages; listing not found in Gumroad Discover for checked terms | Live, published, $79 one-time | 10% + $0.50 direct; 30% via Discover; merchant of record handles tax | No change in this research-only job |

## 3. Destination notes and official sources

### Whop (recommended first cross-list)

- Existing verified account: `biz_9yjg9N1XyXntvc` ("Content Rewards"), status active, individual verification approved, `required_actions: []`, `accept_card_payments` and `standard_payout` active. `whop-api-key.txt` read call worked on `/api/v1/accounts/biz_9yjg9N1XyXntvc`, `/api/v1/products?account_id=...`, and `/api/v1/products?query=...`.
- Existing products: 11 products, none is Cellwork. The two ClearLedger 2027 spreadsheet products ($29 Standard Core, $43 Complete Bundle) are separate 8-tab budget and debt workbooks, distinct from the 37-tab three-suite Cellwork bundle. No duplicate listing exists; product query "cellwork" returned 0.
- Whop pricing: "No setup fees, no monthly costs. 2.7% + $0.30" per successful domestic card transaction; +1.5% international cards; +1% currency conversion; payout options include next-day ACH at $2.50, instant deposit at 4% + $2.50, crypto at 5% + $1.00 and bank wire at $23.00. Compare with Gumroad direct at 10% + $0.50 and Etsy at roughly 10.5% plus $0.20 listing and EUR 0.30 processing.
- Whop market context: the no-key platform trends endpoint reports $230,832,681.57 ecommerce gross revenue for the 30 days ending 2026-12-20 (up from $130,615,080.90 in the prior 30 days), with $77.33 ecommerce average order value and 6,585 ecommerce businesses. This is platform-wide context, not a spreadsheet-specific market size.
- Buyer discovery: `GET https://api.whop.com/api/v1/products?query=budget%20spreadsheet` returned 20 visible products on 2026-12-20 with prices mostly $5 to $27; examples include SpreadStack Budget Spreadsheet Pack at $17 and The Money Method "Budget planner" at $19.99. These show an active supply of spreadsheet listings and a price ceiling below $79 for small single-purpose budgets, which Cellwork answers with three suites, 300 PDF pages, two languages and a 60-day guarantee.
- Next safe action: approve a follow-up packaging job that creates one product under `biz_9yjg9N1XyXntvc` at $79 one-time, uploads `cellwork-all-three-suite.zip` and the cover, publishes, and verifies the public URL and checkout. Keep checkout on Whop; do not put a Gumroad checkout link in the Whop listing copy.
- Sources: https://docs.whop.com/fees , https://whop.com/pricing/ , https://api.whop.com/api/v1/stats/reports/platform_trends , https://whop.com/spreadstack/budget-spreadsheet-pack/ , https://whop.com/the-money-method-b644/budget-planner-ca/ .

### Etsy

- Fees from Etsy Help (read 2026-12-20): "$0.20 USD per listing" charged whether or not it sells; "Etsy charges 6.5% of the total order amount"; payment processing for Bulgaria and Germany bank accounts is "4% + 0.30 EUR"; a one-time set-up fee "varies by location".
- Digital eligibility: "Digital items listed in your store must be made and/or designed by you, the seller." Instant downloads allow up to five files at 20 MB maximum each; no variations for digital items; file names limited to 70 alphanumeric characters, periods, underscores or hyphens. Cellwork is one 729,235-byte ZIP, comfortably under the limit.
- AI and originality: Etsy says "Seller-prompted AI creations must disclose the use of AI" and prohibits "AI-generated functional instructions, such as craft patterns, recipes, and instructions", "Bot-generated content" and "AI prompt bundles". Reselling is not allowed. Confirm authoring history and disclose accurately if any generative tooling contributed.
- VAT: Etsy "collects and remits VAT on digital items purchased by buyers located in certain countries", including the EU; sellers do not add VAT to listing prices.
- Blockers: no Etsy seller account, OAuth keys (`etsy-keystring.txt`, `etsy-shared-secret.txt`) or token (`etsy-token.json`) exist in `~/.secrets`; no `etsy` browser profile exists; Etsy blocks automated search from this host (HTTP 403). The engine's Etsy flow raises a `setup:etsy` card while disconnected. The $0.20 listing fee is new spend and is not allowed in this job.
- Manual steps: Ben opens the shop at https://www.etsy.com/sell and completes payment and tax setup; connects Etsy OAuth through the engine setup card; approves the $0.20 fee. A follow-up listing job then uploads the ZIP, completes title, description, tags, license and disclosure fields, and verifies the public listing and digital delivery.
- Sources: https://help.etsy.com/hc/en-us/articles/360035902374-Etsy-Fee-Basics , https://help.etsy.com/hc/en-us/articles/115015628847-What-are-Payment-Processing-Fees-for-Selling-on-Etsy , https://help.etsy.com/hc/en-us/articles/360024112614-What-Can-I-Sell-on-Etsy , https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings , https://help.etsy.com/hc/en-us/articles/115015587567-How-VAT-Works-on-Digital-Items , https://help.etsy.com/hc/en-us/articles/115015672808-How-to-Open-an-Etsy-Shop .

### Payhip

- Plans: Free Forever is $0/mo with a 5% Payhip fee per transaction; Plus $29/mo reduces the fee to 2%; Pro $99/mo removes it; PayPal or Stripe processing fees apply on top.
- Marketplace discovery: Payhip Marketplace requires at least $50 USD in total sales, accounts team review of the store, and then product approval; review aims for 10 days; only digital products are supported. A new store with 0 sales cannot use Marketplace discovery.
- API limitation: Payhip's public API covers coupons and license keys only; product creation is manual in the dashboard.
- Prohibited products: the restricted list includes "Debt or loan-related content" for "credit repair, debt settlement services, credit transactions, or insurance activities". The Debt Snowball suite is a household budget template, not a settlement service; keep listing copy to budgeting and tracking and avoid settlement, credit-repair or insurance claims.
- EU VAT: Payhip automatically handles digital EU and UK VAT and charges 5% on the sale as shown in its help example.
- Blockers: no Payhip account or credential exists; signup and PayPal or Stripe connection are Ben actions; manual product creation is required.
- Sources: https://help.payhip.com/article/102-billing-and-upgrading , https://help.payhip.com/article/307-marketplace , https://help.payhip.com/article/205-what-products-are-not-allowed-on-payhip , https://help.payhip.com/article/59-adding-a-digital-product , https://help.payhip.com/article/127-digital-eu-vat , https://help.payhip.com/article/347-public-api .

### Ko-fi

- Fees: Free and Standard plans both charge a 5% service fee on Shop sales, plus the creator's PayPal or Stripe processing fees (typical example about 3% + $0.30). No listing fee. Ko-fi Gold is optional.
- Product fit: Ko-fi Shop explicitly supports digital products and lists templates as an example. Payments go directly to the creator's PayPal or Stripe account and the creator handles refunds and terms.
- Discovery: help describes adding a product and sharing a link; no searchable buyer marketplace is documented.
- Blocker: no Ko-fi account; no native discovery makes it lower priority than Whop and Etsy.
- Sources: https://ko-fi.com/pricing , https://help.ko-fi.com/hc/en-us/articles/360002506494-Does-Ko-fi-take-a-fee , https://help.ko-fi.com/hc/en-us/articles/360009712917-Ko-fi-Shop-Sell-digital-physical-products .

### Creative Fabrica (reject for this SKU)

- Official help: "Creative Fabrica became a subscription-only marketplace on June 1st 2026. This means that individual purchases with store credit are no longer possible."
- Store application: requires a Creative Fabrica account, full name, store name, links to existing stores, portfolio links and reason for applying; ownership is checked by matching the account email or account ID on the portfolio; quality rejections can reapply after 2 months.
- Product rules: AI-generated designs must be placed in the specific AI category; don't include own licensing files; compress downloads into a single ZIP without nested ZIPs; preview images at 3:2, recommended 1200 x 800.
- Category guide: spreadsheet trackers and calculators sit under Graphic Templates - Infographics, so the asset category exists, but the subscription-only checkout does not fit a $79 one-time bundle.
- Sources: https://help.creativefabrica.com/hc/en-us/articles/360030052131-How-do-I-pay-with-store-credit , https://help.creativefabrica.com/hc/en-us/articles/360015099500-How-can-I-open-a-store , https://help.creativefabrica.com/hc/en-us/articles/25796577543196-What-are-the-guidelines-for-products-on-Creative-Fabrica , https://help.creativefabrica.com/hc/en-us/articles/22416334315292-The-Ultimate-Product-Category-Guide .

### Creative Market (reject)

- Shop sales help: "By default, shops will earn 50% of their list price for each sale" and commission rates vary per shop and product. A buyer platform fee is charged per order.
- Opening a shop: requires an online portfolio, links to existing stores and a visible ownership email; a human reviews each shop request.
- Creative Market describes itself as a marketplace for digital design goods: photos, graphics, templates, website themes, fonts, add-ons and 3D models.
- Sources: https://support.creativemarket.com/hc/en-us/articles/201193714-All-About-Shop-Sales-Analytics , https://support.creativemarket.com/hc/en-us/articles/201251700-Open-a-Shop-on-Creative-Market , https://support.creativemarket.com/hc/en-us/articles/4404542383259-Creative-Market-Platform-Fee .

### Lemon Squeezy (reject)

- Official migration notice: "Lemon Squeezy is winding down and will stop processing transactions on March 31, 2027"; "November 16, 2026: Lemon Squeezy stops accepting new users and new store sign-ups".
- Existing store has five Listingrail plans only; no Cellwork product.
- Sources: https://docs.lemonsqueezy.com/migration , https://www.lemonsqueezy.com/pricing .

### Amazon KDP (reject for this cross-list)

KDP publishes ebooks and print books, not `.xlsx` digital bundles. The A4 PDFs could only become a separate paperback project with new trim, low-content and ISBN decisions, which is outside cross-listing this ZIP.

## 4. Beat the leader (top 3 competitors by users, opened 2026-12-20)

| Competitor (URL) | Users | Price | Rating | Top complaints or missing features | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html) | Over 18,000 paid Extended users; over 1.4 million free downloads | $9.95 Extended; $39.95 commercial | No star rating shown | No public negative review on page. Free version caps at 10 creditors; commercial license is $39.95; single-purpose calculator; no German or 300-page PDF binder | Cellwork includes a 12-tab, 25-account debt snowball suite plus wedding and trade workbooks, 300 A4 PDF pages, EN and DE, for $79 one-time with a 60-day guarantee |
| [Tiller](https://tiller.com/pricing/) | 131,000+ Google Workspace Marketplace installations; tens of thousands of customers | $99/year after 30-day trial | 4.8 across 131,000+ installations (Google Workspace Marketplace) | No public negative complaint on pricing or review pages. Recurring subscription; bank connections required; no one-time local file, German or 300-page PDF binder | One-time $79 for editable Excel and Google Sheets files plus printable PDFs; manual entry, no bank connection; 60-day money-back guarantee; EN and DE |
| [Plenvo Finance Spreadsheet Bundle](https://plenvo.gumroad.com/l/finance-bundle) | Not disclosed; 0 ratings on Gumroad page | $130 | 0 ratings | 30-day refund only; PDFs are Quick-Start Guides, not 100-page printable workbooks; no German; commercial license only in higher Finance Pro Collection; requires Excel 2016+ or Microsoft 365 | $79 one-time, 60-day guarantee, 300 A4 printable PDF pages, EN and DE in one ZIP, includes the trade bookkeeping suite for small businesses (buyer license terms still to state before cross-listing) |

Supporting listing facts read on 2026-12-20:

- Vertex42 debt page: "Over 1.4 million downloads!", "Over 18,000 Users!", "Include up to 10 creditors. Purchase the extended or pro version to list up to 20 or 40!", 60-day money-back guarantee, $9.95 Extended and $39.95 commercial.
- Vertex42 wedding page: $9.95 personal, $97 professional, 60-day money-back guarantee; personal license says "not for distribution or resale".
- Tiller pricing page: "$99/year", "Try Tiller free for 30 days, then get another 30 days backed by a full refund"; review quote from Eric Kang, Microsoft Appsource Review.
- Plenvo Gumroad page: "$130", "Five Quick-Start Guides (PDF)", "30-day refund policy", "Not included: ... The Commercial-Use License (included only in the Finance Pro Collection)".
- Excel Simplified Gumroad page: "$13.99", 3.7/5 from 3 ratings, single Monthly Budget Dashboard for Excel and Google Sheets, personal use.

## 5. Next safe actions and blockers

1. **Whop (next):** run a follow-up packaging and publish job on the existing verified account. No Ben signup or spend is needed. Verify public product page HTTP 200 and $79 one-time checkout after publish.
2. **Etsy (after Ben):** Ben opens an Etsy shop, connects Etsy OAuth through the engine setup card and approves the $0.20 listing fee. Then write Etsy listing research and publish one instant-download listing with disclosure and license terms.
3. **Payhip (optional):** Ben creates the account and connects PayPal or Stripe; add the product manually; seek Marketplace review only after $50 in sales.
4. **Ko-fi (defer):** revisit only if another low-fee checkout link is wanted; no discovery layer.
5. **Rejected:** Creative Fabrica (subscription-only), Creative Market (50% commission and portfolio gate), Lemon Squeezy (sunsetting), Amazon KDP (wrong format).

## 6. Outcomes tracked separately

- Research: complete for this job. No destination package, upload, post, signup, spend or outreach was performed.
- Staged destination package: none (research-only scope).
- Submitted: no.
- Verified new public listing: no.
- Paid destination sales: 0. Source Gumroad remains live at $79 with 0 sales on 2026-12-20.
# Cross-List Marketplace Eligibility Audit: Cellwork - Small Business & Trade Bookkeeping Suite (Excel + Google Sheets + PDF)

Date: 2026-12-20
Product ID: `gumroad:D68dp6QdXhRmq6cTPsKCIQ==`
Live source URL: https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite

## 1. Product Verification (File Type, Source, Existing Storefronts, Rights)

- Actual file type: digital ZIP archive, `cellwork-trade-bookkeeping-suite.zip`, 245,487 bytes, SHA-256 `76c97d336c5cff5596c8055dac208c7e7fea8e8c52717b4c0d927c109eb170c7`, downloaded from the Gumroad product API and inspected with Python zipfile on 2026-12-20. Not an ebook, printed book, PLR bundle, or resale-rights product.
- Archive contents: `trade-bookkeeping-suite/en/` and `trade-bookkeeping-suite/de/` each hold an Excel workbook (.xlsx, 11 tabs: Dashboard/Uebersicht, Job Costing/Auftragskalkulation, Estimate Calc/Angebotsrechner, Income Ledger/Einnahmen, Expense Ledger/Ausgaben, Monthly P&L/Monats-GuV, Tax & VAT Reserve/Steuer_Ruecklage, Invoices & AR/Rechnungen_OP, Crew Timesheet/Stundenzettel, Vehicle & Tools/Fahrzeug_Werkzeug, Import Guide/Anleitung), a Google Sheets import .xlsx with the same 11 tabs, 11 CSV tab files, `GOOGLE_SHEETS_IMPORT_GUIDE.md`, a 100-page A4 PDF (English 204,672 bytes; German 206,383 bytes; both `%PDF-1.4` with EOF), and `manifest.json`.
- Source: original product authored and published by Ben (`benthepythondev00`). The free 3-tab starter builder exists in this repo at `scripts/build_cellwork_trade_starter.py`, the free starter workbook is `cellwork/trade-bookkeeping/cellwork-trade-pl-starter.xlsx` (5,787 bytes), and the live Gumroad product is published at $29 one-time with tags `small business`, `google sheets`, `bookkeeping excel`, `job costing`, `profit loss sheet`, `contractor profit`, `trade estimator`.
- Existing storefronts and discovery surfaces:
  - Gumroad live source listing (HTTP 200, published, $29 one-time, 0 sales on 2026-12-20): https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite
  - Gumroad 3-suite bundle ($79): https://benthepythondev.gumroad.com/l/cellwork-all-three-suite
  - Owned Listingrail pack page (HTTP 200, canonical, meta robots `index,follow`): https://listingrail.com/packs/cellwork-trade-bookkeeping-suite/
  - Owned GitHub Pages guide (HTTP 200, meta robots `noindex,follow` after repo commit `12350df`): https://benthepythondev00.github.io/cellwork/trade-bookkeeping/
  - Owned free calculator (HTTP 200): https://benthepythondev00.github.io/cellwork/calculators/trade-profit/
  - Books catalog twins: https://benthepythondev00.github.io/books/cellwork-trade-bookkeeping-suite.md, `books/catalog.json`, `books/llms.txt`
  - Pinterest 2:3 Rich Pin assets and catalog feeds: `packs/cellwork-trade-bookkeeping-suite/`
  - No Whop listing and no Etsy listing found for this exact product on 2026-12-20.
- Distribution rights: 100% original work by Ben with full non-exclusive resale rights as the author. Buyers receive a single-business-use license (use and edit for their own business, no resale or redistribution); this is not a PLR or resale-rights product. Gumroad is non-exclusive and the product can be cross-listed. No third-party stock assets or upstream open-source license obligations were found in the archive.
- Reusable existing assets: the paid ZIP (kept on Gumroad, not copied into this public repo), the free 3-tab starter workbook, the 1280x720 cover at `covers/cellwork-trade-bookkeeping-suite.png`, three 1400x2100 2:3 mockups in `packs/cellwork-trade-bookkeeping-suite/`, and the existing product copy.

## 2. Destination-by-Destination Eligibility Matrix

### Indexed Searchable Marketplaces

| Destination | Verdict | Exact Product Check (2026-12-20) | Seller Access (Bulgaria / EU) | Fees | Exclusivity & Rights | Prohibited Content, Originality, AI Disclosure, Duplicate Limits | 
| --- | --- | --- | --- | --- | --- | --- |
| **Whop Marketplace** (`whop.com`) | **ELIGIBLE #1 - STAGED** | No Cellwork listing. `GET https://api.whop.com/api/v5/company/products` returned 11 products for Content Rewards (business id `biz_9yjg9N1XyXntvc`), including the sibling `ClearLedger 2027 Complete Budget & Debt Spreadsheet Bundle`, none Cellwork. `GET https://api.whop.com/api/v1/products?company_id=biz_9yjg9N1XyXntvc&query=cellwork` returned 0 results. | Verified Whop API key (`whop-api-key.txt`) already works for the company (HTTP 200 on `/api/v5/company`); payouts cover 170+ countries per Whop docs. | `$0` listing fee found; 2.7% + $0.30 per domestic card transaction, +1.5% international cards, +1% currency conversion; payout fees listed at https://docs.whop.com/payments-and-billing/fees/fees.md. | Non-exclusive; original digital downloads allowed; no lifetime-access offers (use one-time purchase only). | Spreadsheet/bookkeeping template is not on the prohibited list (https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md). No explicit AI disclosure clause found in Whop prohibited-businesses or community-guidelines docs. Off-platform payment/marketplace steering is forbidden, so the listing copy contains no Gumroad/Etsy/Payhip/Stripe checkout links; the sample only links to our own free guide page. No numeric duplicate cap found; one Cellwork product only. |
| **Etsy** (`etsy.com`, digital downloads) | **ELIGIBLE #2 - DEFERRED** (not staged now) | No Cellwork listing found. Seller account is not connected: no `etsy-token.json`, `etsy-keystring.txt`, or `etsy-shared-secret.txt` in `~/.secrets`; engine `etsy.connected()` is false. | Etsy Payments lists Bulgaria (https://help.etsy.com/hc/en-us/articles/115015710408-Countries-Eligible-for-Etsy-Payments); payment processing for Bulgarian bank accounts is 4% + EUR 0.30 (https://help.etsy.com/hc/en-us/articles/115015628847-What-are-Payment-Processing-Fees-for-Selling-on-Etsy). | $0.20 USD listing fee per listing, charged even with no sale; 6.5% transaction fee; 4% + EUR 0.30 payment processing for Bulgaria; one-time shop setup fee varies by location; Etsy collects/remits VAT on digital items. | Non-exclusive; digital items must be made/designed by the seller; reselling and drop shipping are prohibited. | Up to 5 digital files, max 20 MB each; supported file types include `.zip` and `.pdf` (`.xlsx` is not listed, so upload the ZIP). Digital items with a visual component need a preview of the actual content and at least one unedited photo where required. AI-generated items are allowed only with a clear seller creative role and disclosure; AI-made functional guides (patterns, recipes, instructions) are banned (https://help.etsy.com/hc/en-us/articles/44297885802647-How-Do-Etsy-s-Listing-Image-Requirements-Apply-to-My-Listings). No duplicate cap published. Deferred because shop opening, OAuth connection, setup fee, and the $0.20 listing fee are new spend/account setup not allowed in this job. |
| **Gumroad** (`gumroad.com`) | Existing source storefront (not a new cross-list) | Live, 0 sales, published, $29. | Existing account. | 10% + $0.50 direct, 30% via Discover (https://gumroad.com/pricing). | Non-exclusive. | Product already listed and indexed; no second listing needed. |
| **Creative Market** | **REJECT** (deferred/approval, low margin) | Not listed; no seller account. | Application and approval required; no signup allowed in this job. | 40-50% commission (third-party sources), monthly Tipalti payout with $20 minimum. | Non-exclusive, but low net share on a $29 product. | Template marketplace fit exists, but margin and approval gate make it a poor second destination now. |
| **Teachers Pay Teachers** | **REJECT** (poor fit) | Not listed. | Seller account required. | Free Basic Seller vs paid Premium; Basic Seller exclusivity rules restrict cross-listing. | N/A. | Classroom teacher resources, not contractor or trade bookkeeping; buyer task does not match. |
| **Amazon KDP** | **REJECT** (wrong file type) | Not listed. | KDP accepts books/eBooks/paperbacks, not spreadsheet ZIPs. | N/A. | N/A. | Cannot deliver `.xlsx`, Google Sheets import files, CSVs, and a PDF logbook as a KDP digital product; not a book. |
| **CodeCanyon / Envato** | **REJECT** (access blocked) | Not listed. | New author applications are paused/invitation only (https://help.author.envato.com/hc/en-us/articles/53981083605913-Author-applications-are-paused-new-authors-join-by-invitation-only). | 50% author fee or similar high share; invitation gate. | N/A. | Code marketplace, not spreadsheet templates; cannot self-serve apply. |
| **itch.io** | **REJECT** (poor fit + signup needed) | Not listed. | New account signup required. | $0 listing, open revenue share 0-10% + processing. | Non-exclusive; AI disclosure field required. | Games and game-asset audience, not contractor bookkeeping buyers; no signup allowed here. |

### Checkout-Only Links (Separated From Indexed Discovery)

- **Payhip**: checkout and storefront link only for this buyer task, 5% free-plan fee plus payment processing per engine ecommerce research; no meaningful native search discovery for trade bookkeeping spreadsheets and no signed-in account. Checkout-only, not staged.
- **Lemon Squeezy**: merchant-of-record checkout only (5% + $0.50 per transaction); no buyer marketplace search. Checkout-only, not staged.
- **Polar / Stripe Payment Links / direct Stripe checkout**: checkout-only links requiring external traffic; not indexed discovery.
- **Gumroad product and bundle URLs**: checkout links already live; they are the source storefront, not a new discovery marketplace.
- **Listingrail pack page**: owned product page with checkout link; it is indexed discovery for our own brand but is not a third-party buyer marketplace.

## 3. Searchable Marketplaces and Free Organic Entry Points for This Exact Buyer Task

### Indexed discovery (searchable, crawlable pages)

- **Whop product page (staged, to be created after approval)**: Whop product pages are public and `index,follow` with self-canonical URLs (verified on sibling product https://whop.com/content-rewards-45f2/clearledger-2027-complete-budget-debt-spreadsheet-bundle/, HTTP 200, meta robots `index, follow`). Whop's top-level `/discover` currently redirects to the Whop home page, so do not rely on a Whop keyword search; discovery is the public product page, store page, and indexability. Passive discovery is enough for this free listing.
- **Etsy search (deferred)**: best native buyer-search fit for contractor bookkeeping spreadsheet templates (rivals sell there at $14.99 to $29), blocked until the Etsy shop and OAuth are connected and the $0.20 listing fee is approved.
- **Gumroad Discover (source)**: live listing; tracked buyer terms returned 0 to 43 results and the Cellwork listing was not found in the checked results on 2026-12-19 (`config/cellwork-trade-bookkeeping-suite.json`).
- **Listingrail pack page**: https://listingrail.com/packs/cellwork-trade-bookkeeping-suite/ (HTTP 200, canonical, `index,follow`) with free starter, FAQ, worked example, and comparison table.
- **Owned free guide and calculator**: https://benthepythondev00.github.io/cellwork/trade-bookkeeping/ (HTTP 200, currently `noindex,follow`) and https://benthepythondev00.github.io/cellwork/calculators/trade-profit/ (HTTP 200). GitHub Pages host has 0 of 162 inspected pages indexed per repo commit `12350df`, so treat these as direct/free-sample and AI-crawler entry pages, not Google-indexed discovery.
- **Books markdown/catalog/llms twins**: https://benthepythondev00.github.io/books/cellwork-trade-bookkeeping-suite.md and https://benthepythondev00.github.io/books/llms.txt (public, agent-readable; same unindexed host).
- **Pinterest Rich Pins / visual catalog**: existing 2:3 pins and CSV/XML/JSON catalog feeds under `packs/cellwork-trade-bookkeeping-suite/`; searchable visual discovery for "contractor bookkeeping spreadsheet" and "job costing spreadsheet". No new posts made in this job.
- **Community and forum replies**: drafts for Ben only where self-promotion is allowed; the engine never posts them automatically and never fabricates reviews.

### Checkout-only links (not discovery)

- https://benthepythondev.gumroad.com/l/cellwork-trade-bookkeeping-suite ($29 source checkout)
- https://benthepythondev.gumroad.com/l/cellwork-all-three-suite ($79 bundle checkout)
- Future Whop product checkout page (will be both product page and checkout once published; only a public HTTP 200 Whop buyer URL for this exact product counts as live)
- Any Payhip, Lemon Squeezy, Polar, or direct Stripe link (not created)

## 4. Staged Destination Package Summary

- Selected destination: **Whop Marketplace** (`products/cellwork-trade-bookkeeping-suite/whop/`)
- Staged files: `listing.json`, `description.md`, `status.json`, `sample/cellwork-trade-pl-starter.xlsx`, `sample/README.md`.
- Sample: original free 3-tab Quarter P&L and Job-Costing starter workbook (README, Quarter P&L, Job Costing) with the Gumroad checkout URL replaced by the source-specific owned-guide link using `utm_source=whop_sample&utm_medium=starter_sample&utm_campaign=cellwork_trade_bookkeeping`. The paid archive is referenced by name, size, SHA-256 and contents in `listing.json`; it stays on Gumroad and is not committed to this public repo.
- Actions taken: staged locally in git only. Zero uploads, zero posts, zero spend, zero signups, zero outreach, zero permission changes. No Whop, Gumroad, Etsy, or Pinterest API writes were made.

## 5. Separate Lifecycle and Outcome Status

- **Staged**: yes (`products/cellwork-trade-bookkeeping-suite/whop/`, verified by `tests/test_cellwork_crosslist_package.py`).
- **Submitted**: no (`submittedAt: null`, `destinationProductId: null`).
- **Verified public**: no (`publicBuyerUrl: null`); only a public HTTP 200 Whop buyer URL for this exact product counts as live.
- **Outcomes tracked separately in `status.json`**:
  - `referral`: 0 visits tagged `utm_source=whop_sample`.
  - `first_use`: 0 free starter downloads or Google Sheets imports.
  - `paid`: 0 orders / $0 gross revenue.
