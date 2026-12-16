---
date: 2026-12-15
job: job_90f7abfd9b104def
repo: benthepythondev00.github.io
kind: upgrade
---
Built the free open-source ecosystem starter for the B2B Recruiting Sourcing & ATS Ops Pack: `oss/b2b-recruiting-sourcing-ops-pack/` ships the MIT-licensed `ats_ops.py` CLI (CSV/JSON normalization, stage mapping, dedupe, warnings, ATS handoff JSON, Notion CSV, payback model), README, SKILL.md, llms.txt, 20-row example, pyproject, and an AEO/SEO docs page plus `/oss/` hub, all pointing to the live $79 Gumroad pack with UTM. After QA, rebuilt both pages with self-hosted fonts, no card-kit or gradient tells, dark-mode tokens, 44px mobile targets, GTM plus first-party gclid/utm capture and propagation, added the routes to the crawler, fixed the SKILL.md comp wording, and recorded the UI skill paths and four-competitor screenshot benchmark in `docs/ui-review/`.
Files: oss/index.html, oss/oss.css, oss/attrib.js, oss/fonts/*, oss/b2b-recruiting-sourcing-ops-pack/*, tests/test_b2b_recruiting_oss_starter.py, tests/test_remote_jobs_ops_pack.py, e2e/b2b-recruiting-oss.spec.ts, e2e/routes.json, scripts/retire_stale_copies.py, README.md, changes/job_90f7abfd9b104def.md
Deploy: GitHub Pages after merge; public GitHub source becomes the discoverable funnel
Blocker: none
Next: After merge, verify /oss/ and /oss/b2b-recruiting-sourcing-ops-pack/ return 200, then submit the public repo/SKILL.md and docs to Context7 and Skills.sh if still eligible
