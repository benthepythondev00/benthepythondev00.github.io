# Listing research and SEO/AEO audit: Casa.it Ops Pack

Store: Gumroad, https://benthepythondev.gumroad.com/l/eueaqv, $99 one time, 0 sales on 15 December 2026.
Owned buyer guide: https://listingrail.com/packs/casa-it-ops/.
Registry: `config/casa-it-ops-pack.json` holds the tracked keywords and audit result.

## Current listing state measured 15 December 2026

- Product id `W51DAOJZlr8NkSlaFauFPw==`, published, USD 99, one attached file `casa-it-ops-pack.zip` (7,340 bytes).
- Name was `Casa.it Ops Pack`; `custom_summary` was empty; tags were 6 generic terms
  (`n8n workflow`, `csv dataset`, `automation kit`, `data template`, `b2b ops pack`, `proptech real`).
- Description had no FAQ, no links to the owned guide, the Casa.it guide or the live data source, and still carried
  the old `verified in code` line.
- Live listing audit: HTTP 200, no noindex or X-Robots-Tag, self canonical, `/l/` allowed by robots.txt, present in
  Gumroad's 2026/12 product sitemap (`sitemap5.xml.gz`), 1,621 characters of server-rendered text, 1 link from the
  seller profile.
- Owned guide audit: HTTP 200, index,follow, self canonical, one JSON-LD graph with BreadcrumbList,
  SoftwareApplication and FAQPage. Title was 61 characters and meta description 163 characters, both above the
  60/160 display heuristics; SoftwareApplication did not expose keywords.

## Buyer-intent keyword research

Terms buyers type for this job (based on live store search and competing listings checked 15 December 2026):

| Tracked keyword | Intent | Why it fits |
| --- | --- | --- |
| Casa.it n8n workflow | high | Exact workflow format buyers search for |
| Casa.it Ops Pack | brand | Product name and repeat purchase queries |
| Casa.it property listing monitor | high | The job the workflow automates |
| Casa.it Notion template | high | Notion pipeline blueprint is a core deliverable |
| Casa.it API alternative | high | Casa.it has no public listings API |
| Italy real estate automation | medium | Broader category query |
| Italian proptech ops pack | medium | Category plus buyer audience |
| real estate n8n workflow template | medium | Generic template search |
| Casa.it scraper integration | high | Pairs the kit with a live Casa.it scraper |
| Immobiliare.it Idealista workflow | medium | Adjacent Italian portals the schema supports |

## Competing listings read on 15 December 2026

| Listing | Price seen | What it sells |
| --- | --- | --- |
| [Casa.it Scraper — Italy Real Estate (benthepythondev)](https://apify.com/benthepythondev/casa-it-scraper) | Pay-per-event, from $5/1k free tier | Live Casa.it listing extraction, schema and MCP access |
| [Casa.it Scraper (epicscrapers)](https://apify.com/epicscrapers/casa-it-scraper/api/openapi) | Apify Actor pricing | Listings, €/m², GPS, agency phones and price-drop monitoring |
| [Casa.it Scraper (misterkhan)](https://apify.com/misterkhan/casa-it-scraper/pricing) | $0.75 / 1k results | Casa.it listings across Milan, Rome and Verona |
| [Casa.it Scraper (bovi)](https://apify.com/bovi/casa-properties-scraper/api/python) | $1.16 / 1k results | Casa.it listings from search-result URLs |
| [Casa.it Scraper (logiover)](https://apify.com/logiover/casa-it-scraper-italy-real-estate/api/mcp) | $3.50 / 1k results | Casa.it listings without an API key or browser |
| [Casa.it Scraper (skebby)](https://apify.com/skebby/casa-it-scraper/api/mcp) | $2 / 1k results | Casa.it search URLs, polygons, zones and micro-zones |
| [European Real Estate Aggregator (delightful_unicorn)](https://apify.com/delightful_unicorn/european-real-estate-aggregator/api) | $3.50 / 1k results | Idealista and Immobiliare.it listings plus market analytics |
| [Immobiliare.it Scraper (s_actors)](https://apify.com/s_actors/immobiliare-scraper/pricing) | $0.47 / 1k listings | Italian Immobiliare.it listings and price drops |
| [Automate commercial real estate monitoring (n8n community template)](https://n8n.io/workflows/11927-automate-commercial-real-estate-monitoring-with-scrapegraphai-notion-and-mailchimp/) | free community template | ScrapeGraphAI, Notion and Mailchimp monitoring workflow |

The gap this pack owns: the rivals sell live scraping, while Casa.it Ops Pack sells the n8n plus Notion operations
layer that sits after extraction. The copy now says that plainly, links to the live scraper and feed options, and
never claims to include scraping credits or live listings.

## Changes applied

- Gumroad title: `Casa.it Ops Pack: Italy Real Estate n8n & Notion Kit`.
- Gumroad subtitle (`custom_summary`): states the 3-node workflow, 600-row sample CSV, Notion blueprint, ROI
  calculator, $99 one-time price and instant ZIP.
- Gumroad description: definition first sentence, itemized deliverables, who it is for, how to connect live data,
  price/VAT/delivery, six buyer Q&A blocks and links to the owned guide and Casa.it API alternative guide.
- Gumroad tags: `casa.it`, `italy real estate`, `real estate automation`, `n8n workflow`, `notion template`,
  `proptech`, `property listings`, `real estate data`, `italian proptech`, `csv dataset`.
- Owned guide: 59-character meta title, 159-character meta description, seven visible FAQ entries mirrored in
  FAQPage JSON-LD, `keywords` in SoftwareApplication JSON-LD and meta keywords, and a related-guides section linking
  to the Casa.it API alternative guide, the Apify Casa.it Scraper, Listingrail feeds and the packs hub.
- The Casa.it API alternative guide now links to the owned pack guide and the Gumroad listing.

## Open limits

- No live scraping credits, proxies or live Casa.it listings are part of this pack; the sample CSV is a schema test.
- Gumroad serves no IndexNow key and has no verified Search Console property, so indexing is left to Gumroad's own
  sitemap and profile links.
