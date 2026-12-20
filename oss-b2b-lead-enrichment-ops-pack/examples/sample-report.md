# B2B Lead Enrichment Ops audit

- Input rows: 24
- Unique accounts: 20
- Duplicates merged: 4
- Average completeness: 71.0 / 100
- Status counts: VERIFIED 7, NEEDS_REVIEW 10, INCOMPLETE 3
- Ready for CRM sync: 7

## Missing fields

| Field | Accounts missing |
| --- | --- |
| contact_email | 4 |
| industry | 2 |
| employee_band | 9 |
| tech_stack_signal | 6 |
| crm_id | 10 |

## Accounts

| Account | Canonical domain | Score | Status | Missing fields | Priority action |
| --- | --- | --- | --- | --- | --- |
| ACC-0001 | meridianlogistics.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0002 | kestrelbio.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0003 | foundryworks.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0004 | northstarfreight.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0005 | harborlane.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0006 | portal.vertexbio.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0007 | lumenanalytics.example | 100 | VERIFIED | none | Ready for CRM sync |
| ACC-0008 | cobalthealth.example | 70 | NEEDS_REVIEW | contact_email | Find and verify a work email |
| ACC-0009 | graniteai.example | 70 | NEEDS_REVIEW | contact_email | Find and verify a work email |
| ACC-0010 | fernco.example | 70 | NEEDS_REVIEW | contact_email | Find and verify a work email |
| ACC-0011 | alderfinance.example | 65 | NEEDS_REVIEW | employee_band, crm_id | Fill the employee headcount band |
| ACC-0012 | briarcloud.example | 65 | NEEDS_REVIEW | employee_band, crm_id | Fill the employee headcount band |
| ACC-0013 | cedarhealth.example | 65 | NEEDS_REVIEW | employee_band, crm_id | Fill the employee headcount band |
| ACC-0014 | deltasystems.example | 50 | NEEDS_REVIEW | employee_band, tech_stack_signal, crm_id | Fill the employee headcount band |
| ACC-0015 | echotelecom.example | 70 | NEEDS_REVIEW | tech_stack_signal, crm_id | Detect the technology stack |
| ACC-0016 | frostretail.example | 50 | NEEDS_REVIEW | employee_band, tech_stack_signal, crm_id | Fill the employee headcount band |
| ACC-0017 | grovelabs.example | 30 | INCOMPLETE | industry, employee_band, tech_stack_signal, crm_id | Classify the company industry |
| ACC-0018 | horizonmedia.example | 30 | INCOMPLETE | industry, employee_band, tech_stack_signal, crm_id | Classify the company industry |
| ACC-0019 | ironcladrobotics.example | 50 | NEEDS_REVIEW | employee_band, tech_stack_signal, crm_id | Fill the employee headcount band |
| ACC-0020 | junipertravel.example | 35 | INCOMPLETE | contact_email, employee_band, crm_id | Find and verify a work email |
