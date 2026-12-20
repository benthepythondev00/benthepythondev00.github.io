# Launch week: E-commerce return cost review for n8n (manual kit) localization (Gumroad)

Date: 2026-12-20

## Day 1
- Engine job: merge the site repo PR, let GitHub Pages deploy, and verify every committed localization URL returns HTTP 200:
  - `https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/README.md`
  - `https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/{en,de,es,fr,pt-br,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/llms/{en,de,es,fr,pt-br,ja,ko}.txt`
  - `https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/store-listings/{en,de,es,fr,pt-BR,ja,ko}.md`
  - `https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/jsonld/{en,de,es,fr,pt-br,ja,ko}.json`
- Engine job: verify the Skills.sh listing `https://www.skills.sh/benthepythondev00/benthepythondev00.github.io/ecom-returns-margin-recovery` and the live starter `https://benthepythondev00.github.io/oss-ecom-returns-margin-recovery-pack/llms.txt` still return HTTP 200, then record the verified localization route with the job-scoped `/record_route` callback for `channel=localization`, `source=factory_bundles`, `slug=prd_323e268adfaa444d`, `product_id=prd_323e268adfaa444d`, `url=https://benthepythondev00.github.io/i18n-ecom-returns-margin-recovery-pack/landing/en.md`, `checkout_url=https://benthepythondev.gumroad.com/l/cphqkz`.

## Day 2-3
- Engine job: verify all six localized landing docs, store listing drafts, LLM references and JSON-LD files still return HTTP 200 and keep the $69 price, 600 synthetic observations and Canvas bag SKU 1 wording.
- Engine job: audit the live Gumroad listing against the same facts (title, summary, description, tags) and leave the English listing unchanged unless a separate listing-text job is approved.
- Draft for Ben (do not auto-post): one short n8n community or GitHub Discussion note introducing the manual return cost change-review kit and linking the Gumroad listing, with no live-data or savings claims.

## Day 4-7
- Engine job: re-check the six tracked Gumroad Discover terms from `docs/packs/ecom-returns-margin-recovery-pack/listing-research.md` and append day-7 ranks.
- Engine job: after merge verify `skills.sh.json` exposes the ecom-returns-margin-recovery skill from the repository root and the Context7 submission is still tracked on its API key need; no HTML or visual UI work is part of this PR.
- Draft for Ben (do not auto-post): one short post for the free MIT returnops CLI linking the GitHub folder and the Gumroad pack, with no invented testimonials or revenue claims.

## Measure
- Localized URLs live: 31 generated localization files including README returning HTTP 200 by Day 1
- Route proof: `/record_route` returns `ok: true` and `recorded: true` by Day 1
- Skills.sh listing: HTTP 200 and `skills.sh.json` root install works by Day 1
- Discover visibility: at least 1 of 6 tracked terms shows the listing by Day 30 with no paid spend
- Checkout referrals: at least 10 visits with `utm_source=i18n_listing` by Day 30
- Paid conversions: review after Day 30; keep the $69 price fixed
