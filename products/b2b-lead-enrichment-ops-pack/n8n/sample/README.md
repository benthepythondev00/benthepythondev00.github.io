# Sample for Review B2B account enrichment coverage changes in CSV snapshots

This folder holds the synthetic input used as the default `csvText` in `../workflow.json` and the expected output of the two Code nodes.

- `sample_coverage_snapshots.csv`: 8 observations across 3 account cohorts (`partner-list-1` Partner list 1, `enterprise-list-2` Enterprise ABM cohort, and `partner-list-3` Agency partner list, all in `accounts`). `partner-list-1` moves from 400 to 480 (+20%), stays flat at 480 (no alert), then falls to 360 (-25%); `enterprise-list-2` moves +5% and is not flagged at the default 10% threshold; `partner-list-3` rises +150%.
- `expected_changes.json`: the 3 flagged rows returned by the workflow, including `previous`, `current`, `change_percent` and `direction`.

To run it: import `../workflow.json` into n8n, open **Coverage settings** and keep or replace `csvText` with the CSV above, then click **Test workflow**. Review the 3 output items and compare them with `expected_changes.json`. Set `cohortKeyword` to `agency` to keep only the +150% flag, `changeFilter` to `decrease` to keep only -25%, `maxAbsChangePercent` to 50 to drop the +150% outlier, or `minCompleteAccounts` to 300 to keep only cohorts at or above 300 complete accounts.

Source product for tracking (kept out of the n8n workflow JSON and submission description because n8n's Self-Serve Terms forbid advertising or promotion for another company or site inside published templates): [B2B enrichment coverage review for n8n (manual kit)](https://benthepythondev.gumroad.com/l/rdpjif?utm_source=n8n_template&utm_medium=sample_readme&utm_campaign=factory_bundles) ($129 one-time, includes the 1,000-observation synthetic dataset, expected CSV, review queue worksheet, time budget calculator and setup guide).
