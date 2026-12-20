# Listing research: E-Commerce Returns & Margin Recovery Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/cphqkz ($69 one-time)
Localized drafts: `i18n-ecom-returns-margin-recovery-pack/store-listings.json` and `i18n-ecom-returns-margin-recovery-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the 36 returned results for any term.

- ecommerce returns: rank before: not found of 47
- returns management: rank before: not found of 591
- shopify returns: rank before: not found of 37
- ecommerce spreadsheet: rank before: not found of 78
- ecommerce margin: rank before: not found of 42
- n8n workflow: rank before: not found of 1971

## Rivals

Opened live on 2026-12-20:

- [The Science-based Playbook of Ecommerce Optimization](https://ariyh.gumroad.com/l/ecommerce): "Boost your profits using the latest scientific discoveries. Not opinions or sketchy data."; $59; 21 ratings, 5.0 average, 579 sales; PDF playbooks; leads with university research summaries for ecommerce teams with no claims of a workflow or CSV review.
- [E-commerce Business OS](https://notion4agencies.gumroad.com/l/fwikzc): "Run your entire e-commerce business in one organized Notion system."; $69; 0 ratings; no files listed; leads with a Notion workspace for products, campaigns, suppliers and performance tracking.
- [Pricing & Profitability System (Excel)](https://guideverket.gumroad.com/l/pricing-profitability-system): "A professional Excel-based pricing system for anyone who sells products or services."; list $69, shown at $59 with discount; 0 ratings; one ZIP (229,294 bytes); leads with Excel pricing, break-even and profitability tracking models.
- [Standard Financial Model](https://tdavidson.gumroad.com/l/standard): "A five-year financial model template for Excel or Google Sheets."; $0+ (suggested $199, model plus working session $395+); 54 ratings, 5.0 average; one XLSX (3,959,075 bytes); leads with a three-statement financial model, open source under Apache 2.0, with an MCP server.
- [eCommerce ROI Kit](https://tshapedmarketer.gumroad.com/l/ecommerceroikit): "Start Transforming Your eCommerce Business Into A 6 / 7 Figure Machine in 30 Days"; $19.90; 0 ratings; one XLSX (620,008 bytes); leads with a plug-and-play ROAS, CAC and funnel metrics sheet for beginners to intermediates.
- [Amazon Spend Tracker Dashboard](https://allthingsecommerce.gumroad.com/l/amazoninventorydashboard): "A fully editable Amazon spreadsheet, with a visual dashboard to summarise all your important data!"; £9.99; 0 ratings; leads with an Amazon inventory and spend spreadsheet with dropdowns and a monthly target.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): "Start with 25 ready-to-import automations for n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; leads with a cross-tool collection of 25 workflow starting points.

Public review quotes read on 2026-12-20:

- The Science-based Playbook of Ecommerce Optimization: "I really like the way the Playbook is set out. Easily digestible while still being packed with good info and links to the actual studies. Great work guys." (https://ariyh.gumroad.com/l/ecommerce/reviews.json)
- Standard Financial Model: "Taylor's Foresight model is a game-changer for startup financial planning. Comprehensive, well-structured, and handles complex scenarios like multiple revenue streams and headcount planning with ease. Taylor is also incredibly responsive when questions arise. For the price, this is an absolute steal" (https://tdavidson.gumroad.com/l/standard/reviews.json)

## Applied

- Title: localized product titles for the live $69 listing, e.g. German `E-Commerce-Retourkostenprüfung für n8n (manuelles Kit): 600 Beobachtungen & 10-%-Flags`, Spanish `Revisión de costes de devolución de e-commerce para n8n (kit manual): 600 observaciones y alertas del 10 %`, French `Revue des coûts de retour e-commerce pour n8n (kit manuel) : 600 observations et alertes à 10 %`, Brazilian Portuguese `Revisão de custos de devolução de e-commerce para n8n (kit manual): 600 observações e alertas de 10%`, plus Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n return cost change-review kit at 69 USD one-time, with 600 synthetic observations, four credential-free built-in observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for return cost, 600 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Canvas bag SKU 1 from 600 USD to 720 USD (+20%) to a flat reading and then 540 USD (-25%), open the START-HERE ZIP first, import the inactive workflow into n8n and run the four built-in observations without credentials, compare two flags with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, connect a CSV reader and map fields, AI-assistance disclosure, free MIT `returnops` starter link and per-locale `utm_content` checkout links.
- Why: the live Gumroad listing sells the manual n8n return cost change-review kit while Gumroad Discover terms for ecommerce returns, returns management, shopify returns, ecommerce spreadsheet, ecommerce margin and n8n workflow did not surface our listing in the first 36 results. Rivals sell Notion workspaces, generic financial spreadsheets or PDF playbooks, and none ship localized metadata, a return cost 10% change rule with an expected CSV or a free open-source returns CLI. The localized drafts keep the live purchase facts and limits identical across languages and let each locale link to its own Gumroad checkout with `utm_content=<locale>`.

## Feature baseline

Read on the live pages on 2026-12-20; our checks are in `tests/test_ecom_returns_i18n.py` and `scripts/build_ecom_returns_i18n.py --check`.

- Digital download delivered through Gumroad: baseline (6 of 6 rivals); ours: yes, the live $69 listing returns HTTP 200 and lists two ZIP files totaling 14,078 bytes; copy truth-checked by `tests/test_ecom_returns_i18n.py`.
- Spreadsheet or Notion template: baseline (5 of 6 rivals: fwikzc, pricing-profitability-system, standard, ecommerceroikit, amazoninventorydashboard); ours: yes in the paid pack as described on the live Gumroad listing (review worksheet for spreadsheets or Notion and time budget calculator); copy truth-checked by `tests/test_ecom_returns_i18n.py`.
- Importable n8n workflow JSON: differentiator against the six rivals (1 of 6 rivals mentions workflow automation, workflow-blueprints-25 across n8n, Make and Zapier); ours: yes in the paid pack as described on the live Gumroad listing (inactive n8n workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_ecom_returns_i18n.py`.
- 10% change flags with two flags checked against an expected CSV and the Canvas bag SKU 1 example: differentiator (0 of 6 rivals mention return cost, a 10% threshold or an expected CSV); ours: yes as described on the live Gumroad listing, truth-checked by `tests/test_ecom_returns_i18n.py`.
- Free MIT starter CLI for order and return CSVs (return rates, refund leakage, net margin leak, recovery rate, SKU flags, priority queue): differentiator (0 of 6 Gumroad rivals ship a CLI); ours: yes at https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-ecom-returns-margin-recovery-pack, with 11 passing unit tests and a verified 2026-12-15 sample result.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM reference in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_ecom_returns_i18n.py` and checked by `tests/test_ecom_returns_i18n.py`.

## AI search (GEO/AEO)

- What is the E-commerce return cost review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $69 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow with four credential-free built-in observations, 600 synthetic observations, expected CSV with two flags, review worksheet, time budget calculator and setup guide with START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Canvas bag SKU 1 example 600 USD to 720 USD (+20%) to flat 720 USD to 540 USD (-25%).
- Does the kit scrape my store or sync data?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; connect a CSV reader and map your fields.
- Is there a free version?: answered by the starter CLI section and buyer FAQ: the free MIT `returnops` CLI in `oss-ecom-returns-margin-recovery-pack` validates order and return CSVs and calculates return rates, refund leakage, net margin leak, recovery rate, SKU flags and an open-returns queue locally with Python 3.9+ and the standard library only.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
