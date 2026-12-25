---
date: 2026-12-25
job: job_1dd01e3ced3d42cf
repo: benthepythondev00.github.io
kind: portfolio
---
Added in-place updater and tests for `https://getfeedrail.com/store/packs/app-store-reviews-mcp-pack` (no second page): front-loaded direct answer, honest 3-way comparison table vs Appbot MCP and Cuiar's app review template with exact source citations, review payload fields and offline limits, tested synthetic JSON-RPC 2.0 review input/output (`fetch_app_store_reviews`: 3 records -> 2 unique, 1 duplicate removed, `rating_stars: 7.0`, `helpful_votes: 20.0`) plus missing-`review_id` edge case (`export_csv_diff` / `normalize_records`), and 3 buyer Q&As.
Preserved host dark tokens, typography, hero/Stripe CTA (`$39 one-time`), email capture form, canonical, `GTM-PQG7BMFT`, and `ie_attribution_v1`; fixed H1->H3 heading skip (`skips: 0`, valid `Product` + `SoftwareApplication` + `BreadcrumbList` JSON-LD); visually inspected 1440px and 390px Playwright screenshots (zero overflow, CTA above fold).
Files: `scripts/app_store_reviews_mcp_pack_ai_search.py`, `tests/test_app_store_reviews_mcp_pack_ai_search.py`, `changes/job_1dd01e3ced3d42cf.md`.
Deploy: after ship slot and merge, run `python3 scripts/app_store_reviews_mcp_pack_ai_search.py --apply` (atomic SSH write to `/opt/income-engine/data/public/store/packs/app-store-reviews-mcp-pack.html` on `146.59.68.85`, live citation verification, and GSC sitemap submit + URL Inspection readback).
Blocker: none.
Next: verify GSC URL Inspection for `https://getfeedrail.com/store/packs/app-store-reviews-mcp-pack` transitions to indexed after crawl.
