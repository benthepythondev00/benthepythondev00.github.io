# Listing research: Zumper Rental Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/qulzg (99 USD one-time)
Localized drafts: `i18n-zumper-rental-ops-pack/store-listings.json` and `i18n-zumper-rental-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; the listing did not appear in the returned results for any term (first page returned up to 36 products).

- rental ops: rank before: not found of 5
- n8n rental: rank before: not found of 8
- n8n property management: rank before: not found of 13
- real estate n8n: rank before: not found of 84
- landlord: rank before: not found of 199
- rental property: rank before: not found of 456

The exact brand query `zumper` returned 0 results and `rent revision review` returned 0 results on the same date. Localized demand is thin on Gumroad Discover, so the localized landing docs, metadata, JSON-LD and LLM references target web search and AI answers in each language while the English listing keeps the live product facts.

## Rivals

Opened live on 2026-12-20:

- [Run Rentals Smoothly (Property Management OS by iManage!)](https://extycreate.gumroad.com/l/imanage): "Run properties, tenants, leases, maintenance, vendors, bills, documents, and dates from one operating home."; $179; 1 rating, 5.0 average, 33 sales shown; leads with a lifetime Notion workspace for self-managing landlords and explicitly says it is not accounting software, rent collection, tenant screening or an enterprise property-management platform.
- [10 Real Estate Automation Templates (Built with AI & n8n)](https://automatewithbishal.gumroad.com/l/RealEstateAutomationToolkit): "Automate the repetitive and research-heavy parts of real estate" from tenant screening to property listing; $19; 0 ratings; leads with 10 AI-powered n8n workflows (mortgage rate alerting, rental price prediction, tenant screening) and requires AI model providers such as OpenAI, Cohere, Anthropic and HuggingFace.
- [RentArrears Hunter](https://digitalvelocityco.gumroad.com/l/RETURNARREARS0611): "Automated rent-chasing system that follows up on late rent politely and on time, every time."; $22.24+ (pay what you want); 1 rating, 5.0 average; leads with an automated rent-chasing n8n workflow using Google Sheets and Gmail, and labels the workflow an "untested raw template" in its own disclaimer.
- [N8N Zillow Rental Property Scraper](https://cbanhan.gumroad.com/l/hgjphe): free ($0+); 1 rating, 5.0 average; public 5-star review: "Amazing build!" (https://cbanhan.gumroad.com/l/hgjphe/reviews.json); leads with a free n8n automation that scrapes Zillow property details and uses ChatGPT for a rental analysis.
- [AI Client Ops: 6 n8n Workflows for Agencies](https://hubflowca.gumroad.com/l/ai-client-ops-n8n-workflows): "6 n8n systems for clients: speed-to-lead, AI inbox triage, reviews, invoice chasing, no-show reminders, weekly reports."; €59; 0 ratings; leads with 6 n8n workflows validated with the official n8n Workflow SDK plus a 9-page PDF guide.
- [The Midnight Lab](https://midnightlab.gumroad.com/l/labmembers): $0+ a month; 14 ratings, 4.4 average, 2,582 sales shown; leads with a membership of n8n and AI workflow templates; public 3-star review: "After more than one attempt, I ran into the same issue identified by others: nodes not properly connected inside the workflows. Each time, I had to spend a significant amount of time troubleshooting problems that should already be solved in a paid, “ready-to-use” setup." (https://midnightlab.gumroad.com/l/labmembers/reviews.json)

## Applied

- Title: localized product titles for the live 99 USD listing, for example German `Zumper Rental Ops Pack: n8n-Mietänderungsprüfung, 600 Beobachtungen & Setup-Guide`, Spanish `Zumper Rental Ops Pack: revisión de cambios de alquiler en n8n, 600 observaciones y guía de configuración`, French `Zumper Rental Ops Pack : revue des changements de loyer dans n8n, 600 observations et guide d'installation`, Brazilian Portuguese `Zumper Rental Ops Pack: revisão de mudanças de aluguel no n8n, 600 observações e guia de configuração`, Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n change-review kit for monthly rent observations (600 synthetic rows, 10% flags), 99 USD one-time.
- Description: rebuilt from the live Gumroad listing and delivered START-HERE ZIP read on 2026-12-20: manual n8n change review for monthly rent, 600 synthetic observations (300 flags across the full file), compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Harbor studio 1 example (1,800 USD -> 2,160 +20% -> flat -> 1,620 -25%), open the START-HERE ZIP first, import the inactive workflow into n8n and run the four built-in observations without credentials, compare the two flags with expected.csv, review worksheet (review_queue.csv) for spreadsheets or Notion, time budget calculator (time_budget.csv) with the =B2*B3/60*B4-B5 formula and the 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs example giving 250 USD net, setup guide (START_HERE.md), connect a CSV reader and map fields for own data, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, original archive retained for reference with empty workflow settings, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels, labels and buyer Q&A.
- Why: Gumroad Discover search for the six tracked terms returned 5 to 456 results and the listing did not appear in the first page of any term (the exact brand query `zumper` returned 0 results on the same date). The top results were a Notion property-management workspace, AI and n8n real-estate templates, rent-chasing workflows, a free Zillow scraper and generic n8n template libraries, none localized for this kit. The localized drafts keep the live manual-kit facts and offline limits identical across languages, link the free MIT starter repo separately, use per-locale `utm_content` checkout links and avoid promising live Zumper scraping, listing fetches or Google Sheets writes. The older English landing page at https://benthepythondev00.github.io/zumper-rental-ops-pack/ still describes the earlier rentops CLI and is not edited because this job is a non-UI worker and the packs page belongs to open PR #196.

## Feature baseline

Read on the live pages and delivered ZIPs on 2026-12-20; our checks are in `tests/test_zumper_rental_ops_i18n.py` and `scripts/build_zumper_rental_ops_i18n.py --check`.

- Digital download through Gumroad: baseline (6 of 6 rivals are delivered through Gumroad digital listings: five paid and one free); ours: yes, two ZIP attachments totaling 14,097 bytes (7,507 and 6,590 bytes) as read from the live Gumroad product on 2026-12-20; copy truth-checked by `tests/test_zumper_rental_ops_i18n.py::test_live_facts_fixture_matches_tested_claims`.
- One-time purchase with no mandatory subscription: baseline (5 of 6 rivals are one-time priced or free; The Midnight Lab is a $0+ a month membership); ours: yes, 99 USD one-time on Gumroad, checked in all seven locales by `tests/test_zumper_rental_ops_i18n.py::test_store_listings_match_live_facts_price_and_utm`.
- Ready-to-import n8n workflow JSON: baseline (5 of 6 rivals mention n8n workflows or templates: automatewithbishal, digitalvelocityco, cbanhan, hubflowca and Midnight Lab; iManage is a Notion workspace); ours: yes in the START-HERE ZIP (review_workflow.json with three connected nodes: Run example, Sample observations and Flag material changes); copy truth-checked by `tests/test_zumper_rental_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- Runs the built-in example without credentials or a Zumper login: baseline (2 of 6 rivals run without a live account or paid API key on the core example: the iManage Notion workspace and the Midnight Lab template library; the scrapers and AI workflows depend on Zillow, ChatGPT, OpenAI or Google Sheets); ours: yes, the four built-in observations run without credentials, a Zumper login or a network call; copy truth-checked by `tests/test_zumper_rental_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- 10% change flags between consecutive readings by ID and unit with expected CSV and the Harbor studio 1 example: differentiator (0 of 6 rivals mention a 10% threshold, expected CSV or a worked rent example); ours: yes as described on the live Gumroad listing, with the Harbor studio 1 example (+20%, flat no alert, -25%) verified by `tests/test_zumper_rental_ops_i18n.py::test_worked_example_rule_matches_live_listing`, and 300 of 600 synthetic rows flag.
- Review worksheet for spreadsheets or Notion: differentiator (0 of 6 rivals mention a per-row review worksheet; iManage sells a Notion workspace, not a review queue); ours: yes, review_queue.csv read from the delivered START-HERE ZIP and described in all locales.
- Time budget calculator with a working formula: differentiator (0 of 6 rivals mention a time budget calculator); ours: yes, time_budget.csv with =B2*B3/60*B4-B5 and the 120 reviews, 5 minutes saved each, 30 USD per hour and 50 USD costs example giving 250 USD net; verified from the delivered START-HERE ZIP and `tests/test_zumper_rental_ops_i18n.py`.
- Live rental listing scraping, rent collection or property-management workspace: baseline (4 of 6 rivals offer one of these: iManage workspace, automatewithbishal real-estate workflow templates, cbanhan Zillow scraper, digitalvelocityco rent chasing); ours: missing deliberately, the kit reviews authorized CSV exports and includes no live feed, scraper, downloader, scheduled sync or Google Sheets integration.
- Localized metadata, landing copy, store listing drafts, JSON-LD, hreflang and llms references in six languages: differentiator (0 of 6 rival listings ship localized landing copy or an hreflang set); ours: yes, generated by `scripts/build_zumper_rental_ops_i18n.py` and checked by `tests/test_zumper_rental_ops_i18n.py::test_locale_set_parity_and_translation` and `test_jsonld_and_hreflang_are_valid_and_complete`.
- Free MIT starter CLI with a local JSON API: differentiator (0 of 6 Gumroad rivals ship one in the opened pages); ours: yes at https://github.com/benthepythondev00/zumper-rental-ops-pack-starter (public repo returns HTTP 200 and MIT license; not edited in this branch).

## AI search (GEO/AEO)

- What is the Zumper Rental Ops Pack?: answered by the localized product title, subtitle and meta description in `i18n-zumper-rental-ops-pack/store-listings.json` and each `i18n-zumper-rental-ops-pack/landing/<locale>.md`.
- Does the pack scrape live Zumper listings or fetch rent data?: answered by `honest_limits` in all six localized store listings and buyer question 1 in all seven languages.
- What is inside the 99 USD START-HERE ZIP?: answered by the six-item `whats_inside` list in every localized store listing and the "Files in the START-HERE ZIP" section of every landing copy.
- How does the workflow flag rent changes of 10% or more?: answered by the Harbor studio 1 worked example (1,800 USD -> 2,160 +20% -> flat -> 1,620 -25%) and buyer question 3 in all seven languages, including 300 of 600 flags across observations.csv.
- How can I review my own monthly rent export in n8n?: answered by quickstart step 4 and buyer question 4 covering id, entity_name, monthly_rent, unit, captured_at, same unit and lease duration, and advertised rent versus move-in concessions.
- How much does the pack cost and where do I buy it?: answered by meta title, meta description, `price_display` and the per-locale checkout URL with `utm_content`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
