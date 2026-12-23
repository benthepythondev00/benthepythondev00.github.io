# MedFeed verification record

Checked 2026-12-23. This is prelaunch evidence. No live MedFeed hostname, subscription, charge or ad launch was created.

## Real data and billing

- The [supplied API example](https://data.cms.gov/data-api/v1/dataset/5ebc6246-1861-4d9f-92b4-33c69b315d64/data?size=2) returned ACO contact data. The [CMS catalog](https://data.cms.gov/data.json) identified the [provider table](https://data.cms.gov/data-api/v1/dataset/8889d81e-2ee7-448f-8713-f071038289b5/data?size=2). Its API and the bulk CSV both returned the required columns.
- Filtered 25 Austin rows, retrieved 25 active NPPES profiles by provider number and joined the [November LEIE replacement](https://oig.hhs.gov/exclusions/leie-database-supplement-downloads/). The 84,316-row file had 9,116 nonzero NPIs. Independently fetched NPI 1003019092 matched every stored field, including 2,525 services, 734 beneficiaries and $212,597.27. See [the retained sample](../austin.json).
- Parsed all 30,832 records of the [December 14 to 20 V2 weekly ZIP](https://download.cms.gov/nppes/NPPES_Data_Dissemination_121426_122026_Weekly_V2.zip). The national rebuild requires the production storage and I/O budget. It was not run on this shared test host.
- A single explicitly labeled QA checkout returned HTTP 200 on checkout.stripe.com. Stripe line-item retrieval confirmed MedFeed Starter, 14,900 USD cents per month and “US provider records, Medicare utilization and OIG review flags”. Immediately expired with HTTP 200. No card input or payment. The probe used the application argument builder directly, so no pending customer row existed. Stripe has a cancellation-enabled customer portal. No destination for this hostname was active.
- Resend returned HTTP 200 with a message ID to its [delivery simulator](https://resend.com/docs/dashboard/emails/send-test-emails) from downloads@listingrail.com. No customer was contacted. The key is send-only. No claim of live receipt delivery.
- A 390 px checkout and a 1440 px checkout are saved in [screens](screens). [Desktop home](../static/preview.png) and [mobile home](screens/first-visit-390.png) show the same price and source data. The browser test caught a form-origin issue in an earlier build. Using strict-origin preserves same-site POST verification without disclosing query strings.
- The direct page_checks.py script, using a temporary environment because the local launcher had no configured runtime, reported zero findings from 47 checks each on the home, sample and method pages. This was an offline markup check. The engine's capture script returned HTTP 200. The application serves its derived verification file and sitemap. Search positions and the live pre-ad gate await deployment.

## Tests

- Product tests cover source parsing, incomplete import rollback, full sampled row comparison, spreadsheet safety, exact and name-only flags, monthly boundaries, renewal, cancellation, signed callbacks, quota enforcement, key access, duplicate sends, upstream errors and acquisition fields.
- The repository check ran 1,467 tests with two skips. The additional pytest command reported 1,569 passes, 2 skips and 13 failures. A pristine clone of base 32bdb944 reproduced the identical 13 test identifiers. Three failures come from the packs release assumptions, ten from dependent discovery checks after the generator rewrites packs/llms.txt and packs/sitemap-packs.xml. Neither file belongs to this change. PR 196 lists overlapping pack generator ownership.
- The engine crawler is byte-identical to its source and runs within medfeed/e2e. The root route list remains with PR 113. Each serial run uses an isolated database, ephemeral port and Gunicorn. Local billing uses test doubles. The separate Stripe redirect probe stopped before payment.

## Competitor screenshots and skills

Playwright captured the following pages at a 1440 × 900 viewport on December 23, 2026. Images were visually reviewed before UI code and kept out of the public app. They are referenced by capture name and live source.

- [definitive.png](https://www.definitivehc.com/pricing)
- [veeva.png](https://www.veeva.com/products/opendata-us/)
- [iqvia.png](https://www.iqvia.com/locations/united-states/solutions/life-sciences/information-solutions/onekey-reference-data)
- [alpha.png](https://www.alphasophia.com/pricing)
- [care.png](https://www.careprecise.com/)

The quote form on Definitive Healthcare occupies much of the first screen. IQVIA pairs an image with its offer. Veeva shows the actual product. We used the space to show an actual Austin record, with its own registry and exclusion dates. At 390 px the lookup, sample link and checkout action precede that record. Annual billing has an explicit period toggle, and the fields and warnings stay readable without hover.

- `/home/paseo/.codex/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/impeccable/SKILL.md`
- `/home/paseo/.claude/skills/design-taste-frontend/SKILL.md`
- `/home/paseo/.claude/skills/design-anti-slop/SKILL.md`
- `/home/paseo/.claude/skills/frontend-design/SKILL.md`
- `/home/paseo/.claude/skills/ui-ux-pro-max/SKILL.md`
- `/home/paseo/.claude/skills/redesign-existing-projects/SKILL.md`
- `/home/paseo/.claude/skills/seo-geo/SKILL.md`
- `/home/paseo/.claude/skills/seo-agentic/SKILL.md`
- `/home/paseo/.claude/skills/seo-schema/SKILL.md`
- `/home/paseo/.claude/skills/seo-content/SKILL.md`
- `/home/paseo/.claude/skills/seo-programmatic/SKILL.md`
- `/home/paseo/.claude/skills/seo-cluster/SKILL.md`
- `/home/paseo/.claude/skills/seo-competitor-pages/SKILL.md`
- `/home/paseo/.claude/skills/seo-page/SKILL.md`
- `/home/paseo/.claude/skills/seo-images/SKILL.md`
- [anti-ai-slop-writing/SKILL.md](https://github.com/jalaalrd/anti-ai-slop-writing/blob/main/skills/anti-ai-slop-writing/SKILL.md) was read from its upstream source because no installed copy was found.

Applied rules include visible focus, meaningful labels, real data in the first viewport, server-rendered answers, source attribution and comparable, dated facts. The sample uses Dataset markup. The home FAQ mirrors its visible questions. There are no invented ratings or promises of search placement. Each indexed page has a separate purpose, a self-canonical URL and internal links. The lookup and payment variations are excluded from indexing. Allow crawlers, expose the source guide and keep the above-fold mark sized and eager. No programmatic state or comparison variants without unique evidence.

## References used

- [Stripe subscription webhooks](https://docs.stripe.com/billing/subscriptions/webhooks), [Checkout Sessions](https://docs.stripe.com/api/checkout/sessions/create) and [Resend idempotency](https://resend.com/docs/dashboard/emails/idempotency-keys).
- [GitHub Pages restrictions](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits) exclude commercial SaaS hosting. Only the dedicated runtime serves the application.
- Applied mem_b0822e77bd0d4fbe and mem_1592a69ebe944a75 to live-state checks, mem_30dff9306dcd4cd2 to host selection, mem_72db6aca4b7d4cfe and mem_c64d16bca31f4fab to exact IndexNow responses, mem_cce4d15e7b844eb3 to V2 inputs and mem_e3b2cf54d6324123 to credential handling.

## Webhook isolation review

The shared-account gate requested stricter checkout identification. Checkout events now require explicit MedFeed metadata and an existing local session with the same campaign session and plan before any Stripe subscription retrieval. Recurring events also require a known subscription. Regression coverage includes missing, null, empty and other-product metadata, a mismatched client reference, an unknown order, a wrong plan and foreign renewal and cancellation events. The engine's own isolation check returned no findings on the revision.
