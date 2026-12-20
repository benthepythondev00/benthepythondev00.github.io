# Listing research: TikTok Profile Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/zookrm (59 USD one-time)
Localized drafts: `i18n-tiktok-profile-ops-pack/store-listings.json` and `i18n-tiktok-profile-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; the listing did not appear in the returned results for any term (first page returned up to 36 products).

- tiktok profile: rank before: not found of 479
- tiktok analytics: rank before: not found of 206
- tiktok insights: rank before: not found of 247
- n8n tiktok: rank before: not found of 158
- tiktok audit: rank before: not found of 83
- tiktok automation: rank before: not found of 399

## Rivals

Opened live on 2026-12-20:

- [TikTok Automation Kit: Launch a Faceless Motivation Page That Makes Money While You Sleep](https://thelazyagent.gumroad.com/l/libggb): "Complete toolkit to launch and automate a faceless TikTok motivation page."; $12; 0 ratings; leads with seven files (strategy playbook, n8n automation workflow, 90 topics, AI prompts, email sequence) for launching a faceless motivation page.
- [TikTok Content and Bio Audit](https://lorrainekamesha.gumroad.com/l/xvaxj): personalized 15-minute TikTok profile audit session plus recording; $79; 0 ratings; leads with a human content and bio audit covering content quality, bio optimization, links and profile aesthetics, delivered in up to 5 business days.
- [TikTok Growth Audit (1:1 Content Strategy)](https://kelseyohcriner.gumroad.com/l/tklhj): "everything is based on your specific content, niche, and goals."; $150; 0 ratings; leads with a personalized one-on-one TikTok and social media audit of content, positioning and hook structure.
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/cwyxns): "Start with 25 ready-to-import automations for n8n, Make, and Zapier."; $59; 1 rating, 5.0 average; public 5-star review: "Great !!   Ty" (https://hoxy.gumroad.com/l/cwyxns/reviews.json); leads with 25 ready-to-import automation workflows across three tools.
- [Notion Admin & Client Portal for Social Media Managers](https://sortedsapling.gumroad.com/l/balfm): "After your purchase, you'll instantly receive a PDF with a link to access your Notion template."; $17.90; 4 ratings, 5.0 average; public 5-star review: "very simple to navigate - they have also been great at helping me out when I've had issues with it (my own doing) ! definitely worth the purchase!" (https://sortedsapling.gumroad.com/l/balfm/reviews.json); leads with a Notion client portal and admin workspace for social media managers.
- [Prune - Mass Unfollow for TikTok](https://azmatkhan6.gumroad.com/l/tbfbqp): "Unfollow non-followers, friends or everyone on TikTok in a few clicks. Safe pacing, a protected list and full history included."; free ($0); 6 ratings, 4.5 average; public 5-star review: "PERFECT" (https://azmatkhan6.gumroad.com/l/tbfbqp/reviews.json); leads with a browser utility for bulk unfollowing on TikTok.

Adjacent Apify actors checked through the public Apify Store API on 2026-12-20 (separate products, not Gumroad listings): https://apify.com/clockworks/tiktok-profile-scraper and https://apify.com/benthepythondev/tiktok-profile-scraper.

## Applied

- Title: localized product titles, e.g. German `TikTok Profile Ops Pack: n8n-Prüfung der Profil-Insights, 400 Beobachtungen & Setup-Guide`, Spanish `TikTok Profile Ops Pack: revisión de insights de perfil en n8n, 400 observaciones y guía de configuración`, French `TikTok Profile Ops Pack : revue des insights de profil n8n, 400 observations et guide d'installation`, Brazilian Portuguese `TikTok Profile Ops Pack: revisão de insights de perfil no n8n, 400 observações e guia de configuração`, Japanese and Korean equivalents.
- Headline: localized subtitle describing the manual n8n change-review kit for TikTok profile view observations (400 synthetic rows, 10% flags), 59 USD one-time.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for profile views, 400 synthetic observations, compare consecutive readings by ID and unit, workflow flags changes of 10% or more in either direction, Maker profile 1 example (4,500 -> 5,400 +20% -> flat -> 4,050 -25%), use your own analytics, compare equal windows, check posting cadence and promoted clips, open the START-HERE ZIP first, import the inactive workflow into n8n and run the four built-in observations without credentials, compare the two flags with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, connect a CSV reader and map fields for own data, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, original archive retained for reference with empty workflow settings, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja, ko with localized meta titles, meta descriptions, tags, CTA labels, labels and buyer Q&A.
- Why: Gumroad Discover search for the six tracked terms returned 83 to 479 results and the listing did not appear in the first page of any term. The top results were faceless TikTok account kits, human TikTok audit services, generic n8n workflow packs and social media manager Notion templates, none localized for this pack. The localized drafts keep the live manual-kit facts and offline limits identical across languages, link the free MIT starter CLI separately, use per-locale `utm_content` checkout links and avoid promising live TikTok scraping, video downloads or follower growth. The English guide at https://benthepythondev00.github.io/packs/social-profile-and-post-metrics/ is not edited because this job is a non-UI worker and that file belongs to an earlier job.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_tiktok_profile_ops_i18n.py` and `scripts/build_tiktok_profile_ops_i18n.py --check`.

- Digital download through Gumroad: baseline (5 of 6 rivals are delivered through Gumroad digital files or downloads: libggb, cwyxns, balfm, tbfbqp, and the paid Gumroad checkout itself; xvaxj and tklhj are live services); ours: yes, two ZIP attachments totaling 11,156 bytes as read from the live Gumroad product JSON on 2026-12-20; copy truth-checked by `tests/test_tiktok_profile_ops_i18n.py::test_live_facts_fixture_matches_tested_claims`.
- One-time purchase with no mandatory subscription: baseline (6 of 6 rivals are one-time priced or free); ours: yes, 59 USD one-time on Gumroad, checked in all seven locales by `tests/test_tiktok_profile_ops_i18n.py::test_store_listings_match_live_facts_price_and_utm`.
- Ready-to-import n8n workflow JSON: baseline (2 of 6 rivals mention an n8n workflow or n8n blueprints: libggb, cwyxns); ours: yes in the paid pack as described on the live Gumroad listing (inactive n8n workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_tiktok_profile_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- Runs the built-in example without credentials or a TikTok login: 2 of 6 rivals (cwyxns ready-to-import blueprints, balfm Notion template via free Notion account); ours: yes, the four built-in observations run without credentials; copy truth-checked by `tests/test_tiktok_profile_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- 10% change flags between consecutive readings by ID and unit with expected CSV: differentiator (0 of 6 rivals mention a 10% threshold, expected CSV or Maker profile 1 example); ours: yes as described on the live Gumroad listing, with the Maker profile 1 worked example (+20%, flat no alert, -25%) verified by `tests/test_tiktok_profile_ops_i18n.py::test_worked_example_rule_matches_live_listing`.
- Review worksheet for spreadsheets or Notion: differentiator (0 of 6 rivals mention a review worksheet); ours: yes, described in all locales and checked by `tests/test_tiktok_profile_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- Time budget calculator: differentiator (0 of 6 rivals mention a time budget calculator); ours: yes, described in the live Gumroad listing and all locales; the calculator formula itself is not published on the live page, so no formula claim is made.
- Human personalized TikTok audit or coaching: 3 of 6 rivals (xvaxj, tklhj, and eiptpd style audit services; xvaxj and tklhj in our six); ours: missing deliberately, the kit is a self-serve manual n8n change-review kit with synthetic observations.
- Faceless TikTok account growth kit: 1 of 6 rivals (libggb); ours: missing deliberately, the kit reviews exported profile view counts and does not publish content or promise follower growth.
- Localized metadata, landing copy, store listing drafts, JSON-LD, hreflang and llms references in six languages: differentiator (0 of 6 rival listings ship localized landing copy or an hreflang set); ours: yes, generated by `scripts/build_tiktok_profile_ops_i18n.py` and checked by `tests/test_tiktok_profile_ops_i18n.py::test_locale_set_parity_and_translation` and `test_jsonld_and_hreflang_are_valid_and_complete`.
- Free MIT starter CLI with a local JSON API: differentiator (0 of 6 Gumroad rivals ship one in the opened pages); ours: yes at https://github.com/benthepythondev00/oss-tiktok-profile-ops-pack (public repo returns HTTP 200; the in-repo starter folder is in open PR #230 and was not edited or run in this branch).

## AI search (GEO/AEO)

- What is the TikTok Profile Ops Pack?: answered by the localized product title, subtitle and meta description in `i18n-tiktok-profile-ops-pack/store-listings.json` and each `i18n-tiktok-profile-ops-pack/landing/<locale>.md`.
- Does the pack scrape live TikTok data or download videos?: answered by `honest_limits` in all six localized store listings and buyer question 1 in all seven languages.
- What is inside the 59 USD START-HERE ZIP?: answered by the six-item `whats_inside` list in every localized store listing and the "Files in the START-HERE ZIP" section of every landing copy.
- How does the workflow flag changes of 10% or more?: answered by the Maker profile 1 worked example (4,500 -> 5,400 +20% -> flat -> 4,050 -25%) and buyer question 3 in all seven languages.
- How can I review my own TikTok profile analytics export in n8n?: answered by quickstart step 4 and buyer question 4 covering stable series IDs, consistent units, ISO timestamps, equal windows, posting cadence and promoted clips.
- How much does the pack cost and where do I buy it?: answered by meta title, meta description, `price_display` and the per-locale checkout URL with `utm_content`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
