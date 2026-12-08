# Launch week: Cellwork debt funnel and three $0+ starters (Gumroad)

Date: 2026-12-08

Organic only. No fake or incentivised reviews, no automated posting, no paid spend. Outbound posts below are
drafts for Ben, not things an engine job sends.

## Day 1

- Engine job: apply the two listing rewrites and create the three $0+ starters, read back name, price, files,
  cover and tags from the API (`scripts/apply_gumroad_funnel.py --execute`), then open each live URL and check
  the price, the file list and the cover render.
- Engine job: confirm each starter's receipt carries the day-0 note (Gumroad emails the receipt itself, so
  this is the only step that always sends).
- Engine job: audit each live listing for indexability with `scripts/audit_store_listing.py` (noindex,
  canonical, robots, sitemap, server-rendered body) and report what the host blocks.
- Draft for Ben: one Gumroad product update on the ClearLedger listing announcing the audience split, so the
  store's own followers see the change. No email is possible yet (Gumroad gates all email until the account
  has earned $100 after fees and received a payout).

## Day 2-3

- Engine job: check Discover for the four target terms and record the rank of every listing in
  `docs/listing-research.md` under "Rank after live".
- Draft for Ben: three short posts, one per starter, each answering one buyer question in the title and
  linking the free listing (for example "10 creditors is Vertex42's free limit. Here is the same math as a free
  spreadsheet."). Post them where the buyers already are: r/personalfinance threads about debt payoff order,
  r/coloring pages for the sampler, and r/EstatePlanning for the checklist. Drafts only, never auto-posted.
- Engine job: watch the first sales and downloads; a download with no receipt email delivery is a Gumroad
  setting problem, not a funnel problem, and gets reported before any more copy changes.

## Day 4-7

- Engine job: read the sales list for which starter downloads turn into paid suite sales, and which starter
  gets no download at all.
- Engine job: append the day-7 Discover ranks and the download counts to `docs/listing-research.md`.
- Draft for Ben: the day-7 update on the starter with the most downloads, adding one paragraph that answers
  the question its buyers asked (from the receipt replies, if any).
- Engine job: once the account has earned $100 after fees and has been paid out, paste the day-3 and day-7
  emails from `docs/workflow-emails.md` into a Gumroad Workflow. Until then the series stays unscheduled, and
  the result says so instead of claiming a live workflow.

## Measure

- Starter downloads: at least 10 total by day 7, from near zero in the account's history.
- Gumroad subscribers added: at least 8 by day 7 (one per new buyer, since Gumroad subscribes buyers by default).
- Paid suite conversions: at least 1 Cellwork suite or ClearLedger sale by day 30; below that, the free-to-paid
  step is the problem, not the free traffic.
- Discover rank: any of the four target terms on the first page by day 30, from "not found" on day 0.
- Workflow email open/click: not measurable until the $100 gate lifts; tracked from the first send after it.
- Kill criteria: no downloads by day 14 means the listing copy or the price of free is not the issue (there is
  none), so the distribution line is wrong and the next experiment is a different surface, not more copy.
