---
date: 2026-12-15
job: job_90f7abfd9b104def
repo: benthepythondev00.github.io
kind: upgrade
---
Built the free open-source ecosystem starter for the B2B Recruiting Sourcing & ATS Ops Pack: `oss/b2b-recruiting-sourcing-ops-pack/` ships the MIT-licensed `ats_ops.py` CLI (CSV/JSON normalization, stage mapping, dedupe, warnings, ATS handoff JSON, Notion CSV, payback model), README, SKILL.md, llms.txt, 20-row example, pyproject, and an AEO/SEO docs page plus `/oss/` hub, all pointing to the live $79 Gumroad pack with UTM. Added Python truth tests and a Playwright layout/content spec; both pages carry noindex for the retired host and are registered in retire_stale_copies.
Files: oss/index.html, oss/b2b-recruiting-sourcing-ops-pack/*, tests/test_b2b_recruiting_oss_starter.py, e2e/b2b-recruiting-oss.spec.ts, scripts/retire_stale_copies.py, README.md, changes/job_90f7abfd9b104def.md
Deploy: GitHub Pages after merge; public GitHub source becomes the discoverable funnel
Blocker: none
Next: After merge, verify the GitHub folder and pages URL return 200, then submit the public repo/SKILL.md and docs to Context7 and Skills.sh if still eligible
