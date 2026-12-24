# Sample fixture for SEC Form D amendment review (n8n template)

- `sample_observations.csv`: 6 synthetic SEC Form D observations across 2 offerings (`sample-1` moves 750,000 -> 900,000 (+20%) -> 900,000 (flat) -> 675,000 (-25%); `sample-2` moves 500,000 -> 520,000 (+4%, below the default 10% threshold)).
- `expected_changes.json`: exact 2 flagged output rows emitted by `../workflow.json` under default settings (`minimumPercent=10`, `directionFilter="both"`, `minAmountSold=0`).

## Full paid kit (separate from the n8n template)

The complete **SEC Form D amendment review for n8n (manual kit)** ($149 one-time) includes the 800-row synthetic fixture (`observations.csv`, 400 expected flags), review worksheet (`review_queue.csv`), time-budget calculator (`time_budget.csv`) and setup guide (`START_HERE.md`):

- Source-specific referral link: `https://benthepythondev.gumroad.com/l/nzumh?utm_source=n8n_template`

This link is intentionally kept in this repository sample note only and is never placed inside `workflow.json`, sticky notes or `description.md` (n8n Self-Serve Terms forbid advertising or promotion for external sites inside published workflow templates).
