# Instant-Preview AI Pet Portrait Studio Ops Pack — Version 2 Domain Workflow Refresh

Start with this V2 archive. The original archive remains attached for reference.

# Instant-Preview AI Pet Portrait Studio Ops Pack — Setup Playbook

- Vertical: `dev_data`
- Bundle format: `domain_workflow_v2` (`pet_portrait_print_readiness` v2.0)
- Included workflow: `instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json` (inactive n8n workflow — run manually without credentials)
- Included dataset: `instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv` (450 synthetic rows; columns: `order_id, image_present, image_width_px, image_height_px, print_width_in, print_height_in, min_ppi`)
- Expected sample output: `instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json` (3 verified output items)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `instant-preview-ai-pet-portrait-studio-ops-pack_calculator.csv`

## Domain Rules & Edge-Case Handling
- Under the example 300 PPI at 8x10 in specification, 2400x3000 px returns `print_ready` and 800x1000 px returns `insufficient_resolution`.
- Any order with an absent image or missing pixel dimensions routes to `manual_review` (`absent_image`) and is never marked print-ready.
- Evaluates pixel dimensions against print size only; never infers blur, lighting, color profile, or aesthetic quality.

## Quickstart
1. Open n8n and import `instant-preview-ai-pet-portrait-studio-ops-pack_workflow_v2.json`. Leave the workflow inactive.
2. Run `Sample print orders` -> `Check pixel dimensions & print PPI` manually without credentials and compare output with `instant-preview-ai-pet-portrait-studio-ops-pack_expected_output.json`.
3. Replace `Sample print orders` with a CSV reader using `instant-preview-ai-pet-portrait-studio-ops-pack_sample_450.csv` or your own authorized export mapped to columns: `order_id, image_present, image_width_px, image_height_px, print_width_in, print_height_in, min_ppi`.
4. Import the calculator CSV with formula evaluation enabled and replace C2 to C5 with your own measured numbers.
5. All orders are synthetic. No AI image generator, print-fulfillment API, or visual quality inspection model is included. No live feed, credentials, or vendor integration is included.
