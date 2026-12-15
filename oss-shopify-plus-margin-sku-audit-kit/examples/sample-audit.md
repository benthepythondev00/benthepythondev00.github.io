# Shopify Plus margin and SKU audit

Target gross margin: 30.0% | Low-stock threshold: 5 units

## Summary

| Metric | Value |
| --- | --- |
| SKUs audited | 20 |
| Active / draft / archived | 19 / 1 / 0 |
| Units on hand | 1,851 |
| Retail value | $41,180.50 |
| Inventory cost | $17,377.70 |
| Gross margin value | $23,802.80 |
| Blended margin | 57.8% |
| Negative margin SKUs | 1 |
| Below target margin SKUs | 3 |
| Below MAP SKUs | 3 |
| Out of stock SKUs | 1 |
| Low stock SKUs | 1 |
| Zero price SKUs | 1 |
| Flagged SKUs | 7 |
| Price rise to hit target on below-target SKUs | $972.22 |

## Flagged SKUs

| SKU | Product / variant | Price | Cost | Margin | Margin % | Qty | Flag | Action |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NW-CAP-001 | Five Panel Cap / One Size | $8.50 | $8.90 | -$0.40 | -4.7% | 65 | negative_margin | Reprice or cut cost: loses $0.40 per sale |
| NW-BAG-001 | Canvas Tote / Natural | $12.00 | $9.80 | $2.20 | 18.3% | 95 | below_target_margin | Reach $14.00 or cut cost $1.40 |
| NW-MUG-002 | Enamel Camp Mug / 16 oz | $22.00 | $17.50 | $4.50 | 20.5% | 150 | below_target_margin | Reach $25.00 or cut cost $2.10 |
| NW-HOOD-003 | Heavyweight Hoodie / Large | $68.00 | $51.00 | $17.00 | 25.0% | 12 | below_target_margin | Reach $72.86 or cut cost $3.40 |
| NW-BAG-002 | Canvas Tote / Black | $24.00 | $9.80 | $14.20 | 59.2% | 0 | out_of_stock | Restock or archive; no units available to sell |
| NW-BTL-002 | Insulated Bottle / 32 oz | $38.00 | $15.20 | $22.80 | 60.0% | 4 | low_stock | Low stock: 4 left, threshold 5 |
| NW-SAMPLE-001 | Checkout Sample / Default | $0.00 | $3.00 | -$3.00 | n/a | 0 | zero_price | Set a price or exclude this free SKU from margin targets |

## Formulas

- Gross margin per unit = price minus unit cost.
- Gross margin % = gross margin divided by price, shown as n/a when price is 0.
- Inventory cost = unit cost multiplied by quantity on hand.
- Retail value = price multiplied by quantity on hand.
- Target price = unit cost divided by (1 minus target margin %).
- Below MAP is true when a map_price is present and price is lower.
