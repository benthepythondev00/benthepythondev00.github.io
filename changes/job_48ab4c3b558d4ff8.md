---
date: 2026-12-08
job: job_48ab4c3b558d4ff8
repo: benthepythondev00.github.io
kind: upgrade
---
Split the two overlapping finance listings on Gumroad by audience and opened three $0+ pay-what-you-want starters that each point at their paid build: ClearLedger 2027 becomes the solo cashflow and net worth tracker (named against Tiller at $99/year), Cellwork Debt Snowball becomes the couples and family payoff suite (named against Vertex42's 10-creditor free limit), and "debt snowball" moves off ClearLedger's tags onto Cellwork's.
Files: scripts/apply_gumroad_funnel.py, scripts/build_lead_magnets.py, scripts/build_lead_magnet_covers.py, lead-magnets/*, covers/free-*.png, data/gumroad-covers/free-*.json, docs/listing-research.md, docs/launch-plan.md, docs/workflow-emails.md, tests/test_apply_gumroad_funnel.py, tests/test_build_lead_magnets.py, tests/test_lead_magnet_covers.py
Deploy: not applied yet. This PR adds the code, the files and the copy only; the store stays as it was until python3 scripts/apply_gumroad_funnel.py --execute runs after this merges, because Gumroad fetches each listing cover from https://benthepythondev00.github.io/covers/, which only answers once GitHub Pages publishes the merge
Blocker: Gumroad will not send workflow or broadcast email until the account has earned $100 after fees and received a payout, so the day-3 and day-7 emails are written but unscheduled and day 0 rides in each product's receipt text
Next: after the merge and the Pages deploy, run --execute, then --covers-only for any cover that was not public yet, then --verify --json (it reads the live store and exits 1 until every listing and starter is really there)
