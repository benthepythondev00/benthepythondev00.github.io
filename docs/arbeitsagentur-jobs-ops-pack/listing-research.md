# Listing research: Arbeitsagentur Jobs Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/zepsx ($99 one-time)
Localized drafts: `oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings.json` and `oss/arbeitsagentur-jobs-ops-pack/i18n/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the first page of results for any term.

- arbeitsagentur: rank before: not found of 1
- n8n workflow: rank before: not found of 1971
- recruiting n8n: rank before: not found of 16
- job board automation: rank before: not found of 32
- n8n template: rank before: not found of 995
- job scraper: rank before: not found of 40

## Rivals

Opened live on 2026-12-20:

- [AI-powered Automated Job Search & Application Workflow v3: Multiple Job Boards!](https://denorgerald.gumroad.com/l/multi_job_boards): "Automate Your Job Search: Find Opportunities on LinkedIn, Indeed, Glassdoor & More!"; $39; 3 ratings, 1.3 average (2 of 3 are 1-star); no refunds allowed; leads with AI resume and cover letter generation and multi-board job sourcing, with Apify, Google Sheets, Gmail, OpenRouter and optional Adzuna setup.
- [LinkedIn Talent Pipeline: AI-Powered Candidate Search & Ranking with GPT-4o](https://badrtarik.gumroad.com/l/candidate_ranking): "The Ultimate AI Recruiting Solution for Finding Perfect Candidates"; $49+; 1 rating, 5.0 average; leads with LinkedIn candidate discovery and GPT-4o profile ranking through n8n, Apify and Google Sheets, focused on candidate sourcing rather than Arbeitsagentur role counts.
- [AI Recruitment Automation Pipeline - Resume Parsing, GPT-4 Evaluation, Assessment Triggers & Interview Scheduling](https://ajfreelance.gumroad.com/l/ujwsyy): "Automate Your Hiring Process with AI - End-to-End Recruitment Workflow in n8n"; $30+; 0 ratings; no refunds allowed; leads with resume collection, OpenAI evaluation, assessment triggers and interview scheduling with Google Sheets.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): "Start with 25 ready-to-import automations across n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; leads with a broad 25-workflow template collection for several automation tools, not a job-board or Arbeitsagentur review kit.
- Adjacent API rival: [Arbeitsagentur Job Scraper & Job Search API - DE + Remote](https://apify.com/fast_data_asap/job-search-api) on Apify; description states "$2.50 per 1,000 jobs"; the public Apify API reports 5 total users, 2 users in the last 30 days and 0 actor reviews on 2026-12-20.

## Applied

- Title: localized product titles, e.g. German `Arbeitsagentur Jobs Ops Pack: n8n-Änderungsprüfung, 500 Beobachtungen & Setup-Guide`, Spanish `Arbeitsagentur Jobs Ops Pack: revisión de cambios en n8n, 500 observaciones y guía de configuración`, French, Brazilian Portuguese, Japanese and Korean equivalents.
- Headline: localized subtitle describing the manual n8n change-review kit for Arbeitsagentur open-role observations at 99 USD one-time.
- Description: rebuilt from the live Gumroad listing text read on 2026-12-20: manual n8n change review for open roles, 500 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more, expected sample flags, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: Gumroad has no indexed Arbeitsagentur listing and the local n8n/recruiting rivals are mostly job-seeker application tools or candidate-sourcing pipelines that require Apify, OpenAI, Google Sheets or LinkedIn. The listing and all six localization drafts now state the actual delivered kit and its offline limits, use per-locale `utm_content` checkout links, and keep the English source facts identical across languages.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are the starter tests in `oss/arbeitsagentur-jobs-ops-pack/tests/`.

- Importable n8n workflow JSON: baseline (4 of 4 Gumroad rivals; multi_job_boards, candidate_ranking, ujwsyy and workflow-blueprints-25 all mention n8n); ours: yes in the paid pack as described by the live listing (`review_workflow.json`, inactive 3-node change-review workflow); the free starter CLI does not ship the paid workflow.
- External accounts or API keys required (Apify, OpenAI/GPT-4o, Google Sheets, Gmail, LinkedIn, OpenRouter): baseline (3 of 4 rivals require one or more; the fourth is a generic multi-tool collection); ours: missing deliberately for the free CLI and the paid change-review kit, which are offline with no account, API key or network call, as tested by `tests/test_job_ops.py`.
- AI resume parsing, cover letters or candidate ranking: baseline (3 of 4 rivals; multi_job_boards, candidate_ranking and ujwsyy); ours: missing deliberately, the kit compares numeric open-role observations and flags 10% changes without an LLM.
- Spreadsheet or Notion-friendly output: baseline (3 of 4 rivals mention Google Sheets or Notion); ours: yes, free CLI writes a Google Sheets-ready CSV tested by `tests/test_job_ops.py` and the paid kit includes `review_queue.csv` and `time_budget.csv` per the live listing.
- Arbeitsagentur open-role export review and 10% change flags with expected sample output: differentiator (0 of 4 rivals mention Arbeitsagentur or Bundesagentur); ours: yes in the paid pack as described on the live Gumroad listing, with the copy truth-checked by `tests/test_i18n.py`.
- Localized store metadata, landing copy, JSON-LD, hreflang and `llms.txt` in six languages: differentiator (0 of 4 rivals ship localized metadata or an hreflang set); ours: yes, tested by `oss/arbeitsagentur-jobs-ops-pack/tests/test_i18n.py` and `tests/test_arbeitsagentur_jobs_i18n.py`.
- Read-only local JSON API with OpenAPI 3.1 and Postman collection: differentiator (0 of 4 Gumroad rivals ship one); ours: yes, tested by `oss/arbeitsagentur-jobs-ops-pack/tests/test_job_ops.py` and published at the public Postman collection URL.
- Paid-pack extras (localized store listing drafts, landing copy, JSON-LD, hreflang sitemap, llms references): differentiator (0 of 4 rivals); ours: yes in `oss/arbeitsagentur-jobs-ops-pack/i18n/` and validated by the committed `scripts/build_i18n_docs.py --check`.

## AI search (GEO/AEO)

- What is the Arbeitsagentur Jobs Ops Pack?: answered by the localized product title, subtitle and summary in `i18n/store-listings.json` and the landing docs under `i18n/landing/`.
- What does the $99 pack include?: answered by the six-item `whats_inside` list in every localized store listing (inactive 3-node n8n workflow, 500 synthetic observations, expected flags, review worksheet, time budget calculator, setup guide).
- Is the free job-ops CLI really free?: answered by the first buyer Q&A in every localized store listing and by the free CLI FAQ in `i18n/locales.json`.
- Which input formats does job-ops accept?: answered by the second buyer Q&A in every locale and by the `llms.txt` files, covering UTF-8 CSV, JSON arrays or items under rows/jobs/items/data, alias matching and the 5-column sample schema.
- Does the pack scrape live job boards or call external APIs?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
