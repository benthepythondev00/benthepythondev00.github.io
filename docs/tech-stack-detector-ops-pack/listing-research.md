# Listing research: Tech Stack Detector Ops Pack (Web landing / web2app)

Date: 2026-12-17
Store: Web landing / web2app (benthepythondev00.github.io)

The Gumroad listing at https://benthepythondev.gumroad.com/l/ntqopa is live at $99 and the raw HTML confirms product price 99.0 USD. The Gumroad seller subdomain has 0 indexed pages in Google per engine memory, so this page is the server-rendered description and sample surface.

## Search terms

Read from Brave web search and Google-style buyer phrasing on 2026-12-17. The new landing page returned HTTP 404 before this change, so every term is not found.

- tech stack change detection n8n workflow: rank before: not found of 20 (Brave top 5 showed n8n template 23357 and Apify actors)
- track tech stack changes spreadsheet: rank before: not found of 20
- website technology change alerts: rank before: not found of 20
- n8n csv metric change detection: rank before: not found of 20
- tech stack detector ops pack: rank before: not found of 20
- tech stack detector n8n template: rank before: not found of 20

## Rivals

Opened the live pages on 2026-12-17. The first three are live browser or database detectors; the last two are n8n and Apify workflow products.

- [Wappalyzer pricing](https://www.wappalyzer.com/pricing/): "Start free. Build a list and see how many results you get before you pay."; Free $0, Pro $250/mo, Business $450/mo; leads with lead lists, 12 months of history, a 100-site Watchlist on Pro and 1,000 sites on Business; Chrome extension 3M users, 4.0/5 from 2K ratings.
- [BuiltWith plans](https://builtwith.com/plans): "BuiltWith is free to use for individual site lookups forever."; Basic $295/mo, Pro $495/mo, Team $995/mo; leads with unlimited reports, 541 million domains, 129,160 technologies and usage alerts; Chrome extension 300K users, 3.6/5 from 414 ratings.
- [WhatRuns](https://www.whatruns.com/): "Discover what runs a website"; free browser extension; leads with one-click technology detection, website follow notifications and 450k+ active users claimed on the site; Chrome extension 300K users, 4.3/5 from 859 ratings.
- [n8n template 23357](https://n8n.io/workflows/23357-monitor-weekly-website-tech-stack-changes-with-apify-and-data-tables/): "Monitor weekly website tech stack changes with Apify and data tables"; free; leads with a weekly watchlist diff and digest using an Apify Tech Stack Detector actor and n8n data tables; 0 views in the n8n template search API on 2026-12-17; needs the Apify community node, token and self-hosted n8n data tables.
- [Website Tech Stack Detector & Change Monitor on Apify](https://apify.com/oneth_dias_05/tech-stack-detector): "Website Tech Stack Detector & Change Monitor"; from $1.40 per 1,000 websites; leads with live detection, a built-in change monitor and 7,700+ fingerprints; 5 total users, 4.80/5 rating.
- [Tech Stack Detector on Apify (our related actor)](https://apify.com/benthepythondev/tech-stack-detector): from $2.30 per 1,000 results on the Free plan; leads with HTTP and DNS site detection; 130 total users, 7 monthly users, 100% runs succeeded, no ratings yet.

## Applied

- Title: Tech Stack Detector Ops Pack, n8n Change Review Kit, $99
- Headline: Tech Stack Detector Ops Pack
- Description: A $99 one-time Ops Pack for B2B SaaS teams: a 3-node n8n workflow, 600-row synthetic CSV, Notion outline and ROI calculator that flag material metric changes.
- Why: the landing page leads with the exact product name and the real workflow output (100 -> 110 = +10%, 110 -> 82 = -25.45%) instead of a generic hero. It states plainly that the pack reviews exported observations and does not scan websites, then compares the $99 one-time price with the $250-$995 monthly live detectors and the free n8n template that needs Apify credentials. The 12-row sample and two working calculators (change detector and ROI) let a buyer verify the logic before paying. Buyer complaint themes from the rivals are addressed directly: BuiltWith reviews complain about pay-to-use walls and false positives, so our limits and evidence fields are published; Wappalyzer reviews complain about missed detections, so the page says it does not scan sites and links the separate live actor.

## Feature baseline

Read on the rivals' live pages on 2026-12-17.

- Live website tech detection: baseline (4 of 5 rivals: Wappalyzer, BuiltWith, WhatRuns, oneth Apify actor; n8n 23357 calls an Apify actor); ours: missing deliberately (the pack reviews CSV observations; the page links the separate Apify Tech Stack Detector actor and states the limit in the hero, limits and FAQ)
- Change alerts or watched-site monitoring: baseline (5 of 5 rivals: Wappalyzer Watchlist, BuiltWith Usage Alerts, WhatRuns follow notifications, n8n 23357 weekly digest, oneth monitor); ours: yes on exported observations, tested by the exact workflow fixture (400 flags on 600 rows) and the page demo (8 flags on 12 rows); ours: missing for live sites
- Chrome extension or hosted UI: baseline (4 of 5 rivals: Wappalyzer, BuiltWith, WhatRuns, oneth hosted Apify UI; n8n has a cloud editor); ours: missing (n8n workflow import plus client-side demo page only)
- Importable workflow JSON for ops teams: differentiator (0 of 5 rivals ship a paid pack with an n8n JSON; n8n 23357 is a free template that needs an Apify token); ours: yes, tested by `tests/test_tech_stack_detector_ops_pack_page.py` and Node Code-node harness on the exact ZIP
- Synthetic 600-row CSV fixture with repeated observations: differentiator (0 of 5 rivals provide a test fixture; BuiltWith and Wappalyzer sell live data access); ours: yes, 600 rows / 200 ids / 3 observations each, tested
- Editable ROI spreadsheet calculator with resolving formulas: differentiator (0 of 5 rivals ship a calculator); ours: yes, raw-grid formulas resolve to $600 net on the playbook example, tested
- 12-row public sample CSV and browser-based change detector: differentiator (0 of 5 rivals have a no-signup sample detector on the landing page); ours: yes, tested by e2e spec and page logic
- One-time price with no subscription: differentiator versus Wappalyzer ($250/mo Pro) and BuiltWith ($295/mo Basic); matches free n8n template and freemium WhatRuns; ours: yes, $99 once on Gumroad

## AI search (GEO/AEO)

- What is the Tech Stack Detector Ops Pack?: answered by the h1, hero lede and FAQ 1 with the five files and the $99 price.
- Does the Tech Stack Detector Ops Pack scan websites?: answered by the hero, comparison intro, limits and FAQ 2: no, it reviews CSV observations; the separate Apify actor does live scans.
- What columns does the n8n workflow need?: answered by the demo helper text, workflow rules and FAQ 3: id, positive metric_value, currency, captured_at; optional entity_name.
- How does the workflow flag a material change?: answered by the workflow section and FAQ 4: group by id and currency, sort by captured_at, flag absolute percent change at or above minimumPercent (default 10), stop on same-timestamp conflicts.
- How much can the ROI calculator save?: answered by the ROI section and FAQ 5: 600 records x 1 minute / 60 = 10 hours; 10 hours x $65 - $50 = $600 net monthly savings.
- How much does the Tech Stack Detector Ops Pack cost?: answered by the hero, offer box and FAQ 6: $99 one time on Gumroad with instant ZIP delivery and VAT handled by Gumroad.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
