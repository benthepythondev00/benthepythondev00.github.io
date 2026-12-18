---
date: 2026-12-18
job: job_e87ded56eec54ecc
repo: benthepythondev00.github.io
kind: portfolio
---

Added owned-domain Pinterest Product & Article Rich Pin landing pages, three bespoke 2:3 Thread-Spine visual catalog posters (1400x2100 PNG + 1000x1500 WebP), ungated 12-row sample CSV mirror, CSV/XML/JSON Pinterest Catalog feeds, Markdown twin, interactive hero Thread-Spine + 3-node n8n simulator + raw-grid ROI workbench, and quota-safe Zernio Pinterest syndicator for Threads User Posts Ops Pack ($59 one-time, Gumroad /l/fcdxen).

Files: `scripts/build_threads_user_posts_pinterest_assets.py`, `scripts/syndicate_threads_user_posts_pinterest.py`, `scripts/deploy_packs_to_listingrail.py`, `packs/threads-user-posts-ops-pack/**`, `packs/threads-user-posts-ops-pack.md`, `packs/llms.txt`, `packs/sitemap-packs.xml`, `tests/test_threads_user_posts_pinterest_rich_pins.py`, `e2e/threads-user-posts-pinterest-rich-pins.spec.ts`, `changes/job_e87ded56eec54ecc.md`.
Deploy: Deploys to `https://listingrail.com/packs/threads-user-posts-ops-pack/` and `/guide/` via `scripts/deploy_packs_to_listingrail.py --apply`.
Blocker: None for live owned-domain Rich Pin publishing (`scripts/build_packs_hub.py` is owned by open PR #196; Zernio syndication key lives on OVH host so Pin 1 Zernio syndication and `ecosystem_dist.record_asset` are queued as follow-ups).
Next: Verify live HTTP 200 across all Rich Pin URLs, sample CSV, 2:3 PNG/WebP pins, and catalog feeds on Listingrail; then run `syndicate_threads_user_posts_pinterest.py --publish` on OVH honoring the 3 posts/account/UTC-day cap.
