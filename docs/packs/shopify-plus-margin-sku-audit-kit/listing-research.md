# Listing research: Shopify Plus Margin & SKU Audit Kit (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/rshzfi ($79 one-time)
Localized drafts: `i18n-shopify-plus-margin-sku-audit-kit/store-listings.json` and `i18n-shopify-plus-margin-sku-audit-kit/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the returned results for any term (36 results were returned for the 147-result `shopify profit` and 76-result `n8n shopify` queries; every result was returned for the other four queries).

- shopify margin: rank before: not found of 34
- shopify sku audit: rank before: not found of 1
- shopify profit: rank before: not found of 147
- shopify cogs: rank before: not found of 6
- shopify profit margin: rank before: not found of 20
- n8n shopify: rank before: not found of 76

## Rivals

Opened live on 2026-12-20:

- [Catalog Doctor: Offline Catalog Audit](https://cero.gumroad.com/l/assortproof): "A catalog row can look complete and still contain an invalid price, a blank that overwrites existing data, or a duplicate SKU."; $29; 7 ratings, 4.7 average; leads with an offline HTML app and Quick Start PDF with six catalog audit modes, built-in sample data, staged fixes and a reviewed export.
- [Pricing & Profitability System (Excel)](https://guideverket.gumroad.com/l/pricing-profitability-system): "Most pricing decisions feel small. They rarely are."; $59; 0 ratings; leads with an Excel Price & Profit Calculator, Break-Even Analysis Model and Dynamic Financial Dashboard for e-commerce sellers, founders and consultants.
- [CartMargin OS - US & UK E-Commerce Unit Economics, Tariff/VAT & ROAS Profit Suite](https://openworksheet.gumroad.com/l/cartmargin-os-us-uk): "Your Ads Manager Says 2.8x ROAS. Your Bank Account Says Otherwise."; $29; 0 ratings; leads with six offline modules for SKU contribution margin and break-even ROAS, landed COGS and tariff/VAT builder, ad scaling simulator, cash conversion cycle, bundle AOV lab and a multi-SKU portfolio vault.
- [Multi-Channel E-Commerce Command Center - Amazon, eBay, Etsy & Shopify Profit, Fees & Inventory Tracker (Excel Template)](https://openworksheet.gumroad.com/l/Multi-Channel-E-Commerce-Command-Center): "Know which channel really makes you money"; $19; 0 ratings; leads with 12 connected Excel tabs that map pasted order reports, fee rules, landed cost, price planning and low-stock alerts.
- [Profit Tracker for Shopify Stores v0.1](https://amberkaraditya.gumroad.com/l/xvuzvx): "Shopify Profit Tracker - Automated Profit & P&L Dashboard"; $9+; 0 ratings; leads with an n8n automation workflow JSON and eight setup steps that need a configured n8n environment plus Shopify and data-source credentials.
- [Shopify Year-Over-Year Net Sales, Profit Margin, and Cost of Goods Sold Model](https://patmigliaccio.gumroad.com/l/shopify-monthly-net-sales-profit-margin): "Unlock your Shopify e-commerce analytics with this download for Google Sheets."; $12; 1 rating, 5.0 average; leads with a Google Sheets model for YoY net sales, profit margin and COGS exported from Shopify.

Shopify App Store benchmark read on 2026-12-20: [TrueProfit: Profit Calculator](https://apps.shopify.com/trueprofit) lists from $35 per month ($35 Basic, $60 Advanced), 4.9 from 934 reviews, and English, French and Spanish app languages. Reviewers praise having COGS, ad spend, shipping and product costs in one place instead of nightly spreadsheets, while the 1-star review shown complains about triple billing over $300 and says the app is overpriced.

## Applied

- Title: localized product titles for the live $79 listing, e.g. German `Shopify Plus SKU-Margenprüfung für n8n (manuelles Kit): 750 Beobachtungen & 10-%-Prüfung`, Spanish `Revisión de márgenes por SKU de Shopify Plus para n8n (kit manual): 750 observaciones y revisión del 10 %`, French `Revue des marges par SKU Shopify Plus pour n8n (kit manuel) : 750 observations et revue à 10 %`, Brazilian Portuguese `Revisão de margens por SKU do Shopify Plus para n8n (kit manual): 750 observações e revisão de 10%`, Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n gross-profit change-review kit at 79 USD one-time, with 750 synthetic observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for gross profit, 750 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Accessories SKU 1 from 800 USD to 960 (+20%) to a flat 960 and then 720 (-25%), equal quantities and a consistent cost basis, check returns and discount allocations, four built-in observations without credentials, two flags compared with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, START-HERE ZIP, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing now sells the manual n8n SKU margin review kit (title Shopify Plus SKU margin review for n8n (manual kit), $79), while the older English Listingrail guide at https://listingrail.com/packs/best-shopify-plus-margin-sku-audit-workflow-template/ still says the Gumroad listing returns only the title and cites n8n workflow #24637, the read-only COGS completeness skill and Mixtable formulas. The localized drafts follow the live Gumroad purchase facts and limits, link the free MIT starter CLI separately, and add per-locale `utm_content` checkout links. The older English guide is not edited because this job is a non-UI worker and that file belongs to an earlier job.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_shopify_margin_sku_audit_i18n.py` and `scripts/build_shopify_plus_margin_sku_audit_i18n.py --check`.

- Digital download through Gumroad: baseline (6 of 6 rivals); ours: yes, the live $79 listing returns HTTP 200 with schema Product price 79.0 USD; truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Spreadsheet or Notion template: baseline (4 of 6 rivals: Pricing & Profitability Excel, CartMargin CSV workbooks, Multi-Channel Excel template, Shopify YoY Google Sheets); ours: yes in the paid pack as described on the live Gumroad listing (review worksheet for spreadsheets or Notion and time budget calculator); copy truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Product, margin or profit analysis: baseline (6 of 6 rivals: Catalog Doctor validates catalog rows and flags duplicate SKU and price issues; the other five analyze margins, profit or channel economics); ours: yes, 750 synthetic observations of gross profit by SKU with 10% change flags; copy truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Live Shopify Admin sync or connected store data: present in 1 of 6 rivals (Profit Tracker for Shopify Stores needs a configured n8n environment and Shopify/data-source credentials; the other five are offline files or pasted reports); ours: missing deliberately, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV export and map fields; truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Importable n8n workflow JSON: present in 1 of 6 rivals (Profit Tracker for Shopify Stores, $9+); ours: yes in the paid pack as described on the live Gumroad listing (inactive workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Built-in sample data: present in 1 of 6 rivals (Catalog Doctor ships built-in sample data); ours: yes, four built-in observations that run without credentials and two flags checked against the expected CSV; copy truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- 10% gross-profit change flags with expected CSV and the Accessories SKU 1 example: differentiator (0 of 6 rivals mention a 10% threshold or expected CSV); ours: yes as described on the live Gumroad listing, truth-checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 Gumroad rivals ship localized metadata or an hreflang set; TrueProfit lists English, French and Spanish app languages on its App Store page, not localized listing drafts); ours: yes, generated by `scripts/build_shopify_plus_margin_sku_audit_i18n.py` and checked by `tests/test_shopify_margin_sku_audit_i18n.py`.
- Free MIT starter CLI with a local CSV audit: differentiator (0 of 6 Gumroad rivals ship a free MIT starter CLI); ours: yes at https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-shopify-plus-margin-sku-audit-kit (public folder returns HTTP 200; its `marginop` CLI passes 21 unit tests and reproduces the quoted 57.8% blended margin, 7 flagged SKUs and $972.22 price rise).

## AI search (GEO/AEO)

- What is the Shopify Plus SKU margin review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $79 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow with four credential-free built-in observations, 750 synthetic observations, expected CSV with two flags, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Accessories SKU 1 example 800 USD to 960 USD (+20%) to a flat 960 USD and then 720 USD (-25%).
- Does the kit connect to Shopify or sync data?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV and map fields; use equal quantities and a consistent cost basis and check returns and discount allocations.
- Is there a free version?: answered by the starter CLI section and buyer FAQ: the free MIT licensed `marginop` CLI in the public starter folder validates a product CSV, calculates gross margin per SKU, values inventory, flags negative and below-target margins, checks MAP floors and stock levels, needs Python 3.9 or newer, no account and no API key, and its 20-row sample audit reports a 57.8% blended margin, 7 flagged SKUs and $972.22 price rise.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
