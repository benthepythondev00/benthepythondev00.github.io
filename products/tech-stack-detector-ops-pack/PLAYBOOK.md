# Tech Stack Detector Ops Pack — Setup Playbook

- Vertical: `b2b_saas_ops`
- Included workflow: `tech-stack-detector-ops-pack_workflow.json` (import directly into n8n)
- Included dataset: `tech-stack-detector-ops-pack_sample_600.csv` (600 rows)
- Included Notion blueprint: `NOTION_TEMPLATE.md`
- Included spreadsheet calculator: `tech-stack-detector-ops-pack_calculator.csv`

## Quickstart
1. Open n8n and import the JSON workflow file.
2. Run manually without credentials. The example flags +10% and -25.45%. No external request is made.
3. Replace Sample observations with a CSV reader. Use one item per row, positive metric_value, stable id, currency and an ISO timestamp in captured_at. Only compare like units. Test on the synthetic CSV first.
4. Set minimumPercent in Flag material changes. A single observation has no prior comparison. Duplicate timestamps with conflicting values stop the run. Review flags against the source.
5. Import the calculator CSV with formula evaluation enabled. Replace C2 to C5 with your own inputs. For 600 records at $65/hour and one minute saved per record, $50 monthly cost yields $600 net savings. All records are synthetic. No live feed, credentials, data license or vendor integration is included.
