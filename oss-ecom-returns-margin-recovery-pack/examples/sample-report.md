# E-commerce returns and margin recovery report

As of 2026-12-15. All amounts in the order currency.

## Summary

| Metric | Value |
| --- | --- |
| Order lines | 10 |
| Units sold | 234 |
| Gross revenue | $8,674.00 |
| Returns | 16 rows / 17 units |
| Units return rate | 7.26% |
| Refunded amount | $742.00 |
| Revenue return rate | 8.55% |
| Return shipping | $75.50 |
| Restocking fees | $30.30 |
| Resale recovered | $189.00 |
| Recovered total | $219.30 |
| Gross return cost | $817.50 |
| Net margin leak | $598.20 |
| Recovery rate | 26.83% |
| Average net loss per return | $37.39 |
| Open returns | 6 |
| Open refund exposure | $244.00 |
| High-return SKUs | 4 |
| High-leak SKUs | 3 |

## SKU recovery ranking

| SKU | Product | Units sold | Returned | Return rate | Refunded | Recovered | Net margin leak | Leak ratio | Flags |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| SKU-1001 | Ceramic Pour-Over Set | 20 | 2 | 10.00% | $96.00 | $0.00 | $103.50 | 10.78% | high_return, high_leak |
| SKU-1006 | Glass Storage Jars 6pk | 18 | 2 | 11.11% | $84.00 | $0.00 | $91.00 | 12.04% | high_return, high_leak |
| SKU-1004 | Wool Throw Blanket | 12 | 2 | 16.67% | $178.00 | $105.90 | $88.60 | 8.30% | high_return |
| SKU-1003 | Cast Iron Skillet 10in | 10 | 1 | 10.00% | $79.00 | $0.00 | $88.00 | 11.14% | high_return, high_leak |
| SKU-1008 | Stainless Travel Tumbler | 50 | 3 | 6.00% | $84.00 | $20.80 | $72.20 | 5.16% | none |
| SKU-1005 | Bamboo Utensil Set | 40 | 2 | 5.00% | $48.00 | $4.80 | $49.20 | 5.13% | none |
| SKU-1002 | Linen Apron | 30 | 2 | 6.67% | $64.00 | $28.40 | $45.60 | 4.75% | none |
| SKU-1010 | Knife Sharpener | 14 | 1 | 7.14% | $35.00 | $0.00 | $35.00 | 7.14% | none |
| SKU-1007 | Cotton Bath Towel Set | 15 | 1 | 6.67% | $56.00 | $45.60 | $16.90 | 2.01% | none |
| SKU-1009 | Silicone Baking Mat | 25 | 1 | 4.00% | $18.00 | $13.80 | $8.20 | 1.82% | none |

## Return reasons

| Reason | Returns | Returned units | Refunded | Recovered | Net margin leak |
| --- | ---: | ---: | ---: | ---: | ---: |
| damaged_in_transit | 5 | 5 | $239.00 | $0.00 | $267.00 |
| changed_mind | 6 | 7 | $259.00 | $110.30 | $171.45 |
| wrong_size | 3 | 3 | $120.00 | $74.00 | $62.50 |
| not_as_described | 1 | 1 | $89.00 | $35.00 | $62.25 |
| defective | 1 | 1 | $35.00 | $0.00 | $35.00 |

## Dispositions

| Disposition | Returns | Returned units | Recovered | Net margin leak |
| --- | ---: | ---: | ---: | ---: |
| pending | 6 | 7 | $8.00 | $236.00 |
| scrap | 4 | 4 | $0.00 | $225.00 |
| restock | 5 | 5 | $176.30 | $74.95 |
| liquidate | 1 | 1 | $35.00 | $62.25 |

## Formulas

- Gross return cost = refund_amount + return_shipping
- Recovered total = restocking_fee + resale_value
- Net margin leak = gross return cost - recovered total
- Units return rate = returned units / units sold
- Leak ratio = net margin leak / gross revenue for the SKU
- Recovery rate = recovered total / gross return cost
