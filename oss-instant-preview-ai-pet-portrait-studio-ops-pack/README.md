# pet_portrait_ops: free pet portrait print-readiness triage CLI and local API

`pet_portrait_ops` is a free, MIT-licensed Python 3.9+ command-line tool and local read-only JSON API for custom pet portrait studios and print-on-demand ops teams. It checks explicit image pixel dimensions against target print sizes in inches and minimum PPI thresholds, classifying every order into `print_ready`, `insufficient_resolution`, or `manual_review` using only the Python standard library with zero network calls.

This repository is the open-source starter for the [Instant-Preview AI Pet Portrait Studio Ops Pack](https://benthepythondev.gumroad.com/l/lnempj?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-instant-preview-ai-pet-portrait-studio-ops-pack) ($79 one-time on Gumroad). The paid V2 pack adds an importable offline 3-node n8n workflow (`instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json`), a 450-row synthetic order dataset, verified expected JSON output, a Notion dashboard blueprint, and an editable ROI calculator CSV. The CLI works completely on its own.

- Source repository: https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack
- Repo mirror: https://github.com/benthepythondev00/benthepythondev00.github.io/tree/main/oss-instant-preview-ai-pet-portrait-studio-ops-pack
- Public Postman workspace: https://www.postman.com/benthepythondev0/pet-portrait-print-readiness-ops-starter/overview
- Buyer guide: https://benthepythondev00.github.io/packs/print-ready-pet-portrait-resolution-check-workflow-template/
- Free Notion print triage template: https://benthepythondev00.github.io/notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/
- Skills.sh listing: https://www.skills.sh/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack/pet-portrait-print-readiness-ops
- Install agent skill: `npx skills add benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack --skill pet-portrait-print-readiness-ops`
- License: MIT
- Python: 3.9 or newer (standard library only)
- Version: 2.0.0 (verified 2026-12-25)

## What problem does pet_portrait_ops solve?

Custom pet portrait shops lose margin when low-resolution uploads or missing files reach a print lab, triggering reprints and refunds. `pet_portrait_ops` enforces a deterministic pre-print dimension gate before fulfillment:

- **Exact parity with the V2 n8n workflow rule.** Under the 300 PPI at 8x10 in specification, `2400x3000 px` returns `print_ready` (`300 PPI`), `800x1000 px` returns `insufficient_resolution` (`100 PPI`), and any missing image or blank dimension routes to `manual_review` (`absent_image`).
- **Orientation-aware PPI calculation.** Computes both direct (`w/pw`, `h/ph`) and rotated (`w/ph`, `h/pw`) effective PPI and takes the better fit, so a `3000x2400 px` landscape file ordered for an `8x10 in` frame passes at `300 PPI` (`orientation_mode: rotated`) instead of triggering a false rejection.
- **Strict input validation before writing files.** Missing required columns, blank order IDs, invalid booleans, non-positive print dimensions, or conflicting duplicate order IDs stop the run with the exact CSV line number and exit code `2`. Exact duplicate rows are skipped and counted.
- **Standard frame size matrix.** Given one portrait's pixel dimensions, `matrix` checks print readiness across seven common frame sizes (`5x7`, `8x10`, `11x14`, `12x16`, `16x20`, `18x24`, `24x36 in`).
- **Local read-only JSON API for n8n and Postman.** `serve` binds `127.0.0.1` and exposes `/health`, `/schema`, `/summary`, `/orders`, `/orders/{order_id}`, `/queues`, and `/check` with OpenAPI 3.1 and Postman Collection v2.1 definitions.

## Quick start

```bash
git clone https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack.git
cd oss-instant-preview-ai-pet-portrait-studio-ops-pack

# 1. Verify the 3-order canonical V2 workflow sample
python3 pet_portrait_ops.py triage examples/sample_orders_3.csv --workflow-json reports/workflow_output.json

# 2. Triage the 15-row studio batch (14 unique orders, 1 exact duplicate skipped)
python3 pet_portrait_ops.py triage examples/sample_studio_batch.csv \
  --csv reports/triage.csv \
  --md reports/summary.md \
  --json reports/triage.json

# 3. Check a single order from CLI flags
python3 pet_portrait_ops.py check --order-id ORD-9001 --width-px 3000 --height-px 2400 --print-width-in 8 --print-height-in 10 --min-ppi 300

# 4. Check which standard frame sizes a 3600x4800 px file supports at 300 PPI
python3 pet_portrait_ops.py matrix --width-px 3600 --height-px 4800 --min-ppi 300

# 5. Evaluate the studio ROI calculator against the $79 pack price
python3 pet_portrait_ops.py budget examples/calculator_template.csv --set minutes_saved_per_record=2 --set monthly_cost_usd=25

# 6. Start the local read-only JSON API on 127.0.0.1:8765
python3 pet_portrait_ops.py serve examples/sample_studio_batch.csv --port 8765
```

## Commands

| Command | Purpose | Exit codes |
| --- | --- | --- |
| `triage INPUT [--csv PATH] [--md PATH] [--json PATH] [--workflow-json PATH] [--quiet] [--strict]` | Validate and classify a CSV or JSON batch of print orders. | `0` ok, `1` with `--strict` if any order is undersized or manual review, `2` validation error |
| `check --print-width-in W --print-height-in H [--width-px W] [--height-px H] [--image-present true] [--min-ppi 300] [--order-id ID] [--json]` | Evaluate a single order from CLI flags. | `0` if `print_ready`, `1` otherwise, `2` validation error |
| `matrix --width-px W --height-px H [--min-ppi 300] [--json]` | Test one image resolution across 7 standard portrait print sizes (`5x7` to `24x36 in`). | `0` ok, `2` validation error |
| `budget INPUT [--set PARAM=VALUE ...] [--pack-price 79] [--json PATH] [--md PATH] [--quiet]` | Safely evaluate the studio ROI calculator CSV (`=C2*C4/60`, `=C6*C3-C5`) and compute payback days. | `0` ok, `2` validation error |
| `serve INPUT [--host 127.0.0.1] [--port 8765]` | Serve triaged orders, Notion queues, and stateless `/check` over a local read-only HTTP API. | `0` clean shutdown, `2` validation error |
| `--version` | Print CLI version (`pet_portrait_ops 2.0.0`). | `0` |

## Input schema and column aliases

CSV headers are matched case-insensitively, with spaces, hyphens, and slashes normalized to underscores. Extra columns are ignored.

| Required column | Accepted aliases | Validation rule |
| --- | --- | --- |
| `order_id` | `order_id`, `order`, `id`, `job_id`, `print_order_id`, `sku_order_id` | Non-empty string. Exact duplicate rows are skipped; conflicting duplicates exit `2`. |
| `image_present` | `image_present`, `has_image`, `image_uploaded`, `file_present`, `present` | Boolean (`true`/`false`, `1`/`0`, `yes`/`no`). |
| `image_width_px` | `image_width_px`, `width_px`, `pixel_width`, `img_width`, `image_w` | Finite number or blank. Blank or `<= 0` routes to `manual_review`. |
| `image_height_px` | `image_height_px`, `height_px`, `pixel_height`, `img_height`, `image_h` | Finite number or blank. Blank or `<= 0` routes to `manual_review`. |
| `print_width_in` | `print_width_in`, `print_w_in`, `target_width_in`, `width_in`, `frame_width_in` | Positive finite number (inches). |
| `print_height_in` | `print_height_in`, `print_h_in`, `target_height_in`, `height_in`, `frame_height_in` | Positive finite number (inches). |
| `min_ppi` | `min_ppi`, `required_ppi`, `required_min_ppi`, `target_ppi`, `min_dpi`, `dpi` | Positive finite number (pixels per inch). |

## Triage rules and Notion queue mapping

| Condition | `print_status` | `reason` | Notion Master Dashboard view |
| --- | --- | --- | --- |
| `image_present` is false, or width/height is blank or `<= 0` | `manual_review` | `absent_image` | `Manual Review` |
| `effective_ppi >= min_ppi` | `print_ready` | `meets_dimension_threshold` | `Print-Ready Queue` |
| `effective_ppi < min_ppi` | `insufficient_resolution` | `below_minimum_ppi` | `Undersized Orders` |

Formula:

```text
direct_ppi    = min(image_width_px / print_width_in,  image_height_px / print_height_in)
rotated_ppi   = min(image_width_px / print_height_in, image_height_px / print_width_in)
effective_ppi = round_half_up(max(direct_ppi, rotated_ppi), 2)
```

## Verified sample outputs

All committed files in `examples/` are checked by the unit test suite so documentation numbers cannot drift from code.

### 1. Canonical 3-order V2 sample (`examples/sample_orders_3.csv`)

Matches `instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json` in the paid V2 pack:

| `order_id` | Image px | Print size | Min PPI | `print_status` | `reason` | `effective_ppi` |
| --- | --- | --- | ---: | --- | --- | ---: |
| `ORD-1001` | `2400x3000` | `8x10 in` | `300` | `print_ready` | `meets_dimension_threshold` | `300` |
| `ORD-1002` | `800x1000` | `8x10 in` | `300` | `insufficient_resolution` | `below_minimum_ppi` | `100` |
| `ORD-1003` | absent | `8x10 in` | `300` | `manual_review` | `absent_image` | `null` |

### 2. Studio batch sample (`examples/sample_studio_batch.csv`)

- Rows read: `15` (`14` unique orders reviewed, `1` exact duplicate skipped)
- `Print-Ready Queue` (`print_ready`): `7` (`50%`), including `2` rotated orientation fits (`ORD-2002` and `ORD-2005`)
- `Undersized Orders` (`insufficient_resolution`): `4`, including boundary order `ORD-2011` (`2399x3000 px` on `8x10 in` = `299.88 PPI` vs `300 PPI`) and worst deficit `ORD-2008` (`100 PPI`, deficit `200`)
- `Manual Review` (`manual_review`): `3` (`ORD-2012` absent flag, `ORD-2013` blank dimensions, `ORD-2014` zero width)
- Effective PPI across orders with images: average `243.17`, min `100`, max `400`

### 3. Frame size matrix (`3600x4800 px` at `300 PPI`)

- Print-ready sizes: `5x7 in` (`685.71 PPI`), `8x10 in` (`450 PPI`), `11x14 in` (`327.27 PPI`), `12x16 in` (`300 PPI`)
- Undersized sizes: `16x20 in` (`225 PPI`), `18x24 in` (`200 PPI`), `24x36 in` (`133.33 PPI`)

### 4. Studio ROI calculator (`examples/calculator_template.csv`)

With `monthly_records=450`, `hourly_analyst_rate_usd=65`, `minutes_saved_per_record=2`, and `monthly_cost_usd=25`:
- Hours saved per month: `15`
- Net monthly savings: `$950`
- Payback period against `$79` pack: `2.49 days`
- First-year net savings: `$11,321`

## Local JSON API (`serve`)

```bash
python3 pet_portrait_ops.py serve examples/sample_studio_batch.csv --port 8765
curl -sS http://127.0.0.1:8765/summary
curl -sS "http://127.0.0.1:8765/orders?status=insufficient_resolution"
curl -sS "http://127.0.0.1:8765/check?width_px=2400&height_px=3000&print_width_in=8&print_height_in=10&min_ppi=300"
```

Routes:
- `GET /health`: server status and loaded order count
- `GET /schema`: required columns, aliases, and triage rules
- `GET /summary`: aggregate counts, ready rate, PPI stats, and worst undersized order
- `GET /orders`: list orders with optional `status`, `reason`, `notion_view`, and `limit` query filters
- `GET /orders/{order_id}`: single triaged order
- `GET /queues`: orders grouped into `Print-Ready Queue`, `Undersized Orders`, and `Manual Review`
- `GET /check`: stateless single-order PPI check

OpenAPI 3.1 spec: [`openapi-3.1.json`](openapi-3.1.json). Postman Collection v2.1: [`postman_collection.json`](postman_collection.json). APIs.io manifest: [`apis.json`](apis.json). Context7 config: [`context7.json`](context7.json).

## Run tests

```bash
python3 -m unittest discover -s tests -v
```

## Scope and honest disclosures

- **Pixel dimensions only.** Every output includes `quality_note: "Pixel dimensions only; no visual or print quality inferred."` This tool never infers blur, lighting, color profile, aspect-ratio cropping aesthetics, or print lab color accuracy.
- **Offline and local.** Makes no network calls, connects to no AI image generator, print-fulfillment API, or external store, and sends no data remotely.
- **Synthetic samples.** All committed order IDs and dimensions in `examples/` are synthetic.
- **Provenance.** Created by benthepythondev with AI assistance and verified by automated unit tests.

## Paid companion pack ($79 one-time)

If your studio runs n8n and Notion and wants the complete pre-built workflow bundle alongside this free CLI, the [Instant-Preview AI Pet Portrait Studio Ops Pack](https://benthepythondev.gumroad.com/l/lnempj?utm_source=github_oss&utm_medium=oss_starter&utm_campaign=oss-instant-preview-ai-pet-portrait-studio-ops-pack) ($79 one-time on Gumroad) includes:

- Importable offline 3-node n8n workflow (`instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json`)
- 450-row synthetic print order CSV (`instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv`)
- Verified 3-item expected JSON output and setup playbook
- Notion Master Dashboard blueprint (`Print-Ready Queue`, `Undersized Orders`, `Manual Review`) and ROI calculator CSV
