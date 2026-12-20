# Listing research: Outbound delivery review for n8n (manual kit) (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/pnyxfw ($99 one-time)
Localized drafts: `i18n-cold-outbound-deliverability-icp-pack/store-listings.json` and `i18n-cold-outbound-deliverability-icp-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the first 36 results returned for any term.

- cold outbound: rank before: not found of 120
- deliverability: rank before: not found of 134
- cold email deliverability: rank before: not found of 54
- outbound deliverability: rank before: not found of 21
- n8n workflow: rank before: not found of 1971
- ICP: rank before: not found of 166

## Rivals

Opened live on 2026-12-20:

- [GTM Engineering Bootcamp](https://salesmagic.gumroad.com/l/gtme-bootcamp): "4 moduli on-demand, 12+ asset operativi e una GTM Review 1:1 per progettare un sistema outbound B2B replicabile, misurabile e scalabile."; $997; 11 ratings, 5.0 average; two 670 px cover images and 8 MP4/PDF files (3.88 GB total); leads with a full outbound B2B system course, AI signals, deliverability, automations, KPIs and a private 1:1 review.
- [AI Cold Calling & WhatsApp Outreach Agent JSON Workflow](https://hamway.gumroad.com/l/AI_Cold_Calling_WhatsApp_Outreach_Agent_JSON_Workflow): "End-to-End Automated Cold Outreach with Apify, RAG & WhatsApp. Stop wasting hours manually searching for prospects..."; $9.89; 0 ratings; four 670x446 cover images and five JSON files; leads with n8n workflows that call Apify, RAG research and WhatsApp.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): "Start with 25 ready-to-import automations for n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; one 670x377 cover image; leads with a broad 25-template collection across three automation tools.
- [Cold Email Agency OS](https://notion4agencies.gumroad.com/l/nepnmi): "The complete operating system for cold email agencies."; $99; 0 ratings; no custom summary on the live page; leads with a connected agency OS for lead sourcing, campaigns, inbox management, replies, meetings and client tracking.
- [The Pressure Profile ICP System](https://poddarayush.gumroad.com/l/pressure-profile-icp): "Build Your ICP in Two Hours. Let AI Run Your GTM Every Day After."; $37; 0 ratings; one ZIP file (1,076,638 bytes); leads with a prompt and ICP pressure-profile system rather than deliverability change review.
- [GPT-4 Powered Cold Mail Workflow with Fully Tailored 3-Email Follow-Ups ( n8n template)](https://diagopl.gumroad.com/l/coldmail-leadgen): "AI-Powered Cold Email Sequence Workflow for n8n"; $30; 0 ratings; one JSON file (103,309 bytes); leads with GPT-4 cold email copy and multi-step scheduling.

## Applied

- Title: localized product titles for the live $99 listing, e.g. German `Outbound-Versandprüfung für n8n (manuelles Kit): 650 Beobachtungen & 10-%-Prüfung`, Spanish `Revisión de entrega outbound para n8n (kit manual): 650 observaciones y revisión del 10 %`, French `Revue de délivrabilité outbound pour n8n (kit manuel) : 650 observations et revue à 10 %`, Brazilian Portuguese `Revisão de entregabilidade outbound para n8n (kit manual): 650 observações e revisão de 10%`, Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n hard-bounce change-review kit at 99 USD one-time, with 650 synthetic observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for hard bounces, 650 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Partner cohort 1 from 20 bounces to 24 (+20%) to flat 24 to 18 (-25%), four built-in observations without credentials, two flags compared with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, START-HERE ZIP, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing is now the manual hard-bounce change-review kit, while the English guide page still says Cold Outbound Deliverability & ICP Ops Pack with a 3-node Schedule Trigger to Upsert Sheet workflow and old 5-column schema. The localized drafts describe the actual purchase facts and limits, keep 650 synthetic observations and the 10% threshold identical across languages, and add per-locale `utm_content` checkout links.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_cold_outbound_i18n.py` and `scripts/build_cold_outbound_i18n.py --check`.

- Importable n8n workflow JSON or automation template: baseline (3 of 6 rivals: hamway, diagopl, hoxy); ours: yes in the paid pack as described by the live Gumroad listing (inactive n8n workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_cold_outbound_i18n.py`.
- Third-party accounts or API keys required for the core flow (Apify, WhatsApp, GPT-4): baseline (2 of 6 rivals explicitly require one: hamway and diagopl); ours: missing deliberately, the built-in observations run without credentials and no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included, as truth-checked by `tests/test_cold_outbound_i18n.py`.
- Course, coaching or done-for-you agency operating system: baseline (2 of 6 rivals: GTM Engineering Bootcamp training plus 1:1 review, Cold Email Agency OS); ours: missing deliberately, the kit is a manual hard-bounce change-review kit with synthetic observations.
- Digital download delivered through Gumroad: baseline (6 of 6 rivals); ours: yes, two ZIP attachments totaling 15,059 bytes as read from the live Gumroad product JSON on 2026-12-20; copy truth-checked by `tests/test_cold_outbound_i18n.py`.
- Hard-bounce 10% change flags with expected CSV and Partner cohort example: differentiator (0 of 6 rivals mention hard bounces, bounce thresholds or an expected CSV); ours: yes as described on the live listing, truth-checked by `tests/test_cold_outbound_i18n.py`.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM reference in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_cold_outbound_i18n.py` and checked by `tests/test_cold_outbound_i18n.py`.

## AI search (GEO/AEO)

- What is the Outbound delivery review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $99 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow, 650 synthetic observations, expected CSV, review worksheet, time budget calculator, setup guide and START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer Q&A: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Partner cohort 1 example 20 to 24 (+20%) to 24 flat to 18 (-25%).
- Does the kit scrape, sync or send email?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV and map fields.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
