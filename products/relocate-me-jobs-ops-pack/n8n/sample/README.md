# Sample for Flag material changes in recurring CSV metric snapshots

This folder holds the synthetic input used as the default `csvText` in `../workflow.json` and the
expected output of the two Code nodes.

- `sample_metric_snapshots.csv`: 5 observations across 2 series (`ROLE-001` in USD and `ROLE-002`
  in EUR). `ROLE-001` moves +10% then -25.45%; `ROLE-002` moves +2.5% and is not flagged at the
  default 10% threshold.
- `expected_changes.json`: the 2 flagged rows returned by the workflow, including `previous`,
  `current` and `change_percent`.

To run it: import `../workflow.json` into n8n, open **Change settings** and keep or replace
`csvText` with the CSV above, then click **Test workflow**. Review the 2 output items and compare
them with `expected_changes.json`.

Source product for tracking (kept out of the n8n workflow JSON and submission description because
n8n's Self-Serve Terms forbid advertising or promotion for another company or site inside published
templates): [Relocate.me Jobs Ops Pack](https://benthepythondev.gumroad.com/l/pnjpnt?utm_source=n8n_template&utm_medium=sample_readme&utm_campaign=factory_bundles)
($79 one-time, includes the 500-row synthetic dataset, calculator, Notion blueprint and playbook).
