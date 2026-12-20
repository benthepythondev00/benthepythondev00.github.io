# Waterfall config

`waterfall.json` sets the default budget and the provider order used by `lead_ops.py waterfall`.

| Key | Meaning |
| --- | --- |
| `budget_usd` | Total spending cap in USD for one plan run. Override with `--budget`. |
| `providers[].name` | Unique provider label written to the plan. |
| `providers[].fields` | Enrichment fields the provider can fill: `contact_email`, `industry`, `employee_band`, `tech_stack_signal`, `crm_id`. |
| `providers[].cost_per_call` | Estimated cost in USD for one lookup. Use `0` for a free lookup. |
| `providers[].priority` | Lower numbers run first. Ties break on lower cost, then name. |
| `providers[].requires` | Account fields that must be present before the provider is selected. |

Costs in the sample file are example values, not vendor quotes. Replace them with your own contract rates. The planner never calls a provider.
