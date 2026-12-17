# Sample for Flag material tech-stack metric changes in CSV snapshots

This folder holds the synthetic input used as the default `csvText` in `../workflow.json` and the expected output of the two Code nodes.

- `sample_metric_snapshots.csv`: 7 observations across 3 series (`site-001` Shopify stack in USD, `site-002` Analytics stack in EUR and `site-003` WordPress stack in USD). `site-001` moves +10% then -25.45%; `site-002` moves +2.5% and is not flagged at the default 10% threshold; `site-003` moves +200%.
- `expected_changes.json`: the 3 flagged rows returned by the workflow, including `previous`, `current`, `change_percent` and `direction`.

To run it: import `../workflow.json` into n8n, open **Change settings** and keep or replace `csvText` with the CSV above, then click **Test workflow**. Review the 3 output items and compare them with `expected_changes.json`. Set `technologyKeyword` to `shopify` to keep the 2 Shopify-stack flags, `changeFilter` to `decrease` to keep only -25.45%, `maxAbsChangePercent` to 50 to drop the +200% outlier, or `minMetricValue` to 100 to keep only current values at or above 100.

Source product for tracking (kept out of the n8n workflow JSON and submission description because n8n's Self-Serve Terms forbid advertising or promotion for another company or site inside published templates): [Tech Stack Detector Ops Pack](https://benthepythondev.gumroad.com/l/ntqopa?utm_source=n8n_template&utm_medium=sample_readme&utm_campaign=factory_bundles) ($99 one-time, includes the 600-row synthetic dataset, calculator, Notion outline and playbook).
