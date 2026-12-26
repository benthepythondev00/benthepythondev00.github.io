# Launch week: B2B enrichment coverage review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/` (English buyer page; canonical root)
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/{de,es,fr,pt-br,ja,ko}/` (localized responsive buyer pages)
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: after the live HTML buyer path passes (200 responses, reciprocal language links, canonical metadata, visible $129 terms, Partner list 1 sample, localized renders at 390px and 1440px, and tracked Gumroad CTA), record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_5036ee0c8b1b42e2`, `product_id=prd_5036ee0c8b1b42e2`, `url=https://benthepythondev00.github.io/i18n-b2b-lead-enrichment-ops-pack/`, `checkout_url=https://benthepythondev.gumroad.com/l/rdpjif`.

## Day 2-3
- Engine job: verify all seven localized HTML buyer pages, landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $129 price, 1000 synthetic observations and 10% threshold wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged unless the stale English guide page at https://listingrail.com/packs/b2b-data-ops-enrichment/ is updated in a separate UI job.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual complete-account change review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/b2b-lead-enrichment-ops-pack/listing-research.md` and append day-7 ranks.
- Engine job: after PR #231 merges and the OSS B2B lead enrichment starter repo becomes public, consider adding its free starter link in a separate copy update if Ben approves.
- Engine job: keep the seven localized HTML buyer pages checked at 390px and 1440px after shared site changes; the stale English Listingrail guide and the separate Gumroad drafts stay in their own jobs.

## Measure
- Localized buyer path live: 7 HTML buyer pages plus 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $129 price fixed
