# Cold outbound send plan (2026-12-16)

## Summary

| Metric | Value |
| --- | --- |
| Total leads | 24 |
| Clean leads | 17 |
| Suppressed by hygiene | 7 |
| Below ICP floor | 1 |
| Eligible leads | 16 |
| Queued leads | 16 |
| Unassigned for capacity | 0 |
| Daily capacity | 70 |
| Total capacity over days | 350 |
| Tier A / B / C / D | 5 / 7 / 4 / 1 |
| Planning window | 5 days, minimum tier C |

## Sending domains

| Domain | Score | Action | Daily cap |
| --- | --- | --- | --- |
| send.newco.example | 90 | warmup | 10 |
| send.fixedco.example | 85 | fix_auth | 0 |
| send.rampco.example | 85 | ramp | 20 |
| send.brightpath.example | 80 | scale | 40 |
| send.pausedco.example | 40 | pause | 0 |

## Queue

| Day | Lead | Email | Score | Tier | Sending domain |
| --- | --- | --- | --- | --- | --- |
| 1 | L002 | daniel.ortiz@northwind-saas.example | 95 | A | send.newco.example |
| 1 | L001 | maya.chen@acme-logistics.example | 90 | A | send.rampco.example |
| 1 | L005 | priya.nair@cloudforge-saas.example | 90 | A | send.brightpath.example |
| 1 | L003 | sarah.brandt@keystone-mfg.example | 85 | A | send.newco.example |
| 1 | L004 | tom.reilly@harbor-consulting.example | 85 | A | send.rampco.example |
| 1 | L008 | carlos.mendez@alpine-mfg.example | 70 | B | send.brightpath.example |
| 1 | L021 | olivia.brown@meridian-manufacturing.example | 70 | B | send.newco.example |
| 1 | L022 | samir.patel@oakline-saas.example | 70 | B | send.rampco.example |
| 1 | L006 | eli.walker@transcon-logistics.example | 65 | B | send.brightpath.example |
| 1 | L007 | nina.patel@bright-retail.example | 60 | B | send.newco.example |
| 1 | L009 | chloe.nguyen@vertex-health.example | 60 | B | send.rampco.example |
| 1 | L010 | marcus.lee@summit-finance.example | 55 | B | send.brightpath.example |
| 1 | L012 | jordan.kim@finedge-saas.example | 45 | C | send.newco.example |
| 1 | L014 | fatima.hassan@retailco.example | 40 | C | send.rampco.example |
| 1 | L013 | riley.adams@mediahouse.example | 30 | C | send.brightpath.example |
| 1 | L023 | grace.miller@bluebird-media.example | 30 | C | send.newco.example |

## Skipped by hygiene

| Lead | Email | Reasons |
| --- | --- | --- |
| L011 | sales@apex-logistics.example | role_based |
| L015 | ben.carter@gmail.com | free_provider, domain_mismatch |
| L016 | maya.chen+webinar@acme-logistics.example | duplicate |
| L017 | temp.lead@mailinator.com | disposable_domain, domain_mismatch |
| L018 | alex.wu@personal-mail.example | domain_mismatch |
| L019 | dana.silva@acme-logistics.example | suppressed |
| L020 | ops.lead@blocked-partner.example | suppressed |

## Below ICP floor

| Lead | Email | Score | Tier |
| --- | --- | --- | --- |
| L024 | noah.petrov@hobby-shop.example | 0 | D |

## How the queue is built

- Leads are cleaned first, then scored against `icp-config.json` and sorted by score, then lead id.
- Leads below `--min-tier` are skipped. Domains with a 0 cap are not used.
- Each day assigns leads round-robin across sending domains sorted by health score, within each domain's daily cap.
- This plan is generated locally from the CSV files you supply. No data leaves the machine.
