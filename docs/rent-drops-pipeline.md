# /rent-drops/ weekly snapshot pipeline

`scripts/fetch_rent_drops.py` (logic in `scripts/rent_drops_lib.py`, tests in `tests/test_rent_drops.py`).

- Source: Listingrail API, `source=apartments-com` and `source=zumper`, `type=rent`, `limit=100`, location `"<City>, <ST>"`.
- Roster: 65 ordered candidate metros; the first 50 with >= 60 priced listings (both portals combined, wrong-state rows dropped) are kept. Never padded.
- Output (public on GitHub Pages, so ids and numbers only, no raw blobs, agent names, phones or emails):
  - `data/rent-drops/latest.json`: per-metro concession share, bedroom (Studio-3BR) headline vs net-effective medians (n >= 20, per-bed/co-living plans removed), $/sqft, Zumper vs Apartments.com spread (n >= 20 both), 30-day rent cuts, 25-row sample, and a `method` block with the labelling text.
  - `data/rent-drops/history/<date>.json`: listing id -> asking rent per source plus plan-level rentMin.
  - `data/rent-drops/samples/<slug>.csv`: 25-row sanitized CSV (18 Apartments.com floor plans + 7 Zumper).
- Concessions: strict regex (weeks/months free, %-off for N months, $-off, look & lease, waived fees). Generic taglines, gift cards, reduced fees and "starting at $X" prices do not count. "Rates reflect/include N weeks" is flagged already-net and never discounted twice.
- Rent cuts: locked (`count: null`) until 4 distinct ISO weeks exist in the last 30 days; same-week reruns overwrite.
- Schedule: `.github/workflows/rent-drops.yml`, Thursdays, needs repo secret `LISTINGRAIL_API_KEY` (fails loudly without it). About 13k credits a run, ~40 min with 6 workers.
- Local: `python3 scripts/fetch_rent_drops.py --cache-dir $TMPDIR/rd-cache` (reuses raw responses outside the repo).

## Sunbelt Tier-1 & Tier-2 Submarket & ZIP tier (`/rent-drops/<metro>/<zip-slug>/`)

`scripts/fetch_sunbelt_zips.py` configured by `config/sunbelt_zips.json` (unit tests in `tests/test_fetch_sunbelt_zips.py` and `tests/test_build_rent_drops.py`).

- Source: Listingrail API, `source=apartments-com`, `type=rent`, `limit=100`, using bare 5-digit ZIP codes across Tier-1 (Austin `austin-tx`, Phoenix `phoenix-az`, Denver `denver-co`, Dallas `dallas-tx`, Atlanta `atlanta-ga`) and Tier-2 (Charlotte `charlotte-nc`, Nashville `nashville-tn`, Tampa `tampa-fl`, Orlando `orlando-fl`, Raleigh `raleigh-nc`). Each batch has 50 submarkets (40 single-ZIP + 10 explicit 2-ZIP clusters).
- Exact-ZIP rule: strict `postal_code == target_zip` matching; adjacent ZIPs returned by the portal are dropped and never silently blended. Core ZIPs below 60 exact properties (such as Downtown Phoenix `85003 + 85004` and Raleigh `27609 + 27612`) are paired into explicitly labeled 2-ZIP submarket clusters so every kept page clears `>= 60` priced Apartments.com properties. Rows with raw portal blobs or agent contact PII are rebuilt from whitelisted fields only, never published.
- Output (whitelisted fields only; no raw portal blobs, agent names, emails, or phone numbers):
  - `data/rent-drops/zips/latest.json`: per-submarket concession share, Submarket-vs-Metro spreads against `data/rent-drops/latest.json`, Studio-3BR headline vs net-effective medians (`n >= 20`, co-living filtered), Week-4 30-day rent-cut diffs, and 25-row samples. A single-batch run updates that batch in place and keeps the other batch's committed records; a full run replaces every configured submarket. Each batch keeps its own snapshot date and sample dates.
  - `data/rent-drops/zips/history/<date>.json`: listing id -> asking rent plus plan-level `rentMin`.
  - `data/rent-drops/zips/samples/<metro-slug>__<zip-slug>.csv`: zero-login 25-row Excel-ready ZIP CSV sample.
- Schedule: `.github/workflows/rent-drops.yml` runs `python scripts/fetch_sunbelt_zips.py --workers 3` weekly on Thursdays to refresh both batches in one snapshot; needs repo secret `LISTINGRAIL_API_KEY`.
- Rollout gate (`docs/pseo-rules.md`): Batch 1 stays `<meta name="robots" content="noindex,follow">` until `RENT_DROPS_BATCH1_INDEX=1` is enabled alongside `config/sunbelt_zips.json` `batches.1.indexable=true`; Batch 2 stays `noindex,follow` and out of sitemaps until Batch 1 has been live `>= 14` days, cleared `>= 50%` Google Search Console indexing, has zero kill-switch triggers, and `RENT_DROPS_BATCH2_INDEX=1` is enabled alongside `batches.2.indexable=true`.
