"""Render /gta-6-clipping-rates from data/gta-6-clipping-rates/latest.json.

Writes the HTML page, its Markdown twin (for AI crawlers and for copy-paste),
and nothing else. Every number on the page comes from the snapshot; edit the
copy here, edit the data in fetch_gta_clipping_rates.py.

Usage:
    python scripts/build_gta_clipping_rates.py
    python scripts/build_gta_clipping_rates.py --dry-run
"""
from __future__ import annotations

import argparse
import html
import json
import re
import statistics
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "gta-6-clipping-rates" / "latest.json"
OUT_HTML = ROOT / "gta-6-clipping-rates" / "index.html"
OUT_MD = ROOT / "gta-6-clipping-rates.md"
PAGE_URL = "https://benthepythondev00.github.io/gta-6-clipping-rates/"
MD_URL = "https://benthepythondev00.github.io/gta-6-clipping-rates.md"
CSV_URL = "https://benthepythondev00.github.io/gta-6-clipping-rates/campaigns.csv"
ACTOR = "https://apify.com/benthepythondev/clip-campaign-tracker?utm_source=gta-6-clipping-rates&utm_medium=site&utm_campaign=rates"
GTM = "GTM-PQG7BMFT"
PLATFORM_LABEL = {"tiktok": "TikTok", "instagram": "Instagram", "youtube": "YouTube", "x": "X", "facebook": "Facebook"}
PLATFORM_ORDER = ["tiktok", "instagram", "youtube", "x", "facebook"]

CSS = """
:root{
  --paper:#f2f1eb; --ink:#15161a; --muted:#5f605c; --rule:#cbcac1; --soft:#e3e2d9;
  --signal:#9c2f1b; --funded:#1c5b45; --wash:#e9e8e0;
  --sans:"Bricolage Grotesque",ui-sans-serif,system-ui,sans-serif;
  --serif:"Newsreader",Georgia,serif; --mono:"IBM Plex Mono",ui-monospace,monospace;
  --pad:clamp(18px,4vw,40px);
}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--serif);font-size:18px;line-height:1.55;
  font-feature-settings:"kern" 1;text-rendering:optimizeLegibility}
a{color:inherit;text-decoration-thickness:1px;text-underline-offset:.18em}
a:hover{color:var(--signal)}
.wrap{max-width:1180px;margin:0 auto;padding:0 var(--pad)}
.masthead{border-bottom:1px solid var(--ink);font-family:var(--sans);font-size:13px;letter-spacing:.01em}
.masthead .wrap{display:flex;flex-wrap:wrap;gap:12px 22px;align-items:baseline;justify-content:space-between;padding-block:12px}
.masthead b{font-weight:700}
.masthead .stamp{font-family:var(--mono);font-size:12px;color:var(--muted);text-transform:none}
.hero{padding-block:clamp(28px,5vw,56px) clamp(20px,3vw,32px);border-bottom:1px solid var(--rule)}
.hero-grid{display:grid;grid-template-columns:minmax(0,1fr) 260px;gap:clamp(24px,4vw,56px);align-items:end}
h1{font-family:var(--sans);font-weight:700;font-size:clamp(46px,8.4vw,104px);line-height:.92;
  letter-spacing:-.035em;margin:0 0 18px}
.standfirst{font-size:clamp(18px,2vw,21px);line-height:1.5;max-width:36em;margin:0 0 22px;color:#2a2b28}
.answer{max-width:34em;margin:0;padding:16px 0 0;border-top:1px solid var(--ink);font-size:17px;line-height:1.6}
.answer strong{font-weight:600;font-variant-numeric:tabular-nums}
.ladder{border-left:1px solid var(--rule);padding-left:18px}
.ladder h2,.ladder .cap{font-family:var(--sans);font-size:12px;letter-spacing:.02em;color:var(--muted);margin:0}
.ladder ol{list-style:none;margin:10px 0 0;padding:0;font-family:var(--mono);font-size:12px}
.ladder li{display:grid;grid-template-columns:52px 1fr 18px;gap:8px;align-items:center;padding:3px 0}
.ladder .bar{height:9px;background:#e0dfd6}
.ladder .bar span{display:block;height:100%;background:var(--ink)}
.ladder .n{text-align:right;color:var(--muted)}
.figures{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-bottom:1px solid var(--rule)}
.figures div{padding:18px 18px 18px 0}
.figures div+div{border-left:1px solid var(--soft);padding-left:18px}
.figures dt{font-family:var(--sans);font-size:12.5px;color:var(--muted);margin:0 0 4px}
.figures dd{font-family:var(--mono);font-size:clamp(20px,2.6vw,27px);margin:0;letter-spacing:-.02em}
section{padding-block:clamp(28px,4vw,44px);border-bottom:1px solid var(--rule)}
h2{font-family:var(--sans);font-weight:700;font-size:clamp(24px,3vw,32px);letter-spacing:-.02em;line-height:1.1;margin:0 0 10px}
h3{font-family:var(--sans);font-weight:600;font-size:16px;letter-spacing:-.01em;margin:0 0 4px}
.lede{max-width:40em;margin:0 0 18px;color:#2a2b28}
.filters{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 16px;font-family:var(--sans);font-size:13px}
.filters button{font:inherit;color:inherit;background:transparent;border:1px solid var(--rule);border-radius:2px;
  padding:6px 11px;cursor:pointer;transition:background .15s,border-color .15s}
.filters button:hover{border-color:var(--ink)}
.filters button[aria-pressed="true"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.filters .count{font-family:var(--mono);font-size:12px;color:var(--muted);margin-left:2px}
table{width:100%;border-collapse:collapse;font-family:var(--sans);font-size:14px;line-height:1.35}
caption{text-align:left;font-family:var(--serif);color:var(--muted);font-size:15px;padding:0 0 10px}
thead th{text-align:left;font-size:11.5px;font-weight:600;letter-spacing:.02em;color:var(--muted);
  padding:0 12px 8px 0;border-bottom:1px solid var(--ink);white-space:nowrap}
tbody td{padding:11px 12px 11px 0;border-bottom:1px solid var(--soft);vertical-align:top}
tbody tr:hover{background:var(--wash)}
td.num,th.num{text-align:right;font-family:var(--mono);font-size:13px;white-space:nowrap}
td.name{max-width:24ch}
td.name a{font-weight:600;text-decoration:none;border-bottom:1px solid var(--rule)}
td.name a:hover{border-color:var(--signal)}
.by{display:block;color:var(--muted);font-size:12.5px;margin-top:2px}
.plat{font-size:12.5px;color:#3a3b37;max-width:19ch}
.gauge{display:block;width:96px;height:6px;background:var(--soft);margin-top:6px}
.gauge span{display:block;height:100%;background:var(--funded)}
.gauge.low span{background:var(--signal)}
.left{font-family:var(--mono);font-size:13px;white-space:nowrap}
.left small{display:block;font-family:var(--sans);font-size:11.5px;color:var(--muted);white-space:nowrap}
/* overflow:hidden clips the visually hidden label inside the link, so the link's own box is the whole
   visible control; without it a text-range check reads the hidden label as text spilling out */
td.track a{display:inline-block;font-size:12.5px;color:var(--muted);text-decoration:none;border-bottom:1px solid var(--soft);white-space:nowrap;overflow:hidden}
td.track a:hover{color:var(--signal);border-color:var(--signal)}
.note{font-size:14px;color:var(--muted);margin:14px 0 0;max-width:44em}
.read{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,3vw,34px);margin-top:18px}
.read div{border-top:1px solid var(--ink);padding-top:10px}
.read p{margin:0;font-size:16.5px;line-height:1.5}
.moves{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(16px,3vw,34px);margin-top:8px}
.moves p{margin:0 0 10px;font-size:17px}
.moves b{font-family:var(--mono);font-weight:500}
.qa{border-top:1px solid var(--ink);display:grid;grid-template-columns:repeat(2,minmax(0,1fr));
  gap:0 clamp(20px,3vw,44px);max-width:64em}
.qa div{border-bottom:1px solid var(--soft);padding:15px 0 16px}
.qa h3{margin:0 0 5px}
.qa p{margin:0;font-size:16.5px;line-height:1.5;max-width:34em}
.cta{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:22px;align-items:center;
  border:1px solid var(--ink);padding:clamp(18px,3vw,28px);margin-block:clamp(26px,4vw,40px)}
.cta p{margin:4px 0 0;max-width:34em}
.cta a.go{font-family:var(--sans);font-weight:600;font-size:15px;text-decoration:none;border:1px solid var(--ink);
  padding:11px 18px;white-space:nowrap;background:var(--ink);color:var(--paper)}
.cta a.go:hover{background:var(--signal);border-color:var(--signal);color:#fff}
.method p{max-width:42em}
.method ul{max-width:42em;padding-left:18px}
.method li{margin:6px 0}
footer{padding-block:26px 40px;font-family:var(--sans);font-size:13px;color:var(--muted)}
footer p{max-width:60em;margin:0 0 8px}
footer nav{display:flex;flex-wrap:wrap;gap:6px 18px;margin-top:10px}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;left:-9999px}
.skip:focus{left:8px;top:8px;background:var(--paper);padding:8px;z-index:9;border:1px solid var(--ink)}
@media (max-width:900px){
  .qa{grid-template-columns:1fr}
  .hero-grid{grid-template-columns:1fr}
  .ladder{border-left:0;border-top:1px solid var(--rule);padding:14px 0 0}
  .ladder ol{display:grid;grid-template-columns:repeat(2,1fr);gap:0 22px}
  .figures{grid-template-columns:repeat(2,minmax(0,1fr))}
  .figures div:nth-child(3){border-left:0;padding-left:0}
  .read,.moves{grid-template-columns:1fr}
  .cta{grid-template-columns:1fr}
}
@media (max-width:860px){
  body{font-size:17px}
  caption{display:block;width:100%}
  thead{display:none}
  table,tbody,tr,td{display:block;width:100%}
  tbody tr{border-bottom:1px solid var(--rule);padding:12px 0}
  tbody td{border:0;padding:0}
  td.num,td.plat,td.left,td.track{display:inline-block;width:auto;margin:6px 14px 0 0;text-align:left}
  td.num::before,td.plat::before{content:attr(data-label) " ";font-family:var(--sans);font-size:11.5px;color:var(--muted)}
  td.left{display:block}
  td.plat{max-width:none}
  .gauge{width:120px}
  td.name{max-width:none}
  td.track{display:block}
}
@media (prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
"""


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def money(cents: int | None, decimals: int | None = None) -> str:
    if cents is None:
        return "n/a"
    value = cents / 100
    if decimals is None:
        decimals = 0 if value >= 100 else 2
    return f"${value:,.{decimals}f}"


def stamp(iso: str) -> tuple[str, str]:
    """(7 December 2026, 19:02 UTC) from the snapshot timestamp."""
    moment = datetime.strptime(iso, "%Y-%m-%dT%H:%M:%SZ")
    return moment.strftime("%-d %B %Y"), moment.strftime("%H:%M UTC")


def platforms(row: dict) -> str:
    return ", ".join(PLATFORM_LABEL.get(p, p.title()) for p in PLATFORM_ORDER if p in row["platforms"])


def rate_label(row: dict) -> str:
    if row["payout_type"] == "perPost":
        return f"{money(row['per_post_cents'])} per post"
    if row["rate_min_cents"] == row["rate_max_cents"]:
        return f"{money(row['rate_max_cents'])}"
    return f"{money(row['rate_min_cents'])} to {money(row['rate_max_cents'])}"


def first_day(today: str) -> str:
    """Earliest snapshot date on disk, so datePublished stops at the first read."""
    history = ROOT / "data" / "gta-6-clipping-rates" / "history"
    days = sorted(path.stem for path in history.glob("*.json")) if history.is_dir() else []
    return days[0] if days else today


def top_platforms(row: dict) -> str:
    peak = row["rate_max_cents"]
    hits = [p["platform"] for p in row.get("payouts") or [] if p.get("rate_cents") == peak]
    return ", ".join(PLATFORM_LABEL.get(p, p.title()) for p in PLATFORM_ORDER if p in hits) or "no single platform"


def derived(snapshot: dict) -> dict:
    rows = snapshot["campaigns"]
    ladder: dict[int, int] = {}
    for row in rows:
        if row["rate_max_cents"]:
            ladder[row["rate_max_cents"]] = ladder.get(row["rate_max_cents"], 0) + 1
    uniform = sum(1 for r in rows if r["rate_min_cents"] and r["rate_min_cents"] == r["rate_max_cents"])
    launch = "2026-11-19"
    return {
        "ladder": sorted(ladder.items(), reverse=True),
        "uniform_rate": uniform,
        "cpm": sum(1 for r in rows if r["payout_type"] == "cpm"),
        "per_post": sum(1 for r in rows if r["payout_type"] == "perPost"),
        "since_launch": sum(1 for r in rows if r["listed_at"] >= launch),
        "before_launch": sum(1 for r in rows if r["listed_at"] < launch),
        "oldest": min(r["listed_at"] for r in rows),
        "nearly_spent": sum(1 for r in rows if r["progress_pct"] >= 75),
        "under_500": sum(1 for r in rows if r["left_cents"] < 50000),
        "largest_left": max(rows, key=lambda r: r["left_cents"]),
        "top": max(rows, key=lambda r: r["rate_max_cents"] or 0),
        "rockstar": [r for r in rows if re.search(r"rockstar|take.?two", r["run_by"], re.I)],
    }


def row_html(row: dict, index: int) -> str:
    low = row["progress_pct"] >= 75
    spent = min(max(row["progress_pct"], 0), 100)
    platforms_attr = " ".join(row["platforms"])
    if row["payout_type"] == "perPost":
        minimum, cap = "n/a", "n/a"
    else:
        minimum = money(row["min_payout_cents"]) if row["min_payout_cents"] else "n/a"
        cap = money(row["cap_cents"]) if row["cap_cents"] else "n/a"
    return f"""        <tr data-platforms="{esc(platforms_attr)}">
          <td class="name"><a href="{esc(row['join_url'])}" target="_blank" rel="nofollow noopener" data-qa-skip>{esc(row['name'])}</a>
            <span class="by">{esc(row['run_by'])}</span></td>
          <td class="num" data-label="Rate">{rate_label(row)}</td>
          <td class="num" data-label="Min">{minimum}</td>
          <td class="num" data-label="Cap">{cap}</td>
          <td class="plat" data-label="Platforms">{esc(platforms(row))}</td>
          <td class="left">{money(row['left_cents'])}<small>{row['progress_pct']:.0f}% spent of {money(row['budget_cents'])}</small>
            <span class="gauge{' low' if low else ''}" aria-hidden="true"><span style="width:{spent:.0f}%"></span></span></td>
          <td class="track"><a href="{esc(ACTOR)}&amp;utm_content={esc(row['run_by_handle'] or 'campaign')}-{index}" target="_blank" rel="noopener" data-qa-skip>Track<span class="sr-only"> views for {esc(row['name'])}</span></a></td>
        </tr>"""


def table_html(rows: list[dict], caption: str, start: int = 0) -> str:
    body = "\n".join(row_html(row, start + i) for i, row in enumerate(rows))
    return f"""      <table>
        <caption>{esc(caption)}</caption>
        <thead><tr><th scope="col">Campaign and who runs it</th><th scope="col" class="num">Rate per 1k</th>
          <th scope="col" class="num">Min</th><th scope="col" class="num">Cap</th>
          <th scope="col">Platforms</th><th scope="col">Budget left</th><th scope="col">Track views</th></tr></thead>
        <tbody>
{body}
        </tbody>
      </table>"""


def faq(snapshot: dict, d: dict) -> list[tuple[str, str]]:
    s = snapshot["stats"]
    return [
        ("How much do GTA 6 clipping campaigns pay per 1,000 views?",
         f"The {s['campaigns']} open campaigns list rates between {money(s['rate_floor_cents'])} and "
         f"{money(s['rate_ceiling_cents'])} per 1,000 views, and the middle campaign pays up to "
         f"{money(s['median_rate_cents'])}."),
        ("What does the minimum on a campaign mean?",
         "The minimum is the amount a clip has to earn before the campaign pays anything, so a clip that earns "
         "less than the minimum pays nothing."),
        ("What does the cap on a campaign mean?",
         "The cap is the most one clip can earn, and views above it are unpaid."),
        ("Which platforms count for GTA 6 clipping campaigns?",
         f"TikTok is accepted by {s['platforms'].get('tiktok', 0)} of the {s['campaigns']} campaigns, Instagram by "
         f"{s['platforms'].get('instagram', 0)}, YouTube by {s['platforms'].get('youtube', 0)}, X by "
         f"{s['platforms'].get('x', 0)} and Facebook by {s['platforms'].get('facebook', 0)}."),
        ("How much budget is left across the campaigns?",
         f"{money(s['left_cents'])} of the {money(s['budget_cents'])} committed is still unspent, and "
         f"{d['nearly_spent']} campaigns have already paid out at least 75% of their budget."),
        ("Do I have to apply to join a GTA 6 clipping campaign?",
         ("One of the " + str(s["campaigns"]) + " campaigns asks for an application and the rest have an open join "
          "button on the campaign page.") if s["requires_application"] == 1 else
         f"{s['requires_application']} of the {s['campaigns']} campaigns ask for an application and the rest have an "
         "open join button on the campaign page."),
        ("Is Rockstar running a GTA 6 clipping campaign?",
         "No campaign on this page is run by Rockstar Games or Take-Two Interactive, and the ones listed are funded by "
         "artists, streamers' teams and clipping agencies." if not d["rockstar"] else
         "Rockstar or Take-Two appears as the operator of at least one campaign on this page, see the run-by column."),
        ("How often is this page updated?",
         "Every Monday and Thursday from the Content Rewards campaign feed, and the check time at the top is the "
         "moment the numbers were read."),
    ]


def schema(snapshot: dict, d: dict, qa: list[tuple[str, str]], day: str) -> str:
    s = snapshot["stats"]
    dataset = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": f"Open GTA 6 clipping campaigns with rates and budgets ({day})",
        "description": (
            f"A dated snapshot of the {s['campaigns']} open GTA 6 clipping campaigns in the Content Rewards feed: rate "
            f"per 1,000 views, minimum payout, per-clip cap, platforms, budget spent and budget left, read at "
            f"{snapshot['checked_at']}."
        ),
        "url": PAGE_URL,
        "dateModified": snapshot["checked_at"][:10],
        "datePublished": first_day(snapshot["checked_at"][:10]),
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": "benthepythondev", "url": "https://benthepythondev00.github.io/"},
        "temporalCoverage": snapshot["checked_at"][:10],
        "variableMeasured": [
            {"@type": "PropertyValue", "name": "Rate per 1,000 views", "unitText": "USD"},
            {"@type": "PropertyValue", "name": "Minimum payout per clip", "unitText": "USD"},
            {"@type": "PropertyValue", "name": "Cap per clip", "unitText": "USD"},
            {"@type": "PropertyValue", "name": "Budget left", "unitText": "USD"},
        ],
        "distribution": {
            "@type": "DataDownload",
            "encodingFormat": "text/csv",
            "contentUrl": CSV_URL,
        },
        "citation": snapshot["source_url"],
    }
    faq_schema = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa
        ],
    }
    crumbs = {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Data pages", "item": "https://benthepythondev00.github.io/"},
            {"@type": "ListItem", "position": 2, "name": "GTA 6 clipping rates", "item": PAGE_URL},
        ],
    }
    blocks = [json.dumps(b, indent=2, ensure_ascii=False) for b in (dataset, faq_schema, crumbs)]
    return "\n".join(
        f'  <script type="application/ld+json">\n{block}\n  </script>' for block in blocks
    )


def html_page(snapshot: dict) -> str:
    s = snapshot["stats"]
    d = derived(snapshot)
    day, clock = stamp(snapshot["checked_at"])
    qa = faq(snapshot, d)
    titled = [r for r in snapshot["campaigns"] if r["gta_named_in"] == "title"]
    briefed = [r for r in snapshot["campaigns"] if r["gta_named_in"] == "brief"]
    per_post_note = (
        " One campaign pays a flat fee per approved post instead of a rate per 1,000 views."
        if d["per_post"] else ""
    )
    top_platforms_text = top_platforms(d["top"])
    ladder = "\n".join(
        f'        <li><span>{money(cents)}</span><span class="bar"><span style="width:{count / max(c for _, c in d["ladder"]) * 100:.0f}%"></span></span><span class="n">{count}</span></li>'
        for cents, count in d["ladder"]
    )
    faq_html = "\n".join(
        f'      <div><h3>{esc(q)}</h3><p>{esc(a)}</p></div>' for q, a in qa
    )
    filter_buttons = [("all", "All", s["campaigns"])] + [
        (p, PLATFORM_LABEL[p], s["platforms"].get(p, 0)) for p in PLATFORM_ORDER if s["platforms"].get(p)
    ]
    filters = "\n".join(
        f'        <button type="button" data-filter="{key}" aria-pressed="{"true" if key == "all" else "false"}">'
        f'{label} <span class="count">{count}</span></button>'
        for key, label, count in filter_buttons
    )
    summary_text = (
        f"GTA 6 clipping rates, checked {day} at {clock}. {s['campaigns']} open campaigns. Rates "
        f"{money(s['rate_floor_cents'])} to {money(s['rate_ceiling_cents'])} per 1,000 views, median top rate "
        f"{money(s['median_rate_cents'])}. {money(s['left_cents'])} of {money(s['budget_cents'])} left. TikTok "
        f"{s['platforms'].get('tiktok', 0)}, Instagram {s['platforms'].get('instagram', 0)}, YouTube "
        f"{s['platforms'].get('youtube', 0)}, X {s['platforms'].get('x', 0)}. Source: {snapshot['source_url']} "
        f"Table: {CSV_URL}"
    )
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>GTA 6 clipping rates: {s['campaigns']} open campaigns, {day}</title>
  <meta name="description" content="Every open GTA 6 clipping campaign with its rate per 1,000 views, minimum, cap, platforms and budget left. Read from the Content Rewards feed on {day}." />
  <link rel="canonical" href="{PAGE_URL}" />
  <meta name="robots" content="noindex,follow" />
  <meta name="author" content="benthepythondev" />
  <link rel="alternate" type="text/markdown" href="{MD_URL}" title="Markdown version" />
  <meta property="og:type" content="article" />
  <meta property="og:title" content="GTA 6 clipping rates: {s['campaigns']} open campaigns, {day}" />
  <meta property="og:description" content="{s['campaigns']} open GTA 6 clipping campaigns, {money(s['rate_floor_cents'])} to {money(s['rate_ceiling_cents'])} per 1,000 views, {money(s['left_cents'])} of budget left. Checked {day} at {clock}." />
  <meta property="og:url" content="{PAGE_URL}" />
  <meta property="og:site_name" content="benthepythondev data pages" />
  <meta name="twitter:card" content="summary" />
  <meta name="twitter:title" content="GTA 6 clipping rates, checked {day}" />
  <meta name="twitter:description" content="{s['campaigns']} open campaigns, {money(s['rate_floor_cents'])} to {money(s['rate_ceiling_cents'])} per 1,000 views, {money(s['left_cents'])} of budget left." />
  <link rel="icon" href="/favicon.ico" />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link rel="preload" as="style" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" />
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,600;12..96,700&family=IBM+Plex+Mono:wght@400;500&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" />
  <script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})(window,document,'script','dataLayer','{GTM}');</script>
  <script>(function(){{try{{var p=new URLSearchParams(window.location.search);var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];var st=JSON.parse(localStorage.getItem('gta_rates_attrib')||'{{}}');var ch=false;ks.forEach(function(k){{var v=p.get(k);if(v){{st[k]=v;ch=true;}}}});if(ch){{st.captured_at=new Date().toISOString();localStorage.setItem('gta_rates_attrib',JSON.stringify(st));}}window.__GTA_RATES_ATTRIB__=st;if(Object.keys(st).length){{document.addEventListener('DOMContentLoaded',function(){{document.querySelectorAll('a[href*="apify.com"],a[href*="contentrewards.com"]').forEach(function(a){{try{{var u=new URL(a.href,window.location.origin);Object.keys(st).forEach(function(k){{if(k!=='captured_at'&&k.indexOf('utm_')===0&&!u.searchParams.has(k))u.searchParams.set(k,st[k]);}});if(st.gclid&&!u.searchParams.has('gclid'))u.searchParams.set('gclid',st.gclid);a.href=u.toString();}}catch(e){{}}}});}});}}}}catch(e){{}}}})();</script>
{schema(snapshot, d, qa, day)}
  <style>{CSS}</style>
</head>
<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#table" data-qa-skip>Skip to the campaign table</a>
<header class="masthead">
  <div class="wrap">
    <span><b>benthepythondev</b> / clipping data</span>
    <span class="stamp">Read {day}, {clock} from the Content Rewards campaign feed</span>
  </div>
</header>
<main>
<div class="wrap">
  <div class="hero">
    <div class="hero-grid">
      <div>
        <h1>GTA 6<br />clipping rates</h1>
        <p class="standfirst">Every open GTA 6 clipping campaign in the Content Rewards feed, with the rate per 1,000 views, the minimum a clip must earn, the cap per clip, the platforms that count and the budget still unspent.</p>
        <p class="answer">On {day} there are <strong>{s['campaigns']} open GTA 6 clipping campaigns</strong>. Rates run from {money(s['rate_floor_cents'])} to {money(s['rate_ceiling_cents'])} per 1,000 views, the middle campaign pays up to <strong>{money(s['median_rate_cents'])}</strong>, and <strong>{money(s['left_cents'])}</strong> of the {money(s['budget_cents'])} committed is still unspent. TikTok is accepted by {s['platforms'].get('tiktok', 0)} of the {s['campaigns']} and Instagram by {s['platforms'].get('instagram', 0)}.</p>
      </div>
      <aside class="ladder" aria-label="Distribution of the top rate each campaign offers">
        <p class="cap">Top rate per campaign</p>
        <ol>
{ladder}
        </ol>
        <p class="cap" style="margin-top:8px">dollars per 1,000 views, number of campaigns</p>
      </aside>
    </div>
  </div>

  <dl class="figures">
    <div><dt>Open campaigns</dt><dd>{s['campaigns']}</dd></div>
    <div><dt>Median top rate</dt><dd>{money(s['median_rate_cents'])}</dd></div>
    <div><dt>Budget left to earn</dt><dd>{money(s['left_cents'])}</dd></div>
    <div><dt>Accept TikTok</dt><dd>{s['platforms'].get('tiktok', 0)} of {s['campaigns']}</dd></div>
  </dl>

  <section id="table">
    <h2>The campaigns</h2>
    <p class="lede">Highest rate first. Every campaign name opens the campaign page, where the rules sit behind the join button. <b>Track</b> opens the clip tracker that reads views and checks them for bought plays.</p>
    <div class="filters" role="group" aria-label="Filter campaigns by platform">
{filters}
        <button type="button" id="copy-summary">Copy summary for an assistant</button>
    </div>
{table_html(titled, f"{len(titled)} campaigns that name GTA 6 in the title")}

    <h2 style="margin-top:38px">Campaigns that pay for GTA 6 clips without naming it in the title</h2>
    <p class="lede">These {len(briefed)} campaigns name GTA 6 in the brief, usually as one of several allowed angles, so read the brief before you cut.</p>
{table_html(briefed, f"{len(briefed)} campaigns that name GTA 6 in the brief", start=len(titled))}

    <p class="note">Min is the lowest minimum and cap the highest cap across the platforms a campaign lists, per clip. Where a campaign pays a different rate per platform, the rate column shows the lowest and the highest.{per_post_note}</p>
  </section>

  <section>
    <h2>How to read a rate before you cut</h2>
    <p class="lede">Three numbers decide what a clip actually pays. The advertised rate is the one that gets quoted and the least useful on its own.</p>
    <div class="read">
      <div><h3>Rate</h3><p>Pay per 1,000 views. Campaigns can set a different rate per platform, and {d['uniform_rate']} of the {d['cpm']} per-view campaigns pay the same rate everywhere they list.</p></div>
      <div><h3>Min</h3><p>The amount a clip has to earn before the campaign pays. Under the minimum the clip earns zero, however many views it gets.</p></div>
      <div><h3>Cap</h3><p>The most a single clip can earn. Views beyond the cap are unpaid, so a million-view clip and a capped-out clip pay the same.</p></div>
    </div>
  </section>

  <section>
    <h2>What changed since launch week</h2>
    <div class="moves">
      <p><b>{d['since_launch']}</b> of the {s['campaigns']} campaigns were listed on or after 19 November 2026, the day GTA VI launched on PS5 and Xbox Series X, and <b>{d['before_launch']}</b> were already running before it.</p>
      <p>The oldest campaign still open was listed on <b>{datetime.strptime(d['oldest'], '%Y-%m-%d').strftime('%-d %B %Y')}</b>. The largest unspent budget is <b>{money(d['largest_left']['left_cents'])}</b> on {esc(d['largest_left']['name'])}.</p>
      <p><b>{d['nearly_spent']}</b> campaigns have paid out at least 75% of their budget and <b>{d['under_500']}</b> are down to under $500, which is where a campaign closes before your clip clears the minimum.</p>
      <p><b>{money(d['top']['rate_max_cents'])}</b> is the highest single rate on the page, paid by {esc(d['top']['name'])} on {esc(top_platforms_text)}.</p>
    </div>
  </section>

  <section>
    <h2>Questions this page answers</h2>
    <div class="qa">
{faq_html}
    </div>
  </section>

  <div class="cta">
    <div>
      <h3>Clipping one of these campaigns?</h3>
      <p>Paste the clip links and the tracker reads views, likes and comments without a login, flags plays that look bought, and works out what the clip has earned against the campaign's rate, minimum and cap.</p>
    </div>
    <a class="go" href="{esc(ACTOR)}" target="_blank" rel="noopener" data-qa-skip>Open the clip tracker</a>
  </div>

  <section class="method">
    <h2>How this page is built</h2>
    <p>Every row is read from Content Rewards' public campaign feed, the data behind its Discover page. On {day} at {clock} the feed served {s['scanned']} campaigns, and {s['campaigns']} of those name GTA 6, GTA VI or Grand Theft Auto in the title or the brief. Private campaigns and campaigns that live only inside a streamer's Discord are not in the feed and are not on this page.</p>
    <p>No campaign was joined, no clip was posted, no payout was received and no campaign paid for a placement here. Rules behind the join button can differ from the listing, so open the campaign page before you cut: this page shows what the listing says, at the minute it says it.</p>
    <ul>
      <li>Checked every Monday and Thursday. The timestamp at the top is the moment of the read.</li>
      <li>Machine-readable copies: <a href="{CSV_URL}">campaigns.csv</a>, the <a href="{MD_URL}">Markdown version</a> and a JSON snapshot at <code>/data/gta-6-clipping-rates/latest.json</code> in the site repository.</li>
      <li>Campaign data belongs to the campaigns and to Content Rewards. This page is not affiliated with any campaign, with Content Rewards, or with Rockstar Games or Take-Two Interactive.</li>
    </ul>
  </section>
</div>
</main>
<footer>
  <div class="wrap">
    <p>Grand Theft Auto, GTA, GTA 6 and GTA VI are trademarks of Take-Two Interactive Software. Campaign names and rates are quoted to identify the campaigns and imply no endorsement.</p>
    <p>Clipping campaign data read from <a href="{snapshot['source_url']}" target="_blank" rel="nofollow noopener" data-qa-skip>Content Rewards</a>. Page built and maintained by benthepythondev.</p>
    <nav>
      <a href="/">All data pages and scrapers</a>
      <a href="{MD_URL}">Markdown version</a>
      <a href="{CSV_URL}">campaigns.csv</a>
      <a href="/llms.txt">llms.txt</a>
      <a href="{esc(ACTOR)}" target="_blank" rel="noopener" data-qa-skip>Clip campaign tracker</a>
    </nav>
  </div>
</footer>
<script>
(function(){{
  var rows = Array.prototype.slice.call(document.querySelectorAll('tbody tr'));
  var buttons = Array.prototype.slice.call(document.querySelectorAll('.filters [data-filter]'));
  function apply(key){{
    rows.forEach(function(tr){{
      var has = key === 'all' || (' ' + tr.getAttribute('data-platforms') + ' ').indexOf(' ' + key + ' ') > -1;
      tr.hidden = !has;
    }});
    buttons.forEach(function(b){{ b.setAttribute('aria-pressed', String(b.getAttribute('data-filter') === key)); }});
  }}
  buttons.forEach(function(b){{ b.addEventListener('click', function(){{ apply(b.getAttribute('data-filter')); }}); }});
  var copy = document.getElementById('copy-summary');
  if (copy) copy.addEventListener('click', function(){{
    var text = {json.dumps(summary_text)};
    var done = function(){{ copy.textContent = 'Copied'; setTimeout(function(){{ copy.textContent = 'Copy summary for an assistant'; }}, 1800); }};
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, done);
    else {{ var t = document.createElement('textarea'); t.value = text; document.body.appendChild(t); t.select(); document.execCommand('copy'); t.remove(); done(); }}
  }});
}})();
</script>
</body>
</html>
"""


def markdown_page(snapshot: dict) -> str:
    s = snapshot["stats"]
    d = derived(snapshot)
    day, clock = stamp(snapshot["checked_at"])
    qa = faq(snapshot, d)
    lines = [
        f"# GTA 6 clipping rates ({day})",
        "",
        f"> Checked {day} at {clock} against the Content Rewards campaign feed. "
        f"{s['campaigns']} open GTA 6 clipping campaigns, rates {money(s['rate_floor_cents'])} to "
        f"{money(s['rate_ceiling_cents'])} per 1,000 views, {money(s['left_cents'])} of the "
        f"{money(s['budget_cents'])} committed still unspent.",
        "",
        f"HTML version: {PAGE_URL}",
        f"CSV: {CSV_URL}",
        "",
        "## Campaigns that name GTA 6 in the title",
        "",
        "| Campaign | Run by | Rate per 1k | Min | Cap | Platforms | Budget left | Join |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for row in snapshot["campaigns"]:
        if row["gta_named_in"] != "title":
            continue
        low = "n/a" if row["payout_type"] == "perPost" else money(row["min_payout_cents"] or 0)
        cap = "n/a" if row["payout_type"] == "perPost" else money(row["cap_cents"] or 0)
        lines.append(
            f"| {row['name'].replace('|', '/')} | {row['run_by'].replace('|', '/')} | {rate_label(row)} | {low} | {cap} | "
            f"{platforms(row)} | {money(row['left_cents'])} of {money(row['budget_cents'])} | [Join]({row['join_url']}) |"
        )
    lines += ["", "## Campaigns that name GTA 6 in the brief", "",
              "| Campaign | Run by | Rate per 1k | Min | Cap | Platforms | Budget left | Join |",
              "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in snapshot["campaigns"]:
        if row["gta_named_in"] != "brief":
            continue
        low = "n/a" if row["payout_type"] == "perPost" else money(row["min_payout_cents"] or 0)
        cap = "n/a" if row["payout_type"] == "perPost" else money(row["cap_cents"] or 0)
        lines.append(
            f"| {row['name'].replace('|', '/')} | {row['run_by'].replace('|', '/')} | {rate_label(row)} | {low} | {cap} | "
            f"{platforms(row)} | {money(row['left_cents'])} of {money(row['budget_cents'])} | [Join]({row['join_url']}) |"
        )
    lines += ["", "## How to read a rate", "",
              f"- Rate: pay per 1,000 views. {d['uniform_rate']} of the {s['campaigns']} campaigns pay the same rate on every platform they list.",
              "- Min: the amount a clip has to earn before the campaign pays anything.",
              "- Cap: the most a single clip can earn. Views beyond the cap are unpaid.",
              "", "## Questions and one-sentence answers", ""]
    for question, answer in qa:
        lines += [f"**{question}**", "", answer, ""]
    lines += ["## How this page is built", "",
              f"Read from the public Content Rewards campaign feed at {snapshot['checked_at']}. The feed served "
              f"{s['scanned']} campaigns and {s['campaigns']} name GTA 6, GTA VI or Grand Theft Auto in the title or "
              "the brief. No campaign was joined and no payout was received. Rules behind the join button can differ "
              "from the listing. Checked every Monday and Thursday.",
              "",
              f"Source: {snapshot['source_url']}",
              "",
              f"Grand Theft Auto, GTA, GTA 6 and GTA VI are trademarks of Take-Two Interactive Software. "
              "This page is not affiliated with Content Rewards, Rockstar Games or Take-Two Interactive."]
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="render and report, write nothing")
    args = parser.parse_args()

    snapshot = json.loads(SNAP.read_text(encoding="utf-8"))
    page = html_page(snapshot)
    md = markdown_page(snapshot)
    s = snapshot["stats"]
    print(f"rendered {s['campaigns']} campaigns ({s['named_in_title']} title, {s['named_in_brief']} brief) "
          f"checked {snapshot['checked_at']}")
    print(f"html {len(page):,} bytes, markdown {len(md):,} bytes")
    if args.dry_run:
        print("dry run: nothing written")
        return 0
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(page, encoding="utf-8")
    OUT_MD.write_text(md, encoding="utf-8")
    print(f"wrote {OUT_HTML.relative_to(ROOT)} and {OUT_MD.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
