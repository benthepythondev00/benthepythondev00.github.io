# Launch week: US Build-to-Rent (BTR) Community Concession & Lease-Up Tracker

Date: 2026-12-17

## Day 1
- Engine job: verify `pseo.audit()` passes on `/btr-tracker/` hub + all 5 metro pages (Phoenix, Dallas, Atlanta, Charlotte, Tampa), confirm `sitemap-btr-tracker.xml` is declared in `robots.txt` with zero duplicate URLs, and confirm `Googlebot`, `OAI-SearchBot`, `Claude-SearchBot`, and `PerplexityBot` remain allowed.
- Engine job: verify live HTTP 200 across `/btr-tracker/`, all 5 metro pages, all 5 zero-login 25-row CSVs, and `/data/btr-tracker/latest.json` after GitHub Pages deploys.
- Engine job: submit `sitemap-btr-tracker.xml` to Google Search Console (`google-search-sa.json`) and ping Bing Webmaster / IndexNow (`bing-webmaster-key.txt`).

## Day 2-3
- Engine follow-up: add bidirectional internal links from `/rent-drops/` (Phoenix, Dallas, Atlanta, Charlotte, Tampa metro pages) to `/btr-tracker/` once merged.
- Draft for Ben (Approve card only): stage the two B2B outreach emails from `plan.md` (BTR Developer / Acquisitions VP and CRE Debt Fund / BTR Construction Lender) for Ben's approval before any outbound send.

## Day 4-7
- Engine follow-up: prepare monthly open BTR benchmark snapshot packages for Kaggle Datasets and Hugging Face Datasets, plus directory profiles for Datarade and AlternativeTo.
- Draft for Ben: Product Hunt / Hacker News Show HN / Indie Hackers launch copy highlighting the weekly 5-metro BTR concession CSV and DSCR burn-off calculator.
- Engine cron (Monday 07:00 UTC): run Week-2 weekly snapshot via `.github/workflows/btr-tracker.yml` to unlock Week-2+ concession diffs (`increased_special`, `dropped_special`, `new_lease_up`) and consecutive weeks-in-concession tracking.

## Measure
- Pages passing `pseo.audit()` & live HTTP 200: 6 of 6 (hub + 5 metros) on Day 1
- Verified institutional BTR communities tracked: >= 150 total (>= 30 per metro)
- GSC indexed pages by Day 30: >= 5 of 6 (83%+)
- Zero-login 25-row BTR CSV downloads + DSCR Calculator runs by Day 30: >= 40
- UTM-attributed clicks (`utm_source=btr_tracker`) to `/feeds/#real-estate` and `listingrail.com/pricing/` by Day 30: >= 4
