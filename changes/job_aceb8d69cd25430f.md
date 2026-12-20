---
date: 2026-12-20
job: job_aceb8d69cd25430f
repo: benthepythondev00.github.io
kind: upgrade
---
Localized the Craigslist Real Estate Ops Pack (Gumroad /l/vsdwj, 99 USD one-time) metadata, landing copy and store listing drafts into de, es, fr, pt-BR, ja and ko with English source files, aligned to the live manual-kit facts (inactive n8n workflow, 600 synthetic observations, Maple duplex 1 +20% and -25% example, review worksheet, time budget calculator and setup guide).
Files: `i18n-craigslist-real-estate-ops-pack/**`, `scripts/build_craigslist_real_estate_ops_i18n.py`, `tests/test_craigslist_real_estate_ops_i18n.py`, `docs/packs/craigslist-real-estate-ops-pack/listing-research.md`, `docs/packs/craigslist-real-estate-ops-pack/launch-plan.md`, `changes/job_aceb8d69cd25430f.md`.
Deploy: GitHub Pages after merge at `https://benthepythondev00.github.io/i18n-craigslist-real-estate-ops-pack/`; live Gumroad listing unchanged and localization drafts staged in repo.
Blocker: none
Next: merge and verify generated URLs return HTTP 200, then call `/record_route` with the verified localization URL.
