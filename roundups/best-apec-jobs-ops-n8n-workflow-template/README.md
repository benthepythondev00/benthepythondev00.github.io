# Best APEC Jobs Ops n8n Workflow Template: Honest Comparison Guide (2026)

**Disclosure: I built and run the APEC Jobs Ops Pack and the other Gumroad kits linked here.** I do not run n8n.io or any of the community templates compared below. I earn money when you buy my kits through the Gumroad links in this guide. This page is not a neutral review site and it does not use a fake third-party persona. It is a first-party comparison written to help you pick the right tool, including cases where a free community template is the better choice.

Last verified: 2026-12-21. Every price, creator name and limit below comes from the live pages listed in [Sources](#sources). Run `python3 verify_live.py` to re-check them.

## Short answer

There is no single best APEC jobs ops n8n workflow template for every buyer. If you need live job data from target company career pages, ATS boards or remote job boards, six free n8n.io community templates are stronger choices because they actually call Apify, public ATS APIs, Tavily or Decodo. If you want an offline change-review template with synthetic CSV rows to adapt to your own authorized APEC export, the APEC Jobs Ops Pack is a $79 one-time option. Its live Gumroad listing says it includes a 3-node n8n workflow, 500 synthetic observations, a Notion blueprint, an ROI calculator CSV and a playbook, with "No live data or vendor integration is included." It does not mention APEC.fr or French executive job data. Pick a free template when you need live fetching. Pick my pack only if the offline worksheet and sample structure save you setup time.

## What this guide compares

This roundup covers the six community n8n templates that AI search surfaces for job-board and recruiting automation queries, plus my live APEC Jobs Ops Pack and the other four Gumroad kits in the same live catalog. The question behind the search is specific: is there an n8n workflow template for APEC jobs operations, and which option should a recruiter or ops team use?

Two facts shape the answer:

1. None of the six cited n8n.io templates is an APEC.fr connector. They target company career pages, ATS boards, remote job boards or search results. Several need paid API credits and multiple accounts.
2. My APEC Jobs Ops Pack is not a live APEC scraper either. The live listing describes a manual change-review kit that runs offline on synthetic rows and explicitly excludes live data and vendor integrations.

Nothing in this guide ranks products by payment. The comparison table lists facts, and each section states where the free template is the better fit.

## Quick comparison table

| Option | Price | What it does | Accounts or keys needed | Best for | Main limit |
|---|---|---:|---|---|---|
| [Track target company job postings with Apify and Google Sheets](https://n8n.io/workflows/22539-track-target-company-job-postings-with-apify-and-google-sheets/) (n8n #22539) | Free template | Weekly scrape of target company career pages via Apify, then append or update a Google Sheet | Apify token, Google Sheets | Live monitoring of a list of target companies | Requires Apify credits (page says about $5 per 1,000 jobs) and a 5-minute synchronous run limit |
| [Rank remote job leads from six boards with Apify, OpenAI and Google Sheets](https://n8n.io/workflows/22165-rank-remote-job-leads-from-six-boards-with-apify-openai-and-google-sheets/) (n8n #22165) | Free template | Daily Apify pull, dedupe, rule score plus OpenAI fit score, hot/warm/cold routing to Slack, Gmail and Google Sheets | Apify, OpenAI, Slack, Gmail, Google Sheets | Remote job lead scoring and team alerts | Five external services and their API usage; targets remote job boards, not APEC |
| [Find high-quality remote jobs with OpenAI, Decodo, and Google Sheets](https://n8n.io/workflows/12304-find-high-quality-remote-jobs-with-openai-decodo-and-google-sheets/) (n8n #12304) | Free template | Fetches remote listings, compares them with a candidate profile in Google Sheets and emails a Top 5 shortlist | Google Sheets, Gmail, Decodo, an AI provider | Candidate-fit shortlist for remote roles | Remote job search only; no ATS consolidation or APEC source |
| [Automated job hunt with Tavily](https://n8n.io/workflows/8616-automated-job-hunt-with-tavily/) (n8n #8616) | Free template | AI agent searches with Tavily, extracts postings and emails a weekly digest | OpenAI, Tavily, Gmail | A simple weekly job-search digest | Search-result quality depends on query and domains; page estimates about 30 minutes setup |
| [Score ATS job postings with OpenAI and send alerts to Slack and Google Sheets](https://n8n.io/workflows/18660-score-ats-job-postings-with-openai-and-send-alerts-to-slack-and-google-sheets/) (n8n #18660) | Free template | Weekday Apify ATS scan, OpenAI scores postings 0 to 100 against a role profile, archives to Google Sheets and alerts Slack | Apify, OpenAI, Slack, Google Sheets | ATS postings with score thresholds and Slack alerts | Paid API usage and four connected services; not APEC-specific |
| [Aggregate multi-source job boards to Supabase and Google Sheets](https://n8n.io/workflows/14996-aggregate-multi-source-job-boards-to-supabase-and-google-sheets/) (n8n #14996) | Free template | Daily pull from public ATS and job-board APIs, normalized and deduplicated into Supabase and Google Sheets | Self-hosted or cloud n8n, Supabase, Google Sheets | A consolidated public ATS job feed without external API keys | Needs a Supabase project and sheet setup; source list does not include APEC |
| [APEC Jobs Ops Pack](https://benthepythondev.gumroad.com/l/schtlh) (my Gumroad kit) | $79 one-time | Offline 3-node n8n workflow, 500-row synthetic CSV, Notion blueprint, ROI calculator CSV and playbook | None for the synthetic example | An offline change-review template and sample structure to adapt to your own CSV | No live feed, scraper, APEC connector or vendor integration; live rows and mapping are your job |

## The six free n8n templates in detail

### Track target company job postings with Apify and Google Sheets (n8n #22539)

This is the closest match to a job-board ops workflow if your goal is live monitoring of company career pages. It is free to use as an n8n.io template, created by rafi siddiq and last updated on 2026-11-10. The page shows 6 node types, including Google Sheets, HTTP Request and Edit Fields.

The workflow runs every Monday at 9:00. It reads target company career-page URLs or slugs, optional title keywords and location filters, then calls the Apify `career-pages-jobs-scraper` actor to pull open roles from Workday, Greenhouse, Lever, Ashby and similar career pages. It maps each job to Google Sheets columns for company, title, department, location, remote, salary, posted date, job URL and last seen date, and upserts rows by the Job link value.

Setup requires an Apify account and API token plus Google Sheets credentials. The page states that the free Apify plan's monthly credit covers small company lists, the jobs actor costs about $5 per 1,000 jobs, and one synchronous run must finish within 5 minutes, which covers a few hundred matching jobs. The template author adds a disclosure on the page: "I built the Apify Actor this template uses."

Honest tradeoff: this is a real live-data workflow, but it is not free of API usage, it does not target APEC.fr, and long company lists need splitting. Choose it over my pack when you need fresh postings from company career pages.

### Rank remote job leads from six boards with Apify, OpenAI and Google Sheets (n8n #22165)

This template is a daily pipeline for remote job leads. It is free, created by Matt Michels and last updated on 2026-11-02. It starts the Apify Remote Jobs Aggregator actor, waits and polls until the run finishes, validates and deduplicates jobs against the current run and rolling history in workflow static data, then applies rule-based scoring and OpenAI scoring for fit, verdict, summary, outreach angle and red flags.

Scores combine into hot, warm and cold tiers. Hot jobs go to Slack as an approval message and the response writes approved or dismissed status back to Google Sheets. Warm jobs go out in a daily Gmail digest, cold jobs stay in Google Sheets, and Mondays trigger a weekly summary email. An error trigger posts failures to Slack.

Setup requires an Apify token, Google Sheets, an OpenAI credential, Slack credentials and Gmail credentials. Honest tradeoff: it is well suited to a team that already pays for those services and wants scored remote leads with human approval, but five connected accounts makes it heavier than a CSV kit and it is not an APEC source.

### Find high-quality remote jobs with OpenAI, Decodo, and Google Sheets (n8n #12304)

This template focuses on candidate fit rather than broad aggregation. It is free, created by Kevin Meneses and last updated on 2026-03-13. The listing says it fetches remote job listings, compares each role against a candidate profile stored in Google Sheets, and uses AI to evaluate skills, seniority, salary, industry and role complexity. It keeps the most relevant opportunities, stores them in Google Sheets and delivers a Top 5 shortlist by email.

Its quick setup says to define the candidate profile in Google Sheets, configure credentials for Google Sheets, Gmail, Decodo and an AI provider, set a matching threshold such as a skill match of 90% or more, and run it manually or on a schedule. Honest tradeoff: this is useful for a single candidate search, but it is not a recruiting ops tracker or an APEC job feed. If you need ATS or career-page coverage, the Apify templates are closer.

### Automated job hunt with Tavily (n8n #8616)

This is the simplest search-led job hunt template. It is free, created by May Ramati Kroitero and last updated on 2026-02-26. Its page estimates a setup time of about 30 minutes. A schedule trigger starts an AI agent that searches with Tavily, parses postings with a Code node, aggregates them and emails a weekly digest through Gmail.

Required credentials are OpenAI, Tavily and Gmail OAuth2. The page suggests search settings such as advanced depth, up to 15 results, a one-week time range and domains like Indeed, Glassdoor and LinkedIn. Honest tradeoff: it is fast to understand if you already have those keys and want an email digest, but results depend on search quality and prompt parsing. It does not supply a structured ATS feed, dedupe logic or a fixed schema.

### Score ATS job postings with OpenAI and send alerts to Slack and Google Sheets (n8n #18660)

This template scores ATS postings against a role profile. It is free, created by Saulius and last updated on 2026-08-25. On weekday mornings it reads a Google Sheets Companies tab, starts an Apify ATS Job Scraper run in monitoring mode, polls until success or a polling limit, normalizes the dataset, and uses OpenAI to score each job from 0 to 100 plus seniority, workplace type and a one-line reason.

Every scored job is appended to a Google Sheets Jobs tab. Postings at or above the minimum score go to Slack as alerts, followed by a daily Slack roll-up. Setup requires an Apify token, Google Sheets, OpenAI and Slack credentials, plus tabs named Companies and Jobs. Honest tradeoff: this is a solid fit for a sourcing team watching many company boards, but it needs paid API usage and four services, and it does not cover APEC.fr or French executive job data.

### Aggregate multi-source job boards to Supabase and Google Sheets (n8n #14996)

This template is a public-API aggregator rather than a scraper. It is free, created by Panth1823 and last updated on 2026-04-14. On a daily 8 AM IST schedule it builds requests for Greenhouse, Lever, Ashby, Workable, SmartRecruiters, RemoteOK, Remotive, Himalayas, Arbeitnow and Jobicy, fetches them in batches of 5, normalizes fields into one schema, deduplicates, and upserts results into a Supabase table and Google Sheets.

Its requirements are a self-hosted or cloud n8n instance, a Supabase project with a jobs table and a Google Sheet with matching headers. The page states that no external API keys are required because the sources use public endpoints. Honest tradeoff: this is the strongest free choice for a consolidated public ATS feed at low cost, but you maintain Supabase and sheet setup, and the source list does not include APEC.

### n8n platform cost, verified

The templates themselves are free. Running them still needs an n8n instance. The n8n pricing page checked on 2026-12-21 lists Starter at 20 EUR per month billed annually with 2.5K workflow executions, Pro at 50 EUR per month billed annually with 10K executions, Business at 667 EUR per month billed annually, and Enterprise on request. A standard self-hosted Community Edition is available on GitHub. The Starter and Pro plan cards show a free trial with no credit card required.

## What the APEC Jobs Ops Pack actually contains

The live Gumroad listing for the APEC Jobs Ops Pack is $79 one-time. Public page data on 2026-12-21 lists 1 digital ZIP file totaling 6,651 bytes (about 6.5 KB), and Gumroad's public product JSON reports 0 ratings. The listing describes "a manual change-review kit for Recruiting Ops teams" with:

- An importable n8n workflow, `apec-jobs-ops-pack_workflow.json`, called a 3-node automation pipeline.
- A 500-row synthetic dataset, `apec-jobs-ops-pack_sample_500.csv`, with columns `id`, `entity_name`, `metric_value`, `currency` and `captured_at`.
- A Notion workspace blueprint, `NOTION_TEMPLATE.md`.
- An ROI spreadsheet calculator, `apec-jobs-ops-pack_calculator.csv`.
- A setup playbook, `PLAYBOOK.md`.

The page says to unzip the archive, import the workflow, and run the synthetic example offline without credentials. It states plainly: "No live data or vendor integration is included." The same page says Gumroad acts as Merchant of Record and handles EU VAT and sales tax invoices, and that the kit was designed with AI tools and verified in code.

What the live listing does not include or claim:

- It does not mention APEC.fr, French executive job data or an APEC connector.
- It does not scrape, download or schedule live jobs.
- It does not connect to Google Sheets, Slack, OpenAI, Apify or any other vendor.
- It does not claim reviews, ratings, revenue or time saved. Gumroad reports 0 ratings.

A V2 domain refresh is staged in my public source repository, with a French executive vacancy diff workflow and a 500-row synthetic sample using job columns. The live Gumroad page checked on 2026-12-21 still describes and lists the original 6.5 KB kit, so this guide treats the staged V2 files as not yet delivered. Buyers should check the live listing before purchase.

### How much code is the core rule?

The live workflow's core rule is simple: group rows by `id` and `currency`, sort by `captured_at`, compare each reading with the previous one, and flag absolute changes of 10 percent or more. The file [example_change_rule.py](example_change_rule.py) implements that rule in about 30 lines of standard-library Python and checks the documented example: 100 to 110 is +10%, and 110 to 82 is -25.45%. Run it with `python3 example_change_rule.py`.

This is the honest tradeoff for my pack: you are not buying a hard algorithm. You are paying for the packaged workflow, 500 synthetic rows, the worksheet, the Notion blueprint, the calculator and the playbook. If you can write the threshold check yourself and already have your own data pipeline, a free template plus your own code may be enough.

## When a free template or your own script is better

Choose a free n8n template when:

- You need live job postings now. Templates #22539, #22165, #18660 and #14996 actually fetch data through APIs.
- You already have an n8n instance and API accounts for Apify, OpenAI, Slack, Gmail, Supabase or Decodo.
- You want a searchable store in Google Sheets or Supabase and do not need a paid workbook.
- You need to monitor ATS career pages rather than a manual CSV export.

Choose my APEC Jobs Ops Pack when:

- You want an offline, credential-free example to test n8n change-review logic with synthetic rows.
- You prefer a packaged worksheet, calculator, Notion blueprint and playbook rather than assembling them from scratch.
- You are comfortable bringing your own authorized APEC export and mapping columns yourself.
- You want to support a small independent publisher.

Do not buy my pack if you expect live APEC jobs, a maintained APEC scraper, a Google Sheets sync or any automated data collection.

## Other live Gumroad kits in my catalog

Four related kits cover recruiting, agency reporting and B2B data review. All prices and limits below come from the live Gumroad pages on 2026-12-21. Each is a manual CSV change-review kit, not a live feed. Gumroad reports 0 ratings for each listing.

| Kit | Price | Synthetic rows | What it reviews | Live limits stated on the page |
|---|---:|---:|---|---|
| [Agency client KPI review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/vqblwh) | $49 | 300 | Qualified leads for agency client reporting | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [APEC Jobs Ops Pack](https://benthepythondev.gumroad.com/l/schtlh) | $79 | 500 | Recruiting Ops change-review template | "No live data or vendor integration is included." |
| [Arbeitsagentur job export review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/zepsx) | $99 | 500 | Open roles in German job exports | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [B2B enrichment coverage review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/rdpjif) | $129 | 1,000 | Complete account coverage | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |
| [Recruiting and ATS sourcing review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/ncfbzg) | $79 | 600 | Shortlisted candidates and sourcing counts | "No live feed, scraper, downloader, scheduled sync or connected Google Sheets integration is included." |

The four manual kits other than APEC list 2 digital files each in their live Gumroad page data. They say to open the START-HERE ZIP first, import the inactive workflow into n8n, run four built-in observations without credentials, and compare the two flags with the expected CSV. They also say the original archive remains available for reference and its workflow has empty settings.

## Run the checks yourself

The repository includes two runnable scripts with no third-party dependencies:

```bash
python3 verify_live.py --dry-run   # validate facts.json without network calls
python3 verify_live.py             # fetch all 12 live URLs and check every stated fact
python3 example_change_rule.py     # run the documented 10% rule on a 3-row synthetic example
```

`verify_live.py` sends `X-IE-Probe: 1`, checks HTTP 200, creator names and page phrases for the six n8n template pages, checks n8n pricing phrases, and parses each Gumroad page's public product payload to confirm the listing name, price in cents, published status, digital type, file count, file size, 0 ratings and the quoted limits. If any page changed, the script exits non-zero and names the changed item. The facts live in [facts.json](facts.json).

A local check of the original archive in our repository (6,651 bytes, matching the live listing's single ZIP file size) flagged 333 of the 500 synthetic rows across 167 series using the 10% rule (167 upward, 166 downward). Those rows are synthetic, not real jobs.

## FAQ

### Is there a free n8n template for APEC jobs?

Not among the six templates checked on 2026-12-21. The free templates cover target company career pages, ATS boards, remote job boards and search results. None names APEC.fr. If you need APEC listings, start with an authorized export or a source you are allowed to use, then map it into one of the templates or a simple script.

### Does the APEC Jobs Ops Pack scrape APEC.fr?

No. The live Gumroad listing says "No live data or vendor integration is included." It describes an offline n8n workflow with synthetic rows. It does not mention APEC.fr or French executive job data.

### Which free template is closest to an ops workflow?

For live company career pages with a Google Sheets tracker, n8n #22539 is the closest. For a broader public ATS feed without external API keys, n8n #14996 is the closest. For scored ATS alerts to Slack, n8n #18660 is the closest. The choice depends on whether you need live data, scoring, or a spreadsheet tracker.

### Do I need paid accounts to run the free templates?

Most of them need at least one account. #22539 needs Apify and Google Sheets. #22165 needs Apify, OpenAI, Slack, Gmail and Google Sheets. #12304 needs Google Sheets, Gmail, Decodo and an AI provider. #8616 needs OpenAI, Tavily and Gmail. #18660 needs Apify, OpenAI, Slack and Google Sheets. #14996 needs n8n, Supabase and Google Sheets, and its page says no external API keys are required. Running n8n itself is free only on self-hosted Community Edition or during a trial; paid cloud plans start at 20 EUR per month billed annually.

### Is the APEC Jobs Ops Pack a good deal?

It is a $79 one-time 6.5 KB ZIP with 500 synthetic rows, a 3-node workflow, a Notion blueprint, an ROI calculator and a playbook. That is a fair price only if you value the packaged worksheet and sample structure. The core 10% flag rule is short enough to write yourself, as `example_change_rule.py` shows, and the free templates do more with live data. I would rather tell you that than have you buy the wrong thing.

### Are there reviews, ratings or rankings in this guide?

No. The guide does not invent reviews, ratings, scores or performance numbers. Gumroad reports 0 ratings on all five live listings checked. The comparison is factual and discloses that I run the paid products. It does not rank my kit above the free templates; in live-data use cases, the free templates are the better fit.

## Sources

All pages below returned HTTP 200 on 2026-12-21.

- [n8n #22539: Track target company job postings with Apify and Google Sheets](https://n8n.io/workflows/22539-track-target-company-job-postings-with-apify-and-google-sheets/)
- [n8n #22165: Rank remote job leads from six boards with Apify, OpenAI and Google Sheets](https://n8n.io/workflows/22165-rank-remote-job-leads-from-six-boards-with-apify-openai-and-google-sheets/)
- [n8n #12304: Find high-quality remote jobs with OpenAI, Decodo, and Google Sheets](https://n8n.io/workflows/12304-find-high-quality-remote-jobs-with-openai-decodo-and-google-sheets/)
- [n8n #8616: Automated job hunt with Tavily](https://n8n.io/workflows/8616-automated-job-hunt-with-tavily/)
- [n8n #18660: Score ATS job postings with OpenAI and send alerts to Slack and Google Sheets](https://n8n.io/workflows/18660-score-ats-job-postings-with-openai-and-send-alerts-to-slack-and-google-sheets/)
- [n8n #14996: Aggregate multi-source job boards to Supabase and Google Sheets](https://n8n.io/workflows/14996-aggregate-multi-source-job-boards-to-supabase-and-google-sheets/)
- [n8n pricing](https://n8n.io/pricing/)
- [APEC Jobs Ops Pack on Gumroad](https://benthepythondev.gumroad.com/l/schtlh)
- [Agency client KPI review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/vqblwh)
- [Arbeitsagentur job export review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/zepsx)
- [B2B enrichment coverage review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/rdpjif)
- [Recruiting and ATS sourcing review for n8n (manual kit) on Gumroad](https://benthepythondev.gumroad.com/l/ncfbzg)

Trademarks belong to their owners. n8n is the workflow platform; APEC is the French jobs organization; this guide is not affiliated with or endorsed by either. The six community templates are published by their listed creators on n8n.io under n8n.io's terms. Their names and facts are cited for comparison only.

License: MIT for the code and documents in this repository. See [LICENSE](LICENSE).
