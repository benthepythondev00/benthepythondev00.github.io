# Launch week: Dev and Site Intel MCP server (mcpize)

Date: 2026-12-08

The listing has been live since 2026-12-07. This week is the organic kickoff: the page is now the surface that answers a
buyer's question outside the store, and the directories that were filed last week are read back rather than re-filed.

## Day 1

- Engine job (this one): publish the organic page at `https://benthepythondev00.github.io/dev-site-intel/` with the
  recorded `site_brief` response as the hero, the five tools, install commands, the live plans, the comparison and the
  limits. Ships with `llms.txt`, a recorded `sample-site-brief.json` and a 1200x630 card.
- Engine job: read the store's own search for `github`, `tech stack`, `favicon` and `website` and write the Day 2 ranks
  into `docs/listing-research.md` (#1, #1, #1, #3 today).
- No ad spend on this page. The offer is $9 a month with a free tier, so a $2+ click has no payback; the page exists for
  search and for AI answers.

## Day 2-3

- Engine job: repoint `websiteUrl` in the product's `server.json` from the MCPize listing to the new page, so the
  registry, Glama and PulseMCP carry a link that explains the product instead of a store card. The registry is the input
  for both aggregators.
- Engine job, browser lane: submit to Glama with the engine's saved session, then add the awesome-remote-mcp-servers
  entry their CONTRIBUTING asks for (a Glama backlink) once that listing exists.
- Draft for Ben, no send: one reply in the GitHub issue thread that started the context-bloat discussion
  (github/github-mcp-server#1286), naming the measured 4,288-byte alternative only if he wants it. The plan's
  `outreachDrafts` hold the text; nothing goes out on its own.

## Day 4-7

- Engine job: add the page to `sitemap.xml` and the root `llms.txt` once PR #93 and PR #98 (which own both files) merge.
  Until then the page carries its own `llms.txt` and is reachable from the site's hubs.
- Engine job: read the Google Search Console coverage for `/dev-site-intel/` after it is submitted, and the store ranks
  again on day 7.
- Drafts for Ben, only if he asks: a short post aimed at people who ask an assistant "what is this site built with",
  pointing at the free tier rather than the paid plan.

## Measure

- Indexed: `/dev-site-intel/` answers 200 and appears in Search Console within 7 days of the sitemap entry.
- Store rank: keep #1 for `github`, `tech stack` and `favicon` on day 7; recover top 3 for `website`.
- Free tier: 10+ distinct API keys on the free plan by day 7 (the 30-day test gate in the plan is 50+ installs or 1 paid
  subscriber).
- Paid: 1 paid subscriber by day 30, which is the pass line in the venture plan. Zero outside calls by day 30 freezes
  edits and parks the listing, it does not delete it.
