---
license: cc-by-4.0
language:
- en
pretty_name: Southeast Sunbelt ZIP Apartment Concessions and Net-Effective Rents
tags:
- real-estate
- multifamily
- housing
- rent
- apartments
- concessions
- net-effective-rent
- sunbelt
- csv
size_categories:
- n<1K
configs:
- config_name: monthly
  data_files:
  - split: train
    path: sunbelt-tier2-zips-monthly.csv
---

# Southeast Sunbelt ZIP Apartment Concessions and Net-Effective Rents

This dataset tracks exact-ZIP apartment move-in concessions, Submarket-vs-Metro spreads, and net-effective asking rents across **50 submarkets** in five high-supply Southeast Sunbelt metros (**Charlotte, Nashville, Tampa, Orlando, and Raleigh**), with one row per submarket per calendar month. It powers the Tier-2 submarket directory at [Rent Drops](https://benthepythondev00.github.io/rent-drops/).

In December 2026, 723 of 4,136 exact-ZIP priced Apartments.com properties (17.5%, spanning 14,529 floor plans) advertised a concrete move-in concession across the 50 submarkets (40 single-ZIP submarkets and 10 explicitly labeled 2-ZIP clusters). The median submarket concession share was 14.9%. Highest shares: The Gulch / Midtown (37203, Nashville) at 53.8%, University City / Mallard Creek (28262, Charlotte) at 49.3%, Uptown Charlotte (28202, Charlotte) at 39.7%. Lowest share: Lake Nona (32827, Orlando) at 2.6%. Widest submarket-vs-metro gap: Southeast Raleigh (27610, Raleigh) at 7.8% versus 66.0% metro (-58.2 pp).

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | 50 (50 submarkets x 1 month) |
| Columns | 41 |
| Latest snapshot | 2026-12-06 |
| Metros covered | Charlotte NC, Nashville TN, Tampa FL, Orlando FL, Raleigh NC |
| Exact-ZIP properties | 4,136 (40 single-ZIP, 10 labeled 2-ZIP clusters) |
| Floor plans | 14,529 |
| Source | Publicly advertised Apartments.com listings via the Listingrail API |
| Update cadence | Monthly panel refreshed from the weekly snapshot |
| License | CC-BY-4.0 (attribution required); Kaggle mirror is CC0-1.0 |

## Key columns

| Column | Meaning | Unit |
|---|---|---|
| month, snapshot_date, iso_week | Calendar month, exact snapshot date, ISO week | YYYY-MM / YYYY-MM-DD / YYYY-Www |
| metro_slug, metro_label, city, state | Parent metro identifiers | text |
| submarket_slug, submarket_name | Submarket slug and label | text |
| zips, is_cluster, cluster_reason | Exact 5-digit ZIP (or explicit `ZIP1+ZIP2` cluster) and cluster flag | text / bool |
| exact_properties, priced_listings, floor_plans | Sample sizes after strict `postal_code == target_zip` filtering | count |
| concessions_verified, concession_share_pct | Verified concrete specials and share of exact-ZIP properties | count / percent |
| metro_concession_share_pct, concession_share_spread_pp | Parent metro concession share and percentage-point spread | percent / pp |
| median_free_weeks, max_free_weeks, median_concession_discount_pct | Parsed free-time and effective discount medians | weeks / percent |
| studio_*, br1_*, br2_*, br3_* | Floor-plan count, asking median, and net-effective median (withheld if n < 20) | count / USD |
| rent_per_sqft_median, metro_rent_per_sqft, rent_per_sqft_spread | Asking rent per sq ft and spread vs parent metro | USD / sqft |
| rent_cuts_30d_count, rent_cuts_30d_share_pct | 30-day asking-rent cuts (empty until 4 distinct weekly snapshots exist) | count / percent |
| submarket_page_url, sample_csv_url | Live submarket page and zero-login 25-row Excel-ready CSV sample | URL |

## Method and strict rules

- **Exact-ZIP filtering:** Every property is filtered strictly on `postal_code == target_zip`. Neighboring ZIPs returned by the portal are dropped and never silently blended. Where a core ZIP has fewer than 60 exact properties (such as Raleigh `27609 + 27612`), two adjacent ZIPs are combined into an explicitly labeled 2-ZIP cluster (`is_cluster = true`).
- **Strict concession parser:** Only concrete move-in specials count (weeks/months free, dollar-off, percent-off for N months, look-and-lease, waived fees). Generic marketing taglines, gift cards, and "rents starting at" lines are excluded. Ads whose listed rate already reflects the concession are counted once and never double-discounted.
- **Bedroom medians & 30-day rent cuts:** Co-living and per-bed student plans are removed. Bedroom medians are published only when `n >= 20` floor plans exist. 30-day rent-cut fields stay empty until four weekly snapshots accumulate.
- **Publicly advertised data only:** Every figure reflects publicly advertised asking rents and move-in specials. This is not signed lease transaction data, not private rent-roll pooling, and not pricing or legal advice. Zero raw portal blobs, agent names, emails, or phone numbers are included.

## Quick start

```python
import pandas as pd

df = pd.read_csv("hf://datasets/<owner>/southeast-sunbelt-zip-apartment-concessions/sunbelt-tier2-zips-monthly.csv")
latest = df[df["month"] == df["month"].max()]
print(latest.sort_values("concession_share_pct", ascending=False)[
    ["metro_label", "submarket_name", "zips", "concession_share_pct", "concession_share_spread_pp", "br1_net_effective_median"]
].head(10))
```

## Live directory and weekly managed feeds

- Browse all 50 Southeast Sunbelt submarkets, zero-login 25-row property CSV samples, and the underwriting concession burn-off calculator at [benthepythondev00.github.io/rent-drops/](https://benthepythondev00.github.io/rent-drops/).
- Need full weekly property-level CSV, JSON, or webhook feeds for your target ZIPs? Flat month-to-month plans ($199/$499/$999/mo or 2-months-free annual prepaid) with no seat fees or annual lock-in: [Managed Data Feeds](https://benthepythondev00.github.io/feeds/?utm_source=huggingface&utm_medium=dataset&utm_campaign=sunbelt-tier2-zips#real-estate).
