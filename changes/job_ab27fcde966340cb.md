---
date: 2026-12-20
job: job_ab27fcde966340cb
repo: benthepythondev00.github.io
kind: upgrade
---
Added a free MIT-licensed `cl-ops` starter CLI, README, agent skill, llms.txt and sample data for the Craigslist Real Estate Ops Pack: normalizes CSV/JSON listing exports, dedupes by URL or listing id, computes neighborhood and bedroom medians with a city fallback, flags deals and possible scams, scores leads and writes n8n webhook JSON, Notion CSV, duplicates, listings JSONL and a report.
Scope stays CLI, Markdown docs, samples and unit tests only: no HTML, CSS, web-font or other UI landing files ship from this non-UI OSS job.
Files: oss/craigslist-real-estate-ops-pack/*, tests/test_craigslist_real_estate_ops_pack.py, changes/job_ab27fcde966340cb.md
Deploy: GitHub repository only (no landing page); files are served from the repo once merged
Blocker: none
Next: share the GitHub starter and SKILL.md with the free directories listed in the brief if Ben wants external listings
