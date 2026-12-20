---
date: 2026-12-20
job: job_be1e38adb63d42d7
repo: benthepythondev00.github.io
kind: upgrade
---
Upgraded the expired domains OSS funnel to the live V2 Domain Expiry and Status Split facts: rebuilt the public MIT starter repo https://github.com/benthepythondev00/oss-expired-domains-ops-pack with domain_ops.py (snapshot split into upcoming_expiry, status_changed, past_expiry_status_unconfirmed and monitored_unchanged with available_confirmed false on every result, reference sample reproducing alpha.example, beta.example and gamma.example, time budget resolver for =C2*C4/60 and =C6*C3-C5, local read-only API /health, /schema, /summary, /domains, /domains/{domain}, /buckets and /snapshots), OpenAPI 3.1, Postman Collection v2.1, public Postman workspace collection update, verified live Skills.sh listing https://www.skills.sh/benthepythondev00/oss-expired-domains-ops-pack/expired-domains-ops, SKILL.md plus skills mirror, context7.json, apis.json, llms.txt, fictional samples with committed outputs, CI workflows and 19 starter tests; mirrored the source bundle under oss-expired-domains-ops-pack/ with 8 repo tests (the site folder is a repo-only source mirror with no hosted HTML landing page).
Files: oss-expired-domains-ops-pack/*, tests/test_oss_expired_domains_ops_pack.py, changes/job_be1e38adb63d42d7.md.
Deploy: public starter repo live at https://github.com/benthepythondev00/oss-expired-domains-ops-pack (19/19 tests pass in a clean clone); Postman public workspace updated; Skills.sh listing renders the skill and returns HTTP 200; site folder is source sync only, not a hosted GitHub Pages route.
Blocker: Context7 indexing needs a free Context7 write API key not held (POST /api/v2/add/repo/github returns 401 unauthorized); one needs_ben step opened. APIs.guru requires a public web API so a localhost CLI starter is not eligible; APIs.io is a human-reviewed form behind a bot wall.
Next: after Ben supplies context7-api-key.txt, POST https://context7.com/api/v2/add/repo/github with docsRepoUrl https://github.com/benthepythondev00/oss-expired-domains-ops-pack; submit the public APIs.json to APIs.io by hand if desired.
