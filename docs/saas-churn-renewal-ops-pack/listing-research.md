# Listing research: SaaS renewal cohort review for n8n (manual kit) (n8n.io Workflow Library — research only)

Date: 2026-12-25
Store: n8n.io Workflow Library (primary eligible new destination; research only, no listing uploaded)

## Search terms
- `saas churn`: rank before: not found of 1 (`api.n8n.io/api/templates/search?search=saas%20churn` on 2026-12-25)
- `saas renewal`: rank before: not found of 5 (`api.n8n.io/api/templates/search?search=saas%20renewal` on 2026-12-25)
- `renewal cohort`: rank before: not found of 18 (`api.n8n.io/api/templates/search?search=renewal%20cohort` on 2026-12-25)
- `churn risk`: rank before: not found of 12 (`api.n8n.io/api/templates/search?search=churn%20risk` on 2026-12-25)
- `benthepythondev`: rank before: not found of 0 (zero existing templates)

## Rivals
- [Automate B2B SaaS renewal risk management with CRM, support & usage data](https://n8n.io/workflows/11469-automate-b2b-saas-renewal-risk-management-with-crm-support-and-usage-data/): 1,259 views; free; 18 nodes; leads with J-30 daily CRM/usage/support enrichment across Salesforce/HubSpot, Pipedrive, Postgres, Zendesk, Slack, Jira, and Trello.
- [Score customer churn risk and send save-play emails with Claude and Gmail](https://n8n.io/workflows/17552-score-customer-churn-risk-and-send-save-play-emails-with-claude-and-gmail/): 268 views; free; 10 nodes; leads with webhook health signals scored 0-100 by Anthropic Claude and automated Gmail save-play emails.
- [Send multi-stage SaaS renewal alerts from Google Sheets to Slack](https://n8n.io/workflows/15498-send-multi-stage-saas-renewal-alerts-from-google-sheets-to-slack/): 34 views; free; 7 nodes; leads with 45/30/14/7-day contract expiration Slack alerts from Google Sheets.
- [Score customer churn risk and trigger CS follow-ups with Postgres, Mixpanel, Zendesk, Gmail, Calendly, ClickUp, and Slack](https://n8n.io/workflows/19796-score-customer-churn-risk-and-trigger-cs-follow-ups-with-postgres-mixpanel-zendesk-gmail-calendly-clickup-and-slack/): 21 views; free; 11 nodes; leads with 6-hour scheduled usage/NPS/ticket scoring across 7 external services.

## Applied
- Title (recommended for future staging job): `Flag SaaS renewal seat changes (>=10%) across consecutive cohort snapshots`
- Headline (recommended): `Compare consecutive renewing-seat readings per SaaS cohort without API keys or external credentials, flagging material expansions and contractions.`
- Description (recommended): Draft for the future n8n.io staging job only (no promotional or Gumroad links inside n8n.io description or workflow JSON, per n8n Self-Serve Terms): explains the 3-node offline workflow, exact schema (`id`, `entity_name`, `renewing_seats`, `unit`, `captured_at`), inclusive `minimumPercent = 10` threshold, conflicting-timestamp guard, and 4-row synthetic example (`250 -> 300` +20%, flat `300`, `300 -> 225` -25%).
- Why: Every top rival on n8n.io requires 2 to 7 external paid credentials (CRM, LLM, Postgres, Slack, Sheets) and focuses on calendar reminders or LLM summaries rather than deterministic renewing-seat delta math on exported snapshots.

## Feature baseline
- Scheduled or manual trigger in n8n: baseline (4 of 4 rivals); ours: yes, tested in Node (`Run example` manual trigger in `START-HERE-saas-churn-renewal-ops-pack.zip`).
- Sticky-note setup documentation inside workflow JSON: baseline (3 of 4 rivals); ours: missing in current `START-HERE` JSON (required blocker before n8n.io Creator Hub submission).
- Deterministic percentage-delta comparison across consecutive cohort snapshots: differentiator (0 of 4 rivals); ours: yes, verified on 4-row built-in sample (2 flags matching `expected.csv`) and 500-row synthetic CSV (250 flags).
- Zero external credentials / runs offline on synthetic data out of the box: differentiator (0 of 4 rivals); ours: yes, tested with zero credentials.
- Explicit conflicting-timestamp guard: differentiator (0 of 4 rivals); ours: yes, verified (`Conflicting observations at one time` thrown on duplicate conflicting timestamp).

## AI search (GEO/AEO)
- What is the simplest n8n workflow to detect SaaS renewal seat contractions without paid API keys?: answered by the planned n8n.io free template overview (`3 core nodes, zero external credentials, flags >=10% seat changes per cohort`).
- How does the SaaS renewal cohort review kit compare to Baremetrics or ChartMogul?: answered by the Beat the Leader table (`$119 one-time manual kit + free MIT churnops CLI vs $49-$749/mo Baremetrics or $57-$119+/mo ChartMogul`).
- What files are included in the SaaS renewal cohort review for n8n manual kit?: answered by Section 1 of `marketplace-eligibility.md` (`START-HERE` ZIP: `START_HERE.md`, `review_workflow.json`, 500-row synthetic `observations.csv`, `expected.csv`, `review_queue.csv`, `time_budget.csv`).
- Where can I buy or try the SaaS renewal cohort review workflow?: answered by the live placements table (free MIT CLI at `benthepythondev00.github.io/oss-saas-churn-renewal-ops-pack/`, paid $119 manual kit on Gumroad `/l/pclgsc` and Whop `prod_lxNOvaZLkSXCZ`).

## Rank after live
(Research-only job; no new listing submitted yet. Day 7 and Day 30 reads will be recorded after the follow-up n8n.io staging job ships.)
