---
name: pet-portrait-print-readiness-ops
description: "Validate and triage pet portrait print orders into print_ready, insufficient_resolution, or manual_review using explicit pixel dimensions, target print inches, and minimum PPI with the zero-dependency Python CLI pet_portrait_ops and local JSON API. Free MIT starter for the Instant-Preview AI Pet Portrait Studio Ops Pack."
---

# Pet Portrait Print-Readiness Triage CLI (pet_portrait_ops)

Classify custom pet portrait print orders locally without uploading customer images or order logs. `pet_portrait_ops` from the [Instant-Preview AI Pet Portrait Studio Ops Pack starter](https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack) reads CSV or JSON exports, validates every row, computes orientation-aware effective PPI, routes orders to `Print-Ready Queue`, `Undersized Orders`, or `Manual Review`, checks frame size matrices, resolves the studio ROI calculator CSV, and serves triaged orders over a local read-only JSON API.

- Source repository: https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/pet-portrait-print-readiness-ops-starter/overview
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack/pet-portrait-print-readiness-ops
- Paid V2 pack ($79 one-time): https://benthepythondev.gumroad.com/l/lnempj?utm_source=skill_md&utm_medium=skill_md&utm_campaign=factory_bundles

## When to use

Use this skill when a pet portrait studio, print-on-demand team, or automation engineer asks to:
- Classify print orders into `print_ready`, `insufficient_resolution`, or `manual_review` from pixel dimensions, print inches, and minimum PPI.
- Check whether a portrait image fits a target frame size directly or rotated by 90 degrees.
- Generate a standard frame-size readiness matrix (`5x7` through `24x36 in`) for an image resolution.
- Validate a CSV export before importing it into the V2 n8n print-readiness workflow or Notion Master Dashboard.
- Compute monthly hours saved, net monthly savings, and payback days from the studio ROI calculator CSV.

Not for: generating AI pet portraits, evaluating image blur/lighting/color profiles, upscaling images, or calling live print-fulfillment APIs. The tool evaluates pixel dimensions against print size only and makes no network calls.

## Run it

Requires Python 3.9 or newer. Standard library only.

```bash
git clone https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack.git
cd oss-instant-preview-ai-pet-portrait-studio-ops-pack
python3 pet_portrait_ops.py triage examples/sample_orders_3.csv --workflow-json reports/workflow_output.json
python3 pet_portrait_ops.py triage examples/sample_studio_batch.csv --csv reports/triage.csv --md reports/summary.md --json reports/triage.json
python3 pet_portrait_ops.py check --width-px 2400 --height-px 3000 --print-width-in 8 --print-height-in 10 --min-ppi 300
python3 pet_portrait_ops.py matrix --width-px 3600 --height-px 4800 --min-ppi 300
python3 pet_portrait_ops.py budget examples/calculator_template.csv --set minutes_saved_per_record=2 --set monthly_cost_usd=25
python3 pet_portrait_ops.py serve examples/sample_studio_batch.csv --port 8765
```

## Input schema

Required columns (matched case-insensitively, spaces/hyphens/slashes normalized to underscores):
`order_id`, `image_present`, `image_width_px`, `image_height_px`, `print_width_in`, `print_height_in`, `min_ppi`.

- `print_width_in`, `print_height_in`, and `min_ppi` must be positive finite numbers.
- `image_present` accepts `true`/`false`, `1`/`0`, `yes`/`no`.
- `image_width_px` and `image_height_px` may be blank when `image_present` is false; blank or `<= 0` routes to `manual_review`.
- Exact duplicate rows are skipped and counted. Conflicting rows with the same `order_id` exit with code `2` and the line number.

## Rules

- `direct_ppi = min(image_width_px / print_width_in, image_height_px / print_height_in)`
- `rotated_ppi = min(image_width_px / print_height_in, image_height_px / print_width_in)`
- `effective_ppi = round_half_up(max(direct_ppi, rotated_ppi), 2)`
- Missing image or missing/non-positive dimensions -> `manual_review` (`reason: absent_image`, `effective_ppi: null`, Notion view `Manual Review`).
- `effective_ppi >= min_ppi` -> `print_ready` (`reason: meets_dimension_threshold`, Notion view `Print-Ready Queue`).
- `effective_ppi < min_ppi` -> `insufficient_resolution` (`reason: below_minimum_ppi`, Notion view `Undersized Orders`).
- Every output carries `quality_note: "Pixel dimensions only; no visual or print quality inferred."`

## Verified sample metrics

- Canonical 3-order V2 sample (`examples/sample_orders_3.csv`): `ORD-1001` (`print_ready`, `300 PPI`), `ORD-1002` (`insufficient_resolution`, `100 PPI`), `ORD-1003` (`manual_review`, `null`).
- Studio batch (`examples/sample_studio_batch.csv`): `15` rows read, `14` unique orders reviewed, `1` duplicate skipped; `7` `print_ready` (`50%`, `2` rotated), `4` `insufficient_resolution` (worst `ORD-2008` at `100 PPI`, boundary `ORD-2011` at `299.88 PPI`), `3` `manual_review`; effective PPI avg `243.17`, min `100`, max `400`.
- Frame matrix (`3600x4800 px` at `300 PPI`): largest `print_ready` size is `12x16 in` (`300 PPI`); `16x20 in` is `225 PPI`.
- Calculator (`examples/calculator_template.csv` with `minutes_saved_per_record=2`, `monthly_cost_usd=25`): `15` hours saved/month, `$950` net monthly savings, `2.49` payback days against `$79`, `$11,321` first-year net.

## Local JSON API (`serve`)

Routes on `127.0.0.1:8765`: `GET /health`, `GET /schema`, `GET /summary`, `GET /orders`, `GET /orders/{order_id}`, `GET /queues`, `GET /check`. Non-GET returns JSON `405` with `allowed: ["GET"]`. Unknown paths return JSON `404`. Bad query parameters return JSON `400`. OpenAPI 3.1: `openapi-3.1.json`. Postman Collection v2.1: `postman_collection.json`.

## Verify

```bash
python3 -m unittest discover -s tests -v
```

## Paid V2 pack

The $79 one-time [Instant-Preview AI Pet Portrait Studio Ops Pack](https://benthepythondev.gumroad.com/l/lnempj?utm_source=skill_md&utm_medium=skill_md&utm_campaign=factory_bundles) adds the offline 3-node n8n workflow (`instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json`), 450 synthetic order rows, expected JSON output, Notion blueprint, and ROI calculator CSV. No AI image generator, print-fulfillment API, or visual quality inspection model is included. Source repository: https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack.
