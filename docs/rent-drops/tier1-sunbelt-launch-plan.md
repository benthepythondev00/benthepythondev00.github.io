# Launch week: Sunbelt Tier-1 Submarket & ZIP Concession Wave (Google / AI search)

Date: 2026-12-23

## Day 1
- Engine/UI lane: generate the 50 Tier-1 SSR pages from `data/rent-drops/zips/latest.json` with `python3 scripts/build_rent_drops.py` (visual UI handoff owns the generated HTML).
- Engine: run `pseo.py` audit and cannibal check against `/rent-drops/<metro>/` metro pages, then flip `batches.1.indexable = true` in `config/sunbelt_zips.json` and build with `RENT_DROPS_INDEX=1 RENT_DROPS_BATCH1_INDEX=1 python3 scripts/build_rent_drops.py`.
- Engine: confirm `robots.txt` keeps Googlebot, OAI-SearchBot, Claude-SearchBot and PerplexityBot allowed (verified 2026-12-23; no llms.txt added per `[p-llms]`).

## Day 2-3
- Engine: verify all 5 Tier-1 parent metro hubs (`austin-tx`, `phoenix-az`, `denver-co`, `dallas-tx`, `atlanta-ga`) return HTTP 200 with crawlable links to all 50 Tier-1 submarket pages and 25-row CSVs.
- Engine: add a Tier-1 sitemap (`sitemap-sunbelt-tier1-submarkets.xml`) once pages are indexable and submit via GSC and Bing/IndexNow.
- Draft for Ben: Kaggle and Hugging Face monthly ZIP benchmark dataset card for the Tier-1 metros (outbound requires Approve).

## Day 4-7
- Weekly Thursday GitHub Action (`.github/workflows/rent-drops.yml`) refreshes both batches from bare 5-digit ZIP queries and accumulates Week-2..Week-4 history toward 30-day rent-cut unlock.
- Draft for Ben (outbound requires Approve): B2B email and LinkedIn outreach to multifamily acquisitions analysts in Austin, Phoenix, Denver, Dallas and Atlanta offering the zero-login 25-row ZIP CSVs and weekly feeds.

## Measure (Day 30 from Tier-1 index go-live)
- Google Search Console indexing: >= 50% (25+ of 50 Tier-1 pages) indexed by Day 30 (kill if < 25%)
- Organic search impressions: >= 150/week growing week over week
- Zero-login 25-row ZIP CSV downloads + underwriting calculator runs: >= 60 by Day 30 (kill if < 15)
- UTM-attributed clicks (`utm_source=rent_drops`) to `/feeds/#real-estate`, Listingrail pricing, or Apify: >= 4 by Day 30
