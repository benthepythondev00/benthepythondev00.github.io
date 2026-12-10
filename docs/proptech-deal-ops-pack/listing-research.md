# Listing research: PropTech Rental Deal & Comps Ops Pack (Gumroad)

Date: 2026-12-09
Store: Gumroad, listing https://benthepythondev.gumroad.com/l/pulrzq ($79 one-time)
Snapshot sold: 2026-12-06 apartment comps, Charlotte / Nashville / Orlando / Raleigh / Tampa

This is a quality audit, not a rewrite. The title, the description and the $79 price stay as they are;
the audit rebuilt what the copy promises (500 real comps rows, a working n8n workflow, a Notion
dashboard, a calculator with formulas), replaced the broken cover and fixed the truncated
`proptech real` tag.

## Who buys and who competes

The buyer is an individual investor or a small acquisitions analyst who pulls rent comps for one to
twenty deals a month. The category leaders sell that as seats or API calls:

- [DealCheck](https://dealcheck.io/pricing): Starter $0 (15 saved properties, 5 rental comps), Plus $10/mo, Pro $20/mo. App Store 4.85 from 1,749 ratings (read 2026-12-09): https://apps.apple.com/us/app/dealcheck-analyze-real-estate/id1001869134
- [RentCast](https://www.rentcast.io/pricing): Free $0 with 5 nearby comps, Pro $12/mo billed annually; the API page starts at 50 free calls and charges $0.20 down to $0.015 per extra request (https://www.rentcast.io/api)
- [Mashvisor](https://mashvisor.com/pricing): Lite $19.99/mo on a live Black Friday 50% offer (struck-through $39.99) and Standard $74.99/mo, both billed annually (read 2026-12-09; the list price the page shows without the promo is $39.99)
- [HelloData](https://www.hellodata.ai/pricing): $300 per month per user for automated multifamily rent comps; the page claims 30,000+ multifamily professionals

## Voice of the customer

- "Looks free then outrageous prices to use the app. Waste of time." 1-star App Store review of DealCheck (read 2026-12-09, https://apps.apple.com/us/app/dealcheck-analyze-real-estate/id1001869134?see-all=reviews). The free plan caps rental comps at 5, so the comps are the paywall.
- "Super easy to use, easy to read reports, and still tons of value with the free version." 5-star review of the same app, same date. The tool people praise is the comps and report, not the subscription.
- "I am sure they are all great but when you are just starting is hard to shell out $100 a month for each fancy tool." 5-star DealCheck review, same date. Price of the toolchain is the complaint.
- Mashvisor: "Reddit users report inflated, inaccurate short-term rental estimates." Aggregated by shouldiuse.io (read 2026-12-09): https://shouldiuse.io/r/mashvisor. Accuracy, not features, is where the category loses trust.
- RentCast: accuracy "depends on the scope and quality of RentCast's market data", weaker in thin ZIP codes with few comparable rentals. BNBCalc review (read 2026-12-09): https://www.bnbcalc.com/reviews/rentcast-review-2026

## What we take, and the one difference

Take what works: a visible comp count in the free tier (DealCheck, RentCast), net-effective rent next
to asking rent (HelloData), and a dated market snapshot. Fix what buyers complain about: the comps
themselves are the paywall, and a toolchain of $12 to $300 a month is the reason a small investor
stalls. The difference: one dated, downloadable comp set with the concession math already done, plus
the n8n workflow, Notion dashboard and deal calculator, for a one-time $79 and no seat.

We cannot out-data HelloData and we do not try. The pack is five metros of public listing data, sold
as a workflow, not as a data subscription.

## Economics

- $79 one-time. Gumroad takes its fee and acts as merchant of record; no COGS beyond the weekly
  snapshot that already runs for the public rent-drop pages.
- 0 sales so far. No store analytics on the listing, so the first read is 7 and 30 days after this
  change: sales, Gumroad Discover rank, and whether the free sample pages on
  benthepythondev00.github.io/rent-drops/ send any clicks.
- Kill criteria: no sale in 60 days with the listing live and the cover fixed means the offer, not the
  price, is wrong: the next test is a smaller $29 single-market pack, not a discount.

## Distribution

- Gumroad Discover and its tag pages (the tags are now whole phrases: proptech, real estate, rental
  comps, n8n workflow, csv dataset).
- The public rent-drop pages at https://benthepythondev00.github.io/rent-drops/ already publish the
  source data and the 52 ZIP pages; the pack is the packaged version of that data.
- Etsy draft `etd_afd9e832934149f9` is queued in the engine; not part of this audit.
- AI answer engines: the listing answers what is in the pack, how many rows, which markets and the
  price in the first two paragraphs, so a retrieval answer can quote it.

## Feature baseline

- Real property-level comps with a listing URL per row: baseline (3 of 4: DealCheck, RentCast, HelloData); ours: yes, tested by `test_sample_is_exactly_the_real_snapshot_selection` and the listing links check in `test_every_row_carries_its_own_traceable_listing_and_dated_snapshot`
- Net-effective rent next to asking rent: baseline (1 of 4: HelloData); ours: yes, `net_effective_rent` + `monthly_concession_value_usd`, tested by `test_free_time_rows_use_the_published_net_effective_method`
- Concession detail (text, weeks, type, verified): differentiator (HelloData sells it, DealCheck and RentCast show comps only); ours: yes, same tests
- Bedroom and square-footage split: baseline (2 of 4); ours: yes, `beds` and `sqft` on every row
- Dated snapshot: baseline (3 of 4); ours: yes, 2026-12-06 in every row and on the cover
- Automated refresh workflow: differentiator at this price (the rivals sell a hosted tool); ours: yes, the n8n workflow, tested by `test_code_node_parses_the_real_csv_with_quoted_commas`
- Editable deal calculator: baseline (2 of 4: DealCheck, RentCast); ours: yes, live formulas, tested by `test_values_a_buyer_works_out_by_hand`
- One-time price, no seat: differentiator (all four rivals are subscriptions); ours: yes, $79, unchanged
- Public sample without signup: baseline (2 of 4 show 5 comps free); ours: yes, the 500-row CSV is the product and the source rows are public

## AI search (GEO/AEO)

- What is in the PropTech Rental Deal & Comps Ops Pack? answered by the What's Included list and the playbook.
- How many comps rows and which markets? answered by "500 rows, 52 ZIP codes, 5 US metros, 2026-12-06 snapshot" in the description, the cover and the playbook.
- Is it a subscription? answered by "one-time purchase" in the listing.
- Can I edit the model and the data? answered by the calculator's Inputs/Model rows and the CSV data dictionary.
