# Listing research: MedFeed (site)

Date: 2026-12-23
Store: owned web, https://medfeed.listingrail.com

## Search terms

The hostname returned NXDOMAIN before launch. The research tool provided sets of web results, not position tracking or autocomplete. Counts describe the returned result headings for each query. The long query combines the buyer terms “healthcare provider database”, “NPI lookup”, “Medicare utilization by provider”, and “OIG exclusion screening”. No independent search volumes, exact-match positions, or AI citations were observed.

- healthcare provider database NPI lookup Medicare utilization by provider data OIG exclusion screening data feed pricing: rank before: not found of 22
- healthcare provider data Definitive Healthcare reviews dislikes data outdated Capterra G2 trustRadius: rank before: not found of 19
- Alpha Sophia reviews healthcare dislikes data G2 CarePrecise reviews: rank before: not found of 12
- CarePrecise provider database price quarterly download Gold pricing site:careprecise.com: rank before: not found of 17 (rival-only pricing research, excluded from performance tracking)

## Rivals

- [Definitive Healthcare](https://www.definitivehc.com/pricing) leads with “Pricing that fits your needs” and a quote form. Its navigation leads to a demo. A high-contrast field and a pale form panel dominate the first screen. [Stock Analysis](https://stockanalysis.com/stocks/dh/revenue/) reported $227.31 million trailing revenue through September 2026, down 6.18% year over year. This measures the company, not revenue for one dataset. [G2](https://www.g2.com/products/definitive-healthcare/reviews) showed 3.9/5 across 43 reviews. One reviewer wrote “I wish Definitive Healthcare included non-hospital providers.” A separate reviewer questioned stale contacts. That supports showing provenance and update dates. It does not prove a current product omission.
- [Alpha Sophia](https://www.alphasophia.com/pricing) shows Max and Custom with “On request” pricing. Two columns compare all-payer data, provider filters and CRM/API possibilities. An outlined contact button distinguishes the custom option. [G2](https://www.g2.com/products/alpha-sophia/reviews) showed 5/5 across nine reviews in the retrieved extract. A reviewer asked to “read an explanation about what it is” in the filter panel. We link field definitions next to the sample. Another wanted geographic clusters, which MedFeed lacks.
- [CarePrecise](https://www.careprecise.com/) puts desktop access and sample links above the fold, with an illustrated logo and vertical product navigation. [Gold](https://careprecise.com/detail_access_complete_gold.htm) advertised a one-time $859 download. Buyers can choose updates. No defensible independent rating, complaint quote or user count was found. The product shows the value of a downloadable file without a sales call.
- [Veeva OpenData US](https://www.veeva.com/products/opendata-us/) shows product screenshots and licensed reference data, including affiliations. No price on the page. A customer count is different from the number of people using a license.
- [IQVIA OneKey](https://www.iqvia.com/locations/united-states/solutions/life-sciences/information-solutions/onekey-reference-data) pairs an interactive-looking healthcare image with a contact action and highlights delivery options. No public amount on that page. [IQVIA financial results](https://www.iqvia.com/newsroom/2026/02/iqvia-reports-fourth-quarter-and-full-year-2025-results) document enterprise scale.

These businesses sell directly and document their products on their own sites. No public issue tracker or open-source README was identified for the commercial products. The three direct alternatives above do not publish comparable active user counts. Their order reflects fit with the brief. Revenue by product, MRR and rating trends remain unknown. Their pricing pages, sample links, update plans and demos are observable. The sales conversations after the forms are private.

## Applied

- Title: NPI lookup, Medicare utilization and OIG data | MedFeed
- Headline: Look up a US healthcare provider
- Description: Look up a US provider by NPI, review 2024 Medicare totals and check for possible OIG matches. Download a free sample. Managed feeds from $149/month.
- Why: Let a staffing or medical sales researcher inspect a dated provider record, check the matching limits and export comparable fields before giving an email address. A separate service keeps all paid activity on the owned domain. The repository's clinic intake tool handles administrative workflows. The retired NPPES actor takes registry search criteria. Neither supplies this dated annual Medicare join and separate OIG indicators.

## Feature baseline

Counts cover the three direct alternatives. A feature counts when public materials establish it. Unverified capabilities remain unknown.

- Provider identity, geography and specialty: baseline (3 of 3 rivals); ours: yes, tested by test_provider_join_and_missing_value and @live free sample at both widths.
- Utilization or procedure data: baseline (at least 2 of 3 rivals); ours: yes for Original Medicare totals, tested by test_provider_join_and_missing_value and the 2,525 services, 734 beneficiaries and $212,597.27 assertions in @live free sample.
- Filtered list or data export: baseline (at least 2 of 3 rivals); ours: yes, tested by test_all_plans_and_api and the paid CSV download by state and specialty in flows.spec.ts.
- Company affiliations, commercial claims, direct contacts and sales campaigns: richer capabilities across different rivals; ours: missing. The product restricts its claims to federal records.
- API delivery: differentiator (Alpha Sophia Custom); ours: yes for Growth and Pro, tested by test_all_plans_and_api.
- Recurring file updates: differentiator (CarePrecise); ours: a weekly full replacement job, tested with a real V2 weekly ZIP and test_update_and_deactivation. A full production refresh is still a release gate.
- No-login lookup, three source dates and separate possible-match reasons: differentiator; ours: yes, tested by test_exact_and_possible_flags, test_sample_columns_and_spreadsheet_safety and @live free sample.
- All-payer totals, desktop list software, direct CRM integration, geographic maps and custom consulting: differentiators (Alpha Sophia, CarePrecise and Definitive Healthcare); ours: no.

## AI search (GEO/AEO)

- Where can I look up an NPI without a login? The home lookup accepts a 10-digit provider number.
- How much did Medicare pay a provider? The sample and method page show the 2024 payment field and what it excludes.
- Is an NPI match proof of exclusion? The field guide links directly to the OIG verification service and explains why identity must be confirmed.
- How do I get a US provider CSV without a sales call? The sample route offers 25 Austin records. The pricing section states the subscription and export allowances.
- Does this replace an all-payer claims database? The home comparison names Alpha Sophia and explains the narrower Medicare scope.

## Rank after live

No deployment or post-launch rank yet. Day 7 and day 30 reads belong here.
