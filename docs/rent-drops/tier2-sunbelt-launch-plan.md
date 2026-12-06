# Launch week: Sunbelt Tier-2 Submarket & ZIP Concession Wave (Google / AI search)

Date: 2026-12-06

## Prerequisite Gate (Batch 1)
- Batch 2 (50 pages across Charlotte, Nashville, Tampa, Orlando, Raleigh) ships strictly `noindex,follow` and outside all XML sitemaps until Batch 1 (Austin, Phoenix, Denver, Dallas, Atlanta) has been live `>= 14 days` and cleared `>= 50%` Google Search Console indexing with zero `pseo.py` kill-switch triggers.

## Day 1 (after Batch 1 clears 14d / >=50% GSC gate)
- Engine job: set `batches.2.indexable = true` in `config/sunbelt_zips.json`, rebuild with `RENT_DROPS_INDEX=1 RENT_DROPS_BATCH2_INDEX=1 python3 scripts/build_rent_drops.py`, confirm `sitemap-sunbelt-tier2-submarkets.xml` emits only passing Batch 2 URLs, register sitemap in `robots.txt`, and submit via GSC (`google-search-sa.json`) and Bing + IndexNow (`bing-webmaster-key.txt`).
- Engine: confirm `robots.txt` keeps `Googlebot`, `OAI-SearchBot`, `Claude-SearchBot`, and `PerplexityBot` allowed (no `llms.txt` added per `[p-llms]`).

## Day 2-3
- Engine: verify all 5 parent metro hubs (`charlotte-nc`, `nashville-tn`, `tampa-fl`, `orlando-fl`, `raleigh-nc`) return HTTP 200 with crawlable links to all 50 Batch 2 submarket pages and 25-row CSVs.
- Engine: publish sanitized monthly Southeast Sunbelt ZIP concession benchmark CSVs to Kaggle Datasets and Hugging Face Datasets linking back to `/rent-drops/`.

## Day 4-7
- Weekly Thursday GitHub Action (`.github/workflows/rent-drops.yml`) refreshes all 50 Batch 2 ZIP snapshots and accumulates Week-2..Week-4 history toward 30-day rent-cut unlock.
- Draft for Ben (outbound requires Approve): B2B email and LinkedIn outreach to Southeast multifamily acquisitions analysts in Charlotte, Nashville, Tampa, Orlando, and Raleigh offering the zero-login 25-row ZIP CSVs and $199/mo ($1,990/yr annual) feeds.

## Measure (Day 30 from Batch 2 index go-live)
- Google Search Console indexing: >= 50% (25+ of 50 pages) indexed by Day 30 (kill if < 25%)
- Organic search impressions: >= 150/week growing week over week
- Zero-login 25-row ZIP CSV downloads + underwriting calculator runs: >= 60 by Day 30 (kill if < 15)
- UTM-attributed clicks (`utm_source=rent_drops`) to `/feeds/#real-estate`, Listingrail pricing, or Apify: >= 4 by Day 30
