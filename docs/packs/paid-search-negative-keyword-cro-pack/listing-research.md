# Listing research and SEO/AEO audit: Paid Search Negative-Keyword & CRO Pack

Store: Gumroad, https://benthepythondev.gumroad.com/l/bdogoth, $69 one time, 0 sales on 15 December 2026.
Owned buyer guide: https://listingrail.com/packs/paid-search-negative-keyword-cro-pack/.
Registry: `config/paid-search-negative-keyword-cro-pack.json` holds the tracked keywords, Gumroad tags and audit result.

## Current listing state measured 15 December 2026

- Product id `wTeGPtt74dBPLR2NwXf1ug==`, published, USD 69, one attached file
  `paid-search-neg-keyword-cro-pack.zip` (8,807 bytes, 8.6 KB).
- Name was `Paid Search Negative-Keyword & CRO Pack`; `custom_summary` was empty; tags were 6 generic terms
  (`performance`, `n8n workflow`, `csv dataset`, `automation kit`, `data template`, `b2b ops pack`).
- Description had no FAQ, no links to an owned guide or official negative-keyword references, and carried an old
  `Designed by us with the help of AI tools and verified in code` line.
- Live listing audit (`scripts/audit_store_listing.py`): HTTP 200 for standard, Googlebot, OAI-SearchBot,
  PerplexityBot and Claude-SearchBot user agents, no noindex or X-Robots-Tag, self canonical, `/l/` allowed by
  robots.txt, present in Gumroad's 2026/12 product sitemap (`sitemap6.xml.gz`), 1,772 characters of
  server-rendered text, one link from the seller profile.
- Delivered ZIP contents verified: 3-node n8n workflow JSON (Schedule Trigger, Fetch Data HTTP Request, Upsert
  Sheet Google Sheets; ships inactive with empty node parameters), 700-row 5-column sample CSV, NOTION_TEMPLATE.md
  (one Master Dashboard with Table, Pipeline and Alerts views), ROI calculator CSV (700 monthly records, $65/hr,
  14 hours saved per month, $910 default monthly estimate) and PLAYBOOK.md. The sample rows are placeholder
  `Performance Marketing Record N` rows, not live Google Ads search terms.

## Buyer-intent keyword research

Terms buyers type for this job (checked 15 December 2026 against Google Ads help and script docs, n8n community
workflows, and PPC tool pricing pages):

| Tracked keyword | Intent | Why it fits |
| --- | --- | --- |
| negative keyword list template | high | The core deliverable and phrase used by Google Ads help and PPC guides |
| Google Ads negative keyword spreadsheet | high | Spreadsheet buyer query matching the Google Sheets workflow output |
| n8n Google Ads workflow | high | Automation buyer query matching the 3-node n8n template |
| Google Ads negative keyword automation | high | Job the workflow automates when connected to a search-term source |
| PPC audit checklist template | medium | Audit and operations tracking intent |
| landing page CRO checklist template | medium | CRO side of the product name and Notion tracker |
| negative keyword management Google Ads | high | Category query for tools and processes that manage exclusions |
| search term report negative keywords | high | Exact Google Ads report workflow buyers search for |
| paid search negative keyword tool | medium | Tool-seeking buyer comparing hosted PPC suites |
| n8n PPC reporting workflow | medium | n8n searchers who want a repeatable reporting and alerting template |

## Competing listings read on 15 December 2026

| Listing | Price seen | What it sells |
| --- | --- | --- |
| [Optmyzr pricing](https://www.optmyzr.com/pricing/) | From $209/mo | Hosted PPC toolkit (keyword, search query and budget optimizations; up to 25 accounts) |
| [Opteo pricing](https://www.opteo.com/pricing/) | $129-$499/mo | Hosted Google Ads optimization: Basic $129/mo (10 accounts), Professional $249/mo (25 accounts), Agency $499/mo |
| [Negator](https://negator.io/) | Free; $50-$250/mo | AI Google Ads term classifier: free tier 100 one-time credits, Starter $50/mo (10,000 credits), Professional $250/mo (60,000 credits) |
| [n8n template #15385](https://n8n.io/workflows/15385-analyze-google-ads-search-terms-and-get-negative-keyword-suggestions-with-openai-gpt-54-mini/) | Free template | Analyze Google Ads search terms and get negative keyword suggestions with an LLM; buyer supplies Google Ads API, OpenAI key and Sheets |
| [n8n template #14449](https://n8n.io/workflows/14449-analyze-google-ads-search-terms-with-ai-and-send-wastage-alerts/) | Free template | Analyze Google Ads search terms with AI and send wastage alerts; buyer supplies API and notification credentials |
| [Google Ads Scripts Common Negative List](https://developers.google.com/google-ads/scripts/docs/solutions/common-negative-list) | Free script | Syncs a shared negative keyword list from a Google Spreadsheet; Google Ads only |
| [Google Ads Help: About negative keywords](https://support.google.com/google-ads/answer/2453972) | Free docs | Official reference for negative keyword match types and shared lists |

The gap this pack owns: the rivals are recurring PPC suites at $129-$209+/mo or free n8n/Google Ads scripts that
leave the spreadsheet schema, Notion tracker, ROI calculator and setup playbook to the buyer. This pack sells the
one-time operations layer (3-node n8n workflow template, 700-row sample schema, Notion starter dashboard, ROI
calculator and playbook) at $69. The copy states plainly that the workflow ships with empty node parameters and
that the sample CSV is not live Google Ads data.

## Changes applied

- Gumroad title: `Paid Search Negative-Keyword & CRO Pack: n8n Workflow & Notion`.
- Gumroad subtitle (`custom_summary`): states the 3-node n8n workflow, 700-row sample CSV, Notion dashboard,
  ROI calculator, $69 one-time price and instant ZIP.
- Gumroad description: definition first sentence, itemized deliverables matching the ZIP, who it is for, how to
  connect a live Google Ads search-term export, price/VAT/delivery, buyer Q&A blocks, trademark disclaimer and
  links to the owned guide and official Google Ads negative-keyword references.
- Gumroad tags (all under 20 characters): `negative keyword`, `paid search`, `google ads`, `ppc automation`,
  `n8n workflow`, `notion template`, `cro checklist`, `ppc audit`, `csv dataset`, `b2b ops pack`.
- Owned guide: new page added to the Listingrail /packs/ hub as the 13th pack, with a 59-character meta title,
  155-character meta description, eight visible FAQ entries mirrored in FAQPage JSON-LD, `keywords` in
  SoftwareApplication JSON-LD, resource links to Google Ads docs and n8n community templates, plus hub,
  llms.txt and sitemap updates.
- Internal links: the guide page is linked from the ecom pack page footer and the n8n Craigslist template footer,
  and from the /packs/ hub and related packs section.

## Open limits

- No Google Ads API token, negative-keyword auto-apply or hosted PPC platform is part of this pack; the workflow
  imports inactive with empty node parameters and the sample CSV is a schema-check sample with placeholder rows.
- The Notion blueprint is a lightweight starter dashboard, not a multi-database PPC CRM.
- Gumroad serves no IndexNow key and no verified Search Console property was available for this audit, so
  indexing is left to Gumroad's own sitemap and profile links plus the owned guide.
