---
license: cc-by-4.0
language:
- en
pretty_name: US Metro Apartment Concessions and Net-Effective Rents
tags:
- real-estate
- housing
- rent
- apartments
- concessions
- net-effective-rent
- economics
- csv
size_categories:
- n<1K
configs:
- config_name: monthly
  data_files:
  - split: train
    path: rent-drops-monthly.csv
---

# US Metro Apartment Concessions and Net-Effective Rents

This dataset tracks apartment move-in concessions and the net-effective asking rent behind them in 50 US metros, with one row per metro per month. It is the monthly summary of the public weekly snapshot that powers [Rent Drops](https://benthepythondev00.github.io/rent-drops/).

In December 2026, 2,160 of 4,605 priced Apartments.com properties (46.9%) advertised a concrete move-in concession across the 50 metros. The median metro concession share was 50.8%. The highest shares were Portland, OR at 77.5%, Plano, TX at 66.7%, Scottsdale, AZ at 66.7%; the lowest was New York, NY at 6.2%. The median metro 1-bedroom net-effective asking rent was $1,520.19.

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | 100 (50 metros x 2 months) |
| Columns | 32 |
| Latest snapshot | 2026-12-04 |
| Priced listings in the latest snapshot | 9,599 |
| Apartments.com properties | 4,605 |
| Zumper listings | 4,994 |
| Sources | Apartments.com and Zumper, through the Listingrail API |
| Update cadence | Monthly panel, refreshed from the weekly snapshot |
| License | CC-BY-4.0 (attribution required) |

The Kaggle listing of the same snapshot uses CC0-1.0.

## Columns

| Column | Meaning | Unit |
|---|---|---|
| month | Calendar month of the row | YYYY-MM |
| snapshot_date | Date of the weekly snapshot used for the row | YYYY-MM-DD |
| iso_week | ISO week of the snapshot | YYYY-Www |
| metro | Metro label, for example Seattle, WA | text |
| city, state, slug | Parts of the metro label; slug matches the live metro page | text |
| priced_listings | Listings with an advertised price, both portals | count |
| apartments_com_listings | Apartments.com listings in the sample | count |
| zumper_listings | Zumper listings in the sample | count |
| apartments_com_properties | Priced Apartments.com properties in the sample | count |
| concessions_verified | Properties whose advertised special matched the strict concession parser | count |
| concession_share_pct | concessions_verified divided by apartments_com_properties | percent |
| median_free_weeks | Median weeks free among parsed free-time specials | weeks |
| median_concession_discount_pct | Median effective discount among parsed specials | percent |
| studio_n, br1_n, br2_n, br3_n | Floor plans in each bedroom bucket | count |
| *_headline_median | Median advertised rent for the bucket, when n is 20 or more | USD per month |
| *_net_effective_median | Median rent after the advertised concession, when n is 20 or more | USD per month |
| rent_per_sqft_median | Median advertised rent per square foot | USD |
| zumper_*_spread_pct | Zumper median minus Apartments.com median, as a percent, when both have 20 or more listings | percent |
| metro_page_url | Live metro page with the sample, calculator and method | URL |

Empty cells mean the value was not published for that row. Bedroom medians are withheld below 20 floor plans. The Zumper spread needs 20 or more listings on both portals. Concession medians need at least one parsed special.

## Method

Net-effective rent is the advertised rent adjusted by the largest concrete concession in the ad. Weeks or months free: asking rent times (1 minus free months divided by 12). Dollar-off and look-and-lease: asking rent minus the dollar amount divided by 12. Percent-off: asking rent times (1 minus percent times months divided by 12). Waived fees do not change the monthly rent. Specials that say the advertised rate already reflects the concession are counted but not discounted a second time.

A concession counts only when the ad carries a concrete value: weeks or months free, a percent off for a set number of months, a dollar amount off, look-and-lease, or waived fees. Generic taglines such as "ask about our specials", gift cards and "rents starting at" prices are not counted. The share is based on priced Apartments.com properties; Zumper has no specials field.

Floor plans with two or more bedrooms advertised below 75% of the metro 1-bedroom median, below the same property's cheapest 1-bedroom, or named as student or co-living are removed before medians. Medians are published only from 20 floor plans per bedroom bucket.

## Reader questions

### Which US metros have the most apartment concessions?

In December 2026, the highest concession shares were Portland, OR at 77.5%, Plano, TX at 66.7%, Scottsdale, AZ at 66.7%. New York, NY had the lowest share at 6.2%.

### What is net-effective rent?

Net-effective rent is the monthly rent a renter pays after a move-in concession is spread over the lease. A $1,800 asking rent with six weeks free on a 12-month lease is $1,800 times (1 minus 1.38 months divided by 12), or about $1,593 a month. The advertised rent stays $1,800; the net-effective figure is what the lease costs on average.

### How often is the dataset updated?

The panel is rebuilt from the weekly snapshot and published monthly. Each month's row uses the latest snapshot in that month, so a month can be revised once before the next month starts. The live weekly snapshot and 25-row metro samples are at https://benthepythondev00.github.io/rent-drops/.

### Are these signed lease rents?

No. Every figure comes from publicly advertised asking rents and move-in specials on Apartments.com and Zumper. This is not signed lease data, not private rent-roll data, and not pricing or legal advice.

## Quick start

```python
import pandas as pd

df = pd.read_csv("hf://datasets/<owner>/us-metro-apartment-concessions/rent-drops-monthly.csv")
latest = df[df["month"] == df["month"].max()]
print(latest.sort_values("concession_share_pct", ascending=False)[["metro", "concession_share_pct", "br1_net_effective_median"]].head(10))
```

The CSV is plain UTF-8 with a header row and no index column.

## Free samples and the live directory

Every metro has a 25-row sanitized sample and a net-effective rent calculator at [benthepythondev00.github.io/rent-drops](https://benthepythondev00.github.io/rent-drops/). The directory shows the current weekly numbers, the Zumper-to-Apartments.com gap, and a method page for each metro.

## Weekly data and managed feeds

The monthly panel is a free summary. Weekly files, rent-cut diffs and webhook delivery for every metro are available as a managed feed from $199 to $999 a month, month to month. See the [managed feed plans](https://benthepythondev00.github.io/feeds/?utm_source=huggingface&utm_medium=dataset&utm_campaign=rent-drops#real-estate).

## Limits

- Asking rents and advertised specials, not signed leases or rent rolls.
- The concession value is the largest advertised value, so the net-effective figure is the maximum advertised saving, not a guaranteed one.
- Medians need 20 or more floor plans; smaller buckets keep their count and publish no median.
- The 50-metro roster keeps the first candidate metros with 60 or more priced listings. It is never padded.
- Zumper carries no specials field, so concession figures are Apartments.com only.

## Citation

```
Rent Drops. US Metro Apartment Concessions and Net-Effective Rents, December 2026 snapshot.
https://benthepythondev00.github.io/rent-drops/
```

Licensed CC-BY-4.0. Attribution: Rent Drops (benthepythondev00.github.io/rent-drops).

