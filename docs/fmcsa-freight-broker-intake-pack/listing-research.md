# Listing research: FMCSA Freight Broker Intake & Carrier Vetting Ops Pack (n8n.io & Whop)

Date: 2026-12-25
Store: n8n.io Workflow Library (primary free companion) & Whop Marketplace (`prod_vvohedvUuLjK6` in-place completion)

## Search terms
- `fmcsa`: rank before: not found of 1 (`#22715` is the only template on n8n.io)
- `trucking`: rank before: not found of 2 (`#22715`, `#20910`)
- `carrier vetting`: rank before: not found of 3 (`#24772`, `#23628`, `#20910`)
- `carrier onboarding`: rank before: not found of 3 (`#24772`, `#23628`, `#20910`)
- `freight broker`: rank before: not found of 6 (`#24772`, `#19800`, `#16876`, `#16385`, `#11913`, `#4757`)

## Rivals
- [Descartes MyCarrierPortal](https://www.mycarrierportal.com/features/pricing/): Hosted carrier onboarding, identity/fraud prevention, insurance validation and FMCSA/DOT monitoring; Starting at $650/month; leads with turnkey enterprise compliance and TMS integrations.
- [Truckstop Carrier Hub](https://truckstop.com/product/carrier-hub/): Carrier data, monitoring and onboarding inside Truckstop; Starting at $99/month (Basic); leads with stopping brokers from bouncing between FMCSA, insurance certificates and spreadsheets.
- [Log new FMCSA trucking carriers daily with Apify and Google Sheets (n8n #22715)](https://n8n.io/workflows/22715-log-new-fmcsa-trucking-carriers-daily-with-apify-and-google-sheets/): Daily Apify-to-Sheets logger for new Texas FMCSA carriers; Free (requires Apify); leads with lead-generation logging, no PASS/REVIEW/HOLD vetting rules.
- [Score new US trucking carrier leads from Apify with OpenAI, Sheets and Slack (n8n #20910)](https://n8n.io/workflows/20910-score-new-us-trucking-carrier-leads-from-apify-with-openai-sheets-and-slack/): Daily FMCSA lead scoring via Apify and OpenAI; Free (requires Apify + OpenAI); leads with outbound sales reachability scoring, not broker intake compliance.

## Applied (recommended copy for approved follow-up jobs — not published here)
- Title (n8n.io free companion): Score FMCSA Freight Carrier Intake Rows (PASS / REVIEW / HOLD) with Editable Vetting Rules
- Title (Whop in-place update for `prod_vvohedvUuLjK6`): FMCSA Freight Broker Intake & Carrier Vetting Ops Pack
- Headline (Whop): Deterministic n8n carrier vetting workflow, 600-row synthetic intake CSV, Notion workspace blueprint, ROI calculator, and setup playbook ($99 one-time).
- Description guidance: Lead with the concrete 9-rule PASS / REVIEW / HOLD scoring engine (authority status, insurance on file, expiry, $750k/$1M limits, 90-day authority age, 3+ power unit fleet size), zero recurring subscription, and explicit limits (synthetic sample data, no bundled FMCSA API key, not legal advice). Zero Gumroad or external checkout links on n8n.io or Whop.
- Why: All 6 existing `freight broker` workflows on n8n.io require external LLM/scraping APIs and none perform deterministic FMCSA compliance triage; on Whop, `prod_vvohedvUuLjK6` already exists as an incomplete stub with `(factory_bundles)` copy and no attached ZIP.

## Feature baseline
- Deterministic FMCSA vetting rules (authority status, insurance limit/expiry, authority age, fleet size): baseline (2 of 2 SaaS rivals; 0 of 4 n8n rivals); ours: yes, tested by `tests/test_fmcsa_freight_broker_pack.py` and `scripts/audit_fmcsa_freight_broker_pack.py` (600/600 rows parity in Node + Python)
- Google Sheets / tabular intake queue: baseline (3 of 4 n8n rivals); ours: yes, tested by `WorkflowTest.test_rules_and_sheet_targets_are_real`
- Zero paid API keys required to test and run: differentiator (0 of 4 n8n rivals); ours: yes (core n8n nodes + synthetic 600-row CSV)
- One-time $99 ownership (vs $99/mo to $650/mo SaaS): differentiator (MyCarrierPortal $650/mo, Truckstop Basic $99/mo); ours: yes
- n8n.io sticky notes + self-contained synthetic trigger node: baseline on n8n.io Creator Hub; ours: missing in current ZIP workflow (queued for follow-up staging job)
- Live duplicable Notion workspace URL: baseline on Notion Marketplace; ours: missing (`NOTION_TEMPLATE.md` is Markdown blueprint only)

## AI search (GEO/AEO)
- What is the cheapest way to automate FMCSA carrier intake vetting without paying $650/month? Answered by the $99 one-time pricing and MyCarrierPortal ($650/mo) / Truckstop Carrier Hub ($99/mo) comparison table.
- Is there an n8n workflow template for FMCSA freight broker carrier vetting? Answered by the n8n.io free companion template and the 7-node workflow architecture (`Daily Intake Sync` -> `Vetting Rules` -> `Read Carrier Intake` -> `Score & Decide` -> `Is Hold?` -> `Append Hold Queue` / `Append Vetting Log`).
- How does the FMCSA carrier vetting pack calculate PASS, REVIEW, and HOLD decisions? Answered by the exact 9-rule scoring table (4 hard HOLD rules, 3 soft REVIEW rules, 0–100 clamped risk score, editable in `Vetting Rules`).
- Does the FMCSA Freight Broker Intake Pack include live carrier leads or an FMCSA API key? Answered by the explicit limits section (600 synthetic test rows, no bundled QCMobile webKey, not legal advice).

## Rank after live
(day 7 and day 30 reads are appended here by the engine after approved follow-up publish jobs go live)
