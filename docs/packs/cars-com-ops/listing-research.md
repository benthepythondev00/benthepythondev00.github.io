# Listing research and SEO/AEO audit: Cars.com Ops Pack

Store: Gumroad, https://benthepythondev.gumroad.com/l/bcqxup, $59 one time, 0 sales on 15 December 2026.
Owned buyer guide: https://listingrail.com/packs/cars-com-ops/.
Registry: `config/cars-com-ops-pack.json` holds the tracked keywords, Gumroad tags and audit result.

## Current listing state measured 15 December 2026

- Product id `_dcET_oer4BupeAslinFmw==`, published, USD 59, one attached file
  `cars-com-ops-pack.zip` (5,523 bytes, 5.39 KB).
- Name was `Cars.com Ops Pack`; `custom_summary` was empty; tags were 6 generic terms
  (`n8n workflow`, `csv dataset`, `automation kit`, `data template`, `b2b ops pack`, `dev data`).
- Description had no FAQ, no links to an owned guide or live data source, and carried an old
  `verified in code` line.
- Live listing audit: HTTP 200 for standard, Googlebot, OAI-SearchBot, PerplexityBot and
  Claude-SearchBot user agents, no noindex or X-Robots-Tag, self canonical, `/l/` allowed by
  robots.txt, 1,582 characters of visible text, one link from the seller profile.
- Gumroad sitemap endpoints probed on 15 December 2026 returned 404, so no sitemap inclusion claim
  is made; discovery relies on Gumroad search, the seller profile and the owned guide.
- Owned guide: new page built from `PACKS` in `scripts/build_packs_hub.py`; 59-character meta title,
  146-character meta description, one JSON-LD graph with BreadcrumbList, SoftwareApplication and
  FAQPage, eight visible FAQ entries, `keywords` in SoftwareApplication JSON-LD and meta keywords.
- Delivered ZIP contents verified: 3-node n8n workflow JSON (Schedule Trigger, Fetch Data, Upsert
  Sheet), 400-row 5-column sample CSV, NOTION_TEMPLATE.md (one Master Dashboard with Table,
  Pipeline and Alerts views), ROI calculator CSV (14 hours saved at $65/hr, $910 default monthly
  estimate) and PLAYBOOK.md. The sample rows are placeholder `Dev Data Record` rows, not live
  Cars.com listings.

## Buyer-intent keyword research

Terms buyers type for this job (checked 15 December 2026 against Cars.com data tooling, Apify Store
listings and n8n community workflows):

| Tracked keyword | Intent | Why it fits |
| --- | --- | --- |
| Cars.com scraper | high | Exact extraction tool query with active Apify competitors |
| Cars.com API alternative | high | Cars.com has no self-service public listings API |
| Cars.com vehicle data | high | Data team query for vehicle listing rows |
| Cars.com Ops Pack | brand | Product name and repeat purchase queries |
| car dealership inventory n8n workflow | high | Automation buyer query matching the 3-node workflow |
| Cars.com listing monitor | high | Job the workflow automates when connected to a live source |
| vehicle listing automation template | medium | Generic template search |
| car price tracking spreadsheet | medium | Spreadsheet buyers who do not want a SaaS platform |
| Notion vehicle inventory template | medium | Notion blueprint search |
| used car market data CSV | medium | Data buyer query for structured vehicle rows |

## Competing listings read on 15 December 2026

| Listing | Price seen | What it sells |
| --- | --- | --- |
| [Cars.com Scraper - Vehicle Data & Deal Finder (benthepythondev)](https://apify.com/benthepythondev/cars-com-scraper) | $2.00 / 1,000 results ($0.0025 per dataset row) | Live Cars.com listing extraction with price, mileage, VIN, deal ratings and flip scores |
| [Cars.com Scraper (datascrapers)](https://apify.com/datascrapers/cars-scraper/pricing) | from $1.00 / 1,000 cars | Search-result URL extraction into price, specs, images and dealer info |
| [Cars.com Scraper (crawloop)](https://apify.com/crawloop/cars-com-scraper) | Apify Actor pricing | URL, make/model/ZIP or VIN extraction with optional new-ad monitor mode |
| [Cars.com Scraper (shahidirfan)](https://apify.com/shahidirfan/cars-com-scraper/api) | from $0.80 / 1,000 results | Vehicle listings with pricing, mileage, dealer details, location and images |
| [CARAPIS Vehicles API](https://pypi.org/project/carapis-api/) | Commercial API client (price not listed on PyPI page) | Python client for 25+ automotive marketplaces including Cars.com |
| [Car Sales AI Agent (william-ekholm)](https://github.com/william-ekholm/car-sales-ai-agent) | Free open-source n8n workflow | Dealership email-to-inventory AI sales assistant, not a Cars.com data ops kit |

The gap this pack owns: the rivals sell live extraction or sales-reply demos, while Cars.com Ops Pack sells
the workflow, sample schema, Notion starter dashboard and ROI layer that runs after extraction. The copy says
that plainly, links to the live Cars.com Scraper on Apify and the agent skill, and never claims to include
scraping credits, proxies or live Cars.com listings.

## Changes applied

- Gumroad title: `Cars.com Ops Pack: Vehicle Data n8n Workflow & Notion Kit`.
- Gumroad subtitle (`custom_summary`): states the 3-node n8n workflow, 400-row sample CSV, Notion dashboard,
  ROI calculator, $59 one-time price and instant ZIP.
- Gumroad description: definition first sentence, itemized deliverables matching the ZIP, who it is for,
  how to connect live Cars.com data, price/VAT/delivery, buyer Q&A blocks, trademark disclaimer and links to
  the owned guide and Cars.com Scraper agent skill.
- Gumroad tags (all under 20 characters): `cars.com`, `cars.com scraper`, `vehicle data`, `car dealership`,
  `n8n workflow`, `notion template`, `csv dataset`, `car price tracking`, `auto inventory`, `b2b ops pack`.
- Owned guide: new page added to the Listingrail /packs/ hub in the 11-pack catalog, with 59-character meta title,
  146-character meta description, eight visible FAQ entries mirrored in FAQPage JSON-LD, `keywords` in
  SoftwareApplication JSON-LD and meta keywords, a related-guides section linking to the Cars.com Scraper on
  Apify, the agent skill and the catalog, plus hub, llms.txt and sitemap updates.

## Open limits

- No live scraping, proxies, API keys or live Cars.com listings are part of this pack; the sample CSV is a
  schema-check sample with placeholder rows and the Notion blueprint is a lightweight starter dashboard.
- The n8n workflow imports inactive with empty node parameters and needs the buyer's HTTP source and Google
  Sheets credentials.
- Gumroad serves no IndexNow key and no verified Search Console property was available for this audit, so
  indexing is left to Gumroad's own discovery and the owned guide links.
