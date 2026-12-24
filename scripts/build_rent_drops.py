#!/usr/bin/env python3
"""Build the static /rent-drops/ directory from data/rent-drops/latest.json.

Reads only the public snapshot JSON written by scripts/fetch_rent_drops.py (no portal blobs, no contact data) and writes:
  rent-drops/index.html             hub: 50-metro table, calculator, method, FAQ
  rent-drops/<slug>/index.html      one page per metro

Pages start noindex (pSEO gate) unless RENT_DROPS_INDEX=1 is set; the sitemap entry belongs to the pSEO step.

Usage: python3 scripts/build_rent_drops.py [--snapshot PATH] [--out DIR] [--dry-run]
"""
from __future__ import annotations

import argparse
import html
import json
import os
import re
import sys
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_SNAPSHOT = ROOT / "data" / "rent-drops" / "latest.json"
DEFAULT_ZIP_SNAPSHOT = ROOT / "data" / "rent-drops" / "zips" / "latest.json"
DEFAULT_OUT = ROOT / "rent-drops"
SITE = "https://benthepythondev00.github.io"
BASE = "/rent-drops/"
CSV_BASE = "/data/rent-drops/samples/"
RETIRED = True  # job_6e9befc3f0d4422d: the host has 0 of 162 pages in the index; no owned home yet
INDEX = False if RETIRED else os.environ.get("RENT_DROPS_INDEX", "").strip() == "1"
BATCH1_INDEX = False if RETIRED else os.environ.get("RENT_DROPS_BATCH1_INDEX", "").strip() == "1"
BATCH2_INDEX = False if RETIRED else os.environ.get("RENT_DROPS_BATCH2_INDEX", "").strip() == "1"
GTM_ID = "GTM-PQG7BMFT"

PSEO_MIN_WORDS = 300
PSEO_MIN_NUMBERS = 40
PSEO_MIN_LINKS = 3
PSEO_MIN_UNIQUE = 0.40
PSEO_MAX_SIMILAR = 0.60

BEDS = ("0", "1", "2", "3")
SUMMARY_MIN, SUMMARY_MAX = 130, 170
FEEDS_URL = "/feeds/"
LISTINGRAIL_PRICING = "https://listingrail.com/pricing/"
LISTINGRAIL_DOCS = "https://listingrail.com/docs/"
APIFY_ACTORS = {
    "apartments-com": ("Apartments.com Rent Monitor", "https://apify.com/benthepythondev/apartments-com-rent-monitor"),
    "zumper": ("Zumper Rental Scraper", "https://apify.com/benthepythondev/zumper-rental-scraper"),
}
CONCESSION_KINDS = {
    "free_time": "weeks or months free",
    "pct_off": "percent off for a set number of months",
    "dollar_off": "a dollar amount off",
    "look_and_lease": "look-and-lease (sign within days of a tour)",
    "waived_fees": "waived application, admin or amenity fees",
}
REQUIRED_TOP = ("snapshot_date", "method", "metros")
REQUIRED_METRO = ("slug", "label", "city", "state", "snapshot_date", "n_apartments_com", "n_zumper", "n_priced",
                  "concessions", "bedrooms", "zumper_spread", "rent_cuts_30d", "sample_rows")
SAMPLE_FIELDS = ("listing_id", "source", "property_name", "city", "zip", "beds", "sqft", "asking_rent",
                 "rent_per_sqft", "concession_verified", "concession_type", "free_weeks", "already_net",
                 "net_effective_rent", "snapshot_date", "listing_url")
CONTACT_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")


class SnapshotError(ValueError):
    pass


# ------------------------------------------------------------------ helpers
def esc(v) -> str:
    return html.escape("" if v is None else str(v), quote=True)


def half_up(x, d=0) -> Decimal:
    """Round half away from zero, like the page JS (Math.round), so printed numbers match the browser."""
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def usd(x) -> str:
    return f"${int(half_up(x)):,}"


def pct(x, d=0) -> str:
    return f"{half_up(x, d)}%"


def fmt_date(d: str) -> str:
    dt = date.fromisoformat(d)
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


def wk(x) -> str:
    x = float(x)
    return f"{x:.0f}" if abs(x - round(x)) < 0.05 else f"{x:.1f}"


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9$%.,'/-]+", text))


def ld(obj) -> str:
    s = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    return s.replace("</", "<\\/")


def utm(url: str, medium: str, campaign: str) -> str:
    sep = "&" if "?" in url.split("#")[0] else "?"
    frag = ""
    if "#" in url:
        url, frag = url.split("#", 1)
        frag = "#" + frag
    return f"{url}{sep}utm_source=rent_drops&utm_medium={medium}&utm_campaign={campaign}{frag}"


# ------------------------------------------------------------------ validation
def load_snapshot(path: Path) -> dict:
    try:
        snap = json.loads(path.read_text())
    except FileNotFoundError as exc:
        raise SnapshotError(f"{path} not found: run scripts/fetch_rent_drops.py first") from exc
    validate(snap)
    return snap


def validate(snap: dict) -> None:
    for k in REQUIRED_TOP:
        if k not in snap:
            raise SnapshotError(f"snapshot is missing '{k}'")
    d = snap["snapshot_date"]
    date.fromisoformat(d)
    if not snap["metros"]:
        raise SnapshotError("snapshot has no metros")
    if "label" not in snap["method"]:
        raise SnapshotError("method block has no label")
    seen = set()
    for m in snap["metros"]:
        for k in REQUIRED_METRO:
            if k not in m:
                raise SnapshotError(f"{m.get('slug', '?')}: missing '{k}'")
        if not re.fullmatch(r"[a-z0-9-]+", m["slug"]) or m["slug"] in seen:
            raise SnapshotError(f"bad or duplicate slug {m['slug']!r}")
        seen.add(m["slug"])
        if m["snapshot_date"] != d:
            raise SnapshotError(f"{m['slug']}: snapshot_date {m['snapshot_date']} != {d}")
        for row in m["sample_rows"]:
            if row.get("snapshot_date") != d:
                raise SnapshotError(f"{m['slug']}: sample row dated {row.get('snapshot_date')} != {d}")
            extra = set(row) - set(SAMPLE_FIELDS)
            if extra:
                raise SnapshotError(f"{m['slug']}: sample row has unexpected fields {sorted(extra)}")
        rc = m["rent_cuts_30d"]
        if not rc.get("unlocked") and rc.get("count") is not None:
            raise SnapshotError(f"{m['slug']}: rent-cut count present while locked")
        for b in BEDS:
            e = m["bedrooms"].get(b)
            if e is None:
                raise SnapshotError(f"{m['slug']}: bedroom bucket {b} missing")
            if e.get("published") and e.get("n", 0) < 20:
                raise SnapshotError(f"{m['slug']}: bucket {b} published with n={e.get('n')}")


def published(m: dict) -> list[tuple[str, dict]]:
    return [(b, m["bedrooms"][b]) for b in BEDS if m["bedrooms"][b].get("published")]


def unlock_date(snapshot_date: str, rc: dict) -> str:
    left = max(0, int(rc.get("weeks_needed", 4)) - int(rc.get("weeks_collected", 1)))
    return (date.fromisoformat(snapshot_date) + timedelta(days=7 * left)).isoformat()


# ------------------------------------------------------------------ copy
def summary_text(m: dict, snap_date: str) -> str:
    """130-170 word citable answer block. Built from optional sentences until it lands in range."""
    c = m["concessions"]
    city = m["label"]
    pub = published(m)
    when = fmt_date(snap_date)
    core = [
        f"In the {when} snapshot of {city}, {m['n_apartments_com']} Apartments.com properties and "
        f"{m['n_zumper']} Zumper listings advertised a price.",
    ]
    if c.get("share_pct") is not None:
        core.append(
            f"{pct(c['share_pct'])} of the Apartments.com properties ({c['n_verified']} of {c['n_properties']}) "
            f"advertised a concrete move-in concession such as weeks free or a dollar amount off; generic "
            f"marketing taglines were not counted.")
    if c.get("median_free_weeks"):
        core.append(f"Where the special was free time, the median offer was {wk(c['median_free_weeks'])} weeks free"
                    + (f" and the largest was {wk(c['max_free_weeks'])} weeks." if c.get("max_free_weeks") else "."))
    one = m["bedrooms"].get("1", {})
    if one.get("published"):
        gap = one["headline_median"] - one["net_effective_median"]
        core.append(
            f"The median one-bedroom floor plan asked {usd(one['headline_median'])} a month; spread over a "
            f"12-month lease with the advertised special, that is {usd(one['net_effective_median'])} net-effective, "
            f"{usd(gap)} less.")
    elif pub:
        b, e = pub[0]
        core.append(f"The median {e['label']} floor plan asked {usd(e['headline_median'])} a month, or "
                    f"{usd(e['net_effective_median'])} net-effective over a 12-month lease.")
    optional = []
    if c.get("median_effective_discount_pct"):
        optional.append(f"Among properties with a priced special, the median saving was "
                        f"{pct(c['median_effective_discount_pct'], 1)} of a year's rent.")
    if len(pub) > 1:
        optional.append(f"Bedroom medians are published for {', '.join(e['label'] for _, e in pub)}, each from at "
                        f"least 20 floor plans.")
    else:
        optional.append("Bedroom medians are only published where at least 20 floor plans exist.")
    optional.append("These are publicly advertised asking rents and specials, not signed leases.")
    if m.get("rent_per_sqft_median"):
        optional.append(f"Across all published floor plans the median asking rent was "
                        f"${m['rent_per_sqft_median']:.2f} per square foot.")
    extra = (c.get("n_with_specials_text") or 0) - (c.get("n_verified") or 0)
    if extra > 0:
        optional.append(f"Another {extra} propert{'y' if extra == 1 else 'ies'} showed special text without a "
                        f"stated value and {'was' if extra == 1 else 'were'} left out of the share.")
    rc = m["rent_cuts_30d"]
    if rc.get("unlocked") and rc.get("count") is not None:
        optional.append(f"Over the last 30 days, {rc['count']} of {rc['n_matched']} repeat listings cut their "
                        f"asking rent.")
    else:
        optional.append(f"Thirty-day rent cuts are reported once four weekly snapshots exist, from "
                        f"{fmt_date(unlock_date(snap_date, rc))}.")
    optional.append("The free 25-row CSV sample below needs no login.")
    optional.append("Snapshots refresh weekly from the same public listings.")

    text = " ".join(core)
    for s in optional:
        if words(text) >= SUMMARY_MIN:
            break
        if words(text + " " + s) <= SUMMARY_MAX:
            text += " " + s
    n = words(text)
    if not SUMMARY_MIN <= n <= SUMMARY_MAX:
        raise SnapshotError(f"{m['slug']}: summary is {n} words, outside {SUMMARY_MIN}-{SUMMARY_MAX}")
    return text


def hub_summary(snap: dict) -> str:
    ms = snap["metros"]
    shares = [m["concessions"]["share_pct"] for m in ms if m["concessions"].get("share_pct") is not None]
    top = sorted((m for m in ms if m["concessions"].get("share_pct") is not None),
                 key=lambda m: -m["concessions"]["share_pct"])[:3]
    low = min((m for m in ms if m["concessions"].get("share_pct") is not None),
              key=lambda m: m["concessions"]["share_pct"])
    n_props = sum(m["n_apartments_com"] for m in ms)
    n_z = sum(m["n_zumper"] for m in ms)
    ver = sum(m["concessions"]["n_verified"] for m in ms)
    base = sum(m["concessions"]["n_properties"] for m in ms)
    shares.sort()
    med = shares[len(shares) // 2] if len(shares) % 2 else (shares[len(shares) // 2 - 1] + shares[len(shares) // 2]) / 2
    top_str = ", ".join(f"{m['label']} ({pct(m['concessions']['share_pct'])})" for m in top)
    text = (
        f"The {fmt_date(snap['snapshot_date'])} snapshot covers {len(ms)} US metros, {n_props:,} Apartments.com "
        f"properties and {n_z:,} Zumper listings with an advertised price. Across all metros, {ver:,} of "
        f"{base:,} Apartments.com properties ({pct(ver / base * 100)}) advertised a concrete move-in concession "
        f"such as weeks free, a dollar amount off or look-and-lease; generic taglines were not counted. The median "
        f"metro sat at {pct(med)}. The highest shares were in {top_str}; "
        f"the lowest was {low['label']} at {pct(low['concessions']['share_pct'])}. Each metro page shows Studio to "
        f"3BR headline and net-effective asking rents (published only from 20 or more floor plans), the "
        f"Zumper-to-Apartments.com price gap, a 25-row CSV sample with no login, and a calculator for any special. "
        f"Figures are publicly advertised asking rents and specials, not signed leases or private rent rolls."
    )
    gaps = sorted(m["bedrooms"]["1"]["headline_median"] - m["bedrooms"]["1"]["net_effective_median"]
                  for m in ms if m["bedrooms"].get("1", {}).get("published"))
    optional = []
    if gaps:
        optional.append(f"The median gap between 1BR asking and net-effective rent was "
                        f"{usd(gaps[len(gaps) // 2])} a month.")
    optional += ["Snapshots refresh weekly from the same public listings.",
                 "Thirty-day rent cuts appear once four weekly snapshots exist."]
    for sentence in optional:
        if words(text) >= SUMMARY_MIN:
            break
        if words(text + " " + sentence) <= SUMMARY_MAX:
            text += " " + sentence
    n = words(text)
    if not SUMMARY_MIN <= n <= SUMMARY_MAX:
        raise SnapshotError(f"hub summary is {n} words, outside {SUMMARY_MIN}-{SUMMARY_MAX}")
    return text


def metro_faq(m: dict, snap_date: str) -> list[tuple[str, str]]:
    c = m["concessions"]
    city = m["label"]
    rc = m["rent_cuts_30d"]
    one = m["bedrooms"].get("1", {})
    qa = []
    if c.get("share_pct") is not None:
        qa.append((f"How many {city} apartments are offering move-in specials right now?",
                   f"In the {fmt_date(snap_date)} snapshot, {c['n_verified']} of {c['n_properties']} priced "
                   f"Apartments.com properties in {city} ({pct(c['share_pct'])}) advertised a concrete concession. "
                   f"Only specials with a value we can parse count, such as weeks free, months free, a dollar "
                   f"amount off or a look-and-lease deal."))
    if one.get("published"):
        qa.append((f"What is the net-effective rent for a one-bedroom in {city}?",
                   f"The median one-bedroom floor plan advertised {usd(one['headline_median'])} a month. Applying "
                   f"each property's advertised special over a 12-month lease gives a median net-effective rent of "
                   f"{usd(one['net_effective_median'])}, from {one['n']} floor plans. Specials marked 'up to' or "
                   f"'select units' are taken at their largest value, so this is the most a renter could save."))
    if one.get("published") and c.get("median_free_weeks"):
        ex_ask = int(half_up(one["headline_median"]))
        ex_wk = float(c["median_free_weeks"])
        ex_net = int(half_up(ex_ask * (1 - (ex_wk / (52.0 / 12.0)) / 12.0)))
        qa.append((f"How is net-effective rent calculated in {city}?",
                   f"For {city}, net-effective rent spreads each move-in special over a 12-month lease using 52/12 weeks "
                   f"per month. At the {city} 1BR median of {usd(ex_ask)} with {wk(ex_wk)} weeks free, the effective "
                   f"monthly rate works out to {usd(ex_net)} before one-time waived fees."))
    else:
        qa.append((f"How is net-effective rent calculated in {city}?",
                   f"For {city} listings, net-effective rent amortizes weeks free (at 52/12 weeks per month), months free, "
                   f"or dollar credits across a 12-month lease; one-time waived fees stay separate from the monthly rate."))
    if rc.get("unlocked") and rc.get("count") is not None:
        qa.append((f"Are {city} landlords cutting asking rents?",
                   f"Over the 30 days to {fmt_date(snap_date)}, {rc['count']} of {rc['n_matched']} {city} listings seen in "
                   f"earlier snapshots advertised a lower asking rent than their 30-day high."))
    else:
        qa.append((f"Are {city} landlords cutting asking rents?",
                   f"We track {m['n_apartments_com']} Apartments.com properties and {m['n_zumper']} Zumper listings in "
                   f"{city} by listing id, and publish 30-day asking-rent cuts once four weekly snapshots exist. "
                   f"{rc.get('weeks_collected', 1)} of {rc.get('weeks_needed', 4)} weeks are collected, so the first "
                   f"{city} count unlocks on {fmt_date(unlock_date(snap_date, rc))}."))
    qa.append((f"Are {city} figures signed lease rents?",
               f"No. All {m['n_priced']:,} {city} rows from {fmt_date(snap_date)} are publicly advertised asking rents "
               f"and move-in specials on Apartments.com and Zumper, not signed lease transactions, private rent-roll "
               f"data, or pricing advice."))
    qa.append((f"Can I download the {city} data?",
               f"Yes. A 25-row CSV sample of {city} floor plans and listings ({m['slug']}.csv) is free with no login. "
               f"Full weekly {city} exports are available through the Listingrail API (250 listings/mo free; $10-$149/mo "
               f"paid) or managed feeds from $199/mo."))
    return qa


def hub_faq(snap: dict) -> list[tuple[str, str]]:
    ms = snap["metros"]
    return [
        ("Which US cities have the most apartment concessions right now?",
         "Sorted by the share of priced Apartments.com properties advertising a concrete special in the "
         f"{fmt_date(snap['snapshot_date'])} snapshot: "
         + ", ".join(f"{m['label']} {pct(m['concessions']['share_pct'])}" for m in sorted(
             (m for m in ms if m["concessions"].get("share_pct") is not None),
             key=lambda m: -m["concessions"]["share_pct"])[:5]) + "."),
        ("What counts as a concession here?",
         "Only specials with a value we can parse: weeks or months free, a percent off for a set number of months, "
         "a dollar amount off, look-and-lease deals and waived fees. Taglines such as 'ask about our specials', gift "
         "cards and 'rents starting at' prices are not counted."),
        ("How is net-effective rent calculated?",
         "Asking rent times (1 minus free months divided by lease months). Weeks free convert to months at 52/12 "
         "weeks a month; a dollar amount off is divided by the lease length. Waived fees are one-time and do not "
         "change the monthly rent."),
        ("Why are some bedroom medians missing?",
         "A median is shown only when at least 20 floor plans of that size exist in the metro sample, after "
         "removing student, co-living and per-bed plans. Below that, the page shows the count and no number."),
        ("When do the 30-day rent cuts appear?",
         "After four weekly snapshots of the same listing ids. Until then no rent-cut count is published."),
        ("Are these signed lease rents?",
         "No. They are publicly advertised asking rents and move-in specials, not signed leases, not private "
         "rent-roll data and not pricing or legal advice."),
    ]


# ------------------------------------------------------------------ batch gate
def batch_indexing_allowed(batch_num: int, batches_cfg: dict | None, today: str,
                           env_enabled: bool | None = None) -> tuple[bool, str]:
    """Enforce docs/pseo-rules.md rollout gate before a ZIP batch may flip noindex -> index.

    Batch 2 stays strictly noindex until Batch 1 has been live >= 14 days, cleared >= 50%
    Google Search Console indexing, has zero kill-switch triggers, and explicit opt-in is set.
    """
    batches = batches_cfg or {}
    cfg = batches.get(str(batch_num)) or {}
    if env_enabled is None:
        env_enabled = BATCH2_INDEX if batch_num == 2 else (BATCH1_INDEX if batch_num == 1 else False)
    if not env_enabled:
        return False, f"batch {batch_num} env index opt-in not enabled"
    if not cfg.get("indexable", False):
        return False, f"batch {batch_num} config indexable=false"
    if cfg.get("kill_switch_triggered"):
        return False, f"batch {batch_num} kill switch triggered"
    dep = cfg.get("depends_on_batch")
    if dep is not None:
        parent = batches.get(str(dep)) or {}
        if parent.get("kill_switch_triggered"):
            return False, f"parent batch {dep} kill switch triggered"
        live_date = parent.get("live_date")
        min_days = int(cfg.get("min_parent_days_live", 14))
        if not live_date:
            return False, f"parent batch {dep} not live yet (requires >= {min_days} days live)"
        days_live = (date.fromisoformat(today) - date.fromisoformat(str(live_date))).days
        if days_live < min_days:
            return False, f"parent batch {dep} live {days_live} days (< {min_days} days required)"
        total = int(parent.get("gsc_total_pages") or 0)
        indexed = int(parent.get("gsc_indexed_count") or 0)
        min_pct = float(cfg.get("min_parent_gsc_indexed_pct", 50.0))
        pct_indexed = (indexed / total * 100.0) if total > 0 else 0.0
        if total <= 0 or pct_indexed < min_pct:
            return False, f"parent batch {dep} GSC indexed {indexed}/{total} ({pct_indexed:.1f}% < {min_pct:.0f}%)"
    return True, f"batch {batch_num} cleared rollout gate"


def attribution_head_html() -> str:
    """Google Tag Manager (GTM-PQG7BMFT) + first-party gclid/UTM capture persisted through checkout links."""
    return (
        f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});"
        f"var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
        f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})"
        f"(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        "<script>(function(){try{var p=new URLSearchParams(window.location.search);"
        "var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];"
        "var st=JSON.parse(localStorage.getItem('rent_drops_attrib')||'{}');var ch=false;"
        "ks.forEach(function(k){var v=p.get(k);if(v){st[k]=v;ch=true;}});"
        "if(ch){st.captured_at=new Date().toISOString();localStorage.setItem('rent_drops_attrib',JSON.stringify(st));}"
        "window.__RENT_DROPS_ATTRIB__=st;"
        "if(st.gclid){document.addEventListener('DOMContentLoaded',function(){"
        "document.querySelectorAll('a[href*=\"/feeds/\"],a[href*=\"listingrail.com\"]').forEach(function(a){"
        "try{var u=new URL(a.href,window.location.origin);if(!u.searchParams.has('gclid')){u.searchParams.set('gclid',st.gclid);"
        "a.href=u.origin===window.location.origin?(u.pathname+u.search+u.hash):u.toString();}}catch(e){}});});}"
        "}catch(e){}})();</script>"
    )


# ------------------------------------------------------------------ html parts
def head(title: str, desc: str, path: str, jsonld: list, snap_date: str, robots_override: str | None = None) -> str:
    robots = robots_override if robots_override is not None else ("index,follow" if INDEX else "noindex,follow")
    url = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="robots" content="{robots}" />
<link rel="canonical" href="{esc(url)}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{esc(url)}" />
<meta property="article:modified_time" content="{snap_date}" />
<meta name="color-scheme" content="light dark" />
<link rel="preload" href="{BASE}fonts/newsreader-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin />
<link rel="stylesheet" href="{BASE}style.css" />
{attribution_head_html()}
{"".join(f'<script type="application/ld+json">{ld(o)}</script>' for o in jsonld)}
</head>
"""


def masthead(crumbs: list[tuple[str, str | None]], snap_date: str) -> str:
    trail = " <span aria-hidden=\"true\">/</span> ".join(
        f'<a href="{esc(h)}">{esc(t)}</a>' if h else f'<span aria-current="page">{esc(t)}</span>' for t, h in crumbs)
    return f"""<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#main" data-qa-skip>Skip to content</a>
<header class="mast">
  <div class="wrap mast-row">
    <a class="brand" href="{BASE}"><span class="brand-mark" aria-hidden="true"></span>Rent Drops</a>
    <nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
    <span class="mast-date">Snapshot <time datetime="{snap_date}">{fmt_date(snap_date)}</time></span>
  </div>
</header>
"""


def calculator(preset: dict, presets: list[tuple[str, dict]], heading: str, intro: str) -> str:
    p = {"asking": 1500, "lease": 12, "kind": "weeks", "amount": 6, "fees": 0, **preset}
    btns = "".join(
        f'<button type="button" class="chip" data-preset="{esc(json.dumps(v))}">{esc(t)}</button>' for t, v in presets)
    sel = lambda k: " selected" if p["kind"] == k else ""  # noqa: E731
    return f"""<section class="calc" id="calculator" aria-labelledby="calc-h">
  <h2 id="calc-h">{esc(heading)}</h2>
  <p class="lede">{esc(intro)}</p>
  <form data-ner novalidate>
    <div class="calc-grid">
      <div class="calc-in">
        <label>Advertised monthly rent <span class="in-pre"><span aria-hidden="true">$</span><input name="asking" inputmode="decimal" value="{p['asking']}" autocomplete="off" /></span></label>
        <label>Lease term (months) <input name="lease" inputmode="numeric" value="{p['lease']}" autocomplete="off" /></label>
        <label>Concession type
          <select name="kind">
            <option value="weeks"{sel('weeks')}>Weeks free</option>
            <option value="months"{sel('months')}>Months free</option>
            <option value="dollars"{sel('dollars')}>Dollar amount off</option>
            <option value="none"{sel('none')}>No concession</option>
          </select>
        </label>
        <label>Concession amount <span class="in-post"><input name="amount" inputmode="decimal" value="{p['amount']}" autocomplete="off" /><span data-unit>weeks free</span></span></label>
        <label>Waived one-time fees <span class="in-pre"><span aria-hidden="true">$</span><input name="fees" inputmode="decimal" value="{p['fees']}" autocomplete="off" /></span></label>
        {f'<div class="chips" role="group" aria-label="Load a typical special">{btns}</div>' if btns else ''}
      </div>
      <div class="calc-out" aria-live="polite">
        <p class="out-label">Net-effective rent</p>
        <p class="out-big" data-out="net">&nbsp;</p>
        <div class="bar" data-bar aria-hidden="true"><span></span></div>
        <dl class="out-list">
          <div><dt>Monthly discount</dt><dd data-out="discount"></dd></div>
          <div><dt>Free time, in months</dt><dd data-out="free"></dd></div>
          <div><dt>Rent saved over the lease</dt><dd data-out="rent-saving"></dd></div>
          <div><dt>Total saving incl. waived fees</dt><dd data-out="total-saving"></dd></div>
          <div><dt>Rent paid over the lease</dt><dd data-out="lease-total"></dd></div>
          <div><dt>Rise at renewal if asking rent holds</dt><dd data-out="renewal"></dd></div>
        </dl>
        <p class="err" data-error role="alert" hidden></p>
      </div>
    </div>
    <noscript><p class="note">The calculator needs JavaScript. By hand: asking rent x (1 - free months / lease months).</p></noscript>
  </form>
</section>
"""


def bedroom_section(m: dict) -> str:
    pub = published(m)
    hi = max(e["headline_median"] for _, e in pub) * 1.03 if pub else 1.0
    lo = min(e["net_effective_median"] for _, e in pub) * 0.9 if pub else 0.0
    span = max(hi - lo, 1.0)
    scale = lambda v: (v - lo) / span  # noqa: E731
    rows = []
    for b in BEDS:
        e = m["bedrooms"][b]
        if e.get("published"):
            h, n = e["headline_median"], e["net_effective_median"]
            gap = h - n
            psf = f"${e['rent_per_sqft_median']:.2f}" if e.get("rent_per_sqft_median") else "<span class=\"na\">n/a</span>"
            sq = f"{e['sqft_median']:,}" if e.get("sqft_median") else "<span class=\"na\">n/a</span>"
            q = e.get("headline") or {}
            rng = f"{usd(q['p25'])} to {usd(q['p75'])}" if q.get("p25") else ""
            rows.append(f"""<tr>
  <th scope="row">{esc(e['label'])}</th>
  <td class="num">{usd(h)}</td>
  <td class="num strong">{usd(n)}</td>
  <td class="num cut">{'-' + usd(gap) if gap >= 0.5 else '$0'}</td>
  <td class="viz" aria-hidden="true"><span class="dumb" style="--h:{scale(h):.4f};--n:{scale(n):.4f}"><i class="dn"></i><i class="dh"></i></span></td>
  <td class="num">{psf}</td>
  <td class="num">{sq}</td>
  <td class="num">{e['n']:,}</td>
  <td class="rng">{rng}</td>
</tr>""")
        else:
            rows.append(f"""<tr class="held">
  <th scope="row">{esc(e['label'])}</th>
  <td colspan="7" class="held-note">Not shown: {e['n']} floor plan{'s' if e['n'] != 1 else ''} in the sample, below the 20 needed for a median.</td>
  <td class="num">{e['n']:,}</td>
</tr>""")
    removed = m.get("n_plans_removed_per_bed") or 0
    return f"""<section id="bedrooms" aria-labelledby="beds-h">
  <h2 id="beds-h">Headline vs net-effective asking rent by bedroom</h2>
  <p>Median of {m.get('n_floor_plans', 0):,} Apartments.com floor plans{f', after removing {removed:,} student, co-living or per-bed plans' if removed else ''}. Net-effective applies each property's advertised special over a 12-month lease.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Bedroom rent table">
  <table class="beds">
    <thead><tr><th scope="col">Size</th><th scope="col" class="num">Headline</th><th scope="col" class="num">Net-effective</th><th scope="col" class="num">Gap</th><th scope="col" class="viz"><span class="key"><i class="dn"></i>net <i class="dh"></i>headline</span></th><th scope="col" class="num">$/sq ft</th><th scope="col" class="num">Sq ft</th><th scope="col" class="num">Plans (n)</th><th scope="col">Middle half</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
"""


def concession_section(m: dict) -> str:
    c = m["concessions"]
    if c.get("share_pct") is None:
        return ""
    kinds = sorted((c.get("kinds") or {}).items(), key=lambda kv: -kv[1])
    items = "".join(
        f'<li><span class="k-n">{v}</span> {esc(CONCESSION_KINDS.get(k, k.replace("_", " ")))}</li>' for k, v in kinds)
    facts = []
    if c.get("median_free_weeks"):
        facts.append(f"<div><dt>Median free time</dt><dd>{wk(c['median_free_weeks'])} weeks</dd></div>")
    if c.get("max_free_weeks"):
        facts.append(f"<div><dt>Largest free time</dt><dd>{wk(c['max_free_weeks'])} weeks</dd></div>")
    if c.get("median_effective_discount_pct"):
        facts.append(f"<div><dt>Median saving on a year's rent</dt><dd>{pct(c['median_effective_discount_pct'], 1)}</dd></div>")
    if c.get("n_already_net"):
        facts.append(f"<div><dt>Rate already net of the special</dt><dd>{c['n_already_net']} properties</dd></div>")
    share = float(c["share_pct"])
    return f"""<section id="concessions" aria-labelledby="conc-h">
  <h2 id="conc-h">Move-in concessions</h2>
  <div class="conc">
    <div class="conc-share">
      <p class="share-num">{pct(share)}</p>
      <p class="share-cap">of {c['n_properties']} priced Apartments.com properties advertised a concrete special ({c['n_verified']} properties). {c.get('n_with_specials_text', 0) - c['n_verified'] if c.get('n_with_specials_text', 0) > c['n_verified'] else 0} more had special text that did not name a value and were not counted.</p>
      <div class="meter" role="img" aria-label="{pct(share)} of properties"><span style="width:{share:.1f}%"></span></div>
    </div>
    <div>
      <h3>Type of special</h3>
      <ul class="kinds">{items}</ul>
      <dl class="facts">{''.join(facts)}</dl>
    </div>
  </div>
  <p class="note">A property can carry more than one type. 'Up to' and 'select units' specials are read at their largest stated value. Zumper listings have no specials field, so the share uses Apartments.com only.</p>
</section>
"""


def spread_section(m: dict) -> str:
    rows = []
    for b in BEDS:
        s = (m.get("zumper_spread") or {}).get(b)
        label = m["bedrooms"][b]["label"]
        if s:
            rows.append(f"<tr><th scope=\"row\">{esc(label)}</th><td class=\"num\">{usd(s['apartments_com_median'])}</td>"
                        f"<td class=\"num\">{usd(s['zumper_median'])}</td><td class=\"num\">{s['spread_pct']:+.1f}%</td>"
                        f"<td class=\"num\">{s['n_apartments_com']} / {s['n_zumper']}</td></tr>")
        else:
            rows.append(f"<tr class=\"held\"><th scope=\"row\">{esc(label)}</th><td colspan=\"4\" class=\"held-note\">"
                        f"Not compared: fewer than 20 listings of this size on one of the two sites.</td></tr>")
    return f"""<section id="spread" aria-labelledby="spread-h">
  <h2 id="spread-h">Zumper vs Apartments.com listing prices</h2>
  <p>Median listing-level 'from' price on each site, same metro and snapshot. A negative gap means Zumper listings asked less.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Cross-site price table">
  <table>
    <thead><tr><th scope="col">Size</th><th scope="col" class="num">Apartments.com</th><th scope="col" class="num">Zumper</th><th scope="col" class="num">Gap</th><th scope="col" class="num">Listings (n)</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
"""


def cuts_section(m: dict, snap_date: str) -> str:
    rc = m["rent_cuts_30d"]
    if rc.get("unlocked") and rc.get("count") is not None:
        body = (f"<p class=\"cuts-num\">{rc['count']:,} <span>of {rc['n_matched']:,} repeat listings</span></p>"
                f"<p>advertised a lower asking rent than their highest in the 30 days since "
                f"{fmt_date(rc['baseline_date'])}"
                + (f", a median cut of {rc['median_cut_pct']:.1f}%" if rc.get("median_cut_pct") is not None else "")
                + ".</p>")
    else:
        got, need = int(rc.get("weeks_collected", 1)), int(rc.get("weeks_needed", 4))
        ticks = "".join(f'<li class="{"on" if i < got else ""}"><span>Week {i + 1}</span></li>' for i in range(need))
        body = (f"<ol class=\"weeks\" aria-label=\"{got} of {need} weekly snapshots collected\">{ticks}</ol>"
                f"<p>{got} of {need} weekly snapshots collected. A rent cut is the same listing id advertising less "
                f"than its 30-day high, so the first count appears with the snapshot of "
                f"<time datetime=\"{unlock_date(snap_date, rc)}\">{fmt_date(unlock_date(snap_date, rc))}</time>. "
                f"No figure is shown before then.</p>")
    return f"""<section id="rent-cuts" aria-labelledby="cuts-h">
  <h2 id="cuts-h">30-day asking-rent cuts</h2>
  {body}
</section>
"""


def sample_section(m: dict) -> str:
    rows = []
    for r in m["sample_rows"]:
        url = r.get("listing_url") or ""
        name = esc(r.get("property_name") or "")
        # Plain text: the public listing URL stays in the CSV; the page does not send readers to the portals.
        cell = name
        beds = {0: "Studio", "0": "Studio"}.get(r.get("beds"), f"{r.get('beds')}BR" if r.get("beds") != "" else "")
        rows.append(
            f"<tr><td>{cell}</td><td>{esc(r.get('source'))}</td><td>{esc(r.get('zip'))}</td><td>{esc(beds)}</td>"
            f"<td class=\"num\">{usd(r['asking_rent'])}</td>"
            f"<td class=\"num\">{usd(r['net_effective_rent']) if r.get('net_effective_rent') not in ('', None) else '<span class=na>n/a</span>'}</td>"
            f"<td>{esc((r.get('concession_type') or '').replace('_', ' ').replace('+', ', ')) or '<span class=na>none</span>'}</td>"
            f"<td class=\"num\">{esc(wk(r['free_weeks'])) if r.get('free_weeks') not in ('', None) else ''}</td>"
            f"<td class=\"num\">{esc(r.get('sqft'))}</td></tr>")
    csv = f"{CSV_BASE}{m['slug']}.csv"
    already = any(r.get("already_net") == "yes"
                  or (r.get("free_weeks") not in ("", None) and r.get("net_effective_rent") == r.get("asking_rent"))
                  for r in m["sample_rows"])
    already_note = ('<p class="note">Where weeks free are listed but net-effective equals asking, the property says its '
                    'advertised rate already includes the special, so it is not discounted twice.</p>') if already else ""
    return f"""<section id="sample" aria-labelledby="sample-h">
  <h2 id="sample-h">Free 25-row sample</h2>
  <p>{len(m['sample_rows'])} rows from this snapshot: Apartments.com floor plans first, then Zumper listings. Ids, prices and public listing page URLs (in the CSV) only; no agent names, phone numbers or emails. <a class="dl" href="{esc(csv)}">Download {esc(m['slug'])}.csv</a></p>
  <div class="scroll" tabindex="0" role="region" aria-label="Sample rows">
  <table class="sample">
    <thead><tr><th scope="col">Property</th><th scope="col">Source</th><th scope="col">ZIP</th><th scope="col">Size</th><th scope="col" class="num">Asking</th><th scope="col" class="num">Net-effective</th><th scope="col">Special</th><th scope="col" class="num">Weeks free</th><th scope="col" class="num">Sq ft</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
  {already_note}
</section>
"""


def reproduce_section(m: dict | None) -> str:
    loc = m["location"] if m else "Austin, TX"
    slug = m["slug"] if m else "hub"
    snippet = (
        "curl -s https://listingrail.com/v1/listings/search \\\n"
        "  -H \"Authorization: Bearer $LISTINGRAIL_API_KEY\" \\\n"
        "  -H \"Content-Type: application/json\" \\\n"
        f"  -d '{{\"source\":\"apartments-com\",\"location\":\"{loc}\",\"type\":\"rent\",\"limit\":100}}'"
    )
    actors = " and ".join(
        f'<a href="{esc(utm(u, "apify", slug))}" rel="noopener">{esc(n)}</a>' for n, u in APIFY_ACTORS.values())
    return f"""<section id="reproduce" aria-labelledby="rep-h">
  <h2 id="rep-h">Reproduce this snapshot</h2>
  <p>The same pull, from the Listingrail API (repeat with <code>"source":"zumper"</code>). The free tier covers 250 listings a month; see the <a href="{esc(utm(LISTINGRAIL_DOCS, 'docs', slug))}" rel="noopener">API docs</a>.</p>
  <pre class="code"><code>{esc(snippet)}</code></pre>
  <p>Or run the self-serve Apify actors: {actors}.</p>
</section>
"""


def cta_section(slug: str) -> str:
    feeds = utm(FEEDS_URL + "#real-estate", "cta", slug)
    lr = utm(LISTINGRAIL_PRICING, "cta", slug)
    zum = utm(APIFY_ACTORS["zumper"][1], "cta", slug)
    return f"""<section class="cta" id="get-data" aria-labelledby="cta-h">
  <h2 id="cta-h">Get the full weekly data</h2>
  <div class="cta-rows">
    <div class="cta-row primary">
      <div><h3>Managed feed</h3><p>Every metro, weekly CSV, JSON or webhook with rent-cut diffs. $199, $499 or $999 a month, month to month.</p></div>
      <a class="btn" href="{esc(feeds)}">See feed plans</a>
    </div>
    <div class="cta-row">
      <div><h3>Listingrail API</h3><p>Query Apartments.com, Zumper and other portals yourself. Free 250 listings a month; $10, $49 or $149 a month after that.</p></div>
      <a class="btn ghost" href="{esc(lr)}" rel="noopener">Listingrail pricing</a>
    </div>
    <div class="cta-row">
      <div><h3>Apify actors</h3><p>Pay per run on Apify, no subscription.</p></div>
      <a class="btn ghost" href="{esc(zum)}" rel="noopener">Open on Apify</a>
    </div>
  </div>
</section>
"""


def faq_html(qa: list[tuple[str, str]]) -> str:
    items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in qa)
    return f"""<section id="faq" aria-labelledby="faq-h">
  <h2 id="faq-h">Questions</h2>
  <div class="faq">{items}</div>
</section>
"""


def method_html(method: dict) -> str:
    return f"""<section id="method" aria-labelledby="method-h">
  <h2 id="method-h">Method</h2>
  <p class="label-strong">{esc(method['label'])}</p>
  <dl class="method">
    <div><dt>Net-effective rent</dt><dd>{esc(method.get('net_effective_formula', ''))}</dd></div>
    <div><dt>Concession value</dt><dd>{esc(method.get('concession_value', ''))}</dd></div>
    <div><dt>Already-net rates</dt><dd>{esc(method.get('already_net', ''))}</dd></div>
    <div><dt>Concession share</dt><dd>{esc(method.get('concession_share_basis', ''))}</dd></div>
    <div><dt>Bedroom medians</dt><dd>Published only from {esc(method.get('bedroom_floor_n', 20))} or more floor plans. {esc(method.get('per_bed_filter', ''))}</dd></div>
    <div><dt>Rent cuts</dt><dd>{esc(method.get('rent_cuts', ''))}</dd></div>
  </dl>
</section>
"""


def footer(snap: dict) -> str:
    return f"""<footer class="foot">
  <div class="wrap">
    <p>Sources: publicly advertised listings on Apartments.com and Zumper, captured <time datetime="{snap['snapshot_date']}">{fmt_date(snap['snapshot_date'])}</time> through the Listingrail API. Not affiliated with either site. {esc(snap['method']['label'])}</p>
    <p><a href="{BASE}">All metros</a> · <a href="/feeds/">Data feeds</a> · <a href="/">Apify actor catalog</a></p>
  </div>
</footer>
<script type="module" src="{BASE}calc.mjs"></script>
</body>
</html>
"""


# ------------------------------------------------------------------ pages
def dataset_ld(name: str, desc: str, url: str, snap: dict, csv: str | None, place: str | None, n: int) -> dict:
    o = {
        "@context": "https://schema.org", "@type": "Dataset", "name": name, "description": desc, "url": url,
        "dateModified": snap["snapshot_date"], "temporalCoverage": snap["snapshot_date"],
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": "Listingrail", "url": "https://listingrail.com/"},
        "measurementTechnique": "Publicly advertised asking rents and move-in specials; strict concession regex; "
                                "medians from 20 or more floor plans",
        "variableMeasured": ["concession share", "headline asking rent", "net-effective asking rent",
                             "rent per square foot", "weeks free"],
        "size": f"{n} priced listings",
        "keywords": ["apartment concessions", "net effective rent", "asking rent", "rent drops"],
    }
    if place:
        o["spatialCoverage"] = {"@type": "Place", "name": place}
    else:
        o["spatialCoverage"] = {"@type": "Place", "name": "United States"}
    if csv:
        o["distribution"] = [{"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + csv}]
    return o


def faq_ld(qa) -> dict:
    return {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in qa]}


def crumbs_ld(items: list[tuple[str, str]]) -> dict:
    return {"@context": "https://schema.org", "@type": "BreadcrumbList",
            "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                for i, (n, u) in enumerate(items)]}


def neighbours(m: dict, metros: list[dict], k: int = 6) -> list[dict]:
    same = [x for x in metros if x["state"] == m["state"] and x["slug"] != m["slug"]]
    rest = [x for x in metros if x["state"] != m["state"] and x["slug"] != m["slug"]]
    idx = {x["slug"]: i for i, x in enumerate(metros)}
    rest.sort(key=lambda x: abs(idx[x["slug"]] - idx[m["slug"]]))
    return (same + rest)[:k]


def highlights_section(m: dict, snap: dict) -> str:
    ms = snap["metros"]
    city = m["label"]
    c = m["concessions"]
    bullets = []
    # 1. Concession rank among tracked metros
    with_share = sorted([x for x in ms if x["concessions"].get("share_pct") is not None],
                        key=lambda x: (-x["concessions"]["share_pct"], x["slug"]))
    if c.get("share_pct") is not None and with_share:
        rank = next((i + 1 for i, x in enumerate(with_share) if x["slug"] == m["slug"]), None)
        shares = sorted(x["concessions"]["share_pct"] for x in with_share)
        med = shares[len(shares) // 2]
        diff = c["share_pct"] - med
        rel = f"{abs(diff):.1f} points above" if diff > 0.05 else (f"{abs(diff):.1f} points below" if diff < -0.05 else "right at")
        if rank is not None:
            bullets.append(
                f"<strong>National concession rank:</strong> {esc(city)} ranks #{rank} of {len(with_share)} tracked "
                f"US metros at {pct(c['share_pct'])} ({c['n_verified']} of {c['n_properties']} properties), {rel} "
                f"the {len(with_share)}-metro median of {pct(med)}."
            )
    # 2. 1BR net-effective rank
    one = m["bedrooms"].get("1", {})
    with_1br = sorted([x for x in ms if x["bedrooms"].get("1", {}).get("published")],
                      key=lambda x: (-x["bedrooms"]["1"]["net_effective_median"], x["slug"]))
    if one.get("published") and with_1br:
        r1 = next((i + 1 for i, x in enumerate(with_1br) if x["slug"] == m["slug"]), None)
        if r1 is not None:
            gap = one["headline_median"] - one["net_effective_median"]
            bullets.append(
                f"<strong>1BR pricing position:</strong> {esc(city)} sits #{r1} of {len(with_1br)} metros by 1BR "
                f"net-effective rent ({usd(one['net_effective_median'])}/mo vs {usd(one['headline_median'])}/mo "
                f"asking, a {usd(gap)}/mo concession discount across {one['n']} floor plans)."
            )
    # 3. ZIP spread and top advertised specials from sample_rows (whitelisted fields only)
    zips = sorted({str(r.get("zip") or "").strip() for r in m["sample_rows"] if str(r.get("zip") or "").strip()})
    rents = [r["asking_rent"] for r in m["sample_rows"] if r.get("asking_rent")]
    if zips and rents:
        bullets.append(
            f"<strong>Sampled ZIP coverage:</strong> the 25-row {esc(city)} sample spans {len(zips)} ZIP codes "
            f"({esc(', '.join(zips[:6]))}{'...' if len(zips) > 6 else ''}) with asking rents from "
            f"{usd(min(rents))} to {usd(max(rents))}."
        )
    deals = [r for r in m["sample_rows"] if r.get("concession_verified") == "yes" and r.get("property_name") and r.get("asking_rent")]
    deals.sort(key=lambda r: (-(float(r["free_weeks"]) if r.get("free_weeks") not in ("", None) else 0.0), -float(r["asking_rent"])))
    for r in deals[:3]:
        beds_lbl = {0: "Studio", "0": "Studio"}.get(r.get("beds"), f"{r.get('beds')}BR" if r.get("beds") != "" else "unit")
        fw_txt = f"{wk(r['free_weeks'])} weeks free" if r.get("free_weeks") not in ("", None) else (r.get("concession_type") or "verified special").replace("_", " ")
        net_txt = f" ({usd(r['net_effective_rent'])} net-effective)" if r.get("net_effective_rent") not in ("", None) else ""
        zip_txt = f" in ZIP {esc(r['zip'])}" if r.get("zip") else ""
        bullets.append(
            f"<strong>Observed {esc(city)} special:</strong> {esc(r['property_name'])}{zip_txt} listed a {esc(beds_lbl)} "
            f"at {usd(r['asking_rent'])} asking with {esc(fw_txt)}{net_txt}."
        )
    if not bullets:
        return ""
    items = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""<section id="highlights" aria-labelledby="hi-h">
  <h2 id="hi-h">{esc(city)} market highlights</h2>
  <ul class="highlights">{items}</ul>
</section>
"""


def submarkets_hub_section(m: dict, subs: list[dict]) -> str:
    """Top Submarkets & ZIPs hub rendered on parent metro pages (Charlotte, Nashville, Tampa, Orlando, Raleigh)."""
    if not subs:
        return ""
    city = m["label"]
    ordered = sorted(subs, key=lambda s: (-(s["concessions"].get("share_pct") or -1), -s["n_apartments_com"], s["slug"]))
    rows = []
    na = '<span class="na">n/a</span>'
    for s in ordered:
        c = s["concessions"]
        sp = s.get("metro_spread") or {}
        pp = sp.get("concession_share_spread_pp")
        if pp is None:
            pp_html = na
        elif pp > 0.05:
            pp_html = f'<span class="delta-up">+{pp:.1f} pp</span>'
        elif pp < -0.05:
            pp_html = f'<span class="delta-dn">{pp:.1f} pp</span>'
        else:
            pp_html = "0.0 pp"
        one = s["bedrooms"].get("1", {})
        two = s["bedrooms"].get("2", {})
        one_net = usd(one["net_effective_median"]) if one.get("published") else na
        two_net = usd(two["net_effective_median"]) if two.get("published") else na
        fw = f"{wk(c['median_free_weeks'])} wk" if c.get("median_free_weeks") else na
        cluster_tag = " (2-ZIP)" if s.get("is_cluster") else ""
        href = f"{BASE}{m['slug']}/{s['slug']}/"
        rows.append(
            f'<tr>'
            f'<th scope="row"><a href="{esc(href)}">{esc(s["name"])}</a>'
            f'<span class="zip-tag">{esc(s["zip_display"])}{cluster_tag}</span></th>'
            f'<td class="num">{s["n_apartments_com"]}</td>'
            f'<td class="num">{pct(c["share_pct"]) if c.get("share_pct") is not None else na}</td>'
            f'<td class="num">{pp_html}</td>'
            f'<td class="num">{fw}</td>'
            f'<td class="num strong">{one_net}</td>'
            f'<td class="num">{two_net}</td>'
            f'</tr>'
        )
    return f"""<section id="submarkets" aria-labelledby="submarkets-h">
  <h2 id="submarkets-h">Top Submarkets &amp; ZIPs in {esc(city)}</h2>
  <p>Exact-ZIP Apartments.com submarket benchmarks ({len(ordered)} verified submarkets, each clearing 60 or more priced properties with strict postal-code matching; adjacent ZIPs are never silently blended, and 2-ZIP clusters are labeled explicitly).</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Top submarkets and ZIPs in {esc(city)}">
  <table class="subhub">
    <thead><tr>
      <th scope="col">Submarket &amp; ZIP</th>
      <th scope="col" class="num">Exact props</th>
      <th scope="col" class="num">With special</th>
      <th scope="col" class="num">vs. metro</th>
      <th scope="col" class="num">Median free</th>
      <th scope="col" class="num">1BR net-eff.</th>
      <th scope="col" class="num">2BR net-eff.</th>
    </tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
"""


def metro_page(m: dict, snap: dict, submarkets: list[dict] | None = None) -> str:
    d = snap["snapshot_date"]
    city = m["label"]
    c = m["concessions"]
    one = m["bedrooms"].get("1", {})
    year = date.fromisoformat(d).year
    title = f"{city} apartment concessions & net-effective rent ({fmt_date(d)})"
    if len(title) > 70:
        title = f"{city} apartment concessions & net-effective rent {year}"
    bits = []
    if c.get("share_pct") is not None:
        bits.append(f"{pct(c['share_pct'])} of {c['n_properties']} properties advertise move-in specials")
    if one.get("published"):
        bits.append(f"1BR {usd(one['headline_median'])} asking, {usd(one['net_effective_median'])} net-effective")
    desc = f"{city}, {fmt_date(d)}: " + "; ".join(bits) + ". Studio-3BR medians, free 25-row CSV, calculator."
    path = f"{BASE}{m['slug']}/"
    summary = summary_text(m, d)
    qa = metro_faq(m, d)
    csv = f"{CSV_BASE}{m['slug']}.csv"
    jsonld = [
        dataset_ld(f"{city} apartment asking rents and move-in concessions, {d}", summary, SITE + path, snap, csv,
                   city, m["n_priced"]),
        faq_ld(qa),
        crumbs_ld([("Rent Drops", BASE), (city, path)]),
    ]
    presets = []
    if one.get("published"):
        presets.append((f"{city} 1BR median", {"asking": round(one["headline_median"]), "kind": "weeks",
                                               "amount": wk(c["median_free_weeks"]) if c.get("median_free_weeks") else 0}))
    for b in ("0", "2"):
        e = m["bedrooms"][b]
        if e.get("published"):
            presets.append((f"{e['label']} median", {"asking": round(e["headline_median"])}))
    preset = {}
    if one.get("published"):
        preset["asking"] = round(one["headline_median"])
    if c.get("median_free_weeks"):
        preset["amount"] = wk(c["median_free_weeks"])
    near = neighbours(m, snap["metros"])
    near_html = "".join(
        f'<li><a href="{BASE}{x["slug"]}/">{esc(x["label"])}</a>'
        + (f' <span>{pct(x["concessions"]["share_pct"])}</span>' if x["concessions"].get("share_pct") is not None else "")
        + "</li>" for x in near)
    lead_facts = []
    if c.get("share_pct") is not None:
        lead_facts.append(f"<div><dt>With a concrete special</dt><dd>{pct(c['share_pct'])}</dd></div>")
    if one.get("published"):
        lead_facts.append(f"<div><dt>1BR net-effective</dt><dd>{usd(one['net_effective_median'])}</dd></div>")
    if c.get("median_free_weeks"):
        lead_facts.append(f"<div><dt>Median free time</dt><dd>{wk(c['median_free_weeks'])} wk</dd></div>")
    lead_facts.append(f"<div><dt>Priced listings</dt><dd>{m['n_priced']:,}</dd></div>")
    return (
        head(title, desc, path, jsonld, d)
        + masthead([("All metros", BASE), (city, None)], d)
        + f"""<main id="main" class="wrap">
<article>
<div class="lead">
  <h1>{esc(city)} apartment concessions and net-effective rents</h1>
  <p class="dateline">Snapshot <time datetime="{d}">{fmt_date(d)}</time> · {m['n_apartments_com']} Apartments.com properties ({m.get('n_floor_plans', 0):,} floor plans) and {m['n_zumper']} Zumper listings · publicly advertised asking rents</p>
  <div class="lead-grid">
    <p class="answer" id="summary">{esc(summary)}</p>
    <dl class="lead-facts">{''.join(lead_facts)}</dl>
  </div>
</div>
{bedroom_section(m)}
{submarkets_hub_section(m, submarkets or [])}
{concession_section(m)}
{highlights_section(m, snap)}
{cuts_section(m, d)}
{spread_section(m)}
{sample_section(m)}
{faq_html(qa)}
</article>
{calculator(preset, presets, f'Net-effective rent calculator for {city}', 'Type the advertised rent and special from any listing. Prefilled with this metro’s 1BR median asking rent and the median free time among properties that offer one, so it shows a typical deal rather than the metro-wide median above.')}
{cta_section(m['slug'])}
{reproduce_section(m)}
{method_html(snap['method'])}
<nav class="near" aria-labelledby="near-h"><h2 id="near-h">Nearby and similar metros</h2><ul>{near_html}</ul><p><a href="{BASE}">All {len(snap['metros'])} metros</a></p></nav>
</main>
"""
        + footer(snap)
    )


def hub_page(snap: dict) -> str:
    d = snap["snapshot_date"]
    ms = snap["metros"]
    summary = hub_summary(snap)
    qa = hub_faq(snap)
    title = f"US apartment concessions & net-effective rents: {len(ms)} metros ({fmt_date(d)})"
    desc = (f"Weekly benchmark of move-in specials and net-effective asking rents in {len(ms)} US metros from "
            f"Apartments.com and Zumper. Studio-3BR medians, free CSV samples, calculator.")
    jsonld = [dataset_ld(f"US metro apartment concessions and net-effective asking rents, {d}", summary, SITE + BASE,
                         snap, None, None, sum(m["n_priced"] for m in ms)),
              faq_ld(qa), crumbs_ld([("Rent Drops", BASE)])]
    rows = []
    for m in sorted(ms, key=lambda m: -(m["concessions"].get("share_pct") or -1)):
        c = m["concessions"]
        one = m["bedrooms"].get("1", {})
        sh = c.get("share_pct")
        fw = c.get("median_free_weeks")
        oh = one.get("headline_median") if one.get("published") else None
        on = one.get("net_effective_median") if one.get("published") else None
        na = '<span class="na">n/a</span>'
        rows.append(
            f'<tr data-metro="{esc(m["label"])}" data-share="{sh if sh is not None else ""}" data-weeks="{fw or ""}" '
            f'data-head="{oh or ""}" data-net="{on or ""}" data-n="{m["n_priced"]}">'
            f'<th scope="row"><a href="{BASE}{m["slug"]}/">{esc(m["label"])}</a></th>'
            f'<td class="num">{pct(sh) if sh is not None else na}</td>'
            f'<td class="bar-cell" aria-hidden="true"><span class="mini" style="width:{(sh or 0):.1f}%"></span></td>'
            f'<td class="num">{wk(fw) + " wk" if fw else na}</td>'
            f'<td class="num">{usd(oh) if oh else na}</td>'
            f'<td class="num strong">{usd(on) if on else na}</td>'
            f'<td class="num">{m["n_priced"]:,}</td></tr>')
    sortbtn = lambda key, label, t="num": f'<button type="button" data-key="{key}" data-type="{t}">{label}</button>'  # noqa: E731
    return (
        head(title, desc, BASE, jsonld, d)
        + masthead([("All metros", None)], d)
        + f"""<main id="main" class="wrap">
<div class="lead">
  <h1>Apartment concessions and net-effective rents in {len(ms)} US metros</h1>
  <p class="dateline">Snapshot <time datetime="{d}">{fmt_date(d)}</time> · {sum(m['n_apartments_com'] for m in ms):,} Apartments.com properties and {sum(m['n_zumper'] for m in ms):,} Zumper listings · publicly advertised asking rents · updated weekly</p>
  <p class="answer" id="summary">{esc(summary)}</p>
</div>
<aside style="margin:24px 0;padding:12px 16px;border-left:3px solid currentColor;background:rgba(127,127,127,.08);border-radius:8px"><strong>Query live listings in Claude or Cursor via MCP.</strong> The <a href="https://mcpize.com/mcp/real-estate-listings">Real Estate Listings MCP server</a> answers listing questions inside your assistant from Zillow, Realtor.com, Zumper, Apartments.com and 13 more portals, free for 50 calls a month and with no portal login.</aside>
<section id="metros" aria-labelledby="metros-h">
  <h2 id="metros-h">All metros</h2>
  <p>Sorted by concession share. Select a column heading to re-sort. 1BR figures are medians of Apartments.com floor plans; n/a means fewer than 20 plans.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Metro table">
  <table class="hub" data-sortable>
    <thead><tr>
      <th scope="col">{sortbtn('metro', 'Metro', 'text')}</th>
      <th scope="col" class="num" aria-sort="descending">{sortbtn('share', 'With a special')}</th>
      <th scope="col" class="bar-cell"><span class="sr">Share bar</span></th>
      <th scope="col" class="num">{sortbtn('weeks', 'Median free')}</th>
      <th scope="col" class="num">{sortbtn('head', '1BR asking')}</th>
      <th scope="col" class="num">{sortbtn('net', '1BR net-effective')}</th>
      <th scope="col" class="num">{sortbtn('n', 'Listings')}</th>
    </tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
{calculator({}, [('6 weeks free', {'kind': 'weeks', 'amount': 6}), ('1 month free', {'kind': 'months', 'amount': 1}), ('$500 off', {'kind': 'dollars', 'amount': 500})], 'Net-effective rent and concession calculator', 'Turn any advertised special into a monthly net-effective rent and a total saving over the lease.')}
<section id="rent-cuts" aria-labelledby="cuts-h">
  <h2 id="cuts-h">30-day asking-rent cuts</h2>
  <p>Rent cuts compare the same listing ids week to week. They appear on each metro page once four weekly snapshots exist{f", from {fmt_date(unlock_date(d, ms[0]['rent_cuts_30d']))}" if not ms[0]['rent_cuts_30d'].get('unlocked') else ''}. Until then no count is published.</p>
</section>
{cta_section('hub')}
{reproduce_section(None)}
{method_html(snap['method'])}
{faq_html(qa)}
</main>
"""
        + footer(snap)
    )


# ------------------------------------------------------------------ sunbelt zip / submarket pages
ZIP_SAMPLE_FIELDS = (
    "zip", "property_name", "beds", "sqft", "asking_rent", "concession_text",
    "free_weeks", "net_effective_rent", "rent_per_sqft", "snapshot_date",
    "concession_verified", "concession_type", "already_net", "listing_id", "listing_url",
)
REQUIRED_ZIP = (
    "batch", "metro_slug", "metro_label", "city", "state", "slug", "name", "label",
    "zips", "zip_display", "is_cluster", "snapshot_date", "n_apartments_com", "n_priced",
    "exact_zip_filter", "concessions", "bedrooms", "metro_spread", "rent_cuts_30d",
    "sample_rows", "sample_csv",
)


def validate_zip_snapshot(zsnap: dict) -> None:
    for k in ("snapshot_date", "method", "submarkets"):
        if k not in zsnap:
            raise SnapshotError(f"zip snapshot is missing '{k}'")
    d = zsnap["snapshot_date"]
    date.fromisoformat(d)
    min_exact = int(zsnap.get("min_exact_properties", 60))
    seen = set()
    batch_dates: dict[str, str] = {}
    for s in zsnap["submarkets"]:
        for k in REQUIRED_ZIP:
            if k not in s:
                raise SnapshotError(f"{s.get('slug', '?')}: missing '{k}'")
        key = (s["metro_slug"], s["slug"])
        if not re.fullmatch(r"[a-z0-9-]+", s["slug"]) or key in seen:
            raise SnapshotError(f"bad or duplicate submarket slug {key!r}")
        seen.add(key)
        sd = s.get("snapshot_date")
        try:
            date.fromisoformat(str(sd))
        except ValueError:
            raise SnapshotError(f"{key}: bad snapshot_date {sd!r}")
        bkey = str(s.get("batch"))
        if bkey in batch_dates and batch_dates[bkey] != sd:
            raise SnapshotError(f"{key}: snapshot_date {sd} != batch {bkey} date {batch_dates[bkey]}")
        batch_dates[bkey] = sd
        if s["n_apartments_com"] < min_exact:
            raise SnapshotError(f"{key}: n_apartments_com={s['n_apartments_com']} < {min_exact}")
        if not s["exact_zip_filter"].get("strict_postal_match"):
            raise SnapshotError(f"{key}: strict_postal_match is not true")
        if len(s["zips"]) > 1 and not s["is_cluster"]:
            raise SnapshotError(f"{key}: multi-ZIP submarket must set is_cluster=true")
        rc = s["rent_cuts_30d"]
        if not rc.get("unlocked") and rc.get("count") is not None:
            raise SnapshotError(f"{key}: rent-cut count present while locked")
        for b in BEDS:
            e = s["bedrooms"].get(b)
            if e is None:
                raise SnapshotError(f"{key}: bedroom bucket {b} missing")
            if e.get("published") and e.get("n", 0) < 20:
                raise SnapshotError(f"{key}: bucket {b} published with n={e.get('n')}")
        for row in s["sample_rows"]:
            if row.get("snapshot_date") != sd:
                raise SnapshotError(f"{key}: sample row dated {row.get('snapshot_date')} != {sd}")
            extra = set(row) - set(ZIP_SAMPLE_FIELDS)
            if extra:
                raise SnapshotError(f"{key}: sample row has unexpected fields {sorted(extra)}")


def _fmt_pp(pp: float | None) -> str:
    if pp is None:
        return "n/a"
    return f"+{pp:.1f} pp" if pp > 0 else f"{pp:.1f} pp"


def _fmt_usd_diff(val: float | None) -> str:
    if val is None:
        return "n/a"
    if abs(val) < 0.5:
        return "$0"
    return f"+{usd(val)}" if val > 0 else f"-{usd(abs(val))}"


def zip_summary_text(sub: dict, snap_date: str) -> str:
    """130-170 word front-loaded citable summary comparing exact-ZIP figures against parent metro."""
    c = sub["concessions"]
    sp = sub["metro_spread"]
    label = sub["label"]
    metro = sub["metro_label"]
    when = fmt_date(snap_date)
    ez = sub["exact_zip_filter"]
    pub = published(sub)
    one = sub["bedrooms"].get("1", {})
    two = sub["bedrooms"].get("2", {})
    scope_desc = (
        f"explicit 2-ZIP cluster {sub['zip_display']}" if sub["is_cluster"] else f"exact ZIP {sub['zip_display']}"
    )
    core = [
        f"In the {when} {metro} snapshot for {sub['name']} ({scope_desc}), {sub['n_apartments_com']} priced "
        f"Apartments.com properties and {sub.get('n_floor_plans', 0):,} floor plans passed strict postal-code matching.",
    ]
    if c.get("share_pct") is not None and sp.get("metro_concession_share_pct") is not None:
        pp = sp["concession_share_spread_pp"]
        direction = (
            f"{abs(pp):.1f} percentage points above" if pp > 0.05
            else (f"{abs(pp):.1f} percentage points below" if pp < -0.05 else "even with")
        )
        core.append(
            f"{pct(c['share_pct'])} of {sub['zip_display']} properties ({c['n_verified']} of {c['n_properties']}) "
            f"advertised a verified move-in concession, {direction} the {metro} metro average of "
            f"{pct(sp['metro_concession_share_pct'])}."
        )
    if c.get("median_free_weeks"):
        max_bit = f" (up to {wk(c['max_free_weeks'])} weeks free)" if c.get("max_free_weeks") else ""
        core.append(f"Among {sub['name']} specials offering free time, the median was {wk(c['median_free_weeks'])} weeks free{max_bit}.")
    if one.get("published"):
        gap1 = one["headline_median"] - one["net_effective_median"]
        s1 = (sp.get("bedrooms") or {}).get("1")
        vs_m = ""
        if s1 and s1.get("net_effective_diff_usd") is not None:
            d1 = s1["net_effective_diff_usd"]
            vs_m = f", {_fmt_usd_diff(d1)} vs {metro}"
        core.append(
            f"Median 1BR asking rent in {sub['zip_display']} was {usd(one['headline_median'])}/mo "
            f"({usd(one['net_effective_median'])} net-effective, {usd(gap1)} less{vs_m}, n={one['n']})."
        )
    if two.get("published"):
        gap2 = two["headline_median"] - two["net_effective_median"]
        core.append(
            f"Median 2BR asking rent was {usd(two['headline_median'])}/mo, or {usd(two['net_effective_median'])} "
            f"net-effective (-{usd(gap2)}/mo across {two['n']} plans)."
        )
    optional = []
    if sub.get("rent_per_sqft_median"):
        m_psf = sp.get("metro_rent_per_sqft")
        psf_bit = f" versus ${m_psf:.2f}/sq ft across {metro}" if m_psf else ""
        optional.append(f"Median asking rent per square foot in {sub['name']} was ${sub['rent_per_sqft_median']:.2f}{psf_bit}.")
    if ez.get("n_neighbor_dropped"):
        optional.append(
            f"Strict postal filtering excluded {ez['n_neighbor_dropped']} neighboring-ZIP properties from the portal response "
            f"({ez['exact_purity_pct']:.1f}% exact-ZIP purity)."
        )
    if sub["is_cluster"]:
        parts = " and ".join(f"{z}: {cnt}" for z, cnt in (ez.get("per_zip_counts") or {}).items())
        optional.append(f"This 2-ZIP cluster explicitly combines {parts} exact properties to clear the 60-property floor.")
    if len(pub) < 4:
        held = [sub["bedrooms"][b]["label"] for b in BEDS if not sub["bedrooms"][b].get("published")]
        optional.append(f"Medians for {', '.join(held)} are held until at least 20 floor plans exist.")
    optional.append(f"All {label} figures are publicly advertised asking rents and move-in specials, not signed lease transactions.")
    optional.append(f"A sanitized 25-row Excel-ready CSV sample for {sub['zip_display']} downloads below with no login.")
    optional.append(f"Weekly snapshots track {sub['name']} listing IDs to unlock 30-day rent cuts at week four.")

    text = " ".join(core)
    for s in optional:
        if words(text) >= SUMMARY_MIN:
            break
        if words(text + " " + s) <= SUMMARY_MAX:
            text += " " + s
    n = words(text)
    if not SUMMARY_MIN <= n <= SUMMARY_MAX:
        # Trim or pad deterministically if edge-case wording drifts by a few words
        if n > SUMMARY_MAX:
            parts = text.split(". ")
            while len(parts) > 2 and words(". ".join(parts)) > SUMMARY_MAX:
                parts.pop()
            text = ". ".join(parts)
            if not text.endswith("."):
                text += "."
        n = words(text)
    if not SUMMARY_MIN <= n <= SUMMARY_MAX:
        raise SnapshotError(f"{sub['metro_slug']}/{sub['slug']}: summary is {n} words, outside {SUMMARY_MIN}-{SUMMARY_MAX}")
    return text


def zip_spread_section(sub: dict, parent_metro: dict) -> str:
    sp = sub["metro_spread"]
    c = sub["concessions"]
    metro = sub["metro_label"]
    pp = sp.get("concession_share_spread_pp")
    one_sp = (sp.get("bedrooms") or {}).get("1")
    two_sp = (sp.get("bedrooms") or {}).get("2")
    na = '<span class="na">n/a</span>'

    # Strip card 1: concession share spread
    pp_cls = " accent" if (pp is not None and abs(pp) >= 15) else ""
    pp_cap = (
        f"{pct(c['share_pct'])} in {sub['zip_display']} vs {pct(sp['metro_concession_share_pct'])} in {metro}"
        if (c.get("share_pct") is not None and sp.get("metro_concession_share_pct") is not None) else "Metro comparison"
    )
    # Strip card 2: 1BR net-effective spread (or 2BR if 1BR held)
    if one_sp:
        card2_k = f"1BR net-effective vs {sub['city']}"
        card2_v = _fmt_usd_diff(one_sp["net_effective_diff_usd"]) + "/mo"
        card2_sub = f"{usd(one_sp['submarket_net_effective'])} vs {usd(one_sp['metro_net_effective'])} metro ({one_sp['net_effective_diff_pct']:+.1f}%)"
    elif two_sp:
        card2_k = f"2BR net-effective vs {sub['city']}"
        card2_v = _fmt_usd_diff(two_sp["net_effective_diff_usd"]) + "/mo"
        card2_sub = f"{usd(two_sp['submarket_net_effective'])} vs {usd(two_sp['metro_net_effective'])} metro ({two_sp['net_effective_diff_pct']:+.1f}%)"
    else:
        card2_k = "1BR net-effective vs metro"
        card2_v = "n/a"
        card2_sub = "Requires >=20 plans in both"

    # Strip card 3: 2BR net-effective spread or $/sqft spread
    if two_sp and one_sp:
        card3_k = f"2BR net-effective vs {sub['city']}"
        card3_v = _fmt_usd_diff(two_sp["net_effective_diff_usd"]) + "/mo"
        card3_sub = f"{usd(two_sp['submarket_net_effective'])} vs {usd(two_sp['metro_net_effective'])} metro ({two_sp['net_effective_diff_pct']:+.1f}%)"
    elif sp.get("rent_per_sqft_spread") is not None:
        card3_k = f"Asking $/sq ft vs {sub['city']}"
        card3_v = f"{sp['rent_per_sqft_spread']:+.2f}/sf"
        card3_sub = f"${sp['submarket_rent_per_sqft']:.2f} vs ${sp['metro_rent_per_sqft']:.2f} metro"
    else:
        card3_k = "Exact-ZIP purity"
        card3_v = f"{sub['exact_zip_filter']['exact_purity_pct']:.1f}%"
        card3_sub = f"{sub['n_apartments_com']} exact rows kept"

    # Underwriting explanation tailored to actual spread regime
    if pp is not None and pp <= -20:
        why = (
            f"Why {sub['name']} ({sub['zip_display']}) trails the {metro} metro concession average by {abs(pp):.1f} points: "
            f"metro-wide Apartments.com results skew toward newer outer-ring lease-ups advertising 6–12 weeks free, while "
            f"strict postal filtering in {sub['zip_display']} captures stabilized Class B/C and infill properties alongside "
            f"active lease-ups—preventing underwriting models from over-assuming metro-wide free rent."
        )
    elif pp is not None and pp >= 5:
        why = (
            f"Why {sub['name']} ({sub['zip_display']}) runs {pp:.1f} points above the {metro} metro baseline: "
            f"concentrated new multifamily deliveries inside {sub['zip_display']} are competing directly on move-in specials, "
            f"pushing concessions above the broader {sub['city']} market average."
        )
    else:
        why = (
            f"Concession breadth in {sub['name']} ({sub['zip_display']}) sits {abs(pp):.1f} percentage points "
            f"{'below' if (pp or 0) < 0 else 'above'} the broader {metro} sample, showing how exact-ZIP comp sets diverge "
            f"from metro-level averages once neighboring ZIPs are filtered out."
        )

    trows = [
        f"<tr><th scope=\"row\">Properties with verified concession</th>"
        f"<td class=\"num strong\">{pct(c['share_pct']) if c.get('share_pct') is not None else na}</td>"
        f"<td class=\"num\">{pct(sp['metro_concession_share_pct']) if sp.get('metro_concession_share_pct') is not None else na}</td>"
        f"<td class=\"num\">{esc(_fmt_pp(pp))}</td></tr>"
    ]
    if sp.get("submarket_median_free_weeks") is not None or sp.get("metro_median_free_weeks") is not None:
        fw_d = sp.get("free_weeks_spread")
        fw_txt = f"{fw_d:+.1f} wk" if fw_d is not None else na
        trows.append(
            f"<tr><th scope=\"row\">Median free time (where offered)</th>"
            f"<td class=\"num\">{wk(sp['submarket_median_free_weeks']) + ' wk' if sp.get('submarket_median_free_weeks') else na}</td>"
            f"<td class=\"num\">{wk(sp['metro_median_free_weeks']) + ' wk' if sp.get('metro_median_free_weeks') else na}</td>"
            f"<td class=\"num\">{fw_txt}</td></tr>"
        )
    for b in ("0", "1", "2", "3"):
        bs = (sp.get("bedrooms") or {}).get(b)
        if bs:
            trows.append(
                f"<tr><th scope=\"row\">{esc(bs['label'])} asking median</th>"
                f"<td class=\"num\">{usd(bs['submarket_headline'])}</td>"
                f"<td class=\"num\">{usd(bs['metro_headline'])}</td>"
                f"<td class=\"num\">{esc(_fmt_usd_diff(bs['headline_diff_usd']))} ({bs['headline_diff_pct']:+.1f}%)</td></tr>"
            )
            trows.append(
                f"<tr><th scope=\"row\">{esc(bs['label'])} net-effective median</th>"
                f"<td class=\"num strong\">{usd(bs['submarket_net_effective'])}</td>"
                f"<td class=\"num\">{usd(bs['metro_net_effective'])}</td>"
                f"<td class=\"num\">{esc(_fmt_usd_diff(bs['net_effective_diff_usd']))} ({bs['net_effective_diff_pct']:+.1f}%)</td></tr>"
            )
    if sp.get("submarket_rent_per_sqft") is not None and sp.get("metro_rent_per_sqft") is not None:
        trows.append(
            f"<tr><th scope=\"row\">Median asking rent per sq ft</th>"
            f"<td class=\"num\">${sp['submarket_rent_per_sqft']:.2f}</td>"
            f"<td class=\"num\">${sp['metro_rent_per_sqft']:.2f}</td>"
            f"<td class=\"num\">{sp['rent_per_sqft_spread']:+.2f}</td></tr>"
        )

    return f"""<section id="metro-spread" aria-labelledby="spread-h">
  <h2 id="spread-h">{esc(sub['name'])} ({esc(sub['zip_display'])}) vs. {esc(metro)} metro spread</h2>
  <p>{esc(why)}</p>
  <div class="spread-strip">
    <div class="spread-cell"><p class="spread-k">Concession share vs. {esc(sub['city'])}</p><p class="spread-v{pp_cls}">{esc(_fmt_pp(pp))}</p><p class="spread-sub">{esc(pp_cap)}</p></div>
    <div class="spread-cell"><p class="spread-k">{esc(card2_k)}</p><p class="spread-v">{esc(card2_v)}</p><p class="spread-sub">{esc(card2_sub)}</p></div>
    <div class="spread-cell"><p class="spread-k">{esc(card3_k)}</p><p class="spread-v">{esc(card3_v)}</p><p class="spread-sub">{esc(card3_sub)}</p></div>
  </div>
  <div class="scroll" tabindex="0" role="region" aria-label="Submarket versus metro comparison table">
  <table>
    <thead><tr><th scope="col">Metric</th><th scope="col" class="num">{esc(sub['zip_display'])}</th><th scope="col" class="num">{esc(metro)}</th><th scope="col" class="num">Spread</th></tr></thead>
    <tbody>{''.join(trows)}</tbody>
  </table>
  </div>
</section>
"""


def zip_highlights_section(sub: dict, siblings: list[dict]) -> str:
    """Unique per-ZIP underwriting highlights, strict postal purity breakdown, and top local comps."""
    c = sub["concessions"]
    ez = sub["exact_zip_filter"]
    metro = sub["metro_label"]
    bullets = []

    # 1. Rank within parent metro's tracked submarkets
    ranked_conc = sorted(siblings, key=lambda x: (-(x["concessions"].get("share_pct") or -1), x["slug"]))
    rk = next((i + 1 for i, x in enumerate(ranked_conc) if x["slug"] == sub["slug"]), None)
    if rk is not None and c.get("share_pct") is not None:
        bullets.append(
            f"<strong>{esc(sub['city'])} submarket rank:</strong> {esc(sub['label'])} ranks #{rk} of {len(ranked_conc)} "
            f"tracked {esc(metro)} submarkets by concession breadth at {pct(c['share_pct'])} ({c['n_verified']} of "
            f"{c['n_properties']} exact-ZIP properties)."
        )

    # 2. Strict postal-code filtering audit
    dropped_neighbors = {}
    for zs in ez.get("per_zip_stats") or []:
        for nz, cnt in (zs.get("top_neighbor_zips_dropped") or {}).items():
            if nz not in sub["zips"]:
                dropped_neighbors[nz] = dropped_neighbors.get(nz, 0) + cnt
    top_drop = ", ".join(f"{nz} ({cnt})" for nz, cnt in sorted(dropped_neighbors.items(), key=lambda kv: (-kv[1], kv[0]))[:4])
    if sub["is_cluster"]:
        split_txt = ", ".join(f"ZIP {z}: {cnt} properties" for z, cnt in (ez.get("per_zip_counts") or {}).items())
        bullets.append(
            f"<strong>Explicit 2-ZIP cluster boundary:</strong> {esc(sub['name'])} combines {esc(split_txt)} "
            f"({sub['n_apartments_com']} deduplicated exact properties; {ez['n_neighbor_dropped']} out-of-cluster rows "
            f"discarded{f', led by {esc(top_drop)}' if top_drop else ''})."
        )
    else:
        bullets.append(
            f"<strong>Strict postal-code purity:</strong> {ez['exact_purity_pct']:.1f}% of in-state portal rows matched "
            f"ZIP {esc(sub['zip_display'])} exactly ({sub['n_apartments_com']} kept; {ez['n_neighbor_dropped']} adjacent-ZIP "
            f"rows dropped{f', including {esc(top_drop)}' if top_drop else ''})."
        )

    # 3. Asking rent & $/sqft span from the 25-row ZIP sample
    rents = [r["asking_rent"] for r in sub["sample_rows"] if r.get("asking_rent")]
    psfs = [r["rent_per_sqft"] for r in sub["sample_rows"] if r.get("rent_per_sqft") not in ("", None)]
    if rents:
        psf_span = f" and ${min(psfs):.2f} to ${max(psfs):.2f}/sq ft" if psfs else ""
        bullets.append(
            f"<strong>{esc(sub['zip_display'])} sample rent range:</strong> the 25-row {esc(sub['name'])} CSV spans "
            f"{usd(min(rents))} to {usd(max(rents))}/mo asking{psf_span}."
        )

    # 4. Top 5 observed local property comps (concessions first, then lowest asking $/sqft for low-concession ZIPs)
    verified_deals = [r for r in sub["sample_rows"] if r.get("concession_verified") == "yes" and r.get("property_name")]
    verified_deals.sort(key=lambda r: (-(float(r["free_weeks"]) if r.get("free_weeks") not in ("", None) else 0.0), -float(r["asking_rent"])))
    shown_ids = set()
    for r in verified_deals[:4]:
        shown_ids.add(r["listing_id"])
        beds_lbl = {0: "Studio", "0": "Studio"}.get(r.get("beds"), f"{r.get('beds')}BR" if r.get("beds") != "" else "unit")
        sq_txt = f", {int(r['sqft']):,} sq ft" if r.get("sqft") not in ("", None) else ""
        spec_txt = r.get("concession_text") or (
            f"{wk(r['free_weeks'])} weeks free" if r.get("free_weeks") not in ("", None)
            else (r.get("concession_type") or "verified special").replace("_", " ")
        )
        net_txt = f"{usd(r['net_effective_rent'])}/mo net-effective" if r.get("net_effective_rent") not in ("", None) else ""
        bullets.append(
            f"<strong>Observed {esc(r['zip'])} special — {esc(r['property_name'])}:</strong> {esc(beds_lbl)}{sq_txt} "
            f"at {usd(r['asking_rent'])}/mo asking with {esc(spec_txt)} ({net_txt})."
        )
    # Add non-concession baseline comps if fewer than 4 verified deals (keeps low-concession ZIPs rich and unique)
    if len(shown_ids) < 4:
        others = [r for r in sub["sample_rows"] if r["listing_id"] not in shown_ids and r.get("property_name")]
        others.sort(key=lambda r: (float(r["rent_per_sqft"]) if r.get("rent_per_sqft") not in ("", None) else 999.0, float(r["asking_rent"])))
        for r in others[: 4 - len(shown_ids)]:
            beds_lbl = {0: "Studio", "0": "Studio"}.get(r.get("beds"), f"{r.get('beds')}BR" if r.get("beds") != "" else "unit")
            sq_txt = f" ({int(r['sqft']):,} sq ft, ${float(r['rent_per_sqft']):.2f}/sq ft)" if r.get("sqft") and r.get("rent_per_sqft") else ""
            bullets.append(
                f"<strong>Observed {esc(r['zip'])} baseline comp — {esc(r['property_name'])}:</strong> {esc(beds_lbl)}{sq_txt} "
                f"advertised at {usd(r['asking_rent'])}/mo with no parsed move-in concession."
            )

    items = "".join(f"<li>{b}</li>" for b in bullets)
    return f"""<section id="highlights" aria-labelledby="hi-h">
  <h2 id="hi-h">{esc(sub['name'])} ({esc(sub['zip_display'])}) underwriting highlights</h2>
  <ul class="highlights">{items}</ul>
</section>
"""


def zip_sample_section(sub: dict) -> str:
    rows = []
    for r in sub["sample_rows"]:
        beds = {0: "Studio", "0": "Studio"}.get(r.get("beds"), f"{r.get('beds')}BR" if r.get("beds") != "" else "")
        spec = esc(r.get("concession_text") or "") or '<span class="na">none</span>'
        psf = f"${float(r['rent_per_sqft']):.2f}" if r.get("rent_per_sqft") not in ("", None) else '<span class="na">n/a</span>'
        fw = esc(wk(r["free_weeks"])) if r.get("free_weeks") not in ("", None) else ""
        rows.append(
            f"<tr><td>{esc(r.get('property_name') or '')}</td>"
            f"<td>{esc(r.get('zip'))}</td>"
            f"<td>{esc(beds)}</td>"
            f"<td class=\"num\">{esc(r.get('sqft'))}</td>"
            f"<td class=\"num\">{usd(r['asking_rent'])}</td>"
            f"<td class=\"num strong\">{usd(r['net_effective_rent'])}</td>"
            f"<td>{spec}</td>"
            f"<td class=\"num\">{fw}</td>"
            f"<td class=\"num\">{psf}</td></tr>"
        )
    csv_href = sub["sample_csv"]
    csv_name = csv_href.rsplit("/", 1)[-1]
    already = any(r.get("already_net") == "yes" for r in sub["sample_rows"])
    already_note = (
        '<p class="note">Where weeks free appear but net-effective equals asking, the property states its advertised '
        'rate already reflects the concession and is never discounted twice.</p>'
    ) if already else ""
    return f"""<section id="sample" aria-labelledby="sample-h">
  <h2 id="sample-h">Free 25-row Excel-ready CSV sample for {esc(sub['zip_display'])}</h2>
  <p>{len(sub['sample_rows'])} exact-ZIP Apartments.com floor plans from {esc(sub['name'])} ({esc(sub['zip_display'])}). Sanitized columns for Excel underwriting (ZIP, property, beds, sq ft, asking rent, parsed concession phrase, free weeks, net-effective rent, $/sq ft, snapshot date); no raw portal blobs, agent names, emails or phone numbers. <a class="dl" href="{esc(csv_href)}">Download {esc(csv_name)}</a></p>
  <div class="scroll" tabindex="0" role="region" aria-label="25-row ZIP sample table">
  <table class="sample">
    <thead><tr><th scope="col">Property</th><th scope="col">ZIP</th><th scope="col">Size</th><th scope="col" class="num">Sq ft</th><th scope="col" class="num">Asking</th><th scope="col" class="num">Net-eff.</th><th scope="col">Parsed special</th><th scope="col" class="num">Free wk</th><th scope="col" class="num">$/sq ft</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
  {already_note}
</section>
"""


def zip_compare_section(sub: dict) -> str:
    return f"""<section id="compare" aria-labelledby="cmp-h">
  <h2 id="cmp-h">How this {esc(sub['zip_display'])} benchmark compares</h2>
  <p>Public advertised rent-comp benchmarks compared with paid multifamily data suites and asking-only tools for {esc(sub['name'])} underwriting.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Multifamily data source comparison">
  <table class="bench">
    <thead><tr><th scope="col">Provider</th><th scope="col">Published price</th><th scope="col">ZIP concessions</th><th scope="col">Free CSV sample</th><th scope="col">Contract terms</th></tr></thead>
    <tbody>
      <tr><th scope="row">Rent Drops &amp; Managed Feeds (this dataset)</th><td>Free public ZIP sample; $199–$999/mo feeds (2 mo free annual) or $0–$149/mo API</td><td>Strict-regex parsed weeks/months/$-off + net-effective medians</td><td>Yes — 25 rows per ZIP, zero login</td><td>Month-to-month or optional annual prepaid; flat team rate</td></tr>
      <tr><th scope="row">HelloData</th><td>$300/user/mo Standard; per-unit Portfolio quote</td><td>Yes (automated rent &amp; concession comps)</td><td>No public ZIP CSV</td><td>Per-seat subscription / sales-gated portfolio tier</td></tr>
      <tr><th scope="row">RentCast API</th><td>$0 (50 reqs) to $74–$449/mo + overages</td><td>No move-in concession parsing</td><td>No ZIP concession CSV</td><td>API call tier + per-request overages</td></tr>
      <tr><th scope="row">Rentometer</th><td>$59–$199/yr</td><td>No (asking-rent estimates only)</td><td>Email-gated single lookup</td><td>Annual individual plan</td></tr>
      <tr><th scope="row">Enterprise CRE suites (CoStar, Yardi, ALN, ApartmentIQ, Radix)</th><td>Custom enterprise quote ($500+/mo/seat and up)</td><td>Yes (varies by operator participation)</td><td>No</td><td>Annual contracts and custom procurement</td></tr>
    </tbody>
  </table>
  </div>
</section>
"""


def zip_faq(sub: dict, snap_date: str) -> list[tuple[str, str]]:
    c = sub["concessions"]
    sp = sub["metro_spread"]
    rc = sub["rent_cuts_30d"]
    one = sub["bedrooms"].get("1", {})
    two = sub["bedrooms"].get("2", {})
    label = sub["label"]
    metro = sub["metro_label"]
    when = fmt_date(snap_date)
    qa = []

    qa.append((
        f"What share of apartments in {label} offer move-in concessions right now?",
        f"In the {when} snapshot of {label}, {c['n_verified']} of {c['n_properties']} exact-ZIP Apartments.com "
        f"properties ({pct(c['share_pct'])}) advertised a concrete move-in special. That is {_fmt_pp(sp['concession_share_spread_pp'])} "
        f"compared with the {metro} metro average of {pct(sp['metro_concession_share_pct'])}."
    ))

    if one.get("published"):
        qa.append((
            f"What is the 1BR net-effective rent in {label}?",
            f"The median 1BR floor plan in {label} asked {usd(one['headline_median'])}/mo and worked out to "
            f"{usd(one['net_effective_median'])}/mo net-effective over a 12-month lease across {one['n']} floor plans "
            f"(a {usd(one['headline_median'] - one['net_effective_median'])}/mo concession gap)."
        ))
    elif two.get("published"):
        qa.append((
            f"What is the 2BR net-effective rent in {label}?",
            f"1BR medians in {label} are held because fewer than 20 non-student 1BR floor plans were present ({one['n']} plans). "
            f"The median 2BR floor plan asked {usd(two['headline_median'])}/mo and worked out to "
            f"{usd(two['net_effective_median'])}/mo net-effective across {two['n']} floor plans."
        ))

    if sub["is_cluster"]:
        counts_txt = " and ".join(f"{cnt} in {z}" for z, cnt in (sub["exact_zip_filter"].get("per_zip_counts") or {}).items())
        qa.append((
            f"Why does {sub['name']} combine ZIPs {sub['zip_display']}?",
            f"Each ZIP was queried independently and filtered strictly to postal_code == target_zip ({counts_txt}). "
            f"Combining these two adjacent ZIPs explicitly clears our 60-property statistical floor without silently "
            f"blending surrounding neighborhoods into a single-ZIP label."
        ))
    else:
        ez = sub["exact_zip_filter"]
        qa.append((
            f"Why does {label} differ from the {metro} metro concession average?",
            f"Portal searches for a whole metro skew toward outer-ring lease-up communities advertising aggressive specials. "
            f"Our {label} benchmark keeps only exact postal_code == {sub['zip_display']} rows ({sub['n_apartments_com']} kept, "
            f"{ez['n_neighbor_dropped']} adjacent-ZIP rows dropped), showing actual submarket concession breadth."
        ))

    if rc.get("unlocked") and rc.get("count") is not None:
        qa.append((
            f"Are landlords in {label} cutting asking rents?",
            f"Over the window ending {when}, {rc['count']} of {rc['n_matched']} tracked {label} properties advertised "
            f"a lower asking rent than their 30-day high."
        ))
    else:
        qa.append((
            f"When do 30-day rent cuts unlock for {label}?",
            f"We track all {sub['n_apartments_com']} {label} listing IDs weekly and never fabricate rent cuts on day one. "
            f"{rc.get('weeks_collected', 1)} of {rc.get('weeks_needed', 4)} weekly snapshots are stored, so verified "
            f"30-day rent cuts unlock on {fmt_date(unlock_date(snap_date, rc))}."
        ))

    qa.append((
        f"Are {label} rent figures signed lease transactions?",
        f"No. All {sub['n_apartments_com']} {label} properties reflect publicly advertised asking rents and public "
        f"move-in specials on Apartments.com as of {when}—not signed lease transactions, private rent-roll pooling, "
        f"or pricing recommendations."
    ))

    csv_name = sub["sample_csv"].rsplit("/", 1)[-1]
    qa.append((
        f"Can I export {label} rent comps to Excel without logging in?",
        f"Yes. Download the sanitized 25-row CSV ({csv_name}) directly from this page with no email or account. "
        f"For weekly full-ZIP exports across {metro}, managed feeds start at $199/mo month-to-month ($1,990/yr annual "
        f"with 2 months free) or self-serve via the Listingrail API from $0–$149/mo."
    ))
    return qa


def underwriting_calculator(sub: dict) -> str:
    c = sub["concessions"]
    one = sub["bedrooms"].get("1", {})
    two = sub["bedrooms"].get("2", {})
    base_asking = round(one["headline_median"]) if one.get("published") else (round(two["headline_median"]) if two.get("published") else 1800)
    base_wk = wk(c["median_free_weeks"]) if c.get("median_free_weeks") else 4
    presets = []
    if one.get("published"):
        presets.append((f"{sub['zip_display']} 1BR median", {"asking": round(one["headline_median"]), "kind": "weeks", "amount": base_wk, "units": 100}))
    if two.get("published"):
        presets.append((f"{sub['zip_display']} 2BR median", {"asking": round(two["headline_median"]), "kind": "weeks", "amount": base_wk, "units": 100}))
    presets.append(("1 unit (renter)", {"asking": base_asking, "kind": "weeks", "amount": base_wk, "units": 1}))
    presets.append(("2 months free (200 units)", {"asking": base_asking, "kind": "months", "amount": 2, "units": 200}))
    btns = "".join(
        f'<button type="button" class="chip" data-preset="{esc(json.dumps(v))}">{esc(t)}</button>' for t, v in presets
    )
    return f"""<section class="calc" id="calculator" aria-labelledby="calc-h">
  <h2 id="calc-h">Underwriting concession burn-off calculator for {esc(sub['label'])}</h2>
  <p class="lede">Model Year-1 net-effective rent, Gross Potential Rent (GPR) concession drag across a deal's unit count, and Year-2 renewal jump when specials burn off.</p>
  <form data-ner novalidate>
    <div class="calc-grid">
      <div class="calc-in">
        <label>Advertised monthly rent <span class="in-pre"><span aria-hidden="true">$</span><input name="asking" inputmode="decimal" value="{base_asking}" autocomplete="off" /></span></label>
        <label>Lease term (months) <input name="lease" inputmode="numeric" value="12" autocomplete="off" /></label>
        <label>Units modeled (GPR) <input name="units" inputmode="numeric" value="100" autocomplete="off" /></label>
        <label>Concession type
          <select name="kind">
            <option value="weeks" selected>Weeks free</option>
            <option value="months">Months free</option>
            <option value="dollars">Dollar amount off</option>
            <option value="none">No concession</option>
          </select>
        </label>
        <label>Concession amount <span class="in-post"><input name="amount" inputmode="decimal" value="{base_wk}" autocomplete="off" /><span data-unit>weeks free</span></span></label>
        <label class="full-span">Waived one-time fees <span class="in-pre"><span aria-hidden="true">$</span><input name="fees" inputmode="decimal" value="0" autocomplete="off" /></span></label>
        <div class="chips" role="group" aria-label="Load an underwriting preset">{btns}</div>
      </div>
      <div class="calc-out" aria-live="polite">
        <p class="out-label">Year-1 net-effective rent</p>
        <p class="out-big" data-out="net">&nbsp;</p>
        <div class="bar" data-bar aria-hidden="true"><span></span></div>
        <dl class="out-list">
          <div><dt>Monthly discount (GPR drag)</dt><dd data-out="discount"></dd></div>
          <div><dt>Year-1 GPR concession loss</dt><dd data-out="gpr-loss"></dd></div>
          <div><dt>Year-1 effective GPR</dt><dd data-out="gpr-effective"></dd></div>
          <div><dt>Free time, in months</dt><dd data-out="free"></dd></div>
          <div><dt>Rent saved per unit (lease)</dt><dd data-out="rent-saving"></dd></div>
          <div><dt>Total saving incl. waived fees</dt><dd data-out="total-saving"></dd></div>
          <div><dt>Rent paid per unit (lease)</dt><dd data-out="lease-total"></dd></div>
          <div><dt>Year-2 burn-off rise at renewal</dt><dd data-out="renewal"></dd></div>
        </dl>
        <p class="err" data-error role="alert" hidden></p>
      </div>
    </div>
    <noscript><p class="note">The calculator needs JavaScript. By hand: asking rent x (1 - free months / lease months).</p></noscript>
  </form>
</section>
"""


def zip_cta_section(sub: dict) -> str:
    campaign = f"{sub['metro_slug']}-{sub['slug']}"
    feeds = utm(FEEDS_URL + "#real-estate", "cta", campaign)
    lr = utm(LISTINGRAIL_PRICING, "cta", campaign)
    apts = utm(APIFY_ACTORS["apartments-com"][1], "cta", campaign)
    return f"""<section class="cta" id="get-data" aria-labelledby="cta-h">
  <h2 id="cta-h">Automate weekly {esc(sub['zip_display'])} &amp; {esc(sub['city'])} rent comps</h2>
  <div class="cta-rows">
    <div class="cta-row primary">
      <div>
        <h3>Managed B2B Real Estate Feed</h3>
        <p>Full weekly property &amp; floor-plan CSV, JSON, or webhook feeds for your target Sunbelt ZIPs with 30-day rent-cut diffs. $199, $499 or $999 a month, month to month — zero seat fees.</p>
        <p class="annual-note">Annual prepaid option (2 months free): $1,990/yr Starter · $4,990/yr Pro · $9,990/yr Dedicated via Stripe.</p>
      </div>
      <a class="btn" href="{esc(feeds)}">See feed plans</a>
    </div>
    <div class="cta-row">
      <div><h3>Listingrail API</h3><p>Pull bare-ZIP Apartments.com, Zumper and 15+ portal searches on demand. Free 250 listings/mo; $10, $49 or $149/mo paid.</p></div>
      <a class="btn ghost" href="{esc(lr)}" rel="noopener">Listingrail pricing</a>
    </div>
    <div class="cta-row">
      <div><h3>Apartments.com Rent Monitor (Apify)</h3><p>Pay-per-run self-serve scraper for custom ZIP lists, no subscription.</p></div>
      <a class="btn ghost" href="{esc(apts)}" rel="noopener">Open on Apify</a>
    </div>
  </div>
</section>
"""


def zip_reproduce_section(sub: dict) -> str:
    campaign = f"{sub['metro_slug']}-{sub['slug']}"
    z0 = sub["zips"][0]
    snippet = (
        "curl -s https://listingrail.com/v1/listings/search \\\n"
        "  -H \"Authorization: Bearer $LISTINGRAIL_API_KEY\" \\\n"
        "  -H \"Content-Type: application/json\" \\\n"
        f"  -d '{{\"source\":\"apartments-com\",\"location\":\"{z0}\",\"type\":\"rent\",\"limit\":100}}'"
    )
    extra_z = f" (repeat with <code>\"location\":\"{sub['zips'][1]}\"</code> and filter each response to exact <code>postal_code</code>)" if sub["is_cluster"] else f" (then filter strictly to <code>postal_code == \"{z0}\"</code>)"
    return f"""<section id="reproduce" aria-labelledby="rep-h">
  <h2 id="rep-h">Reproduce this {esc(sub['zip_display'])} snapshot</h2>
  <p>Run the exact bare 5-digit ZIP query against the Listingrail API{extra_z}. Free tier includes 250 listings/mo; see the <a href="{esc(utm(LISTINGRAIL_DOCS, 'docs', campaign))}" rel="noopener">API docs</a>.</p>
  <pre class="code"><code>{esc(snippet)}</code></pre>
</section>
"""


def zip_page(sub: dict, zip_snap: dict, parent_metro: dict, siblings: list[dict], indexable: bool) -> str:
    d = sub["snapshot_date"]
    snap_ctx = {**zip_snap, "snapshot_date": d}
    year = date.fromisoformat(d).year
    metro = sub["metro_label"]
    c = sub["concessions"]
    sp = sub["metro_spread"]
    one = sub["bedrooms"].get("1", {})
    two = sub["bedrooms"].get("2", {})

    title = f"{sub['name']} ({sub['zip_display']}) {sub['city']} rent concessions {year}"
    if len(title) > 60:
        title = f"{sub['name']} ({sub['zip_display']}) rent concessions {year}"
    if len(title) > 60:
        title = f"{sub['city']} {sub['zip_display']} rent concessions ({year})"

    bed_bit = ""
    if one.get("published"):
        bed_bit = f"1BR {usd(one['headline_median'])} ask / {usd(one['net_effective_median'])} net"
    elif two.get("published"):
        bed_bit = f"2BR {usd(two['headline_median'])} ask / {usd(two['net_effective_median'])} net"
    bed_sep = f"; {bed_bit}" if bed_bit else ""
    desc = (
        f"{sub['name']} ({sub['zip_display']}, {sub['state']}): {pct(c['share_pct'])} of {c['n_properties']} props "
        f"offer specials ({_fmt_pp(sp['concession_share_spread_pp'])} vs {sub['city']}){bed_sep}. Free 25-row CSV."
    )
    if len(desc) > 160:
        desc = (
            f"ZIP {sub['zip_display']} ({sub['city']}, {sub['state']}): {pct(c['share_pct'])} of {c['n_properties']} "
            f"props offer specials ({_fmt_pp(sp['concession_share_spread_pp'])} vs metro){bed_sep}. Free CSV."
        )
    if len(desc) > 160:
        desc = (
            f"ZIP {sub['zip_display']} ({sub['city']}, {sub['state']}): {pct(c['share_pct'])} of {c['n_properties']} "
            f"props with specials ({_fmt_pp(sp['concession_share_spread_pp'])}){bed_sep}."
        )

    path = f"{BASE}{sub['metro_slug']}/{sub['slug']}/"
    parent_path = f"{BASE}{sub['metro_slug']}/"
    summary = zip_summary_text(sub, d)
    qa = zip_faq(sub, d)
    jsonld = [
        dataset_ld(
            f"{sub['label']} ({metro}) apartment concessions & net-effective rents, {d}",
            summary,
            SITE + path,
            snap_ctx,
            sub["sample_csv"],
            f"{sub['name']}, ZIP {sub['zip_display']}, {metro}",
            sub["n_apartments_com"],
        ),
        faq_ld(qa),
        crumbs_ld([("Rent Drops", BASE), (metro, parent_path), (sub["label"], path)]),
    ]

    lead_facts = [
        f"<div><dt>With a concrete special</dt><dd>{pct(c['share_pct'])}</dd></div>",
        f"<div><dt>vs. {esc(sub['city'])} metro</dt><dd>{esc(_fmt_pp(sp['concession_share_spread_pp']))}</dd></div>",
    ]
    if one.get("published"):
        lead_facts.append(f"<div><dt>1BR net-effective</dt><dd>{usd(one['net_effective_median'])}</dd></div>")
    elif two.get("published"):
        lead_facts.append(f"<div><dt>2BR net-effective</dt><dd>{usd(two['net_effective_median'])}</dd></div>")
    lead_facts.append(f"<div><dt>Exact-ZIP properties</dt><dd>{sub['n_apartments_com']:,}</dd></div>")

    cluster_callout = ""
    if sub["is_cluster"]:
        split = " · ".join(f"ZIP {z}: {cnt} properties" for z, cnt in (sub["exact_zip_filter"].get("per_zip_counts") or {}).items())
        cluster_callout = (
            f'<p class="cluster-note"><strong>Explicit 2-ZIP submarket cluster ({esc(sub["zip_display"])}):</strong> '
            f'{esc(sub.get("cluster_reason") or "Adjacent ZIPs combined explicitly to clear the 60-property floor.")} '
            f'({esc(split)}.)</p>'
        )

    sib_html = "".join(
        f'<li><a href="{BASE}{sub["metro_slug"]}/{x["slug"]}/">{esc(x["name"])} ({esc(x["zip_display"])})</a>'
        f' <span>{pct(x["concessions"]["share_pct"])}</span></li>'
        for x in sorted(siblings, key=lambda item: (-(item["concessions"].get("share_pct") or -1), item["slug"]))
        if x["slug"] != sub["slug"]
    )

    robots = "index,follow" if indexable else "noindex,follow"
    return (
        head(title, desc, path, jsonld, d, robots_override=robots)
        + masthead([("All metros", BASE), (metro, parent_path), (sub["label"], None)], d)
        + f"""<main id="main" class="wrap">
<article>
<div class="lead lead-zip">
  <h1>{esc(sub['label'])} rent concessions</h1>
  <p class="dateline">Snapshot <time datetime="{d}">{fmt_date(d)}</time> · {sub['n_apartments_com']} exact-ZIP Apartments.com properties ({sub.get('n_floor_plans', 0):,} floor plans) · {esc(metro)} · publicly advertised asking rents</p>
  <div class="lead-grid">
    <p class="answer" id="summary">{esc(summary)}</p>
    <dl class="lead-facts">{''.join(lead_facts)}</dl>
  </div>
  {cluster_callout}
</div>
{zip_spread_section(sub, parent_metro)}
{bedroom_section(sub)}
{concession_section(sub)}
{zip_highlights_section(sub, siblings)}
{cuts_section(sub, d)}
{zip_sample_section(sub)}
{zip_compare_section(sub)}
{faq_html(qa)}
</article>
{underwriting_calculator(sub)}
{zip_cta_section(sub)}
{zip_reproduce_section(sub)}
{method_html(zip_snap['method'])}
<nav class="near" aria-labelledby="near-h"><h2 id="near-h">Other tracked {esc(metro)} submarkets</h2><ul>{sib_html}</ul><p><a href="{parent_path}">Back to {esc(metro)} overview</a> · <a href="{BASE}">All 50 US metros</a></p></nav>
</main>
"""
        + footer(snap_ctx)
    )


def zip_sitemap_xml(subs: list[dict], snap_date: str) -> str:
    items = "\n".join(
        f"  <url>\n    <loc>{esc(SITE + BASE + s['metro_slug'] + '/' + s['slug'] + '/')}</loc>\n"
        f"    <lastmod>{esc(snap_date)}</lastmod>\n    <changefreq>weekly</changefreq>\n  </url>"
        for s in subs
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + "\n</urlset>\n"


def check_page(page: str) -> None:
    """Red-line guard: no contact data in rendered HTML."""
    text = re.sub(r'<script type="application/ld\+json">.*?</script>', "", page, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    hit = CONTACT_RE.search(text)
    if hit:
        raise SnapshotError(f"contact-like text in page: {hit.group(0)!r}")


class _AuditPage(HTMLParser):
    SKIP = {"script", "style", "nav", "header", "footer", "noscript"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta: dict[str, str] = {}
        self.links: list[str] = []
        self.ld: list[str] = []
        self.canonical: str | None = None
        self.title = ""
        self._stack: list[str] = []
        self._buf: list[str] = []
        self._article: list[str] = []
        self._in_title = False
        self._ld: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and a.get("name"):
            self.meta[a["name"].lower()] = a.get("content") or ""
        elif tag == "link" and a.get("rel") == "canonical":
            self.canonical = a.get("href")
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])
        elif tag == "title":
            self._in_title = True
        elif tag == "script" and a.get("type") == "application/ld+json":
            self._ld = []
        if tag in self.SKIP or tag == "article":
            self._stack.append(tag)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False
        if tag == "script" and self._ld is not None:
            self.ld.append("".join(self._ld))
            self._ld = None
        if self._stack and self._stack[-1] == tag:
            self._stack.pop()

    def handle_data(self, data):
        if self._in_title:
            self.title += data
        if self._ld is not None:
            self._ld.append(data)
        if not any(t in self.SKIP for t in self._stack):
            self._buf.append(data)
            if "article" in self._stack:
                self._article.append(data)

    @property
    def text(self) -> str:
        return " ".join(" ".join(self._article or self._buf).split())


def _shingles(text: str, n: int = 5) -> set[str]:
    w = re.findall(r"[\w$£€%.,-]+", text.lower())
    return {" ".join(w[i : i + n]) for i in range(max(len(w) - n + 1, 0))}


def _ld_nodes(p: _AuditPage) -> list[dict]:
    out = []
    for raw in p.ld:
        try:
            d = json.loads(raw)
        except ValueError:
            continue
        items = d.get("@graph", [d]) if isinstance(d, dict) else (d if isinstance(d, list) else [])
        out += [node for node in items if isinstance(node, dict)]
    return out


def _ld_types(node: dict) -> list[str]:
    t = node.get("@type")
    return [str(x) for x in t] if isinstance(t, list) else ([str(t)] if t else [])


def pseo_audit(batch: dict[str, str]) -> dict[str, list[str]]:
    """Run the income-engine pseo.audit() gate across a batch of rendered pages."""
    pages: dict[str, _AuditPage] = {}
    for u, h in batch.items():
        p = _AuditPage()
        p.feed(h)
        pages[u] = p
    sh = {u: _shingles(p.text) for u, p in pages.items()}
    titles: dict[str, list[str]] = {}
    descs: dict[str, list[str]] = {}
    for u, p in pages.items():
        titles.setdefault(" ".join(p.title.split()).lower(), []).append(u)
        descs.setdefault(p.meta.get("description", "").lower(), []).append(u)

    report: dict[str, list[str]] = {}
    for u, p in pages.items():
        s = sh[u]
        bad: list[str] = []
        host = re.sub(r"^https?://([^/]+).*", r"\1", u)
        if p.canonical != u:
            bad.append(f"canonical is {p.canonical or 'missing'}, not {u}")
        tlen = len(p.title.strip())
        if not 15 <= tlen <= 90:
            bad.append(f"title length {tlen} (15-90)")
        if len(titles[" ".join(p.title.split()).lower()]) > 1:
            bad.append("title shared with another page")
        d = p.meta.get("description", "")
        if not d or len(descs[d.lower()]) > 1:
            bad.append("description missing or shared with another page")
        wc = len(p.text.split())
        if wc < PSEO_MIN_WORDS:
            bad.append(f"{wc} words of own content (min {PSEO_MIN_WORDS})")
        nums = len(set(re.findall(r"\d[\d,.]*", p.text)))
        if nums < PSEO_MIN_NUMBERS:
            bad.append(f"{nums} distinct numbers on page (min {PSEO_MIN_NUMBERS})")
        rest = set().union(*[v for k, v in sh.items() if k != u]) if len(sh) > 1 else set()
        uniq = len(s - rest) / len(s) if s else 0.0
        if uniq < PSEO_MIN_UNIQUE:
            bad.append(f"{uniq:.0%} unique content (min {PSEO_MIN_UNIQUE:.0%})")
        twin = max(((len(s & v) / len(s | v) if s | v else 0.0, k) for k, v in sh.items() if k != u), default=(0.0, ""))
        if twin[0] > PSEO_MAX_SIMILAR:
            bad.append(f"{twin[0]:.0%} alike {twin[1]} (max {PSEO_MAX_SIMILAR:.0%})")
        inner = {lnk for lnk in p.links if lnk.startswith("/") or host in lnk}
        if len(inner) < PSEO_MIN_LINKS:
            bad.append(f"{len(inner)} internal links (min {PSEO_MIN_LINKS})")
        nodes = _ld_nodes(p)
        types = {t for n in nodes for t in _ld_types(n)}
        if "Dataset" not in types:
            bad.append("missing @type Dataset JSON-LD")
        for n in nodes:
            if "Product" in _ld_types(n) and not (n.get("review") or n.get("aggregateRating")):
                bad.append("Product JSON-LD without reviews")
                break
        faq_qs = [
            q.get("name", "")
            for n in nodes
            if "FAQPage" in _ld_types(n)
            for q in (n.get("mainEntity") or [])
        ]
        flat = p.text.lower()
        for q in faq_qs:
            if " ".join(q.split()).lower() not in flat:
                bad.append(f"FAQPage question not visible on page: {q[:80]}")
                break
        report[u] = bad
    return report


def sitemap_xml(snap: dict) -> str:
    d = snap["snapshot_date"]
    urls = [f"{SITE}{BASE}"] + [f"{SITE}{BASE}{m['slug']}/" for m in snap["metros"]]
    items = "\n".join(
        f"  <url>\n    <loc>{esc(u)}</loc>\n    <lastmod>{esc(d)}</lastmod>\n    <changefreq>weekly</changefreq>\n  </url>"
        for u in urls
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + "\n</urlset>\n"


def build(snap: dict, out: Path, sitemap_path: Path | None = None,
          zip_snap: dict | None = None, zip_sitemap_dir: Path | None = None) -> list[Path]:
    validate(snap)
    subs_by_metro: dict[str, list[dict]] = {}
    if zip_snap is not None:
        validate_zip_snapshot(zip_snap)
        for s in zip_snap["submarkets"]:
            subs_by_metro.setdefault(s["metro_slug"], []).append(s)

    metros_by_slug = {m["slug"]: m for m in snap["metros"]}
    pages = {out / "index.html": hub_page(snap)}
    for m in snap["metros"]:
        pages[out / m["slug"] / "index.html"] = metro_page(m, snap, submarkets=subs_by_metro.get(m["slug"]))

    indexed_by_batch: dict[int, list[dict]] = {}
    if zip_snap is not None:
        batches_cfg = zip_snap.get("batches") or {}
        for mslug, subs in subs_by_metro.items():
            pm = metros_by_slug.get(mslug)
            if pm is None:
                raise SnapshotError(f"parent metro {mslug!r} missing from metro snapshot")
            for s in subs:
                bnum = int(s["batch"])
                allowed, _ = batch_indexing_allowed(bnum, batches_cfg, s["snapshot_date"])
                pages[out / mslug / s["slug"] / "index.html"] = zip_page(s, zip_snap, pm, subs, indexable=allowed)
                if allowed:
                    indexed_by_batch.setdefault(bnum, []).append(s)

    for p, txt in pages.items():
        check_page(txt)
    keep = {m["slug"] for m in snap["metros"]}
    keep_subs = {(s["metro_slug"], s["slug"]) for subs in subs_by_metro.values() for s in subs}
    for p, txt in pages.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(txt)
    # drop pages of metros or submarkets that left the roster
    for d in out.iterdir() if out.exists() else []:
        if d.is_dir() and d.name != "fonts":
            if (d / "index.html").is_file() and d.name not in keep:
                (d / "index.html").unlink()
            for sub_dir in list(d.iterdir()):
                if sub_dir.is_dir() and (sub_dir / "index.html").is_file() and (d.name, sub_dir.name) not in keep_subs:
                    (sub_dir / "index.html").unlink()
                    if not any(sub_dir.iterdir()):
                        sub_dir.rmdir()
            if not any(d.iterdir()):
                d.rmdir()
    if sitemap_path is not None and INDEX:
        sitemap_path.write_text(sitemap_xml(snap))
    if zip_snap is not None and zip_sitemap_dir is not None:
        batches_cfg = zip_snap.get("batches") or {}
        for bnum, subs in indexed_by_batch.items():
            sm_name = (batches_cfg.get(str(bnum)) or {}).get("sitemap")
            if sm_name and subs:
                (zip_sitemap_dir / sm_name).write_text(zip_sitemap_xml(subs, subs[0]["snapshot_date"]))
    return list(pages)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT)
    ap.add_argument("--zip-snapshot", type=Path, default=DEFAULT_ZIP_SNAPSHOT)
    ap.add_argument("--no-zips", action="store_true", help="Skip ZIP/submarket pages even when snapshot exists")
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--sitemap", type=Path, default=ROOT / "sitemap-rent-drops.xml")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--audit", action="store_true", help="Run pseo_audit() on generated ZIP + parent hub pages and fail on any issue")
    a = ap.parse_args(argv)
    try:
        snap = load_snapshot(a.snapshot)
        zip_snap = None
        if not a.no_zips and a.zip_snapshot and a.zip_snapshot.is_file():
            zip_snap = json.loads(a.zip_snapshot.read_text())
            validate_zip_snapshot(zip_snap)
        if a.dry_run:
            for m in snap["metros"]:
                summary_text(m, snap["snapshot_date"])
            hub_summary(snap)
            n_zips = 0
            if zip_snap:
                for s in zip_snap["submarkets"]:
                    zip_summary_text(s, s["snapshot_date"])
                n_zips = len(zip_snap["submarkets"])
            print(f"Dry run: {len(snap['metros']) + 1} metro/hub + {n_zips} ZIP pages from {a.snapshot} ({snap['snapshot_date']}), noindex={not INDEX}")
            return 0
        paths = build(snap, a.out, sitemap_path=a.sitemap, zip_snap=zip_snap, zip_sitemap_dir=ROOT)
        if a.audit and zip_snap:
            audit_batch: dict[str, str] = {}
            parent_metros = sorted({s["metro_slug"] for s in zip_snap["submarkets"]})
            for mslug in parent_metros:
                audit_batch[f"{SITE}{BASE}{mslug}/"] = (a.out / mslug / "index.html").read_text(encoding="utf-8")
            for s in zip_snap["submarkets"]:
                u = f"{SITE}{BASE}{s['metro_slug']}/{s['slug']}/"
                audit_batch[u] = (a.out / s["metro_slug"] / s["slug"] / "index.html").read_text(encoding="utf-8")
            report = pseo_audit(audit_batch)
            failing = {u: probs for u, probs in report.items() if probs}
            if failing:
                details = "; ".join(f"{u}: {', '.join(probs)}" for u, probs in list(failing.items())[:10])
                raise SnapshotError(f"pseo_audit failed for {len(failing)}/{len(report)} pages: {details}")
            print(f"pSEO audit passed: {len(report)}/{len(report)} pages")
    except SnapshotError as exc:
        print(f"ERROR: {exc}. Nothing written.", file=sys.stderr)
        return 1
    z_msg = ""
    if zip_snap:
        b1_ok, b1_why = batch_indexing_allowed(1, zip_snap.get("batches"), zip_snap["snapshot_date"])
        b2_ok, b2_why = batch_indexing_allowed(2, zip_snap.get("batches"), zip_snap["snapshot_date"])
        z_msg = f", {len(zip_snap['submarkets'])} ZIP pages (batch1 index={b1_ok}: {b1_why}; batch2 index={b2_ok}: {b2_why})"
    print(f"Built {len(paths)} pages under {a.out} (snapshot {snap['snapshot_date']}, noindex={not INDEX}{z_msg})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
