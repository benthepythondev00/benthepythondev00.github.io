# Listing research: Expired Domains Ops Pack (Gumroad)

Date: 2026-12-20
Store: Gumroad
Listing: https://benthepythondev.gumroad.com/l/yvjml ($59 one-time)
Localized drafts: `i18n-expired-domains-ops-pack/store-listings.json` and `i18n-expired-domains-ops-pack/store-listings/<locale>.md` (de, es, fr, pt-BR, ja, ko).

## Search terms

Totals read from `https://gumroad.com/discover?query=<term>` on 2026-12-20; our listing did not appear in the returned results for any term (36 results per page, except `expired domains`, which returned all 30 results).

- expired domains: rank before: not found of 30
- domain drops: rank before: not found of 104
- domain portfolio: rank before: not found of 168
- n8n template: rank before: not found of 996
- n8n workflow: rank before: not found of 1971
- seo ops: rank before: not found of 29

## Rivals

Opened live on 2026-12-20:

- [Domaining Playbook - The Ultimate Guide To Make Money From Selling Domain Names](https://dnplaybook.gumroad.com/l/qigobk): $49.99; 0 ratings; leads with an e-book on finding, buying and selling domains (including expired and closeout domains), not a workflow or CSV review tool.
- [Daily Expired Domain Auction Newsletter & More...](https://domainsmoke.gumroad.com/l/premium-access): $9+ a month; 1 rating, 5.0 average; leads with a daily newsletter listing expired-domain auctions and GoDaddy closeout domains.
- [Domain Resurrection: SEO Course](https://charlesfloate.gumroad.com/l/domain-resurrection): $19; 7 ratings, 4.6 average; leads with an SEO domaining course and live example site build, and the description itself starts `[THIS PRODUCT IS REDUCED AS THE INFORMATION IS 6-12+ MONTHS OLD]`.
- [Domain Flipping, Easy As Pancakes](https://darryllopes.gumroad.com/l/domainflip): $25; 32 ratings, 4.8 average, 360 sales; leads with a domain-flipping method and a `$2,228.35` in four months story; names expired auctions as one acquisition path.
- [Mrkehel domains](https://mrkehel.gumroad.com/l/PJtSK): $5+ a month; 139 ratings, 4.8 average, 105 sales; leads with 600 handpicked domain recommendations published twice weekly and says "No automated tools and no random generators."
- [Workflow Blueprints: The 25](https://hoxy.gumroad.com/l/workflow-blueprints-25): $59; 1 rating, 5.0 average; leads with 25 ready-to-import automations across n8n, Make and Zapier, without domain-specific triage rules or expected outputs.

Voice quotes read from Gumroad review JSON on 2026-12-20:

- MrKehel: "Good service" (https://mrkehel.gumroad.com/l/PJtSK)
- Darryl Lopes: "Thanks for your guidance" (https://darryllopes.gumroad.com/l/domainflip)
- HOXY: "Great !!   Ty" (https://hoxy.gumroad.com/l/workflow-blueprints-25)

## Applied

- Title: localized product titles for the live $59 listing, for example German `Expired Domains Ops Pack: Offline-n8n-Trennung von Domain-Ablauf und Statuswechsel`, Spanish `Expired Domains Ops Pack: separación offline de vencimiento y estado de dominios en n8n`, French `Expired Domains Ops Pack : tri hors ligne des échéances et changements de statut de domaines dans n8n`, Brazilian Portuguese `Expired Domains Ops Pack: triagem offline de vencimento e status de domínios no n8n`, Japanese and Korean equivalents.
- Headline: localized subtitles for the offline n8n domain candidate triage kit at 59 USD one-time, with a 3-node workflow, 400 synthetic rows, 3 verified reference results, a Notion blueprint and a spreadsheet calculator.
- Description: rebuilt from the live Gumroad product JSON read on 2026-12-20 and the delivered V2 ZIP (`V2-expired-domains-ops-pack.zip`, 5,142 bytes, SHA-256 `eede5c135fb8920b218645293a33962b9053c7ad034ef43e5485388d4b88ef24`): offline n8n triage that splits `upcoming_expiry`, `status_changed` and `past_expiry_status_unconfirmed` without equating expiry dates to registration availability; 400 synthetic rows across 300 unique domains, 3 expected output items (`alpha.example` upcoming_expiry at 6 days, `beta.example` status_changed at -9 days, `gamma.example` past_expiry_status_unconfirmed at -18 days), `available_confirmed: false` on every item, V2 ZIP first with the original archive retained for reference, no WHOIS/RDAP query tool or registrar purchase integration, no live data, and the AI-assistance disclosure. Localized into de, es, fr, pt-BR, ja and ko with localized meta titles, meta descriptions, tags, CTA labels and buyer Q&A.
- Why: the live Gumroad listing sells the V2 Domain Release (updated 2026-12-20T17:18:03Z) while the older packs guide and staged n8n price-change workflow describe the earlier archive retained only for reference, and the repository has no localized landing copy, metadata or store listing drafts for this pack yet. The drafts follow the live Gumroad facts and delivered V2 ZIP, link the 59 USD checkout with per-locale `utm_content`, and keep the retired price-change wording out of every locale.

## Feature baseline

Read on the live pages and manifests on 2026-12-20; our checks are in `tests/test_expired_domains_ops_i18n.py` and `scripts/build_expired_domains_ops_i18n.py --check`.

- Digital download through Gumroad with an explicit one-time price: baseline (6 of 6 rivals); ours: yes, the live $59 listing returns HTTP 200 and its product JSON lists two ZIP attachments totaling 11,143 bytes (V2 ZIP 5,142 bytes and original archive 6,001 bytes), tested by `test_live_listing_facts_in_readme_and_bundle`.
- Importable n8n workflow or automation templates: baseline (1 of 6 rivals: HOXY ships ready-to-import automations across n8n, Make and Zapier); ours: yes, inactive 3-node workflow `expired-domains-ops-pack_workflow_v2.json` with no credential fields, tested by `test_workflow_facts_and_expected_results`.
- Domain buying, selling or curation guidance: baseline (5 of 6 domain rivals: Domaining Playbook, Domain Resurrection, Domain Flipping, Daily Expired Domain Auction Newsletter, Mrkehel domains); ours: missing deliberately, the pack is an offline CSV triage workflow for authorized snapshot exports rather than investment advice or curated domain lists.
- Live or curated domain data: baseline (3 of 6 rivals: Daily Expired Domain Auction Newsletter, Mrkehel domains, Domain Flipping references expired auctions); ours: missing deliberately, all sample domains and dates are synthetic and no live feed, scraper or WHOIS/RDAP lookup is included.
- Recurring subscription or weekly list: baseline (2 of 6 rivals: Daily Expired Domain Auction Newsletter and Mrkehel domains); ours: missing deliberately, one-time payment with no subscription, as stated in `honest_limits` and tested by `test_localized_copy_keeps_v2_facts_and_limits`.
- Domain expiry and status split into `upcoming_expiry`, `status_changed`, `past_expiry_status_unconfirmed` with `available_confirmed: false`: differentiator (0 of 6 rivals); ours: yes, verified in the delivered V2 workflow on the 5-row built-in sample (3 results) and the 400-row sample (100/99/101 across 300 unique domains), tested by `test_workflow_facts_and_expected_results`.
- 400-row synthetic CSV with 3 verified reference results in an expected output JSON: differentiator (0 of 6 rivals); ours: yes, `expired-domains-ops-pack_sample_400.csv` and `expired-domains-ops-pack_expected_output.json` read from the live V2 ZIP, tested by `test_workflow_facts_and_expected_results`.
- Spreadsheet calculator with resolving hours-saved and net-savings formulas: differentiator (0 of 6 rivals); ours: yes, `expired-domains-ops-pack_calculator.csv` with `=C2*C4/60` and `=C6*C3-C5` resolving to 0 hours and $0 at defaults and 10 hours and $600 net at 600 records, $65/hour, 1 minute saved and $50 monthly cost, tested by `test_calculator_formulas`.
- Notion workspace blueprint: differentiator (0 of 6 rivals mention Notion); ours: yes, `NOTION_TEMPLATE.md` with 3 review views, tested by `test_workflow_facts_and_expected_results`.
- Localized store metadata, landing copy, JSON-LD, hreflang and LLM references in six languages: differentiator (0 of 6 rivals ship localized metadata or an hreflang set); ours: yes, generated by `scripts/build_expired_domains_ops_i18n.py` and tested by `test_localized_copy_keeps_v2_facts_and_limits`.

## AI search (GEO/AEO)

- What is the Expired Domains Ops Pack?: answered by the localized product title, subtitle, summary and meta description in `store-listings.json` and each `landing/<locale>.md`.
- What does the V2 workflow split domains into?: answered by `what.p1` in every locale: `upcoming_expiry` for expiries within 30 days with no status change, `status_changed` for a status change between snapshots, `past_expiry_status_unconfirmed` for a past expiry date with no confirmed status change, and `monitored_unchanged` when none applies.
- What is in the $59 V2 download?: answered by the six-item `whats_inside` list: inactive 3-node n8n workflow, 400-row synthetic CSV, expected output JSON with 3 results, Notion blueprint, spreadsheet calculator, setup playbook and V2 ZIP.
- Does an expiry date mean the domain is available to register?: answered by `hero_notes`, `honest_limits` and the buyer FAQ: no; every result keeps `available_confirmed: false`, and no WHOIS/RDAP query tool or registrar purchase integration is included.
- How do I run the built-in sample without credentials?: answered by `steps` and the buyer FAQ: open the V2 ZIP, import `expired-domains-ops-pack_workflow_v2.json` into n8n, leave it inactive, run `Sample domain registry snapshots` then `Split upcoming expiry vs status changes`, and compare the 3 results with `expired-domains-ops-pack_expected_output.json`.
- How much does it cost and where do I buy it?: answered by `price_display`, `meta_title`, `meta_description` and the per-locale Gumroad checkout URL with `utm_content=<locale>`.

## Rank after live

(day 7 and day 30 reads are appended here by the engine)
