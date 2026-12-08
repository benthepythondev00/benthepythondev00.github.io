# Listing research: Dev and Site Intel MCP server (mcpize)

Date: 2026-12-08
Store: mcpize

The MCPize listing has been live since 2026-12-07. This record covers the store listing text that is live now and the
organic page that carries it outside the store, at https://benthepythondev00.github.io/dev-site-intel/.

## Search terms

Read from the live MCPize marketplace search (`https://mcpize.com/marketplace`, the store's own search box, typed term by
term) on 2026-12-08. MCPize matches the server name and description and orders newest first.

- github: rank before: #1 of 24 (2026-12-07: #1 of 24)
- tech stack: rank before: #1 of 8 (2026-12-07: #1 of 8)
- favicon: rank before: #1 of 1 (2026-12-07: #1 of 1)
- website: rank before: #3 of 24 (2026-12-07: #1 of 24; two newer servers took the first two slots)
- get website tech stack: not found of 24 in the store (that query is answered by the organic page instead)

## Rivals

Opened on the store itself on 2026-12-08, each listing title, first line, tool count and price read from the page:

- [domain-intel](https://mcpize.com/mcp/domain-intel): "Website intelligence for AI agents. Given any URL, returns tech stack (CMS, frameworks, analytics, CDN), hosting provider, security posture, email security, SEO metadata, social profiles, and DNS records"; Free 500 calls, Pro $9.99/10,000; 4 tools; 5 subscribers. Leads with hosting, DNS, WHOIS and SEO depth, and returns the whole enrichment in one call.
- [Website Intelligence MCP](https://mcpize.com/mcp/website-intel-mcp): "Website intelligence for AI agents: enrich companies from their domain, detect a site's tech stack, and find broken links"; Free 100, Starter $9/1,000, Pro $15/3,000; 13 tools. Leads with domain enrichment plus GSC/GA4 helpers.
- [Website Technology Detector: Tech Stack Scanner](https://mcpize.com/mcp/tech-stack-detector-mcp): "Detect what technology any website runs on, CMS, framework, ecommerce, analytics, CDN and hosting, from a single URL"; Free 50, Pro $19/4,000; 2 tools. Leads with a single narrow detector and a cheaper per-call price at volume.
- [GitHub Repository Manager](https://mcpize.com/mcp/github-tracker): "Automate your GitHub workflow with AI. Manage issues, pull requests, projects, workflows, and security alerts"; Free 500, Pro $9/10,000, Team $29/1,000,000; 28 tools. Leads with write access to GitHub, the space we deliberately do not enter.
- [github/github-mcp-server](https://github.com/github/github-mcp-server): the official server, free and open source, 35.1k stars. Leads with complete GitHub coverage, and is the server whose tool-definition weight drives the complaint quoted under Voice below.

## Applied

- Title: Dev and Site Intel: GitHub Activity, Tech Stack & Favicon for Any Website
- Headline: One-call website and GitHub intelligence for coding agents: inspect any website's tech stack with matched header/script/meta evidence and checked_at timestamp, extract its best favicon, and summarize 30-day GitHub repository or org activity in under 2 KB. 5 tools, flat plans (1 tool call = 1 call, no credits).
- Description: leads with the problem (a coding agent needs live stack evidence, a favicon and repo health), then a real 833-byte `site_brief` response, the five tool signatures, the rate-limit guard and the honest limits, then the comparison and the pricing table.
- Page (organic): title "Dev and Site Intel MCP server: tech stack, favicon and GitHub activity in one call", one h1, the recorded response as the hero (switchable between three real recordings), the five tools with their live arguments, install for Claude Code and JSON, plans read from the live listing, a comparison table, the limits, and seven quotable answers.
- Why: the store search rewards the words in the name and description, so `github`, `tech stack`, `favicon` and `website` all sit in the title and the first sentence. No other MCPize server combines a website stack with a favicon and the linked repository's 30-day activity in one compact call, and `favicon` still returns exactly one server: ours.

## Feature baseline

Read on the rivals' store pages and their own sites on 2026-12-08.

- Website tech stack detection from one public URL: baseline (4 of 5 rivals); ours: yes, tested by `test_tech_stack_evidence_confidence_and_limit` and the recorded `site_brief` sample for vercel.com, stripe.com and fastapi.tiangolo.com.
- Free tier for evaluation before any card: baseline (5 of 5 rivals); ours: yes, tested by `e2e/dev-site-intel.spec.ts` (plans in the JSON-LD offer list are Free 0, Pro 9, Business 29) and `test_canonical_plans_match_listing_and_readme`.
- The listing opens with a plain sentence saying what it is and who for: baseline (5 of 5 rivals); ours: yes, checked by `e2e/dev-site-intel.spec.ts` on the page description and h1.
- Per-row evidence behind each detection: differentiator (0 of 5 rivals publish the matched signal); ours: yes, tested by `test_tech_stack_evidence_confidence_and_limit`.
- Favicon and declared icon links as a first-class tool: differentiator (0 of 5 rivals; `favicon` returns 1 server on the store, ours); ours: yes, tested by `test_favicon_extraction_and_ranking`.
- Compact responses with a hard size budget under 2 KB: differentiator (the 13-tool and 28-tool rivals return large payloads); ours: yes, tested by the byte counts in `e2e/dev-site-intel.spec.ts` (833, 911, 840 bytes).
- GitHub 30-day activity for the repository the site links to: differentiator (only the official GitHub server covers GitHub, and it does not read a website); ours: yes, tested by `test_github_cache_10_min_ttl_and_rate_limit_response` and the recorded fastapi sample.

## AI search (GEO/AEO)

- What does the Dev and Site Intel MCP server do?: answered by the page's first paragraph, the `site_brief` tool row, and FAQ answer 1 (one call returns stack with evidence, favicon, 30-day GitHub activity, `checked_at`).
- How much does the Dev and Site Intel MCP server cost?: answered by the plans table and FAQ answer 2 (Free 100 calls a month, Pro $9 for 1,000, Business $29 for 5,000, one tool call equals one call).
- Does it work with Claude Code and Cursor?: answered by the install section and FAQ answer 3 (remote streamable HTTP at `https://dev-site-intel.mcpize.run/mcp` with a bearer MCPize key, plus the `claude mcp add` command).
- How do I find out what a website is built with from a coding agent?: answered by the `get_tech_stack` row and FAQ answer 4, with the vercel.com example naming Mintlify, Next.js and Vercel plus the header each came from.
- Why use this instead of the official GitHub MCP server?: answered by FAQ answer 5 and the comparison table (5 tool definitions and 4,288 bytes against the reported 66+ tools and the 34k to 80k token jump).
- How accurate is the detection, and can it read a private repo?: answered by the limits section and FAQ answers 6 and 7 (visible signals only, high or medium confidence per row, public REST only).

## Distribution ledger

Every row was premise-checked on 2026-12-08 before anything was submitted. Live state, not what a form promised.

| Where | Premise check | State on 2026-12-08 | Who owns the next move |
|---|---|---|---|
| Official MCP Registry | `GET /v0/servers?search=dev-site-intel` returns our record | Live: `io.github.benthepythondev00/dev-site-intel` 1.0.0, `websiteUrl` points at the MCPize listing | Done. Follow-up: repoint `websiteUrl` at the new page |
| Docker MCP Catalog | `gh pr list --repo docker/mcp-registry --author benthepythondev00` shows the PR | Submitted: PR #8415 "Add dev-site-intel remote server", open, Docker team reviews | Docker team. Nothing to ask a human |
| mcp.so | Issue search on `chatmcp/mcpso` | Submitted: issue #9153 open, waiting for the maintainer | Maintainer |
| mcpservers.org | `https://mcpservers.org/sitemap.xml` has 18 locs, none ours | Submitted, not published yet. Their free tier is queue-based | Their queue |
| Glama | Search page for our name returns no record; our GitHub repo is private so their crawl cannot see it | Not listed. Their API needs a key and demands visible attribution; a manual add needs their console login | Engine browser session, not Ben |
| PulseMCP | Ingests the official registry; our registry record is there | Not visible yet (their site answers 403 to bots, so this is read from their index page only) | Their ingest lag |
| awesome-remote-mcp-servers | Their CONTRIBUTING requires a backlink to the contributor's Glama listing | Blocked until Glama lists us | Follows Glama |
| Smithery | Closed since 2026-10-31 per the plan | Skipped | None |
| RapidAPI, API.market, Zyla | All three sell HTTP APIs, not MCP servers | Not eligible for this product, nothing submitted | None |

## Rank after live

- 2026-12-07 (Day 1): github #1 of 24, tech stack #1 of 8, favicon #1 of 1, website #1 of 24.
- 2026-12-08 (Day 2): github #1 of 24, tech stack #1 of 8, favicon #1 of 1, website #3 of 24.
(day 7 and day 30 reads are appended here)
