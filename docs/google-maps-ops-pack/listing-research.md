# Listing research: Google Maps Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/boyksz ($79 one-time)
Localized drafts: `oss/google-maps-ops-pack/i18n/store-listings.json` and `oss/google-maps-ops-pack/i18n/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the first page of results for any term.

- google maps scraper: rank before: not found of 63
- n8n google maps: rank before: not found of 73
- local seo: rank before: not found of 372
- google business profile: rank before: not found of 308
- google maps audit: rank before: not found of 32
- google maps: rank before: not found of 1193

## Rivals

Opened live on 2026-12-20:

- [MapLeads Pro: Unlimited Google Maps Leads Extractor & Automated WhatsApp Outreach](https://rachidnichan.gumroad.com/l/mapleads-pro): leads with unlimited Google Maps lead extraction and WhatsApp outreach from a desktop or server; $97 list, displayed at $29.10 with the LAUNCH70 code; 3 ratings, 5.0 average; requires live scraping and WhatsApp connection, no offline change-review workflow.
- [Automate SendGrid Email Workflows with Leads from Google Maps & Business Websites](https://buzdesigns.gumroad.com/l/from-lead-to-email-campaign): leads with a six-workflow n8n lead-generation and email campaign system; $150+; 0 ratings; requires Apify, Google Sheets, SendGrid, Gmail and OpenAI, and scrapes live Maps data.
- [Google Maps leads Scraper 2.0 (Runs autonomously for FREE)](https://primeflowautomation.gumroad.com/l/GoogleMapsleadsScraper): leads with territory-grid browser miners and website contact extraction; £20 plus paid options; 0 ratings; requires live scraping and browser miners.
- [Google Maps Lead Scraping with Emails without any paid tools](https://zainkhanofficial.gumroad.com/l/google-maps-lead-generation-with-email-enrichment): leads with an n8n workflow that enriches a browser-extension Google Maps export with emails; $25; 0 ratings; requires n8n, Google Sheets and website crawling.
- [Complete Local SEO SOP (14-Module System Built on the Koray Framework)](https://ehsankhanseo.gumroad.com/l/local-seo-sop): leads with a 14-module local SEO training SOP; $9+; 18 ratings, 4.8 average; education only, no CSV workflow or CLI.
- Adjacent actor rival: [Google Maps Scraper](https://apify.com/compass/crawler-google-places) on Apify; JSON-LD price $1.50 per 1,000 scraped places (page text says from $0.40 per 1,000 on higher plans); 749,275 users and 4.7 average across 1,834 reviews on 2026-12-20; scrapes live Google Maps rather than reviewing an offline export.

## Applied

- Title: localized product titles, e.g. German `Google Maps Ops Pack: manuelle n8n-Änderungsprüfung für Richtungsanfragen, 450 synthetische Beobachtungen & Setup-Guide`, Spanish, French, Brazilian Portuguese, Japanese and Korean equivalents.
- Headline: localized subtitle describing the manual n8n change-review kit for Google Maps direction requests at 79 USD one-time.
- Description: rebuilt from the live Gumroad listing text read on 2026-12-20: manual n8n change review for direction requests, 450 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, the West branch 1 example (200 to 240 at +20%, flat, then 180 at -25%), review worksheet for spreadsheets or Notion, time budget calculator, START-HERE setup guide, original archive kept for reference with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: Gumroad Discover has no indexed Google Maps listing for the six checked terms and the local rivals are live scraping, outreach or education products that require Apify, SendGrid, OpenAI or a browser extension. The listing and all six localization drafts now state the actual delivered kit and its offline limits, use per-locale `utm_content` checkout links, and keep the English source facts identical across languages.

## Feature baseline

Read on the live pages and bundled ZIPs on 2026-12-20; our checks are the starter tests in `oss/google-maps-ops-pack/tests/`.

- Live scraping or lead extraction (Apify, browser extension, browser miners): baseline (4 of 5 Gumroad rivals: mapleads-pro, from-lead-to-email-campaign, GoogleMapsleadsScraper, google-maps-lead-generation-with-email-enrichment); ours: missing deliberately, the starter CLI and paid kit are offline and compute only from the CSV you supply, as tested by `tests/test_mapsops.py`.
- n8n workflow: baseline (2 of 5 Gumroad rivals: from-lead-to-email-campaign, google-maps-lead-generation-with-email-enrichment); ours: yes in the paid pack as described by the live listing (`review_workflow.json`, inactive 3-node manual change-review workflow); the free starter CLI does not ship the paid workflow.
- Spreadsheet or CSV output: baseline (4 of 5 Gumroad rivals); ours: yes, free CLI writes an enriched CSV and JSON tested by `tests/test_mapsops.py`; the paid kit includes `observations.csv`, `expected.csv`, `review_queue.csv` and `time_budget.csv` per the live listing.
- External accounts or API keys required (Apify, SendGrid, OpenAI, Google Sheets, Gmail): baseline (3 of 5 rivals require one or more); ours: missing deliberately, the free CLI and the paid change-review kit are offline with no account, API key or network call, as tested by `tests/test_mapsops.py`.
- Localized store metadata, landing copy, JSON-LD, hreflang and `llms.txt` in six languages: differentiator (0 of 5 rivals ship localized metadata or an hreflang set); ours: yes, tested by `oss/google-maps-ops-pack/tests/test_i18n.py` and `tests/test_google_maps_ops_i18n.py`.
- Read-only local JSON API with OpenAPI 3.1 and Postman collection: differentiator (0 of 5 Gumroad rivals ship one); ours: yes, tested by `tests/test_mapsops.py` and published at the public Postman collection URL.
- Offline Google Maps business profile audit with category-and-city medians, profile score, opportunity score, flags and next action: differentiator (0 of 5 rivals; Apify rival scrapes live data but has no offline scorecard); ours: yes, tested by `tests/test_mapsops.py`.
- Manual 10% change-review workflow for Google Maps direction requests with 450 synthetic observations, expected flags, review worksheet and time budget calculator: differentiator (0 of 5 rivals); ours: yes in the paid pack as described on the live Gumroad listing, with the copy truth-checked by `tests/test_i18n.py`.

## AI search (GEO/AEO)

- What is the Google Maps Ops Pack?: answered by the localized product title, subtitle and summary in `i18n/store-listings.json` and the landing docs under `i18n/landing/`.
- What does the $79 pack include?: answered by the six-item `whats_inside` list in every localized store listing (inactive 3-node n8n workflow, 450 synthetic observations and expected flags, review worksheet, time budget calculator, setup guide, original reference archive).
- Is the free Google Maps Ops CLI really free?: answered by the first buyer Q&A in every localized store listing and by the free CLI FAQ in `i18n/locales.json`.
- Does the pack scrape Google Maps or connect Google Sheets?: answered by `honest_limits` and the second buyer Q&A in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration.
- How does the n8n workflow flag a material change?: answered by the third buyer Q&A and the landing docs: compares consecutive readings by `id` and `unit`, flags changes of 10% or more in either direction, flat readings produce no alert, conflicting readings stop the run.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
