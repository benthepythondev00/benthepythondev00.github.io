# Listing research: Facebook profile export review for n8n (manual kit) (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/kltowm ($59 one-time)
Localized drafts: `i18n-facebook-profile-ops-pack/store-listings.json` and `i18n-facebook-profile-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the returned results for any term (36 results per page; `facebook profile export` returned all 27 results).

- facebook profile: rank before: not found of 604
- facebook profile export: rank before: not found of 27
- facebook analytics: rank before: not found of 244
- n8n template: rank before: not found of 995
- n8n workflow: rank before: not found of 1971
- n8n: rank before: not found of 2865

## Rivals

Opened live on 2026-12-20:

- [Meta Ads Campaign Report by Period – Auto-Send via WhatsApp & Email](https://iloveflows.gumroad.com/l/MetaAdsCampaignReportbyPeriodN8N): "pulling campaign data by period, calculating key metrics, filtering only what matters, and sending everything via WhatsApp or Email"; $24; 0 ratings; one JSON file (32,396 bytes); leads with an n8n workflow that pulls Meta Ads data, computes CPC, CTR, CPV, conversions and spend, and sends formatted reports through WhatsApp or Gmail, requiring Google Sheets, Gmail, Meta Ads and Facebook Graph API access.
- [Google Analytics 4 (GA4) Marketing Report Looker Studio Dashboard](https://mediasesh.gumroad.com/l/ga4-marketing-report-looker-studio-dashboard): "Analyzing and interpreting data is at the core of every marketer's role"; $59; 0 ratings, 4 sales; one cover; leads with a Looker Studio dashboard with cross-filtering across acquisition, engagement, monetization and user pages for GA4 data.
- [Notion Admin & Client Portal for Social Media Managers](https://sortedsapling.gumroad.com/l/admin-client-portal-social-media): "This Ultimate Notion Admin & Client Portal is your all-in-one solution for seamless social media management"; $17.90; 4 ratings, 5.0 average; one PDF (779,625 bytes) and eight covers; leads with a paired admin and client portal for social media agencies.
- [Meta Ads Auto-Optimizer Agent: Pauses Losers & Scales Winners While You Sleep](https://cubedop.gumroad.com/l/iulody): "Stop babysitting your campaigns. This AI agent pauses losers, scales winners, and sends you a daily report, automatically, every 30 minutes."; $47; 2 ratings, 5.0 average; one ZIP file (9,036 bytes); leads with an AI agent connected to Meta Ads that pauses campaigns by ROAS and CPA thresholds and sends a daily Telegram summary.
- [[n8n template] Customer Feedback Analysis with AI, QuickChart & HTML Report Generator](https://hippolyte7.gumroad.com/l/pwsjz): "This workflow automates the analysis of customer feedback or social media data from Google Sheets using DeepSeek LLM"; $29; 0 ratings; JSON and XLSX files (55,181 bytes); leads with LLM semantic analysis, QuickChart graphs and an emailed HTML report, requiring a DeepSeek API key, Gmail OAuth2 and Google Sheets.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): "Start with 25 ready-to-import automations across n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; one cover; leads with a broad 25-template automation collection across three tools.

Voice quotes read from Gumroad review JSON on 2026-12-20:

- Sorted Sapling: "I use this for my social media managment agency, i so convient. It has a lot of this already built in that i didnt even know i will need. Very professional !" (https://sortedsapling.gumroad.com/l/admin-client-portal-social-media)
- Sorted Sapling: "I love this template.. it's a huge help for my social media work. It really has everything I could possibly need. thank you for this!!" (https://sortedsapling.gumroad.com/l/admin-client-portal-social-media)
- HOXY: "Great !!   Ty" (https://hoxy.gumroad.com/l/workflow-blueprints-25)

## Applied

- Title: localized product titles for the live $59 listing, e.g. German `Facebook-Profil-Export-Review für n8n (manuelles Kit): 400 Beobachtungen & 10-%-Prüfung`, Spanish `Revisión de exportación de perfil de Facebook para n8n (kit manual): 400 observaciones y revisión del 10 %`, French `Revue d'export de profil Facebook pour n8n (kit manuel) : 400 observations et revue à 10 %`, Brazilian Portuguese `Revisão de exportação de perfil do Facebook para n8n (kit manual): 400 observações e revisão de 10 %`, Japanese and Korean equivalents.
- Headline: localized subtitles for the manual n8n Facebook profile-visit change review kit at 59 USD one-time, with 400 synthetic observations, expected CSV, review worksheet, time budget calculator and setup guide.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for profile visits, 400 synthetic observations, compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Studio profile 1 from 1,200 visits to 1,440 (+20%) to a flat reading and then 1,080 (-25%), separate paid campaign periods from organic weeks, four built-in observations without credentials, two flags compared with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, START-HERE ZIP first, original archive retained with empty workflow settings, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing sells the manual n8n profile-visit change review kit, and the repository has no localized landing copy, metadata or store listing drafts for it yet. The localized drafts follow the live Gumroad purchase facts and limits, link the free MIT starter CLI separately, and add per-locale `utm_content` checkout links. No existing English guide or starter file is changed by this job.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_facebook_profile_ops_i18n.py` and `scripts/build_facebook_profile_ops_i18n.py --check`.

- Digital download through Gumroad: baseline (6 of 6 rivals); ours: yes, the live $59 listing returns HTTP 200 with two ZIP attachments totaling 11,030 bytes as read from the product JSON on 2026-12-20.
- Importable n8n workflow JSON or automation template: baseline (3 of 6 rivals: iloveflows, hippolyte7, hoxy); ours: yes in the paid pack as described on the live Gumroad listing (inactive n8n workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_facebook_profile_ops_i18n.py`.
- Third-party accounts or API keys required for the core flow (Meta Graph API, DeepSeek, Gmail, Google Sheets): baseline (2 of 6 rivals explicitly require at least one: iloveflows and hippolyte7); ours: missing deliberately, the built-in observations run without credentials and no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included, as truth-checked by `tests/test_facebook_profile_ops_i18n.py`.
- Scheduled or automated report delivery or dashboard: baseline (3 of 6 rivals: mediasesh, iloveflows, hippolyte7); ours: missing deliberately, the kit is a manual change-review kit worked from CSV exports.
- Notion or client portal workspace: baseline (1 of 6 rivals: sortedsapling); ours: missing deliberately, the paid pack includes a review worksheet for spreadsheets or Notion, not a portal.
- Course, coaching or broad automation bundle: baseline (2 of 6 rivals: hoxy, cubedop); ours: missing deliberately, the kit is a focused manual change-review workflow.
- Facebook profile visit 10% change flags with expected CSV and Studio profile 1 example: differentiator (0 of 6 rivals mention Facebook profile visits, a 10% change threshold or an expected CSV); ours: yes as described on the live listing, truth-checked by `tests/test_facebook_profile_ops_i18n.py`.
- Credential-free built-in observations with 400 synthetic observations: differentiator (0 of 6 rivals ship built-in observations or synthetic datasets); ours: yes as described on the live listing, truth-checked by `tests/test_facebook_profile_ops_i18n.py`.
- Free MIT starter CLI with a local JSON API: differentiator (0 of 6 Gumroad rivals ship one); ours: yes at https://github.com/benthepythondev00/oss-facebook-profile-ops-pack (public repo returns HTTP 200; 23 unit tests pass on Python 3.12).
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_facebook_profile_ops_i18n.py` and checked by `tests/test_facebook_profile_ops_i18n.py`.

## AI search (GEO/AEO)

- What is the Facebook profile export review for n8n manual kit?: answered by the localized product title, subtitle and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the $59 kit include?: answered by the six-item `whats_inside` list in every localized store listing: inactive n8n workflow, 400 synthetic observations, expected CSV, review worksheet, time budget calculator, setup guide and START-HERE archive.
- How does the workflow decide what to flag?: answered by the landing section on the 10% threshold and buyer FAQ: compare consecutive readings by ID and unit, flag changes of 10% or more in either direction, Studio profile 1 example 1,200 visits to 1,440 (+20%) to a flat reading and then 1,080 (-25%).
- Does the kit scrape Facebook or sync data?: answered by `honest_limits` in all six locales: no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration; bring your own CSV export and map fields.
- Is there a free version?: answered by the starter CLI section and buyer FAQ: the free MIT facebook_profile_ops.py CLI and local JSON API on GitHub need Python 3.9 or newer, no account and no API key.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
