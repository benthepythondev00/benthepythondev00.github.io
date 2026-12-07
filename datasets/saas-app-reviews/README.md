---
license: cc-by-4.0
language:
- en
pretty_name: SaaS and Productivity App Store Reviews
tags:
- saas
- reviews
- voice-of-customer
- app-store
- productivity
- product-research
- csv
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: saas-app-reviews.csv
---

# SaaS and Productivity App Store Reviews

A free CSV of recent US App Store reviews for Slack, Notion, Asana, monday.com, ClickUp, Dropbox, Zoom, Evernote and Todoist: rating, title, review text, app version and date. Reviewer names are removed.

This is the free sample behind the managed data feed at [Listingrail pricing](https://listingrail.com/pricing/). The page for this dataset, with a live preview of the first rows and the field dictionary, is https://benthepythondev00.github.io/snapshots/saas-app-reviews/.

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | 1500 |
| Columns | 10 |
| Snapshot | 2026-12-07 |
| Category | SaaS reviews |
| Coverage | United States |
| License | CC-BY-4.0 (attribution required) |

## Columns

| Column | Meaning | Unit |
|---|---|---|
| `review_id` | App Store review id | text |
| `app_name` | App the review is for | text |
| `app_store_id` | App Store id of the app | text |
| `platform` | Store the review is from | ios |
| `rating` | Stars, 1 to 5 | 1-5 |
| `title` | Review headline | text |
| `review_text` | Review body, cut at 400 characters in this sample | text |
| `app_version` | App version reviewed | text |
| `country` | Store country | US |
| `review_date` | Date of the review | YYYY-MM-DDThh:mm:ss |

## How it was collected

- Reviews come from the public App Store review feed Apple publishes per app, the same one the App Store shows. No login and no key.
- The nine apps are established SaaS and productivity tools, so the file reads as a category rather than one product. Up to four pages of the most recent reviews per app.
- Reviewer names, reviewer profile URLs and helpfulness votes are dropped at fetch time. Reviews are cut at 400 characters here; the managed feed keeps the full text.
- Not included: reviewer identity, app analytics, private support conversations, or anything that would identify a person who wrote a review.

## Use it

- **Mine objections in the buyer's own words.** The text is unfiltered: the wording a churn review uses is the wording a competitor's product page is missing.
- **Track a release.** Compare the share of one and two star reviews before and after a version number shows up.
- **Benchmark a competitor.** Nine established tools with the same fields, so a complaint that repeats across all of them is a category gap.

## License and attribution

CC-BY-4.0. Attribute the source as "Listingrail, SaaS and Productivity App Store Reviews, https://benthepythondev00.github.io/snapshots/saas-app-reviews/" and keep this licence notice with any rows you republish. The managed feed with daily or weekly delivery is at https://listingrail.com/pricing/.
