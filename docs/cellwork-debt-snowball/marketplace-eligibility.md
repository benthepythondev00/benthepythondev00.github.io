# Marketplace eligibility: Cellwork Debt Snowball & Annual Family Finance Suite (`gumroad:eBZ100VgyVHTjkLcBioP_w==`)

Date: 2026-12-21
Source store: books / Gumroad
Live checkout: https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite

Research only: no packaging, upload, post, spend, signup, outreach or permission change was performed. The manifest fields `storeIds`, `testCommand` and `deployCommand` were absent; they were not guessed.

## 1. Product verification (before any cross-listing)

- **Live file:** Gumroad API v2 `products/eBZ100VgyVHTjkLcBioP_w==` returned one attached file, `cellwork-debt-snowball-suite.zip`, size 232,939 bytes, filetype zip, `stream_only: false`. Downloaded directly from the signed Gumroad file URL on 2026-12-21 for audit.
- **SHA-256:** `dfe0804ebae2e6ba0b6062aedd88401648aaa3f27a60221b946df125c8bddbc8`.
- **ZIP contents:** 36 entries: 2 Excel workbooks (.xlsx), 2 Google Sheets import workbooks (byte-identical copies of the Excel files), 24 CSV tab files (12 per language), 2 import guides, 2 PDF workbooks, 2 per-language manifests, 2 Google Sheets manifests, and no standalone LICENSE file.
- **Tabs and formulas:** 12 tabs per edition (Dashboard, Debt Inventory, Snowball Schedule, Avalanche Compare, Annual Budget, Monthly CashFlow, Expense Log, Sinking Funds, Net Worth, Bills Calendar, Emergency Fund, Import Guide; German titles mirror them). Each workbook carries 406 formula tags; the EN and DE manifests both declare `formula_count: 406`, `sheets_count: 12`, `pdf_pages: 100`, `price_usd: 29`. No macros and no external links or external workbook parts were found.
- **Manifest check:** 34 of 34 manifest-listed artifacts (17 EN + 17 DE) match declared size and SHA-256; zero mismatches, zero missing files.
- **PDFs:** 2 PDFs, one per language, 100 pages each, A4 (595.276 x 841.89 pts), valid `%PDF-1.4` with EOF. Metadata names "Cellwork Deterministic Bundle Generator" and ReportLab. Page 1 carries a license line: one-time purchase, personal and single-business use, zero subscription (English and German editions).
- **Capacity:** the Debt Inventory tab is labeled "Debt Inventory (Up to 25 Accounts)" (German: "Schuldenuebersicht (bis zu 25 Kredite)") with 25 account rows. The Snowball Schedule and Avalanche Compare tabs model a 36-month horizon, and the listing states the snowball payoff schedule runs for up to 25 debts with automatic monthly roll-over and interest saved.
- **Price model:** $29 one-time, published true, `sales_count: 0`, `sales_usd_cents: 0`, 7 tags on 2026-12-21. The three-suite collection is $79; separately the three suites cost $97, saving $18.
- **Rights:** original Cellwork workbooks, PDFs, CSV files and cover generated for this product; no third-party stock art, third-party data or trademarked assets found in the ZIP or workbook XML strings. Gumroad is non-exclusive. No generative AI art, AI-generated instructions or AI mentions were found in the ZIP text or workbook strings.
- **Rights gap:** no standalone `LICENSE` file in the ZIP and the Gumroad description does not state buyer license terms, although PDF page 1 carries a one-line usage statement. Before cross-listing, put explicit personal or single-business use terms (no resale or redistribution) on the Gumroad page and in the ZIP, and keep the not-financial-tax-legal-advice disclaimer.

### Existing placements checked 2026-12-21

| Placement | URL | Status | Notes |
| --- | --- | --- | --- |
| Gumroad product | https://benthepythondev.gumroad.com/l/cellwork-debt-snowball-suite | 200 | Published, $29 USD, 0 sales, 7 tags; raw HTML exposes title and meta description, non-JS body is thin |
| Gumroad profile | https://benthepythondev.gumroad.com/ | 200 | Storefront live |
| Listingrail SSR buyer page | https://listingrail.com/packs/cellwork-debt-snowball-suite/ | 200 | `index,follow`, self canonical, JSON-LD graph with Product, SoftwareApplication, HowTo, BreadcrumbList and FAQPage |
| Listingrail setup guide | https://listingrail.com/packs/cellwork-debt-snowball-suite/guide/ | 200 | Server-rendered setup guide, `index,follow`, self canonical |
| Books markdown twin | https://benthepythondev00.github.io/books/cellwork-debt-snowball-suite.md | 200 | States $29, 12 linked tabs, up to 25 debts, English and German, 60-day refund |
| Books catalog and agent files | https://benthepythondev00.github.io/books/ | 200 | `catalog.json`, `index.md`, `llms.txt` and NLWeb twin live |
| Free debt snowball calculator | https://benthepythondev00.github.io/cellwork/calculators/debt-snowball/ | 200 | `noindex,follow`, WebApplication JSON-LD |
| Owned GitHub Pages landing page | https://benthepythondev00.github.io/cellwork-debt-snowball/ | 200 | Free 5-creditor starter sheet and Cellwork vs Tiller comparison; `noindex,follow` |
| Free 5-creditor starter workbook | https://listingrail.com/packs/cellwork-debt-snowball-suite/cellwork-debt-snowball-starter-5-creditor.xlsx | 200 | 28,200 bytes, SHA-256 `f68cbb856681d06c43f89a156e16f9c0cd0d966ed052532a409ed9aa6520b3a2`, identical to repo copy |
| Cover image | https://benthepythondev00.github.io/covers/cellwork-debt-snowball-suite.png | 200 | 1280x720 PNG, unique cover recorded in `data/gumroad-covers/cellwork-debt-snowball-suite.json` |
| Pinterest Rich Pin catalog | https://listingrail.com/packs/cellwork-debt-snowball-suite/pinterest-catalog.json | 200 | 3 pins staged (cascade, setup guide, cost benchmark); live Pinterest publishing not verified in this job |
| Whop sibling listings (existing account) | https://whop.com/content-rewards-45f2/clearledger-2027-complete-budget-debt-spreadsheet-bundle/ | 200 | Account `biz_9yjg9N1XyXntvc` has 11 products, none Cellwork; ClearLedger 2027 Standard Core at $29 and Complete Bundle at $43 are separate 8-tab budget/debt workbooks |

## 2. Destination matrix

| Destination | Status | Buyer discovery | Eligibility and rules | Costs | Blocker and next safe action |
| --- | --- | --- | --- | --- | --- |
| **Whop** | **Eligible now, recommended first** | Public searchable catalog via `GET https://api.whop.com/api/v1/products?query=...`; queries "debt snowball", "debt payoff", "debt payoff spreadsheet", "family budget spreadsheet" and "budget spreadsheet" each returned 20 results with a next page on 2026-12-21; query "cellwork" returned 0. Product pages are canonical and `index,follow` on the live sibling ClearLedger page | Existing account `biz_9yjg9N1XyXntvc` ("Content Rewards") authenticated with the held API key (HTTP 200) and lists 11 products, none Cellwork. Prohibited list bans debt and lending services (credit repair, loan modification, debt relief, debt collection, personal-loan brokering) and "lifetime access" offers. This product is a household budget and payoff spreadsheet template, makes no debt-relief, lending or credit-repair claim, and the staged copy must avoid any lifetime claim and any off-platform checkout link | "No setup fees, no monthly costs"; 2.7% + $0.30 per domestic card transaction; +1.5% international cards; +1% currency conversion; financing 15%; ACH 1.5% (max $5); payouts: next-day ACH $2.50, instant bank 4% + $2.50, crypto 5% + $1.00, wire $23.00 | No Ben blocker. Follow-up job can create one $29 one-time product under `biz_9yjg9N1XyXntvc`, upload the ZIP and cover, publish, and verify the public Whop buyer URL and checkout. Write scope was not exercised here because packaging and uploads are out of scope |
| **Etsy** | **Eligible, blocked on account and spend** | Etsy marketplace search and categories for planners, spreadsheets and digital downloads; automated Etsy search from this host returns HTTP 403, so rank was not measured | Digital instant downloads allowed when made or designed by the seller; one ZIP fits the limit of 5 files at 20 MB each; `.zip` is a supported file type; no variations for digital items; listings with a visual component need a preview of actual content and at least one unedited photo for most items; AI use must be disclosed and AI-generated functional instructions are prohibited; Etsy collects and remits VAT on digital items; Etsy Payments is available in Bulgaria and processing there is 4% + 0.30 EUR | $0.20 USD listing fee per listing, charged whether or not it sells; 6.5% transaction fee; 4% + 0.30 EUR payment processing for Bulgarian bank accounts; a one-time non-refundable shop set-up fee varies by location; new seller identity check requires government ID and selfie | No verified Etsy seller session: `etsy-token.json`, `etsy-keystring.txt` and `etsy-shared-secret.txt` are missing and `~/.secrets/web-etsy-com-state.json` cookies returned 404/403 on 2026-12-21. Ben must open and verify the Etsy shop, connect OAuth through the engine setup card, and approve the $0.20 listing fee plus the one-time shop set-up fee before a follow-up listing job |
| **Payhip** | **Eligible, blocked on signup** | Indexable Payhip product pages; Payhip Marketplace requires at least $50 USD in total sales, accounts team review of the store, and per-product approval; only digital products are supported on the marketplace | Digital products allowed; EU and UK digital VAT handled; prohibited list includes "Debt or loan-related content" covering credit repair, debt settlement services, credit transactions or insurance activities. Keep the Debt Snowball copy framed as a household budget and payoff template and make no settlement, credit-repair or insurance claim | Free Forever $0/mo with 5% Payhip fee per transaction; Plus $29/mo at 2%; Pro $99/mo at 0%; PayPal or Stripe processing fees apply on top; no listing fee | No Payhip account or credential in `~/.secrets`; signup and PayPal or Stripe connection are Ben actions; product creation is manual in the dashboard; Marketplace discovery is gated at $50 sales. Follow-up proposal after Whop or Etsy shows buyer response |
| **Ko-fi** | **Eligible, low priority, blocked on account** | Link-in-bio creator shop; Ko-fi help describes setting up a Shop and sharing it, not a searchable buyer marketplace | Digital and physical products allowed; creators set terms and handle refunds; payments go directly to creator PayPal or Stripe; no listing fees; 5% service fee on Shop sales on Free and Standard plans | 5% service fee on Shop items plus the payment processor's usual fees (help cites about 3% + $0.30); no listing fee | No Ko-fi account or payment connection in `~/.secrets`; lacks native discovery. Defer until Whop and Etsy are handled |
| **Creative Fabrica** | **Reject for this SKU** | Subscription craft and design marketplace | Official help: "Creative Fabrica became a subscription-only marketplace on June 1st 2026. This means that individual purchases with store credit are no longer possible." | Subscription download earnings; no $29 one-time checkout | Business model mismatch for a $29 one-time spreadsheet suite; no account |
| **Creative Market** | **Reject** | Design asset marketplace for fonts, graphics and templates; no seller account | Official help: "By default, shops will earn 50% of their list price for each sale." Commission rates vary per shop/product; no Cellwork account | Default 50% commission of list price | Low margin and no account; poor fit for a $29 spreadsheet suite |
| **Lemon Squeezy** | **Reject** | Checkout and merchant of record only; no marketplace discovery | Official migration notice: "Lemon Squeezy is no longer accepting new sign-ups and will shut down on March 31, 2027" | Processing stops 2027-03-31; no new signups since 2026-11-16 | Closing platform; do not add a new listing |
| **Amazon KDP** | **Reject for this cross-list** | Amazon book search | KDP publishes ebooks and print books, not `.xlsx` digital spreadsheet bundles delivered by ZIP | Not assessed | Wrong format; a print edition of the 100-page PDF would be a separate book project with trim, low-content and ISBN decisions |
| **Gumroad** | **Existing placement, live** | Direct product URL, profile and external SSR pages; listing not found in Gumroad Discover for checked terms | Live, published, $29 one-time, original work, non-exclusive | 10% + $0.50 direct; 30% via Discover; merchant of record handles tax | No change in this research-only job |

## 3. Destination notes and official sources

### Whop (recommended first cross-list)

- Existing account: `biz_9yjg9N1XyXntvc` ("Content Rewards"). `GET https://api.whop.com/api/v5/company` returned HTTP 200 with id, title and route; `/api/v5/company/products` returned 11 products; none is Cellwork. The two ClearLedger 2027 products are separate 8-tab budget and debt workbooks priced at $29 Standard Core and $43 Complete Bundle on Whop, while Cellwork Debt Snowball is 12 tabs with 100-page PDFs and English/German editions.
- Duplicate check: public query "cellwork" returned 0 products. No Cellwork Debt Snowball listing exists on the account.
- Buyer discovery: public queries "debt snowball", "debt payoff", "debt payoff spreadsheet", "family budget spreadsheet" and "budget spreadsheet" each returned 20 products with a next page on 2026-12-21; Whop does not publish a total count. Products are one-time spreadsheet templates and trackers in the $5 to $47 range, with debt payoff plans around $8 to $27.
- Platform context: the no-key trends endpoint reports $738,391,477.42 gross revenue and 48,016 businesses for the 30-day window ending 2026-12-21 (platform-wide, not spreadsheet-specific).
- Rules: prohibited "Debt and Lending Services" covers credit repair, loan modification, debt relief, debt collection, personal-loan brokering or other consumer lending that requires licensing; "Lifetime access" offers are prohibited. Cellwork is a household budget template, not a lending or debt-relief service; keep listing copy to budgeting and payoff tracking, disclose the access period as a one-time download, and include no Gumroad or other external checkout link.
- Next safe action: approve a follow-up packaging and publish job that creates one product under `biz_9yjg9N1XyXntvc` at $29 one-time, uploads the 232,939-byte ZIP and the existing cover, publishes, and verifies the public page and $29 checkout. No Ben signup or spend is needed.
- Sources: https://docs.whop.com/payments-and-billing/fees/fees.md, https://whop.com/pricing/, https://docs.whop.com/trust-and-safety/trust-safety-overview/what-is-not-allowed-on-whop.md, https://api.whop.com/api/v1/stats/reports/platform_trends, https://whop.com/content-rewards-45f2/clearledger-2027-complete-budget-debt-spreadsheet-bundle/

### Etsy

- Fees from Etsy Help, read 2026-12-21: "The listing fee is a flat rate charge of $0.20 USD per listing. This fee is charged regardless of whether or not the item listed sells." Etsy also states "Etsy charges 6.5% of the total order amount". Payment processing for a Bulgarian bank account is "4% + 0.30 EUR". Opening a shop requires "a one-time, non-refundable shop set-up fee" and identity verification with a government ID and selfie.
- Digital eligibility: "Digital items listed in your store must be made and/or designed by you, the seller." Instant downloads allow "up to five digital files. The maximum size for each file is 20MB." Supported file types include `.zip` and `.pdf`; variations are not allowed for digital items; file names are limited to 70 characters. Etsy collects and remits VAT on digital items purchased by buyers in certain countries, including the EU.
- Preview and AI rules: for digital downloads with a visual component, "include a preview of the actual content buyers will receive"; Etsy requires at least one unedited photo for most items. "Sellers must disclose within their listing description if an item is created with the use of AI." Prohibited: "AI-generated functional instructions, such as craft patterns, recipes, and instructions". The ZIP has no AI mentions; confirm authoring history and disclose only if any generative tooling contributed. No reselling.
- Blockers: no Etsy seller account, OAuth keys (`etsy-keystring.txt`, `etsy-shared-secret.txt`) or token (`etsy-token.json`); the saved `web-etsy-com-state.json` cookies are not an authenticated seller session (requests returned 404/403 on 2026-12-21); automated Etsy search returns HTTP 403 from this host. The $0.20 listing fee and the one-time shop set-up fee are new spend not allowed in this job.
- Manual steps for Ben: open the Etsy shop at https://www.etsy.com/sell and complete identity, payment and tax setup; connect Etsy OAuth through the engine setup card; approve the $0.20 listing fee. A follow-up listing job then uploads the ZIP, fills title, description, tags, preview images, license and disclosure fields, publishes, and verifies the public listing and digital delivery.
- Sources: https://help.etsy.com/hc/en-us/articles/360035902374-Etsy-Fee-Basics, https://help.etsy.com/hc/en-us/articles/115015628847-What-are-Payment-Processing-Fees-for-Selling-on-Etsy, https://help.etsy.com/hc/en-us/articles/360024112614-What-Can-I-Sell-on-Etsy, https://help.etsy.com/hc/en-us/articles/115015628347-How-to-Manage-Your-Digital-Listings, https://help.etsy.com/hc/en-us/articles/115015587567-How-VAT-Works-on-Digital-Items, https://help.etsy.com/hc/en-us/articles/115015672808-How-to-Open-an-Etsy-Shop, https://help.etsy.com/hc/en-us/articles/115015710408-Countries-Eligible-for-Etsy-Payments, https://help.etsy.com/hc/en-us/articles/44297885802647-How-Do-Etsy-s-Listing-Image-Requirements-Apply-to-My-Listings

### Payhip

- Plans: Free Forever is $0/mo and "you will be charged a 5% fee by us on any transactions processed through your Payhip site"; Plus is $29/mo with 2%; Pro is $99/mo with 0%; PayPal and Stripe processing fees apply on top.
- Marketplace: to be eligible a store must "Have made at least $50 (USD) in total sales" and have its accounts team review the store before individual products are approved; only digital products are supported. A new store with 0 sales cannot use Marketplace discovery.
- Prohibited products: the restricted list includes "Debt or loan-related content: Content that involves credit repair, debt settlement services, credit transactions, or insurance activities." Frame the Debt Snowball suite as a household budget and payoff template and make no settlement, credit-repair or insurance claims.
- Blockers: no Payhip account or credential in `~/.secrets`; signup and PayPal or Stripe connection are Ben actions; product creation is manual in the Payhip dashboard. Marketplace discovery is gated at $50 in sales.
- Sources: https://help.payhip.com/article/102-billing-and-upgrading, https://help.payhip.com/article/307-marketplace, https://help.payhip.com/article/205-what-products-are-not-allowed-on-payhip

### Ko-fi

- Fees: Ko-fi Free and Standard both cost $0/mo and charge a 5% service fee on Shop items; tips are 0% on Free and 5% on Standard; payment processor fees still apply (help cites typically about 3% + $0.30); there are no listing fees. Ko-fi Shop supports digital and physical products, payments go straight into the creator's PayPal or Stripe account, and the creator sets terms and handles refunds.
- Discovery: Ko-fi help describes setting up a Shop and sharing it; it does not document a searchable buyer marketplace. That makes it lower priority than Whop and Etsy.
- Blocker: no Ko-fi account or payment connection in `~/.secrets`; defer until Whop and Etsy are handled.
- Sources: https://ko-fi.com/pricing, https://help.ko-fi.com/hc/en-us/articles/360002506494-Does-Ko-fi-take-a-fee, https://help.ko-fi.com/hc/en-us/articles/360009712917-Ko-fi-Shop-Sell-digital-physical-products

### Creative Fabrica (reject for this SKU)

- Official help: "Creative Fabrica became a subscription-only marketplace on June 1st 2026. This means that individual purchases with store credit are no longer possible."
- Business model mismatch for a $29 one-time spreadsheet suite; no account.
- Source: https://help.creativefabrica.com/hc/en-us/articles/360030052131-How-do-I-pay-with-store-credit

### Creative Market (reject)

- Official help: "By default, shops will earn 50% of their list price for each sale." Commission rates vary per shop and product. No seller account exists.
- Source: https://support.creativemarket.com/hc/en-us/articles/201193714-All-About-Shop-Sales-Analytics

### Lemon Squeezy (reject)

- Official migration notice: "Lemon Squeezy is no longer accepting new sign-ups and will shut down on March 31, 2027". Processing stops 2027-03-31.
- Source: https://docs.lemonsqueezy.com/migration

### Amazon KDP (reject for this cross-list)

- KDP publishes ebooks and print books, not `.xlsx` digital bundles delivered by ZIP. The 100-page A4 PDF could only become a separate paperback project with new trim, low-content and ISBN decisions, which is outside cross-listing this ZIP.

## 4. Beat the leader (top competitors by users, opened 2026-12-21)

| Competitor (URL) | Users | Price | Rating | Top complaints or missing features | What ours does about it |
| --- | --- | --- | --- | --- | --- |
| [Vertex42 Debt Reduction Calculator](https://www.vertex42.com/Calculators/debt-reduction-calculator.html) | Over 18,000 paid Extended users; over 1.4 million free downloads | $9.95 Extended; $39.95 commercial | No public star rating shown | Free version "Include up to 10 creditors"; Extended version raises the cap but costs more; license line says "Personal Use Only (not for distribution or resale, see below for a professional license)"; single-purpose calculator; no German edition or 100-page printable workbook | Cellwork Debt Snowball is 12 linked tabs with up to 25 accounts, annual budget, monthly cash flow, sinking funds, net worth and emergency fund, plus 100-page A4 printable PDFs in English and German for $29 one-time with a 60-day guarantee |
| [Tiller](https://tiller.com/pricing/) | 131,000+ Google Workspace Marketplace installations (https://tiller.com/reviews/) | $99/year after 30-day trial, up to 60 days risk-free | 4.8 across 131,000+ installations (https://tiller.com/reviews/) | Recurring subscription with bank connections; no one-time local Excel/Google Sheets file, no German edition and no 100-page printable PDF workbook | One-time $29 for editable Excel and Google Sheets files plus printable PDFs; manual entry, no bank login; English and German; 60-day money-back guarantee |
| [Undebt.it](https://undebt.it/pricing-features-reviews.php) | "100,000s of people helped" (https://undebt.it/) | Free $0; Undebt.it+ $10/year | No public star rating on pricing page | Web-based account; "It doesn't connect directly to your bank (but there are options!)"; "The interface is English only"; Plus costs $10/year; no editable offline Excel/Google Sheets workbook, no German edition and no 100-page printable PDF | One-time $29 offline-capable Excel and Google Sheets files, printable 100-page PDFs in English and German, no subscription and no account required |
| [Pawfect Plan Debt Payoff Tracker](https://pawfectplan.gumroad.com/l/PurpleDebtSnowball) | 335 sales; 8 ratings on Gumroad page | $8 | 5.0 from 8 ratings | Google Sheets only, no Excel workbook or PDF; gamified cat tracker; no annual family budget, cash flow, net worth or sinking-fund tabs; no German edition | 12 tabs including annual budget, cash flow, sinking funds and net worth; Excel and Google Sheets plus 100-page PDF in English and German; $29 with 60-day guarantee |
| [Plenvo Finance Spreadsheet Bundle](https://plenvo.gumroad.com/l/finance-bundle) | Not disclosed; 0 ratings on Gumroad page | $130 | 0 ratings | Five-spreadsheet bundle only; debt tracker covers "up to 10 debts over 360 months"; 30-day refund; PDFs are Quick-Start Guides, not printable workbooks; no German edition | Debt suite alone at $29 (bundle $79), up to 25 debts, 100-page A4 printable workbook, English and German, 60-day guarantee |
| [Living Richly on a Budget Debt Snowball Calculator](https://livingrichly.gumroad.com/l/debt-snowball-calculator) | 45 sales; 1 rating on Gumroad page | $17 | 5.0 from 1 rating | Google Sheets plus walkthrough video only; refund policy says "No refunds allowed"; personal-use only; no Excel workbook, printable workbook or German edition | Excel and Google Sheets files, 100-page PDF, English and German, 60-day guarantee at $29 |
| [Sheets and Notions Debt Free Date Calculator](https://sheetsandnotions.gumroad.com/l/privatedebtfree) | Not disclosed; 0 ratings on Gumroad page | $27 | 0 ratings | Up to 10 debts; printable 100-Box Debt Payoff Tracker; payday breakdown; no annual budget, sinking funds, net worth or German edition; no 100-page workbook PDF | Up to 25 debts, 12 tabs including annual budget, cash flow, sinking funds and net worth, 100-page A4 PDF in English and German, 60-day guarantee |
| [Excel Simplified Monthly Budget Dashboard](https://excelsimplified1.gumroad.com/l/monthly-expenses-tracker) | Not disclosed; 3 ratings on Gumroad page | $13.99 | 3.7 from 3 ratings | Single monthly budget dashboard, not a debt payoff planner; personal use; Quick-Start Guide PDF only; no German edition | Debt payoff plus annual family finance suite, 12 tabs, 100-page PDF, English and German, $29 once |

Supporting listing facts read on 2026-12-21:

- Vertex42 debt page: "Over 1.4 million downloads!", "Over 18,000 Users!", "Include up to 10 creditors. Purchase the extended or pro version to list up to 20 or 40!", "$9.95", "$39.95", "60-DAY MONEY-BACK Guarantee", "License : Personal Use Only (not for distribution or resale, see below for a professional license)".
- Tiller pricing page: "After 30 days, Tiller is just $99/year", "Try Tiller free for 30 days, then get another 30 days backed by a full refund. That's up to 60 days risk-free.", "Sign up with your Microsoft or Google account". Tiller reviews page: "4.8 Across 131,000+ Installations", "95% Would be Disappointed to Lose Tiller".
- Undebt.it pricing page: "Undebt.it Free $0", "Undebt.it+ $10 /year", "The free tier isn't a crippled demo: the calculator, the payoff schedule, unlimited debts and the Excel export are all free and always have been.", "What Undebt.it Doesn't Do ... It doesn't connect directly to your bank (but there are options!)", "The interface is English only."
- Plenvo Gumroad page: $130, "All five Plenvo finance spreadsheets for Excel and Google Sheets in one purchase, each with its own Quick-Start Guide", "Debt Payoff & Savings Tracker: Snowball and avalanche payoff plans for up to 10 debts over 360 months", "30-day money back guarantee".
- Pawfect Plan Gumroad page: $8, 335 sales, 8 ratings at 5.0, "Debt Snowball Tracker Spreadsheet for Google Sheets", "plan up to 35 debts".
- Living Richly Gumroad page: $17, 45 sales, 1 rating at 5.0, "PURCHASE POLICY - Due to the digital nature of this product, all sales are final. No refunds available."
- Sheets and Notions Gumroad page: $27, 0 ratings, "Debt Free Date Calculator - up to 10 debts", "Snowball vs. Avalanche comparison", "Printable 100-Box Debt Payoff Tracker", "No bank login. No Plaid connection. No subscription."
- Excel Simplified Gumroad page: $13.99, 3.7 from 3 ratings, "Works in Microsoft Excel and Google Sheets", "Quick-Start Guide (PDF)".

## 5. Next safe actions and blockers

1. **Whop (next):** run a follow-up packaging and publish job on the existing account `biz_9yjg9N1XyXntvc`. No Ben signup or spend is needed. Verify public product page HTTP 200 and the $29 one-time checkout after publish. Keep checkout on Whop and avoid any "lifetime" claim.
2. **Etsy (after Ben):** Ben opens the shop at https://www.etsy.com/sell, completes identity, payment and tax setup, connects Etsy OAuth through the engine setup card, and approves the $0.20 listing fee plus the one-time shop set-up fee. Then a follow-up listing job uploads the ZIP with preview images, license terms and accurate AI disclosure.
3. **Payhip (later):** Ben creates the account and connects PayPal or Stripe; add one manual product framed as a household budget template; submit to Payhip Marketplace only after the store reaches $50 in sales.
4. **Ko-fi (defer):** revisit only if another low-fee checkout link is wanted; no searchable marketplace discovery.
5. **Rejected:** Creative Fabrica (subscription-only), Creative Market (50% default commission), Lemon Squeezy (sunsetting), Amazon KDP (wrong format for a ZIP spreadsheet bundle).

## 6. Outcomes tracked separately

- Research: complete for this job. No destination package, upload, post, spend, signup, outreach or permission change was performed.
- Staged destination package: none (research-only scope).
- Submitted: no.
- Verified new public listing: no.
- Paid destination sales: 0. Source Gumroad remains live at $29 with 0 sales on 2026-12-21.
