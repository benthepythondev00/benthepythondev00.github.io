---
license: cc-by-4.0
language:
- en
pretty_name: Tech Job Postings from Public ATS Boards
tags:
- jobs
- hiring
- recruiting
- greenhouse
- job-postings
- tech
- csv
size_categories:
- 1K<n<10K
configs:
- config_name: default
  data_files:
  - split: train
    path: tech-job-postings.csv
---

# Tech Job Postings from Public ATS Boards

A free CSV of live job posts from 26 public Greenhouse boards: company, title, location, a remote flag, and the date the posting was first published and last changed. Captured 7 December 2026, one snapshot.

This is the free sample behind the managed data feed at [Listingrail pricing](https://listingrail.com/pricing/). The page for this dataset, with a live preview of the first rows and the field dictionary, is https://benthepythondev00.github.io/snapshots/tech-job-postings/.

## Dataset at a glance

| Field | Value |
|---|---|
| Rows | 1136 |
| Columns | 10 |
| Snapshot | 2026-12-07 |
| Category | Jobs and hiring |
| Coverage | Worldwide |
| License | CC-BY-4.0 (attribution required) |

## Columns

| Column | Meaning | Unit |
|---|---|---|
| `source` | Board software the post came from | greenhouse |
| `board` | Board token, the company's slug | text |
| `company` | Company that published the post | text |
| `title` | Job title as posted | text |
| `location` | Location string as posted | text |
| `remote` | Whether the location string says remote | yes | no |
| `posted_date` | First published | YYYY-MM-DDThh:mm:ss |
| `updated_date` | Last changed | YYYY-MM-DDThh:mm:ss |
| `job_id` | Posting id inside the board | text |
| `url` | Public posting page | URL |

## How it was collected

- Rows come from the public Greenhouse board API, the same endpoint every Greenhouse-hosted careers page reads from. No login, no key, no scraping of the careers page itself.
- The 26 boards that answered with open roles on 2026-12-07 were sampled, at most 46 postings per board, so the file spans companies rather than one giant board.
- Fields are the posting's own fields. The remote flag is set from the word remote in the location string, nothing else is inferred.
- Not included: applicant data, recruiter contact details, salary (Greenhouse only returns it inside the description, which this endpoint does not carry), or closed postings.

## Use it

- **Track hiring velocity.** Count new posts per company per week instead of reading career pages by hand.
- **Find roles that keep reopening.** Compare posted_date with updated_date to spot requisitions that are being reposted.
- **Build a target list.** Filter by location or company to shape an outbound list for a recruiting or sales team.

## License and attribution

CC-BY-4.0. Attribute the source as "Listingrail, Tech Job Postings from Public ATS Boards, https://benthepythondev00.github.io/snapshots/tech-job-postings/" and keep this licence notice with any rows you republish. The managed feed with daily or weekly delivery is at https://listingrail.com/pricing/.
