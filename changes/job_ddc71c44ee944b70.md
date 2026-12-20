---
date: 2026-12-20
job: job_ddc71c44ee944b70
repo: benthepythondev00.github.io
kind: upgrade
---
Added six-locale localization (de, es, fr, pt-BR, ja, ko) for the Outbound delivery review for n8n (manual kit) / Cold Outbound Deliverability & ICP Ops Pack: localized metadata, landing copy, store listing drafts, LLM references, JSON-LD, reciprocal hreflang map and sitemap, generated from live Gumroad facts by a deterministic builder with 8 unit tests and no web UI edits.
Files: `i18n-cold-outbound-deliverability-icp-pack/**`, `scripts/build_cold_outbound_i18n.py`, `tests/test_cold_outbound_i18n.py`, `docs/packs/cold-outbound-deliverability-icp-pack/listing-research.md`, `docs/packs/cold-outbound-deliverability-icp-pack/launch-plan.md`, `changes/job_ddc71c44ee944b70.md`.
Deploy: GitHub Pages after merge at `https://benthepythondev00.github.io/i18n-cold-outbound-deliverability-icp-pack/`; live Gumroad listing unchanged and localization drafts staged in repo.
Blocker: none
Next: merge and verify generated URLs return HTTP 200, then call `/record_route` with the verified localization URL.
