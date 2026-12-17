---
date: 2026-12-17
job: job_ff04a2e4bed845d6
repo: benthepythondev00.github.io
kind: portfolio
---

Added owned-domain Pinterest Product & Article Rich Pin landing pages, three bespoke 2:3 visual search catalog mockups (1400x2100 PNG + 1000x1500 WebP), ungated free Quarter P&L Excel starter mirror, CSV/XML/JSON Pinterest Catalog feeds, Markdown twin, interactive contractor job-costing formula ledger + 3-year savings calculator, and quota-safe Zernio Pinterest syndication for Cellwork Small Business & Trade Bookkeeping Suite ($29 one-time, Gumroad /l/cellwork-trade-bookkeeping-suite).

Files: `scripts/build_cellwork_trade_pinterest_assets.py`, `scripts/syndicate_cellwork_trade_pinterest.py`, `scripts/deploy_packs_to_listingrail.py`, `packs/cellwork-trade-bookkeeping-suite/**`, `packs/cellwork-trade-bookkeeping-suite.md`, `packs/llms.txt`, `packs/sitemap-packs.xml`, `tests/test_cellwork_trade_pinterest_rich_pins.py`, `e2e/cellwork-trade-pinterest-rich-pins.spec.ts`, `changes/job_ff04a2e4bed845d6.md`.
Deploy: Deploys to `https://listingrail.com/packs/cellwork-trade-bookkeeping-suite/` and `/guide/` via `scripts/deploy_packs_to_listingrail.py --apply` (supports both local Contabo and remote OVH SSH deploy).
Blocker: None for live owned-domain Rich Pin publishing (`scripts/build_packs_hub.py` is owned by open PR #196; Zernio syndication key lives on OVH host and is queued as a small follow-up alongside `ecosystem_dist.record_asset`).
Next: Verify HTTP 200 live across all Rich Pin URLs, starter `.xlsx`, 2:3 PNG/WebP pins, and catalog feeds on Listingrail; then run `syndicate_cellwork_trade_pinterest.py --publish` on OVH honoring the 3 posts/account/UTC-day cap.
