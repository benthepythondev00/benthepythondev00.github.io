---
date: 2026-12-25
job: job_8222a8fc9d7d4bd9
repo: benthepythondev00.github.io
kind: portfolio
---
Added in-place updater and tests for `https://getfeedrail.com/store/packs/tiktok-profile-mcp-pack` (no second page): front-loaded direct answer, honest 3-way comparison table vs PixelStaff TikTok MCP and Porter Metrics TikTok Organic MCP with exact source citations, profile fields and offline limits, tested JSON-RPC 2.0 input/output (`fetch_tiktok_profile`: 3 records -> 2 unique, 1 duplicate removed, `followers: 60700.0`, `likes: 1105000.0`, `videos: 182.0`) plus missing-`key_field` edge case (`export_csv_diff` / `normalize_records`), and 3 buyer Q&As.
Preserved host dark tokens, typography, hero/Stripe CTA (`$39 one-time`), canonical, `GTM-PQG7BMFT`, and `ie_attribution_v1`; fixed H1->H3 heading skip (`skips: 0`, `word_count: 1299`, valid `Product` + `SoftwareApplication` + `BreadcrumbList` JSON-LD, `templated: false`); visually inspected 1440px and 390px Playwright screenshots (zero overflow, CTA above fold).
Files: `scripts/tiktok_profile_mcp_pack_ai_search.py`, `tests/test_tiktok_profile_mcp_pack_ai_search.py`, `changes/job_8222a8fc9d7d4bd9.md`.
Deploy: after ship slot and merge, run `python3 scripts/tiktok_profile_mcp_pack_ai_search.py --apply` (atomic SSH write to `/opt/income-engine/data/public/store/packs/tiktok-profile-mcp-pack.html` on `146.59.68.85`, live citation verification, and GSC sitemap submit + URL Inspection readback).
Blocker: none.
Next: verify GSC URL Inspection for `https://getfeedrail.com/store/packs/tiktok-profile-mcp-pack` transitions from `URL is unknown to Google` to indexed after crawl.
