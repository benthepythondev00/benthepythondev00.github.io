# Pet Portrait Print-Readiness Triage Summary (sample_studio_batch.csv)

- Orders reviewed: 14 (rows read: 15, exact duplicates skipped: 1)
- Print-Ready Queue (`print_ready`): 7 (50%)
- Undersized Orders (`insufficient_resolution`): 4
- Manual Review (`manual_review`): 3
- Rotated orientation fits: 2
- Effective PPI (orders with images): avg 243.17, min 100, max 400

| order_id | print_status | reason | notion_view | effective_ppi | required_min_ppi | orientation |
| --- | --- | --- | --- | ---: | ---: | --- |
| ORD-2001 | print_ready | meets_dimension_threshold | Print-Ready Queue | 300 | 300 | direct |
| ORD-2002 | print_ready | meets_dimension_threshold | Print-Ready Queue | 300 | 300 | rotated |
| ORD-2003 | print_ready | meets_dimension_threshold | Print-Ready Queue | 300 | 300 | direct |
| ORD-2004 | print_ready | meets_dimension_threshold | Print-Ready Queue | 200 | 200 | direct |
| ORD-2005 | print_ready | meets_dimension_threshold | Print-Ready Queue | 300 | 300 | rotated |
| ORD-2006 | print_ready | meets_dimension_threshold | Print-Ready Queue | 400 | 300 | direct |
| ORD-2007 | print_ready | meets_dimension_threshold | Print-Ready Queue | 200 | 200 | direct |
| ORD-2008 | insufficient_resolution | below_minimum_ppi | Undersized Orders | 100 | 300 | direct |
| ORD-2009 | insufficient_resolution | below_minimum_ppi | Undersized Orders | 150 | 300 | direct |
| ORD-2010 | insufficient_resolution | below_minimum_ppi | Undersized Orders | 125 | 200 | direct |
| ORD-2011 | insufficient_resolution | below_minimum_ppi | Undersized Orders | 299.88 | 300 | direct |
| ORD-2012 | manual_review | absent_image | Manual Review | null | 300 | n/a |
| ORD-2013 | manual_review | absent_image | Manual Review | null | 300 | n/a |
| ORD-2014 | manual_review | absent_image | Manual Review | null | 300 | n/a |

> Note: Pixel dimensions only; no visual or print quality inferred.

Free MIT starter: https://github.com/benthepythondev00/oss-instant-preview-ai-pet-portrait-studio-ops-pack
Paid n8n + 450-row V2 Ops Pack ($79 one-time): https://benthepythondev.gumroad.com/l/lnempj?utm_source=cli_report&utm_medium=oss_starter&utm_campaign=oss-instant-preview-ai-pet-portrait-studio-ops-pack
