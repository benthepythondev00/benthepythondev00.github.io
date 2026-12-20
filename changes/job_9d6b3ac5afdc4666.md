---
date: 2026-12-20
job: job_9d6b3ac5afdc4666
repo: benthepythondev00.github.io
kind: repair
---
Applied the reviewed additive V2 stock_sentiment_window_agg refresh to the live $59 Gumroad offer via income-engine `legacy_packs.refresh_pack` (bundleRefresh receipt recorded; original 6,224-byte archive preserved, V2 5,939-byte archive sha256 94a10e66308d6892ab5e8f4172b7191f24f040b482d39acacadc3b7d6863a66b attached, seller copy now the honest V2 copy).
Verified an isolated networkless n8n 3.6.8 run (Run example -> Sample ticker observations -> Aggregate by ticker/window & guard empties): ACME 2026-W50 weighted_score 0.5, ACME 2026-W51 0.7 score_change 0.2, ZERO 2026-W51 null empty_observation; matches expected_output.json and the independent Python aggregation check across all 400 CSV rows.
Live buyer audit passes (`ok: true`, 2 files totaling 12,163 bytes, $59, 200 cover image/png); `pack_release_qa` verify_public_listing passed and released `distributionReady=true` at 2026-12-20T17:49:49Z, promotion hold is clear and the 3 stalled distribution jobs are unblocked.
Live factory cover/preview PNGs still show legacy V1 claims (Automated Daily Sync Pipeline, 5-column id/entity_name/metric_value/currency/captured_at schema, 5-file archive, Flag material changes, 60-day guarantee); owned pack page `packs/stock-sentiment-intelligence-ops-pack/index.html` still states V1 ZIP sizes/fields/workflow flags. No visual UI file edited; visual handoff requested.
Files: config/stock-sentiment-intelligence-ops-pack.json, products/stock-sentiment-intelligence-ops-pack/v2/, products/stock-sentiment-intelligence-ops-pack/files/, scripts/build_stock_sentiment_intelligence_ops_pack.py, scripts/audit_stock_sentiment_intelligence_ops_pack.py, tests/test_audit_stock_sentiment_intelligence_ops_pack.py, changes/job_9d6b3ac5afdc4666.md
Deploy: GitHub Pages on merge (static config, V2 pack reference and audit tooling only); live Gumroad refresh already applied and verified on the engine host.
Blocker: live factory cover/preview PNGs and `packs/stock-sentiment-intelligence-ops-pack/index.html` still carry V1 claims (visual UI handoff; the packs page is also in open PR #196).
Next: visual UI owner regenerates the factory cover/preview PNGs and updates the owned pack page to the V2 archive; distribution jobs can proceed on their own.
