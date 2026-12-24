# Listing research: Flag material amount-sold changes in SEC Form D CSV snapshots (n8n.io workflow library)

Date: 2026-12-24
Store: n8n.io workflow library

## Search terms

Counts read from `GET https://api.n8n.io/api/templates/search?search=<term>&rows=10` on 2026-12-24; our staged template is not submitted yet, so every rank before is not found.

- sec form d: rank before: not found of 6
- sec edgar: rank before: not found of 4
- sec filings: rank before: not found of 4
- deal flow: rank before: not found of 2
- startup funding: rank before: not found of 2
- amount sold: rank before: not found of 1

## Rivals

- [Scale deal flow with a Pitch Deck AI vision, chatbot and QDrant vector store](https://n8n.io/workflows/2464-scale-deal-flow-with-a-pitch-deck-ai-vision-chatbot-and-qdrant-vector-store/): "This n8n template uses Multimodal LLMs to parse and extract valuable data from even the most overly designed pitch decks"; free ($0); leads with Airtable pitch-deck ingestion, AI vision transcription and Qdrant RAG chatbot (7,997 views).
- [Startup Funding Research Automation with Claude, Perplexity AI, and Airtable](https://n8n.io/workflows/3107-startup-funding-research-automation-with-claude-perplexity-ai-and-airtable/): "automatically discovers and analyzes recently funded startups"; free ($0); leads with TechCrunch/VentureBeat scraping plus Claude, Perplexity/Jina and Airtable (7,294 views).
- [Automated SEC Form D Filings Tracker with Google Sheets Integration](https://n8n.io/workflows/6755-automated-sec-form-d-filings-tracker-with-google-sheets-integration/): "monitors and tracks SEC Form D filings (private placement offerings) by fetching data from the SEC EDGAR database every 10 minutes"; free ($0); leads with scheduled EDGAR XML polling into Google Sheets (968 views).
- [Track SEC Form D filings and send issuer and investor data to Google Sheets](https://n8n.io/workflows/12851-track-sec-form-d-filings-and-send-issuer-and-investor-data-to-google-sheets/): "continuously monitors the SEC's EDGAR database for new Form D filings"; free ($0); leads with 10-minute EDGAR XML parsing into Google Sheets (183 views).
- [Monitor SEC Form D raises with Apify, qualify leads via OpenAI, Slack and Sheets](https://n8n.io/workflows/20906-monitor-sec-form-d-raises-with-apify-qualify-leads-via-openai-slack-and-sheets/): "Pulls new Form D filings from SEC EDGAR through Apify, skips amendments and pooled funds"; free ($0); leads with Apify actor polling, OpenAI lead scoring, Slack approval and Sheets upsert (32 views).
- [Send daily SEC Form D funding digests with Apify, Google Sheets and Gmail](https://n8n.io/workflows/23400-send-daily-sec-form-d-funding-digests-with-apify-google-sheets-and-gmail/): "fetches yesterday's SEC Form D funding filings via Apify, logs new qualifying companies to Google Sheets, and emails an HTML digest through Gmail"; free ($0); leads with Apify + Sheets + Gmail daily digest (0 views).

## Applied

- Title: `Flag material amount-sold changes in SEC Form D CSV snapshots` (61 characters).
- Headline: `Venture capital analysts, private-market researchers and B2B outbound teams that export recurring SEC Form D and Form D/A amendment observations and want a repeatable queue of material amount_sold movements without paid data-enrichment keys or fragile spreadsheet formulas.`
- Description: concise, factual markdown in `products/sec-form-d-deal-flow-kit/n8n/description.md` covering Who it is for, How it works, Setup, and Requirements and limits. States zero credentials, exact 5-column CSV header (`id,entity_name,amount_sold,unit,captured_at`), `minimumPercent` default 10, `directionFilter` default `both`, `minAmountSold` default 0, exact built-in sample flags (+20% and -25%), and timestamp-conflict stopping. Zero external links or checkout promotion (compliant with n8n Self-Serve Terms).
- Why: every existing SEC Form D template on n8n.io requires external credentials (Google Sheets, Apify, OpenAI, Gmail or Slack) and focuses on logging new filings—`#20906` explicitly skips amendments. None compares consecutive `amount_sold` readings per offering ID across Form D/A amendments offline. Our free template fills that exact gap with built-in nodes only, strict CSV validation, direction and minimum-raise filters, and 100% parity with the live $149 Gumroad kit.

## Feature baseline

- Importable n8n workflow JSON: baseline (6 of 6 rivals); ours: yes, staged at `products/sec-form-d-deal-flow-kit/n8n/workflow.json`, tested by `tests/test_sec_form_d_n8n_crosslist.py`.
- Runs on built-in n8n nodes with zero credentials or API keys: differentiator (0 of 6 rivals; `#2464` needs Airtable+OpenAI+Qdrant, `#3107` needs Claude+Perplexity+Airtable, `#6755` and `#12851` need Google Sheets, `#20906` needs Apify+OpenAI+Slack+Sheets, `#23400` needs Apify+Sheets+Gmail); ours: yes, tested for zero credential blocks and zero external URLs.
- CSV schema and data validation (required headers, positive `amount_sold`, 3-letter `unit`, ISO 8601 `captured_at`, unclosed quotes): differentiator (0 of 6 rivals); ours: yes, tested by unit tests on invalid inputs.
- Consecutive `amount_sold` amendment delta calculation per `(id, unit)` series: differentiator (0 of 6 rivals; `#20906` explicitly skips amendments and `#6755`/`#12851`/`#23400` log new filings); ours: yes, tested on the 6-row sample (2 flags: +20% and -25%) and the exact pack's 800-row fixture (400 flags: 200 rises, 200 drops).
- Direction filter (`both`, `increases`, `decreases`) and minimum `amount_sold` floor (`minAmountSold`): differentiator (0 of 6 rivals for amendment deltas); ours: yes, tested by unit tests.
- Conflict halt on differing `amount_sold` values at the same timestamp: differentiator (0 of 6 rivals); ours: yes, tested error path.
- Scheduled polling trigger: baseline (4 of 6 rivals: `#6755`, `#12851`, `#20906`, `#23400`); ours: missing deliberately (Manual Trigger so the template runs immediately with zero setup; Setup notes how to attach a trigger/reader).
- Live EDGAR/Apify/news ingestion and external Sheets/Slack/Gmail output: baseline (6 of 6 rivals); ours: missing deliberately (offline CSV snapshot review with no live scraping or external write credentials).
- Paid-kit extras (800-row synthetic fixture, review queue worksheet, time-budget calculator, START_HERE guide): differentiator (0 of 6 n8n rivals); ours: yes in the separate $149 Gumroad kit, not promoted inside the n8n template.

## AI search (GEO/AEO)

- What does this n8n SEC Form D workflow do?: answered by the title and opening section of `description.md`: validates exported SEC Form D CSV snapshots and flags consecutive `amount_sold` percentage changes at or above a configurable threshold.
- Does it require SEC EDGAR scraping, Apify, OpenAI or Google Sheets credentials?: answered by Setup and the overview sticky note: no credentials or external services are required; it uses built-in Manual Trigger, Edit Fields and Code nodes only.
- What CSV columns and settings are expected?: answered by Setup: header `id,entity_name,amount_sold,unit,captured_at` (`entity_name` optional), `minimumPercent` default 10, `directionFilter` default `both`, and `minAmountSold` default 0.
- How do I filter only capital-raise increases above $1M?: answered by How it works and Customization: set `directionFilter` to `increases` and `minAmountSold` to `1000000`.
- What happens when two rows for the same offering have the same timestamp but different amounts?: answered by How it works: conflicting values at the same timestamp stop the run instead of guessing.
- How much does the n8n template cost?: answered by `listing.json` (`priceUsd: 0`, free n8n template); the full $149 manual kit on Gumroad is separate and not linked inside the n8n template.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
