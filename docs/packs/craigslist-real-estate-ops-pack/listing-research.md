# Listing research: Craigslist Real Estate Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/vsdwj (99 USD one-time)
Localized drafts: `i18n-craigslist-real-estate-ops-pack/store-listings.json` and `i18n-craigslist-real-estate-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; the listing (`vsdwj`) did not appear in the returned results for any tracked term.

- craigslist rental: rank before: not found of 1
- craigslist: rank before: not found of 54
- rental property spreadsheet: rank before: not found of 35
- rental comps: rank before: not found of 11
- landlord spreadsheet: rank before: not found of 12
- real estate spreadsheet: rank before: not found of 112

## Rivals

Opened live on 2026-12-20 (public product data page and public `reviews.json`):

- [Short Term Rental Analyzer](https://cedarandvale.gumroad.com/l/ceqnq): "Evaluate Short-Term Rental Deals in Minutes, Not Hours"; 49 USD; 0 ratings; leads with an Excel spreadsheet that models short-term rental cash flow and nightly rate assumptions.
- [Property Management & Rental Tracker (Google Sheets)](https://vivescript.gumroad.com/l/qpzkbe): "A Google Sheets system to track properties, bookings, expenses and profit, with an automated dashboard. Pay once, own forever."; 29 USD; 0 ratings; leads with a one-time Google Sheets tracker and dashboard.
- [Rental Property Analyzer: Deal, BRRRR, Flip & Airbnb Calculator Spreadsheet (Excel + Google Sheets)](https://axrioproductivity.gumroad.com/l/ahzre): "Type in any rental and get a grade from A to F, cash flow, cash-on-cash, cap rate, DSCR, a 30-year projection and the most you should offer."; 19 USD; 1 rating, 5.0 average; leads with a 21-tab underwriting spreadsheet.
- [RADAR Method Rental Arbitrage Deal Analyzer](https://bnbjustin.gumroad.com/l/mzdrlv): "Most rental arbitrage operators lose money on their first deal because they guessed. RADAR gives you the math before you commit."; 29 USD; 0 ratings; leads with a paste-comps web app that returns Green Light, Caution, High Risk or No Deal.
- [Real Estate Investor Deal Analyzer OS](https://notion4agencies.gumroad.com/l/ucgsxx): "A complete operating system designed for real estate investors, deal sourcers, acquisition specialists, and portfolio managers"; 149 USD; 0 ratings; leads with connected Notion databases for deal analysis and portfolio operations.
- [2026 Bullet Proof Lease Template](https://ryanripe.gumroad.com/l/dhkotx): "You'll get a word document template with the exact wording and clauses Ryan uses. Just fill in the blanks with street address, rent charges, and a few other details and you're ready for cash flow!"; 67 USD; 34 ratings, 5.0 average; public 5-star review: "Exactly what I needed." (https://ryanripe.gumroad.com/l/dhkotx/reviews.json); leads with a fill-in-the-blanks lease template.
- [Property Management OS by iManage](https://extycreate.gumroad.com/l/zltma): "Run properties, tenants, leases, maintenance, vendors, bills, documents, and dates from one operating home."; 179 USD; 1 rating, 5.0 average; leads with a Notion property operations workspace.
- [Real Life Monopoly: AirBnB Course](https://reallifemonopoly.gumroad.com/l/azwso): "Everything you need to start making money with AirBnb"; 199 USD; 11 ratings, 5.0 average; leads with an Airbnb arbitrage course.

Adjacent noting: Craigslist Discover returned 54 products, none of them a listing-review kit for Craigslist rental rent changes. The top rental spreadsheet and Notion listings above set the baseline: one-time purchase, spreadsheet or workbook delivery, and a clear analyst or landlord audience. None of the six primary rivals ships localized landing copy or an hreflang set.

## Applied

- Title: localized product titles, e.g. German `Craigslist Real Estate Ops Pack: n8n-Prüfung von Mietangeboten, 600 Beobachtungen & Setup-Guide`, Spanish `Craigslist Real Estate Ops Pack: revisión de anuncios de alquiler en n8n, 600 observaciones y guía de configuración`, French `Craigslist Real Estate Ops Pack : revue des annonces locatives dans n8n, 600 observations et guide d'installation`, Brazilian Portuguese `Craigslist Real Estate Ops Pack: revisão de anúncios de aluguel no n8n, 600 observações e guia de configuração`, Japanese and Korean equivalents.
- Headline: localized subtitle describing the manual n8n change-review kit for Craigslist rental listing monthly rent observations (600 synthetic rows, 10% flags), 99 USD one-time.
- Description: rebuilt from the live Gumroad listing read on 2026-12-20: manual n8n change review for monthly rent, 600 synthetic observations, compare consecutive readings by listing ID and unit, workflow flags changes of 10% or more in either direction, Maple duplex 1 example (1,600 USD -> 1,920 +20% -> flat -> 1,440 -25%; match the same unit and lease term, separate utilities and introductory concessions), open the START-HERE ZIP first, import the inactive workflow into n8n and run the four built-in observations without credentials, compare the two flags with the expected CSV, review worksheet for spreadsheets or Notion, time budget calculator, setup guide, connect a CSV reader and map fields for own data, no live feed, scraper, downloader, scheduled sync or connected Google Sheets integration, original archive retained for reference with empty workflow settings, and AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja, ko with localized meta titles, meta descriptions, tags, CTA labels, labels and buyer Q&A.
- Why: Gumroad Discover search for the six tracked terms returned 1 to 112 results and the listing did not appear for any term. The top results were rental underwriting spreadsheets, Notion property operations templates, a lease template and an Airbnb course, none localized for this kit. The localized drafts keep the live manual-kit facts and offline limits identical across languages, add the explicit no-scrape and non-affiliation statement the live page leaves implicit, and use per-locale `utm_content` checkout links. The English guide at `https://benthepythondev00.github.io/packs/` is not edited because this job is a non-UI worker and those files belong to other open PRs.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_craigslist_real_estate_ops_i18n.py` and `scripts/build_craigslist_real_estate_ops_i18n.py --check`.

- Digital download through Gumroad: baseline (8 of 8 rivals are delivered through Gumroad digital files) ; ours: yes, two ZIP attachments totaling 14,170 bytes as read from the live Gumroad product JSON on 2026-12-20; copy truth-checked by `tests/test_craigslist_real_estate_ops_i18n.py::test_live_facts_fixture_matches_tested_claims`.
- One-time purchase with no mandatory subscription: baseline (8 of 8 rivals are one-time priced) ; ours: yes, 99 USD one-time on Gumroad, checked in all seven locales by `tests/test_craigslist_real_estate_ops_i18n.py::test_store_listings_match_live_facts_price_and_utm`.
- Spreadsheet or worksheet compatible with Excel or Google Sheets: baseline (6 of 8 rivals ship an Excel, Google Sheets, Word or Notion document) ; ours: yes, the review worksheet works in spreadsheets or Notion as described on the live Gumroad listing; copy truth-checked by `tests/test_craigslist_real_estate_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- Ready-to-import n8n workflow JSON: 2 of 8 rivals mention n8n or ready-made automation blueprints (the rest are spreadsheets, Notion or courses); ours: yes in the paid pack as described on the live Gumroad listing (inactive n8n workflow with four built-in observations that run without credentials); copy truth-checked by `tests/test_craigslist_real_estate_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- Runs the built-in example without credentials or a live platform login: 3 of 8 rivals (Notion and spreadsheet templates open without an account; the web app needs pasted comps) ; ours: yes, the four built-in observations run without credentials; copy truth-checked by `tests/test_craigslist_real_estate_ops_i18n.py::test_localized_copy_keeps_live_facts`.
- 10% change flags between consecutive readings by ID and unit with expected CSV: differentiator (0 of 8 rivals mention a 10% threshold, an expected CSV or a worked rent example); ours: yes as described on the live Gumroad listing, with the Maple duplex 1 worked example (+20%, flat no alert, -25%) verified by `tests/test_craigslist_real_estate_ops_i18n.py::test_worked_example_rule_matches_live_listing`.
- Time budget calculator: differentiator (0 of 8 rivals mention a time budget calculator) ; ours: yes, described in the live Gumroad listing and all locales; the calculator formula itself is not published on the live page, so no formula claim is made.
- Localized metadata, landing copy, store listing drafts, JSON-LD, hreflang and llms references in six languages: differentiator (0 of 8 rival listings ship localized landing copy or an hreflang set); ours: yes, generated by `scripts/build_craigslist_real_estate_ops_i18n.py` and checked by `tests/test_craigslist_real_estate_ops_i18n.py::test_locale_set_parity_and_translation` and `test_jsonld_and_hreflang_are_valid_and_complete`.
- Underwriting calculator, grade or cash flow model: baseline (5 of 8 rivals: ceqnq, qpzkbe, ahzre, mzdrlv, ucgsxx); ours: missing deliberately, the kit reviews rent changes in exported listing data and does not value deals.
- Live scanner, scraper or scheduled sync: 2 of 8 rivals depend on live inputs (mzdrlv derives a projection from pasted comps; zltma is a connected workspace); ours: missing deliberately, the kit states no live feed, scraper, downloader or scheduled sync is included.

## AI search (GEO/AEO)

- What is the Craigslist Real Estate Ops Pack?: answered by the localized product title, subtitle and meta description in `i18n-craigslist-real-estate-ops-pack/store-listings.json` and each `i18n-craigslist-real-estate-ops-pack/landing/<locale>.md`.
- Does the pack scrape live Craigslist data or fetch listings?: answered by `honest_limits` in all six localized store listings and buyer question 1 in all seven languages.
- What is inside the 99 USD START-HERE ZIP?: answered by the six-item `whats_inside` list in every localized store listing and the "Files in the START-HERE ZIP" section of every landing copy.
- How does the workflow flag rent changes of 10% or more?: answered by the Maple duplex 1 worked example (1,600 USD -> 1,920 +20% -> flat -> 1,440 -25%) and buyer question 3 in all seven languages.
- How can I review my own Craigslist rental listing export in n8n?: answered by quickstart step 4 and buyer question 4 covering stable listing IDs, one unit per listing, positive numeric rent values, ISO timestamps, same unit and lease term, utilities and introductory concessions, equal windows and conflicting readings.
- How much does the pack cost and where do I buy it?: answered by meta title, meta description, `price_display` and the per-locale checkout URL with `utm_content`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
