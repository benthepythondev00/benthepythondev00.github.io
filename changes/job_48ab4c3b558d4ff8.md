---
date: 2026-12-08
job: job_48ab4c3b558d4ff8
repo: benthepythondev00.github.io
kind: upgrade
---
Split the two overlapping finance listings on Gumroad by audience and opened three $0+ pay-what-you-want starters that each point at their paid build: ClearLedger 2027 is now the solo cashflow and net worth tracker (named against Tiller at $99/year), Cellwork Debt Snowball is now the couples and family payoff suite (named against Vertex42's 10-creditor free limit), and "debt snowball" moved off ClearLedger's tags onto Cellwork's.
Files: scripts/apply_gumroad_funnel.py, scripts/build_lead_magnets.py, scripts/build_lead_magnet_covers.py, lead-magnets/*, covers/free-*.png, data/gumroad-covers/free-*.json, docs/listing-research.md, docs/launch-plan.md, docs/workflow-emails.md, tests/test_apply_gumroad_funnel.py, tests/test_build_lead_magnets.py, tests/test_lead_magnet_covers.py
Deploy: applied to the live Gumroad store with scripts/apply_gumroad_funnel.py, read back from the API; covers render from https://benthepythondev00.github.io/covers/ after the Pages deploy
Blocker: Gumroad will not send workflow or broadcast email until the account has earned $100 after fees and received a payout, so the day-3 and day-7 emails are written but unscheduled and day 0 rides in each product's receipt text
Next: after the first payout, publish the six emails in docs/workflow-emails.md as three Purchase workflows (one per free product) and read the day-7 Discover ranks into docs/listing-research.md
