# Listing research: Remote Jobs Ops Pack (Gumroad)

Date: 2026-12-15
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/wbpri ($99 one-time)

## Search terms

- remote jobs n8n workflow: rank before not tracked on Gumroad Discover; rivals on n8n.io and Gumroad carry the phrase
- recruiting ops n8n template: rank before not tracked; page copy did not mention recruiting ops or n8n workflow together
- jobicy api n8n workflow: rank before not tracked; no listing in the store names Jobicy + n8n
- remote job board csv dataset: rank before not tracked; old description promised a generic "structured sample dataset" with placeholder rows
- remote jobs spreadsheet template: rank before not tracked; old tags said "b2b ops pack" and "data template"
- recruiting operations notion template: rank before not tracked; Notion blueprint was six lines and the listing did not name views

## Rivals

- [n8n.io community template #22165](https://n8n.io/workflows/22165-rank-remote-job-leads-from-six-boards-with-apify-openai-and-google-sheets/): free template; daily remote jobs from six boards via Apify plus OpenAI ranking, Google Sheets, Slack and Gmail; requires your own Apify actor and model API key.
- [n8n.io community template #18105](https://n8n.io/workflows/18105-match-cvs-to-remote-jobs-with-groq-google-sheets-and-gmail/): free template; pulls Remotive and Arbeitnow jobs, scores against CVs with Groq, writes Google Sheets and emails digests.
- [Apify Jobicy Remote Jobs Scraper](https://apify.com/jobspipe/jobicy-jobs-scraper): from $2.00 per 1,000 results; hosted pay-per-result Jobicy feed with keyword filters and JSON/CSV output.
- [remote-jobs-api on PyPI](https://pypi.org/project/remote-jobs-api/1.2.8/): normalized remote jobs across five boards, optional fit score and salary parsing.

## Applied

- Title: `Remote Jobs Ops Pack: n8n Recruiting Workflow + CSV` (50 chars).
- Subtitle (`custom_summary`): `n8n workflow, 500 real Jobicy remote job rows, Notion pipeline and ROI calculator for recruiting ops teams. $99 one-time.`
- Description: rebuilt from the delivered ZIP. Opens with the product name and $99 definition, then the five files, the four workflow nodes, honest comparison table, six FAQs and limits.
- Tags: remote jobs, recruiting ops, n8n workflow, job board data, jobicy api, csv dataset, google sheets, notion template, job scraper.
- Buyer guide: https://listingrail.com/packs/remote-jobs-ops-pack/ with SoftwareApplication, FAQPage and BreadcrumbList JSON-LD, sample rows, comparison, visible FAQs, GTM and llms.txt/sitemap entries.
- Why: the old listing shipped placeholder rows (`Recruiting Ops Record 1` with `metric_value`), empty n8n node parameters, a four-row calculator and a six-line Notion file. The new copy describes only what the rebuilt ZIP contains.

## Feature baseline

- Importable n8n workflow: baseline (2 of 2 community templates); ours: yes, tested by `tests/test_remote_jobs_ops_pack.py` WorkflowTest with the Node Code-node harness.
- Google Sheets output: baseline (2 of 2); ours: yes, tested by the workflow target assertions.
- Scheduled daily run: baseline (2 of 2); ours: yes, schedule trigger tested.
- No external API key for the source: differentiator (rivals require Apify, OpenAI or Groq keys); ours: yes, Jobicy public GET tested live on 2026-12-15.
- Notion tracker blueprint: differentiator (none of the four rivals ship a Notion blueprint); ours: yes, blueprint test asserts two databases and three views.
- ROI calculator with live formulas: differentiator (none of the four rivals ship one); ours: yes, calculator test evaluates all formulas.

## AI search (GEO/AEO)

- What is the Remote Jobs Ops Pack?: answered by the title, subtitle, first paragraph and buyer guide hero: a $99 one-time n8n workflow, 500-row Jobicy remote job CSV, Notion tracker and ROI calculator.
- Do I need a paid API key to fetch Jobicy jobs?: answered by the FAQ and playbook: no API key for the Jobicy GET; you need n8n and a Google Sheets credential.
- Is the 500-row CSV live or a sample?: answered by the FAQ and playbook: real point-in-time snapshot of public Jobicy listings fetched 2026-12-15; listings expire, open the URL before applying.
- Does it scrape LinkedIn or replace an ATS?: answered by the FAQ: no, public Jobicy API only; not a hosted job board, ATS or recruiting CRM.
- What does it cost and what is the refund policy?: answered by the last FAQ and playbook: $99 one-time via Gumroad, 60-day money-back guarantee by email.

## Tracked keywords (feed the engine's Store rank tracker)

remote jobs ops pack, remote jobs n8n workflow, recruiting ops automation template, jobicy api n8n workflow, remote job board csv dataset, remote jobs spreadsheet template, n8n google sheets job scraper, recruiting operations notion template, remote job listings export

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
