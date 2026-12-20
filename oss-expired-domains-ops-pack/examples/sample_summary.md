# Expired Domains Ops Pack: Domain Expiry and Status Split

- Upcoming window: 30 days
- Rows read: 17
- Unique snapshots: 16
- Domains: 9
- Duplicate snapshots skipped: 1
- upcoming_expiry: 3
- status_changed: 2
- past_expiry_status_unconfirmed: 2
- monitored_unchanged: 2
- Needs review: 7
- Results with available_confirmed true: 0

| Domain | Bucket | Previous status | Current status | Expiry date | Days to expiry | Available confirmed |
| --- | --- | --- | --- | --- | --- | --- |
| alder.example | upcoming_expiry | active | active | 2027-01-05 | 17 | false |
| aspen.example | status_changed | active | inactive | 2027-02-01 | 44 | false |
| birch.example | monitored_unchanged | active | active | 2027-01-19 | 31 | false |
| cedar.example | upcoming_expiry | active | active | 2027-01-18 | 30 | false |
| linden.example | monitored_unchanged |  | active | 2027-03-01 | 72 | false |
| maple.example | status_changed | active | pending_delete | 2026-12-15 | -4 | false |
| poplar.example | past_expiry_status_unconfirmed | active | active | 2026-12-10 | -9 | false |
| spruce.example | upcoming_expiry |  | active | 2026-12-19 | 0 | false |
| willow.example | past_expiry_status_unconfirmed |  | active | 2026-12-18 | -1 | false |

Expiration date alone never establishes registration availability. Verify live registrar availability separately.
