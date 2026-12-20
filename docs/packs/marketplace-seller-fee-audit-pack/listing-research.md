# Listing research: Marketplace Seller Fee & Margin Audit Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/zsrqge ($79 one-time)
Localized drafts: `i18n-marketplace-seller-fee-audit-pack/store-listings.json` and `i18n-marketplace-seller-fee-audit-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=seller%20fees` and the same query URL for each term on 2026-12-20. Gumroad returned 36 listings per page, and our listing did not appear in the returned results for any term.

- seller fees: rank before: not found of 226
- marketplace seller: rank before: not found of 123
- amazon seller fee: rank before: not found of 19
- etsy fee calculator: rank before: not found of 13
- fba profit calculator: rank before: not found of 15
- n8n workflow: rank before: not found of 1971

## Rivals

Opened live on 2026-12-20:

- [Digital Seller Fee Calculator | Free Etsy, Gumroad, Shopify & Payhip Fee Comparison Spreadsheet for Digital Product Sellers](https://ellacreativeworks.gumroad.com/l/cwezeu): free; 0 ratings; one XLSX file (12,299 bytes); leads with a spreadsheet that compares take-home pay on Etsy, Gumroad direct, Gumroad Discover, Shopify, Payhip and an own site, and notes a $6.20 swing on a $24 sale between the best and worst platform.
- [THE AMAZON REALITY CHECK How Much Do You Actually Keep After Amazon Takes Its Cut?](https://ccsuiteretail.gumroad.com/l/nrggo): $24.99; 0 ratings; two files (PDF and XLSX, 4,971,689 bytes); leads with an Amazon FBA profitability guide plus the CC Retail Suite Excel Calculator covering referral fees, fulfillment, storage and advertising.
- [Etsy Shop Manager](https://jordilabs.gumroad.com/l/Etsy-Shopmanager): $19; 6 ratings, 5.0 average; no files shown in the product JSON; leads with an all-in-one Etsy store management, analysis and growth tool, and the one public review reads "Jordi made it, I buy it".
- [SourceLens: The Smartest Keepa Overlay for Amazon OA Sellers](https://cleartheshelf.gumroad.com/l/SourceLens): $47; 6 ratings, 5.0 average; no files shown in the product JSON; leads with a Chrome extension that overlays Keepa with Amazon eligibility checks and seller research, and a public review reads "A well thought out extension with so many useful functions packed into a single tool.".
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): $59; 1 rating, 5.0 average; no files shown in the product JSON; leads with 25 ready-to-import automations for n8n, Make and Zapier.
- [Small Business Manager (Pro)](https://sunnyhub.gumroad.com/l/tzinh): $9.99; 8 ratings, 5.0 average; no files shown in the product JSON; leads with a Notion template for handmade and product sellers to track orders, stock, money, marketing and monthly profit. A public review says: "Exactly what I need, I had only played with the free version for like 10 minutes to look at it properly when I decided that $10 was a very fair price for all this work".

## Applied

- Title: localized product titles for the live $79 listing, e.g. German `Prüfung der Marktplatz-Verkäufergebühren für n8n (manuelles Kit): 800 Beobachtungen & 10-%-Flags`, Spanish `Revisión de comisiones de vendedor de marketplace para n8n (kit manual): 800 observaciones y alertas del 10 %`, French `Revue des frais vendeur marketplace pour n8n (kit manuel) : 800 observations et alertes à 10 %`, Brazilian Portuguese `Revisão de taxas de vendedor de marketplace para n8n (kit manual): 800 observações e alertas de 10%`, Japanese `n8n向けマーケットプレイス販売手数料レビュー（マニュアルキット）：800件の観測と10%フラグ`, Korean `n8n용 마켓플레이스 판매자 수수료 검토(수동 키트): 관측 800건 및 10% 플래그`.
- Headline: localized subtitles for the manual n8n seller fee change-review kit at 79 USD one-time, with 800 synthetic observations, an inactive workflow with four credential-free built-in observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for selling fees, 800 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Outdoor SKU batch 1 from 240 USD to 288 USD (+20%) to a flat 288 USD and then 216 USD (-25%), compare the same order volume and check category changes, promotions and fulfillment fees, four built-in observations without credentials, two flags checked against the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, START-HERE ZIP first, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and the AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing now sells the manual seller fee change-review kit at $79, while the older OSS starter README still describes the 3-node Schedule Trigger to Upsert Sheet workflow and 5-column schema. The localized drafts follow the live Gumroad purchase facts and limits, link the free MIT starter CLI feeaudit.py on GitHub separately, and add per-locale `utm_content` checkout links. No visual UI file is edited by this non-UI job.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_marketplace_seller_fee_audit_i18n.py` and `scripts/build_marketplace_seller_fee_audit_i18n.py --check`.

- Digital download delivered through Gumroad: baseline (6 of 6 rivals are Gumroad listings); ours: yes, the live $79 listing returns HTTP 200 with two ZIP files totaling 17,054 bytes in the product JSON.
- Spreadsheet, calculator or worksheet for seller fees or margins: baseline (4 of 6 rivals: Digital Seller Fee Calculator, THE AMAZON REALITY CHECK, Etsy Shop Manager, Small Business Manager (Pro)); ours: yes in the paid pack as described on the live Gumroad listing (review worksheet for spreadsheets or Notion and time budget calculator); copy truth-checked by `tests/test_marketplace_seller_fee_audit_i18n.py`.
- Importable n8n workflow JSON: differentiator (0 of 6 rivals mention n8n); ours: yes in the paid pack as described on the live Gumroad listing (inactive workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_marketplace_seller_fee_audit_i18n.py`.
- 10% seller fee change flags with two flags checked against an expected CSV and the Outdoor SKU batch 1 example: differentiator (0 of 6 rivals mention a 10% threshold or an expected CSV); ours: yes as described on the live Gumroad listing, truth-checked by `tests/test_marketplace_seller_fee_audit_i18n.py`.
- Free MIT starter CLI with a local JSON API: differentiator (0 of 6 Gumroad rivals ship one); ours: yes at https://github.com/benthepythondev00/marketplace-seller-fee-audit-pack-starter (public repository returns HTTP 200; feeaudit.py on the 16-SKU sample reports $58,010.00 gross revenue, $16,288.23 fees, a 28.1% blended fee rate, $39,491.47 net revenue, $5,174.17 net profit, a 9.7% blended net margin and 1 row missing COGS, checked by `tests/test_marketplace_seller_fee_audit_i18n.py`).
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_marketplace_seller_fee_audit_i18n.py` and checked by `tests/test_marketplace_seller_fee_audit_i18n.py`.
- Live marketplace settlement sync, scraping or a seller API: baseline (0 of 6 rivals offer it); ours: missing deliberately, the paid kit is a manual change-review workflow and the copy states that no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.

## AI search (GEO/AEO)

- What is the Marketplace seller fee review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $79 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow with four built-in observations, 800 synthetic observations, expected CSV with two flags, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Outdoor SKU batch 1 from 240 USD to 288 USD (+20%) to a flat 288 USD and then 216 USD (-25%).
- Does the kit scrape marketplaces or sync data?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV export and map fields.
- Is there a free version?: answered by the starter CLI section and buyer FAQ: the free MIT `feeaudit.py` CLI and local read-only JSON API on GitHub need Python 3.9 or newer, no account and no API key; the 16-SKU sample spans Amazon, eBay, Etsy, Walmart and TikTok Shop.
- Is the pack accounting, tax or investment advice?: answered by the buyer FAQ: the 10% rule and free CLI flags are screening heuristics; confirm fee categories, refunds and missing COGS against settlement reports, and the sample rows are fictional.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
