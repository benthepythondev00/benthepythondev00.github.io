# stack-ops: free website tech stack detector and change review CLI

`stack_ops.py` is a zero-dependency Python 3.9+ command line tool that turns a local JSON snapshot of website signals into a deduplicated technology stack, compares two snapshots into a change-review worklist, and serves the same records from a local read-only JSON API. It matches response headers, HTML, script URLs, cookies, meta tags and DNS MX/TXT records against 73 built-in signatures across 9 categories.

It is the free MIT starter for the [Tech Stack Detector Ops Pack](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) ($99 one-time). The paid pack adds the 3-node n8n workflow, the 600-row synthetic sample dataset, the Notion workspace blueprint, the ROI spreadsheet calculator and the quickstart playbook. The CLI works on its own with no account, no API key, no network call and no third-party package.

## Quickstart

Requires Python 3.9 or newer. There is nothing to install.

```bash
git clone https://github.com/benthepythondev00/oss-tech-stack-detector-ops-pack.git
cd oss-tech-stack-detector-ops-pack
python3 stack_ops.py scan examples/sample_sites.json --out out
```

The run prints one line of JSON:

```json
{"detections_count": 61, "out": "out", "sites_read": 9, "sites_scanned": 8, "unique_technologies": 53, "warnings_count": 1}
```

It writes `out/detections.jsonl`, `out/detections.csv` and `out/report.json`. The example file has 8 fictional sites plus one entry with a missing URL, which is skipped and listed as a warning.

Compare two snapshots into a change review:

```bash
python3 stack_ops.py review examples/sample_baseline.json examples/sample_current.json --out review
```

That writes `review/changes.jsonl`, `review/changes.csv`, `review/review.json` and `review/summary.md`:

```json
{"added": 2, "changes_count": 5, "domains_changed": 3, "domains_compared": 5, "out": "review", "removed": 1, "unchanged": 22, "version_changed": 2, "warnings_count": 0}
```

Start the local read-only API:

```bash
python3 stack_ops.py serve examples/sample_sites.json --port 8765
curl -sS http://127.0.0.1:8765/summary
curl -sS http://127.0.0.1:8765/changes
```

## Commands

| Command | What it does |
| --- | --- |
| `scan INPUT --out DIR` | Match one snapshot and write `detections.jsonl`, `detections.csv` and `report.json`. Add `--strict` to exit 1 when any warning exists, or `--now ISO` to fix the timestamp. |
| `review BASELINE CURRENT --out DIR` | Compare two snapshots and write `changes.jsonl`, `changes.csv`, `review.json` and `summary.md`. Add `--include-unchanged`, `--strict` or `--now ISO`. |
| `catalog` | Print every signature, its category and its signal kinds as JSON. |
| `payback` | Model monthly time value, monthly benefit, payback days and first-year net for the $99 pack. Override with `--hours-saved-weekly`, `--hourly-rate`, `--saas-monthly` and `--pack-price`. |
| `serve SNAPSHOT --port 8765` | Serve the snapshot from a local read-only JSON API. Add `--baseline BASELINE` to populate `/changes`, or `--host` to bind another address. |
| `--version` | Print the CLI version. |

`INPUT` is a snapshot JSON file, or `-` to read stdin. The top level can be an array of site objects or an object with a `sites`, `items` or `data` array. An object may also carry `captured_at`, `source` and `monitor_id` strings, which are echoed in the report.

## Snapshot input

Each site object needs a `url` (the scheme is optional and `https://` is assumed). All other fields are optional signals:

| Field | Type | Meaning |
| --- | --- | --- |
| `url` | string | Site URL. The hostname is normalized to a lowercase domain without `www.`. |
| `status_code` | integer | HTTP status from the fetch, 100 to 599. Invalid values are flagged and ignored. |
| `headers` | object | Response header name to value, for example `server`, `x-powered-by`, `cf-ray`. |
| `html` | string | Raw HTML. |
| `scripts` | array | Script URLs, or full `script` tags. |
| `cookies` | array | Cookie strings in `name=value` form. |
| `meta` | object | Meta tag name to content, for example `generator`. |
| `dns` | object | `mx` and `txt` arrays. SPF `include:` entries and verification tokens are matched here. |

Version numbers are extracted when a signal exposes one, for example `WordPress 6.5` from the generator meta tag, `jQuery 3.7.1` from a filename, `Angular 17.2.0` from `ng-version` and `nginx 1.25.3` from the `Server` header.

## Signature catalog

The built-in catalog has 73 technologies in 9 categories. Run `python3 stack_ops.py catalog` for the full list with signal kinds.

| Category | Examples |
| --- | --- |
| CMS | WordPress, Shopify, Drupal, Joomla, Webflow, Wix, Squarespace, Ghost |
| Frontend Framework | Next.js, React, Vue.js, Nuxt, Angular, Svelte, Gatsby, jQuery, Bootstrap, Alpine.js, htmx, Tailwind CSS |
| Analytics | Google Tag Manager, Google Analytics 4, Segment, Mixpanel, Hotjar, Plausible, PostHog, Matomo |
| Payment | Stripe, PayPal, Klarna, Square, Braintree |
| Customer Support | Intercom, Zendesk, HubSpot, Crisp, Drift, Tawk.to, Freshdesk |
| CDN | Cloudflare, Fastly, Amazon CloudFront, Vercel, Netlify, Akamai, GitHub Pages |
| Server | nginx, Apache, Express, PHP, ASP.NET, Ruby on Rails |
| Email Provider | Google Workspace, Microsoft 365, Zoho Mail, Fastmail, SendGrid, Mailgun, Amazon SES, Postmark |
| Verified SaaS | Atlassian, Slack, Zoom, OpenAI, DocuSign, Canva, Notion, Figma, GitHub, Dropbox, Adobe, Salesforce |

Every detection carries `confidence` (`high` or `medium`), `detected_by` (`header`, `cookie`, `html`, `script`, `meta` or `dns`) and a short `evidence` string. The first matching rule for a technology is kept, with high confidence preferred over medium.

## Output files

`scan` writes:

- `detections.jsonl`: one detection per line with `site_url`, `domain`, `technology`, `category`, `confidence`, `version`, `detected_by`, `evidence`.
- `detections.csv`: the same rows and columns.
- `report.json`: `sites_read`, `sites_scanned`, `sites_skipped`, `detections_count`, `unique_technologies`, counts by category, technology, confidence and signal, warnings and the site list.

`review` writes:

- `changes.jsonl` and `changes.csv`: rows with `change` (`added`, `removed`, `version_changed`, and `unchanged` with `--include-unchanged`), `flag` (`new_tool`, `removed_tool`, `version_change`), `baseline_version`, `current_version`, `confidence`, `detected_by` and `evidence`.
- `review.json`: counts, `changes_by_category`, `domains_changed`, warnings and attribution.
- `summary.md`: a short Markdown review with a change table.

Rows are sorted deterministically, so the same input always produces byte-identical files.

## Validation and warnings

Bad input never crashes the run. A non-object site or a site without a URL is skipped with a warning (`invalid_site`, `missing_url`). A duplicate URL after normalization is skipped with `duplicate_url`. Invalid `headers`, `html`, `scripts`, `cookies`, `meta` or `dns` values are ignored with a typed warning (`invalid_headers`, `invalid_scripts`, `invalid_dns`, `invalid_dns_mx` and others). An out-of-range `status_code` is flagged as `invalid_status_code`. Every warning appears in `report.json` with its site and field.

## Local API

`stack_ops.py serve examples/sample_sites.json --port 8765` exposes:

| Route | Returns |
| --- | --- |
| `GET /health` | Tool name, version and status. |
| `GET /schema` | Snapshot fields, output column names and category list. |
| `GET /summary` | The same report object as `report.json`. |
| `GET /technologies` | Every detection row. |
| `GET /sites` | One summary row per scanned site with its technology list. |
| `GET /sites/{domain}` | One site, or a 404 JSON error. |
| `GET /changes` | The change review when started with `--baseline`, otherwise an empty list with a note. |

The API binds `127.0.0.1` by default and does not write files. `openapi-3.1.json` is the OpenAPI 3.1 description and `postman_collection.json` is a Postman Collection v2.1 with requests and tests for every route.

## Payback model

`python3 stack_ops.py payback` uses 1.5 hours saved per week, $70 per hour, $49 per month replaced SaaS and the $99 one-time pack price, with 52 weeks per year. On those defaults:

| Metric | Default output |
| --- | --- |
| Monthly time value | $455.00 |
| Monthly benefit | $504.00 |
| Payback | 5.98 days |
| First-year net after pack price | $5,949.00 |

These are editable model inputs, not a guarantee of savings.

## The 5-column pack schema

The sample dataset in the paid pack uses the 5-column schema `id, entity_name, metric_value, currency, captured_at`. See `examples/pack_schema_sample.csv`; each `entity_name` is a site domain and `metric_value` is its technology count from the sample scan.

## What the free CLI does not do

- It does not fetch websites, resolve DNS, run a browser or call any API. You supply the snapshot signals; the CLI matches them locally and deterministically.
- It does not prove what a page loads at runtime in a logged-in session. Header, HTML, cookie, script, meta and DNS matches are the evidence, with confidence and `detected_by` fields.
- It does not cover every technology. The catalog has 73 signatures, and anything outside it will not appear. Add signatures in `stack_ops.py` for private or niche tools.
- It does not bundle the paid pack's n8n workflow, 600-row dataset, Notion blueprint, ROI spreadsheet or playbook.
- It does not store or send data to a hosted service.

## Tests

```bash
python3 -m unittest discover -s tests -v
```

The suite covers detection, version extraction, validation warnings, deterministic output, review changes, the payback model, every API route and asset consistency.

## Related developer files

- `SKILL.md`: Agent Skill for coding assistants and skills directories.
- `llms.txt`: compact reference for AI crawlers and agents.
- `context7.json`: Context7 library documentation configuration.
- `apis.json`: APIs.io manifest pointing to the OpenAPI spec, Postman collection and Skill.
- `openapi-3.1.json`: OpenAPI 3.1 spec for the local API.
- `postman_collection.json`: Postman Collection v2.1 for the local API.

## License

MIT. The paid Tech Stack Detector Ops Pack on [Gumroad](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=github_oss&utm_medium=readme&utm_campaign=factory_bundles) is a separate one-time purchase with a 60-day money-back guarantee.
