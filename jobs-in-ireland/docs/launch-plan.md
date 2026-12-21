# Launch week: Ireland permit-ready English jobs with 2026 MAR checks (site)

Date: 2026-12-21

## Day 1
- Complete Codex visual UI handoff (`jobs-in-ireland/index.html` + `e2e/flows-ireland.spec.ts`) on this PR, merge to `main`, and deploy to `https://benthepythondev00.github.io/jobs-in-ireland/` via GitHub Pages (engine job).
- Verify HTTP 200 on `/jobs-in-ireland/`, `/favicon.ico`, direct ATS apply links, and waitlist form capture (engine job).
- Present launch directory drafts (Product Hunt, AlternativeTo, BetaList, Hacker News Show HN) and 3 plain-text outreach emails from `jobs-in-ireland/docs/launch-and-outreach-drafts.md` for Ben's approval (never auto-posted).

## Day 2-3
- Submit approved directory listings (AlternativeTo as alternative to Relocate.me and VisaJobs.ie, BetaList, Product Hunt, Show HN) only after Ben approves exact copy.
- Send the 3 approved outreach emails (Irish university international career centres and Ireland relocation guides) only after Ben approves exact text.

## Day 4-7
- Refresh `jobs-in-ireland/data/sample-jobs.json` via `python3 scripts/fetch_ireland_jobs.py` to keep the 120-day cutoff fresh.
- Track organic visits and optional weekly-alert waitlist signups (budget $0).

## Measure (30-day waitlist test)
- Test window: 30 days from live deploy, budget $0.
- Pass criteria: 5 or more waitlist signups and 100+ organic visits, or the Denmark page hits its 10-signup bar.
- Measured baseline (2026-12-21): 276 active <=120-day English Ireland postings across 25 DETE 2025-2026 employers, 56 with stated EUR salary (20.3% coverage).
- Record the final 30-day measured result back into the venture plan folder.
