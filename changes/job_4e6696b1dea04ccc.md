---
date: 2026-12-24
job: job_4e6696b1dea04ccc
repo: benthepythondev00.github.io
kind: repair
---
Added the isolated APEC Jobs Ops Pack V2 sample execution artifact and regression test: Run example -> Sample vacancy snapshots -> Filter French cadre roles & detect reposts returns the 6 reviewed rows and 3 expected events (APEC-101 repost, APEC-102 closed_role, APEC-103 new_role), matching the committed 5,572-byte V2 ZIP (sha256 75596c78def6ea1912203eb1317d3178a57ae7fe7a4b3e501586861d08b04419), the engine bundle_workflows refresh output and verify_domain_run; regenerated stale NLWeb catalogs so the repo check passes on main.
Reconfirmed the live $79 Gumroad checkout/listing and cover claims with scripts/audit_apec_jobs_ops_pack.py --json --ocr-cover (ok true, 0 findings; original 6,651-byte and V2 5,572-byte attachments, V2 copy/summary, both GitHub Pages covers HTTP 200 and sha256-matched, Gumroad cover dHash matches the reviewed V2 hero); reproduced the unrelated advisory flow-landing-390.png defect on /ecom-catalog-pricing-pack/ (comparison table 449px wide in a 330px wrapper at 390px, columns 74-115px) without editing visual UI files.
Files: products/apec-jobs-ops-pack/n8n-execution.json, tests/test_audit_apec_jobs_ops_pack.py, nlweb/catalog.json, nlweb/functions/catalog.mjs, nlweb/site/catalog.json, changes/job_4e6696b1dea04ccc.md
Deploy: GitHub Pages on merge (isolated sample QA artifact, test and NLWeb catalog data); live Gumroad V2 delivery and V2 cover already live and verified.
Blocker: engine catalog still needs bundleRefresh (bundleFormat domain_workflow_v2, workflowKind apec_french_executive_jobs, workflowVersion 2.0, workflowFingerprint 195b12cf73afe0e5) so pack_release_qa can release distributionReady; this remote worker cannot reach /opt/income-engine or the engine DB, so the engine host must run backend/app/legacy_packs.py refresh_pack (reconcile only, no upload) with products/apec-jobs-ops-pack/n8n-execution.json.
Next: run legacy_packs.refresh_pack --mode refresh --apply <staged review digest> --execution products/apec-jobs-ops-pack/n8n-execution.json on the engine host, then pack_release_qa releases distributionReady and resumes job_ddbe672b277d4af5; separate Codex UI handoff for the ecom comparison table at 390px.
