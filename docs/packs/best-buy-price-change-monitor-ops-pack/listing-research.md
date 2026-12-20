# Listing research: Best Buy price export review for n8n (manual kit) (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/opwcmp ($79 one-time)
Localized drafts: `i18n-best-buy-price-change-monitor-ops-pack/store-listings.json` and `i18n-best-buy-price-change-monitor-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the first 36 results returned for any term.

- best buy price monitor: rank before: not found of 49
- best buy price tracker: rank before: not found of 90
- price change monitor: rank before: not found of 91
- n8n price monitoring: rank before: not found of 29
- price monitor: rank before: not found of 487
- n8n workflow: rank before: not found of 1971

Localized Discover probes on the same date: `best buy preis monitor` 0 results, `preisänderung monitor` 0, `n8n preisüberwachung` 0, `monitor de precios` 1, `seguimiento de precios n8n` 2, `suivi des prix` 80, `surveillance des prix n8n` 0, `monitor de preços` 0, `monitoramento de preços n8n` 0, `価格監視` 1, `価格変更 モニター` 1, `n8n 価格 監視` 0, `가격 모니터링` 0, `가격 변동 추적` 0, `n8n 가격 모니터링` 0. Localized demand is thin on Gumroad Discover, so the localized landing docs, metadata, JSON-LD and LLM references target web search and AI answers in each language while the English listing keeps the twelve live tags.

## Rivals

Opened live on 2026-12-20:

- [Price Match Profits for Retail Arbitrage - How I Earn Extra $1,000s from Price Matching](https://pricematchgoat.gumroad.com/l/price-match-profits): "Are you struggling to find valuable products to flip?"; $49; 2 ratings, 5.0 average; one cover and three files (MP4, ODS, PDF, 113.6 MB); leads with a retail arbitrage price matching course and spreadsheet, not a repeatable price-change review workflow.
- [Amazon Price Tracker Paid version](https://amarindaz.gumroad.com/l/jKGwF): "Please try the free version first and check whether it meets your expectations before buying this!"; $2; 0 ratings; one cover, 39.3 KB Google Sheets tracker; leads with pasting ASINs in column A and clicking "Update ASIN details", no change threshold or expected CSV.
- [Amazon Review Tracker - Daily Monitoring [CLAUDE/AGENT SKILL]](https://aiplus3.gumroad.com/l/amzreviews): "Save every review your products get before Amazon makes them inaccessible forever."; $19; 1 rating, 5.0 average; no cover, 29.6 KB local Claude Code/agent skill; leads with daily review scraping into local SQLite, desktop alerts and a CSV/JSON export, not shelf prices.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): "Start with 25 ready-to-import automations for n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; one cover; leads with 25 broad automations across three tools without Best Buy or shelf-price logic.
- [n8n Ops Center: Catch Silent Failures Before Clients Do](https://hubflowca.gumroad.com/l/n8n-ops-center-monitoring): "The n8n Ops Center monitors and audits every workflow of an n8n instance through its API: incidents, health baselines, silent triggers and security risks."; €79; 0 ratings; four covers, 774 KB; leads with three n8n workflows (26 nodes), grouped incidents, a daily health report, an A to F audit and 14 logic checks, and needs n8n API access.
- [100+ Premium n8n Templates (Worth $1000+)](https://usamaakrm.gumroad.com/l/100-premium-n8n-templates): "100+ n8n Templates Makes Your Life Easier"; free+ (pay what you want, suggested $43); 301 ratings, 4.9 average; one cover; leads with a huge cross-purpose n8n template vault and no domain-specific test data.

Real review quotes read on 2026-12-20:

- 100+ Premium n8n Templates, 5 stars, 2026-01-20 (https://usamaakrm.gumroad.com/l/100-premium-n8n-templates/reviews): "You are dope bro. thanks heaps for these cool n8n templates, saves so so much time."
- 100+ Premium n8n Templates, 5 stars, 2025-12-22 (https://usamaakrm.gumroad.com/l/100-premium-n8n-templates/reviews): "I have no idea how to use these. So will start playing. Thank you for the opportunity for me to learn." The same listing has a 1-star review on 2026-09-21 that says "Worst".
- Amazon Review Tracker, 5 stars, 2026-07-10 (https://aiplus3.gumroad.com/l/amzreviews/reviews): "Anthony is a mad scientist. Highly recommend anything he offers that is relevant to you."
- Workflow Blueprints: The 25, 5 stars, 2026-12-15 (https://hoxy.gumroad.com/l/workflow-blueprints-25/reviews): "Great !! Ty"

Sources checked on 2026-12-15 and 2026-12-20:

- Live Gumroad product JSON read through the seller API on 2026-12-20: title "Best Buy price export review for n8n (manual kit)", $79 one-time, two ZIP attachments of 6,883 and 5,870 bytes (12,753 bytes total), public schema Product price 79.0 USD.
- Delivered START-HERE ZIP read on 2026-12-20: START_HERE.md, inactive review_workflow.json (manual trigger "Run example" plus Code nodes "Sample observations" and "Flag material changes", three connected nodes), observations.csv (500 synthetic rows across 125 IDs, 250 expected flags), expected.csv (2 flags), review_queue.csv (worksheet), time_budget.csv (net_usd =B2*B3/60*B4-B5; 120 reviews, 5 minutes saved each, $30 per hour and $50 in costs gives $250 in B6).
- Original archive retained in the download: best-buy-price-change-monitor-ops-pack_workflow.json with three empty-parameter nodes (Schedule Trigger, Fetch Data, Upsert Sheet), best-buy-price-change-monitor-ops-pack_sample_500.csv (500 rows, metric_value and currency columns), NOTION_TEMPLATE.md, best-buy-price-change-monitor-ops-pack_calculator.csv and PLAYBOOK.md.
- Live Apify actor https://apify.com/benthepythondev/bestbuy-scraper checked through the public API on 2026-12-20: 161 total users, 48 monthly active users, $0.0025 per result, monitor mode compares runs for new SKUs and price changes. It is a separate product and not part of the $79 kit.
- Older English guide https://listingrail.com/packs/best-best-buy-price-change-monitor-ops-n8n-workflow-template/ still describes the retired schedule-and-sheet pack, the 500-row 5-column sample CSV and the $910 ROI calculator.
- n8n community template https://n8n.io/workflows/5219-automated-competitor-price-monitoring-with-bright-data-and-n8n/ is a generic Bright Data price-monitoring template with no dedicated Best Buy template.

## Applied

- Title: localized product titles for the live $79 listing, for example German `Best-Buy-Preisexport-Prüfung für n8n (manuelles Kit): 500 Beobachtungen & 10-%-Flags`, Spanish `Revisión de exportación de precios de Best Buy para n8n (kit manual): 500 observaciones y alertas del 10 %`, French `Revue des exports de prix Best Buy pour n8n (kit manuel) : 500 observations et alertes à 10 %`, Brazilian Portuguese `Revisão de exportação de preços da Best Buy para n8n (kit manual): 500 observações e alertas de 10%`, Japanese `Best Buy価格エクスポートレビュー for n8n（マニュアルキット）：500件の観測と10%フラグ`, Korean `n8n용 Best Buy 가격 내보내기 검토(매뉴얼 키트): 500개 관측 및 10% 플래그`.
- Headline: localized subtitles for the manual n8n shelf-price change review kit at 79 USD one-time, with 500 synthetic observations, four credential-free built-in observations, expected CSV, review worksheet (review_queue.csv), time budget calculator (time_budget.csv) and setup guide.
- Description: rebuilt from the live Gumroad listing and delivered START-HERE ZIP read on 2026-12-20: manual n8n change review for shelf price, 500 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Monitor SKU 42 1 from 300 USD to 360 (+20%) to a flat reading at 360 and then 270 (-25%), match model, condition and seller, record membership prices as a separate series, four built-in observations without credentials, two flags compared with expected.csv, review worksheet for spreadsheets or Notion, time budget calculator with =B2*B3/60*B4-B5 and $250 example, setup guide, START-HERE ZIP first, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, not affiliated with Best Buy, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels, buyer Q&A and an optional companion Apify actor link.
- Why: the live Gumroad listing now sells the manual review kit with 500 synthetic observations and a START-HERE ZIP, while the older English Listingrail guide still describes the retired 3-node schedule workflow, the metric_value sample CSV and the $910 ROI calculator. The localized drafts follow the live purchase facts and limits, keep the 10% threshold and Monitor SKU 42 1 example identical across languages, add per-locale `utm_content` checkout links, and leave the older English guide untouched because this job is a non-UI worker. The live Apify actor is linked separately with current verified facts (161 total users, 48 monthly active users, $0.0025 per result; the older 155 users, 43 monthly active users and $3.20 per 1,000 results figures are stale).

## Feature baseline

Read on the live pages and delivered ZIP files on 2026-12-20; our checks are in `tests/test_best_buy_price_change_i18n.py` and `scripts/build_best_buy_price_change_i18n.py --check`.

- Digital download through Gumroad: baseline (6 of 6 rivals); ours: yes, the live $79 listing returns HTTP 200 with schema Product price 79.0 USD and serves two ZIP attachments of 6,883 and 5,870 bytes; copy truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Spreadsheet or Notion worksheet: baseline (5 of 6 rivals: Price Match Profits includes ODS, Amazon Price Tracker is Google Sheets, Amazon Review Tracker exports CSV/JSON, n8n Ops Center includes an Ops Center sheet, and 100+ Premium n8n Templates is a template pack; Workflow Blueprints The 25 is workflow JSON only); ours: yes in the paid pack as described on the live Gumroad listing (review_queue.csv worksheet for spreadsheets or Notion and time_budget.csv calculator); copy truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Importable n8n workflow JSON: baseline (3 of 6 rivals: Workflow Blueprints The 25, n8n Ops Center and 100+ Premium n8n Templates); ours: yes in the paid pack as described on the live Gumroad listing (inactive review_workflow.json with three connected nodes and four built-in observations that run without credentials); copy truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Built-in sample data with an expected output to check a run: present in 1 of 6 rivals (n8n Ops Center ships a 14-check logic test file with its workflows); ours: yes, 500 synthetic observations and expected.csv with two flags, plus four built-in observations that run without credentials; copy truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Live scraping, instance access or connected Google Sheets data: present in 3 of 6 rivals (Amazon Price Tracker reads Amazon through its sheet button, Amazon Review Tracker scrapes Amazon daily, n8n Ops Center reads the n8n API); ours: missing deliberately, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, bring your own CSV export and map fields; truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Broad multi-tool template library or course: baseline (3 of 6 rivals: Price Match Profits is a course, Workflow Blueprints The 25 spans three tools, 100+ Premium n8n Templates is a large vault); ours: missing deliberately, the kit is a focused shelf-price change review kit with 500 synthetic observations.
- 10% shelf-price change flags with two flags checked against an expected CSV and the Monitor SKU 42 1 example: differentiator (0 of 6 rivals mention a 10% threshold, a shelf-price change review or an expected CSV); ours: yes as described on the live listing, truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Optional companion Best Buy data source: differentiator (0 of 6 rivals link a separate Best Buy pricing actor); ours: yes in every localized landing doc and LLM reference, linking https://apify.com/benthepythondev/bestbuy-scraper with verified 2026-12-20 facts (161 total users, 48 monthly active users, $0.0025 per result), clearly marked as not part of the $79 kit; truth-checked by `tests/test_best_buy_price_change_i18n.py`.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_best_buy_price_change_i18n.py` and checked by `tests/test_best_buy_price_change_i18n.py`.

## AI search (GEO/AEO)

- What is the Best Buy price export review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $79 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow with four built-in observations, 500 synthetic observations, expected CSV with two flags, review worksheet for spreadsheets or Notion, time budget calculator, setup guide and START-HERE archive.
- Which changes does the workflow flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, threshold inclusive and editable in minimumPercent, Monitor SKU 42 1 example 300 USD to 360 USD (+20%) to a flat reading at 360 USD and then 270 USD (-25%).
- What counts as a valid observation row?: answered by the landing copy and buyer FAQ: each row needs a non-empty id, a unit, a positive numeric shelf_price and an ISO captured_at with time zone; keep id stable across revisions, convert amounts to the same unit first, a single observation has no comparison and conflicting readings at one time stop the run.
- Does the kit scrape Best Buy or write to Google Sheets?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV and map fields, match model, condition and seller, and record membership prices as a separate series.
- How does the time budget calculator work?: answered by the buyer FAQ in all six locales: time_budget.csv uses =B2*B3/60*B4-B5; 120 reviews, 5 minutes saved each, $30 per hour and $50 in costs gives $250 in B6.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
