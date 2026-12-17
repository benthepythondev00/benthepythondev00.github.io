#!/usr/bin/env python3
"""Build static SSR /btr-tracker/ hub + 5 Sunbelt BTR metro pages from data/btr-tracker/latest.json.

Reuses /rent-drops/style.css and /rent-drops/calc.mjs (via /btr-tracker/dscr-calc.mjs and /btr-tracker/btr.css).
Enforces pseo.audit() gates (self canonical, unique title/description, >=300 words, >=40 distinct numbers,
>=40% unique 5-word shingles, <=60% pairwise similarity, >=3 internal links, visible FAQPage questions,
@type Dataset JSON-LD, zero contact PII). Writes sitemap-btr-tracker.xml for passing pages only.

Usage:
    python3 scripts/build_btr_tracker.py [--snapshot PATH] [--out DIR] [--sitemap PATH] [--dry-run]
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
DEFAULT_SNAPSHOT = ROOT / "data" / "btr-tracker" / "latest.json"
DEFAULT_OUT = ROOT / "btr-tracker"
DEFAULT_SITEMAP = ROOT / "sitemap-btr-tracker.xml"
SITE = "https://benthepythondev00.github.io"
BASE = "/btr-tracker/"
CSV_BASE = "/data/btr-tracker/samples/"
RETIRED_HOST = True  # benthepythondev00.github.io has 0/162 indexed; owned twin on listingrail.com enables index
INDEX = False if RETIRED_HOST else os.environ.get("BTR_TRACKER_INDEX", "").strip() == "1"
GTM_ID = "GTM-PQG7BMFT"

BEDS = ("2", "3", "4", "1")
SUMMARY_MIN, SUMMARY_MAX = 130, 170
FEEDS_URL = "/feeds/"
LISTINGRAIL_PRICING = "https://listingrail.com/pricing/"
LISTINGRAIL_DOCS = "https://listingrail.com/docs/"
APIFY_ACTOR_URL = "https://apify.com/benthepythondev/apartments-com-rent-monitor"

CONCESSION_KINDS = {
    "free_time": "weeks or months free",
    "pct_off": "percent off for a set number of months",
    "dollar_off": "dollar amount off rent",
    "look_and_lease": "look-and-lease (sign within days of tour)",
    "waived_fees": "waived application, admin or amenity fees",
}

CONTACT_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")

REQUIRED_TOP = ("snapshot_date", "method", "metros")
REQUIRED_METRO = (
    "slug", "label", "city", "state", "snapshot_date", "n_communities", "n_floor_plans",
    "concessions", "bedrooms", "by_operator", "by_format", "by_submarket", "weekly_diffs", "sample_rows",
)
SAMPLE_FIELDS = (
    "community_id", "metro", "submarket", "community_name", "operator_brand", "property_format",
    "city", "state", "zip", "beds", "sqft", "asking_rent", "net_effective_rent", "rent_per_sqft",
    "concession_verified", "concession_type", "concession_summary", "free_weeks", "already_net",
    "consecutive_weeks_in_concession", "diff_status", "snapshot_date", "apartments_url",
)

# pSEO audit thresholds matching /opt/income-engine/backend/app/pseo.py
PSEO_MIN_WORDS = 300
PSEO_MIN_NUMBERS = 40
PSEO_MIN_LINKS = 3
PSEO_MIN_UNIQUE = 0.40
PSEO_MAX_SIMILAR = 0.60


class BuildError(ValueError):
    pass


# ------------------------------------------------------------------ formatting helpers
def esc(v) -> str:
    return html.escape("" if v is None else str(v), quote=True)


def half_up(x, d: int = 0) -> Decimal:
    return Decimal(str(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def usd(x) -> str:
    return f"${int(half_up(x)):,}"


def pct(x, d: int = 0) -> str:
    return f"{half_up(x, d)}%"


def fmt_date(d: str) -> str:
    dt = date.fromisoformat(d)
    return f"{dt.strftime('%B')} {dt.day}, {dt.year}"


def wk(x) -> str:
    v = float(x)
    return f"{v:.0f}" if abs(v - round(v)) < 0.05 else f"{v:.1f}"


def words(text: str) -> int:
    return len(re.findall(r"[A-Za-z0-9$%.,'/-]+", text))


def ld(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def utm(url: str, medium: str, campaign: str) -> str:
    base_part, frag = (url.split("#", 1)[0], "#" + url.split("#", 1)[1]) if "#" in url else (url, "")
    sep = "&" if "?" in base_part else "?"
    return f"{base_part}{sep}utm_source=btr_tracker&utm_medium={medium}&utm_campaign={campaign}{frag}"


def next_monday(snapshot_date: str) -> str:
    dt = date.fromisoformat(snapshot_date)
    days_ahead = (7 - dt.weekday()) % 7 or 7
    return (dt + timedelta(days=days_ahead)).isoformat()


# ------------------------------------------------------------------ validation
def validate(snap: dict) -> None:
    for k in REQUIRED_TOP:
        if k not in snap:
            raise BuildError(f"snapshot is missing '{k}'")
    d = snap["snapshot_date"]
    date.fromisoformat(d)
    if not snap["metros"]:
        raise BuildError("snapshot has no metros")
    if "label" not in snap["method"]:
        raise BuildError("method block missing label")
    seen = set()
    for m in snap["metros"]:
        for k in REQUIRED_METRO:
            if k not in m:
                raise BuildError(f"{m.get('slug', '?')}: missing '{k}'")
        if not re.fullmatch(r"[a-z0-9-]+", m["slug"]) or m["slug"] in seen:
            raise BuildError(f"invalid or duplicate slug: {m['slug']!r}")
        seen.add(m["slug"])
        if m["snapshot_date"] != d:
            raise BuildError(f"{m['slug']}: snapshot_date {m['snapshot_date']} != {d}")
        for row in m["sample_rows"]:
            extra = set(row) - set(SAMPLE_FIELDS)
            if extra:
                raise BuildError(f"{m['slug']}: sample row has unexpected fields {sorted(extra)}")
        wd = m["weekly_diffs"]
        if not wd.get("unlocked") and wd.get("increased_special") is not None:
            raise BuildError(f"{m['slug']}: weekly diffs present while locked")


def load_snapshot(path: Path) -> dict:
    try:
        snap = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise BuildError(f"{path} not found: run scripts/fetch_btr_tracker.py first") from exc
    validate(snap)
    return snap


# ------------------------------------------------------------------ built-in pseo.audit() mirror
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
    """Run the exact income-engine pseo.audit() gate across all rendered BTR pages."""
    pages = {}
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


def check_page_pii(page_html: str) -> None:
    text = re.sub(r'<script type="application/ld\+json">.*?</script>', "", page_html, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    hit = CONTACT_RE.search(text)
    if hit:
        raise BuildError(f"contact-like text detected in HTML: {hit.group(0)!r}")


# ------------------------------------------------------------------ 130-170 word GEO summaries
def _best_bed(m: dict) -> tuple[str, dict] | None:
    for b in ("3", "2", "4", "1"):
        e = m["bedrooms"].get(b) or {}
        if e.get("published"):
            return b, e
    return None


def metro_summary_text(m: dict, snap_date: str) -> str:
    """130-170 word front-loaded citable GEO summary for one BTR metro."""
    c = m["concessions"]
    city = m["label"]
    when = fmt_date(snap_date)
    top_ops = [
        x["label"]
        for x in (m.get("by_operator") or [])
        if x["label"] not in ("Independent BTR", "Regional Institutional BTR")
    ][:3]
    top_subs = [f"{x['label']} ({x['n_communities']})" for x in (m.get("by_submarket") or [])[:3]]
    core = [
        f"In the {when} {city} Build-to-Rent tracker snapshot, {m['n_communities']} verified institutional BTR "
        f"communities ({m['n_floor_plans']:,} active floor plans) posted public asking rents.",
    ]
    if c.get("share_pct") is not None:
        core.append(
            f"{pct(c['share_pct'])} of tracked {city} BTR communities ({c['n_verified']} of {c['n_communities']}) "
            f"advertised a concrete move-in concession parsed by strict regex; generic marketing taglines were excluded."
        )
    if c.get("median_free_weeks"):
        core.append(
            f"Where free time was offered, the median {city} special stood at {wk(c['median_free_weeks'])} weeks free"
            + (f" and peaked at {wk(c['max_free_weeks'])} weeks free." if c.get("max_free_weeks") else ".")
        )
    three = m["bedrooms"].get("3", {})
    two = m["bedrooms"].get("2", {})
    if three.get("published"):
        gap3 = three["headline_median"] - three["net_effective_median"]
        core.append(
            f"Three-bedroom BTR homes in {city} asked a median {usd(three['headline_median'])}/mo, or "
            f"{usd(three['net_effective_median'])}/mo net-effective over 12 months ({usd(gap3)} monthly concession drag)."
        )
    elif two.get("published"):
        gap2 = two["headline_median"] - two["net_effective_median"]
        core.append(
            f"Two-bedroom BTR homes in {city} asked a median {usd(two['headline_median'])}/mo, or "
            f"{usd(two['net_effective_median'])}/mo net-effective ({usd(gap2)} monthly concession drag)."
        )

    optional = []
    if two.get("published") and three.get("published"):
        optional.append(
            f"Two-bedroom BTR floor plans averaged {usd(two['headline_median'])} asking versus "
            f"{usd(two['net_effective_median'])} net-effective across {two['n']} plans."
        )
    four = m["bedrooms"].get("4", {})
    if four.get("published"):
        optional.append(
            f"Four-bedroom BTR homes asked {usd(four['headline_median'])}/mo ({usd(four['net_effective_median'])}/mo net-effective)."
        )
    if top_subs:
        optional.append(f"Largest {city} BTR corridors tracked include {', '.join(top_subs)}.")
    if top_ops:
        optional.append(f"Registered operators in {city} include {', '.join(top_ops)}.")
    if m.get("rent_per_sqft_median"):
        optional.append(f"Median {city} asking rent across all BTR floor plans was ${m['rent_per_sqft_median']:.2f}/sq ft.")
    optional.append(
        "All figures come from publicly advertised asking rents and move-in specials—never private landlord lease rolls."
    )
    optional.append(f"Download the unredacted 25-row {m['city']} BTR CSV sample below with zero login.")
    optional.append("Weekly Monday refreshes track consecutive weeks in concession and lender DSCR burn-off.")

    text = " ".join(core)
    for s in optional:
        if words(text) >= SUMMARY_MIN:
            break
        if words(text + " " + s) <= SUMMARY_MAX:
            text += " " + s
    wc = words(text)
    if not SUMMARY_MIN <= wc <= SUMMARY_MAX:
        raise BuildError(f"{m['slug']}: GEO summary is {wc} words, outside {SUMMARY_MIN}-{SUMMARY_MAX}")
    return text


def hub_summary_text(snap: dict) -> str:
    """130-170 word front-loaded citable GEO summary for the 5-metro BTR hub."""
    ms = snap["metros"]
    when = fmt_date(snap["snapshot_date"])
    total_comms = sum(m["n_communities"] for m in ms)
    total_plans = sum(m["n_floor_plans"] for m in ms)
    total_ver = sum(m["concessions"]["n_verified"] for m in ms)
    share_all = (total_ver / total_comms * 100.0) if total_comms else 0.0
    ranked = sorted(ms, key=lambda m: (-(m["concessions"].get("share_pct") or 0.0), m["slug"]))
    top2 = ", ".join(f"{m['label']} ({pct(m['concessions']['share_pct'])})" for m in ranked[:2])
    low = ranked[-1]
    fw_all = [m["concessions"]["median_free_weeks"] for m in ms if m["concessions"].get("median_free_weeks")]
    max_fw = max((m["concessions"].get("max_free_weeks") or 0 for m in ms), default=0)

    core = [
        f"The {when} US Build-to-Rent (BTR) Concession Tracker monitors {total_comms} verified institutional single-family, "
        f"detached cottage, and townhome communities ({total_plans:,} floor plans) across Phoenix, Dallas, Atlanta, "
        f"Charlotte, and Tampa.",
        f"Across all five Sunbelt BTR metros, {total_ver} of {total_comms} communities ({pct(share_all)}) advertised a "
        f"concrete move-in concession such as weeks free, percent off, or waived fees.",
        f"Concession prevalence was highest in {top2}, and lowest in {low['label']} at {pct(low['concessions']['share_pct'])}.",
    ]
    if fw_all and max_fw:
        core.append(
            f"Metro medians ranged from {wk(min(fw_all))} to {wk(max(fw_all))} weeks free, with lease-up specials "
            f"reaching {wk(max_fw)} weeks free."
        )
    optional = [
        "Every community is verified in our institutional BTR registry by Operator/Brand, Property Format, and Submarket rather than blind suburban ZIP sweeps.",
        "Each metro page publishes 2BR-4BR asking versus net-effective medians, an interactive Lease-Up Concession & DSCR Impact Calculator, and a zero-login 25-row Excel-ready CSV sample.",
        "All figures reflect publicly advertised asks and specials—never private landlord lease rolls or rent-setting advice.",
        "Snapshots update every Monday to track consecutive weeks in concession and Week-2+ burn-off diffs.",
    ]
    text = " ".join(core)
    for s in optional:
        if words(text) >= SUMMARY_MIN:
            break
        if words(text + " " + s) <= SUMMARY_MAX:
            text += " " + s
    wc = words(text)
    if not SUMMARY_MIN <= wc <= SUMMARY_MAX:
        raise BuildError(f"hub GEO summary is {wc} words, outside {SUMMARY_MIN}-{SUMMARY_MAX}")
    return text


# ------------------------------------------------------------------ FAQs (unique per metro)
def metro_faq(m: dict, snap_date: str) -> list[tuple[str, str]]:
    c = m["concessions"]
    city = m["label"]
    when = fmt_date(snap_date)
    three = m["bedrooms"].get("3", {})
    two = m["bedrooms"].get("2", {})
    wd = m["weekly_diffs"]
    top_op = (m.get("by_operator") or [{}])[0].get("label", "institutional operators")
    qa = [
        (
            f"What share of {city} Build-to-Rent communities offer move-in concessions?",
            f"In the {when} snapshot, {c['n_verified']} of {m['n_communities']} verified institutional BTR communities "
            f"in {city} ({pct(c['share_pct'])}) advertised a concrete move-in special parsed by strict regex. "
            + (
                f"Among communities advertising free time, the median was {wk(c['median_free_weeks'])} weeks free and the highest reached {wk(c['max_free_weeks'])} weeks free."
                if c.get("median_free_weeks")
                else "Generic marketing taglines without a concrete rent credit are excluded."
            ),
        ),
        (
            f"What is the median 3BR Build-to-Rent asking vs. net-effective rent in {city}?",
            (
                f"Across {three['n']} verified 3BR BTR floor plans in {city}, median asking rent is "
                f"{usd(three['headline_median'])}/mo and median net-effective rent over a 12-month lease is "
                f"{usd(three['net_effective_median'])}/mo (a {usd(three['headline_median'] - three['net_effective_median'])}/mo concession spread)."
                if three.get("published")
                else (
                    f"In {city}, 2BR BTR floor plans ({two['n']} plans) ask {usd(two['headline_median'])}/mo versus "
                    f"{usd(two['net_effective_median'])}/mo net-effective; 3BR counts sit below the 5-plan floor."
                    if two.get("published")
                    else f"{city} bedroom medians publish only once at least 5 non-co-living BTR floor plans exist per bedroom size."
                )
            ),
        ),
        (
            f"Which BTR operators and formats are tracked in {city}?",
            f"The {city} registry tracks {m['n_communities']} institutional single-family, detached cottage, and townhome "
            f"BTR communities—led by {top_op}—rather than scattered individual rentals or blind suburban ZIP queries.",
        ),
        (
            f"How do {city} BTR lease-up concessions affect construction loan DSCR?",
            f"Offering {wk(c['median_free_weeks'] or 6)} weeks free on a 12-month lease reduces Year-1 Effective Gross Income by "
            f"{round((float(c['median_free_weeks'] or 6) / 52.0) * 100, 1)}% while property taxes, insurance, and HOA expenses remain fixed. "
            f"Use the {city} DSCR Impact Calculator below to test NOI drag and your 1.15x/1.25x lender covenant headroom.",
        ),
        (
            f"When do weekly {city} concession diffs (increased, dropped, new lease-up) unlock?",
            (
                f"Week-2+ diffs are live for {city}: comparing {when} against {fmt_date(wd['prior_date'])}, "
                f"{wd['increased_special']} communities increased specials, {wd['dropped_special']} dropped specials, "
                f"and {wd['new_lease_up']} entered heavy lease-up."
                if wd.get("unlocked")
                else f"The {city} tracker is on Week {wd['weeks_collected']} of {wd['weeks_needed']} ({when} baseline). "
                f"Consecutive-week streaks and diffs (increased_special, dropped_special, new_lease_up) unlock automatically on "
                f"the next Monday refresh ({fmt_date(next_monday(snap_date))})."
            ),
        ),
        (
            f"Are {city} BTR rents pooled from private landlord lease rolls?",
            f"No. Every {city} metric is compiled strictly from publicly advertised asking rents and move-in specials on "
            f"verified institutional BTR community pages—zero non-public landlord rent-roll pooling and zero algorithmic rent-setting advice.",
        ),
        (
            f"How can I download the {city} BTR rent and concession CSV?",
            f"Download the unredacted 25-row Excel-ready {m['slug']}.csv directly from this page with no email or login. "
            f"For full weekly 5-metro CSV, JSON, or webhook feeds, managed plans start at $199/mo month-to-month "
            f"($1,990/yr annual with 2 months free, zero seat fees).",
        ),
    ]
    return qa


def hub_faq(snap: dict) -> list[tuple[str, str]]:
    ms = snap["metros"]
    when = fmt_date(snap["snapshot_date"])
    ranked = sorted(ms, key=lambda m: (-(m["concessions"].get("share_pct") or 0.0), m["slug"]))
    top_list = ", ".join(f"{m['label']} ({pct(m['concessions']['share_pct'])})" for m in ranked)
    total_comms = sum(m["n_communities"] for m in ms)
    return [
        (
            "Which Sunbelt Build-to-Rent metros have the highest concession share right now?",
            f"In the {when} snapshot across {total_comms} verified institutional BTR communities, concession shares rank: {top_list}.",
        ),
        (
            "How is BTR Tracker different from Yardi Matrix SFR/BTR, Zonda BTR, HelloData, and RentCast?",
            "Yardi Matrix SFR/BTR and Zonda Enterprise BTR require enterprise sales demos with no public pricing and lag monthly; "
            "HelloData charges $300/user/month with a 5-survey Standard cap; RentCast covers scattered SFR without concession parsing. "
            "BTR Tracker publishes weekly Monday snapshots of verified BTR communities with zero-login 25-row CSVs and flat $199/$499/$999/mo team-wide feeds (2 months free annual).",
        ),
        (
            "Why use a verified BTR Community Registry instead of suburban ZIP searches?",
            "Outer-ring suburban ZIP queries frequently return zero structured rows or mix scattered individual landlords with "
            "institutional horizontal-apartment developments. Tracking verified BTR communities by canonical URL, Operator/Brand, "
            "and Property Format ensures clean 2BR-4BR lease-up benchmarks every week.",
        ),
        (
            "How does the Lease-Up Concession & DSCR Impact Calculator work?",
            "It amortizes weeks free (at 52/12 weeks per month), months free, or dollar credits across the lease term, applies "
            "the resulting Effective Gross Income drag against fixed operating expenses and annual debt service (amortizing or interest-only), "
            "and reports Year-1 DSCR alongside maximum supportable weeks free before breaching a 1.15x covenant.",
        ),
        (
            "Does this tracker pool non-public landlord rent rolls or recommend rent prices?",
            "Never. Every figure reflects publicly advertised asking rents and move-in specials only. We do not pool non-public "
            "lease rolls, collect leasing-agent PII, or publish algorithmic rent-setting recommendations.",
        ),
    ]


# ------------------------------------------------------------------ HTML components
def attribution_head_html() -> str:
    """GTM-PQG7BMFT + first-party gclid/UTM capture + shared X-IE-Session + mid-funnel telemetry."""
    return (
        f"<script>(function(w,d,s,l,i){{w[l]=w[l]||[];w[l].push({{'gtm.start':new Date().getTime(),event:'gtm.js'}});"
        f"var f=d.getElementsByTagName(s)[0],j=d.createElement(s),dl=l!='dataLayer'?'&l='+l:'';j.async=true;"
        f"j.src='https://www.googletagmanager.com/gtm.js?id='+i+dl;f.parentNode.insertBefore(j,f);}})"
        f"(window,document,'script','dataLayer','{GTM_ID}');</script>\n"
        "<script>(function(){try{var p=new URLSearchParams(window.location.search);"
        "var ks=['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];"
        "var st={};try{st=JSON.parse(localStorage.getItem('btr_tracker_attrib')||'{}');}catch(_){}"
        "if(!st.session_id){st.session_id='ie_'+Math.random().toString(36).slice(2,10)+Date.now().toString(36);}"
        "var ch=false;ks.forEach(function(k){var v=p.get(k);if(v){st[k]=v;ch=true;}});"
        "if(ch||!st.captured_at){st.captured_at=new Date().toISOString();try{localStorage.setItem('btr_tracker_attrib',JSON.stringify(st));}catch(_){}}"
        "window.__BTR_ATTRIB__=st;window.__IE_SESSION__=st.session_id;window.dataLayer=window.dataLayer||[];"
        "function pushEv(ev,extra){window.dataLayer.push(Object.assign({event:ev,ie_session:st.session_id,gclid:st.gclid||'',utm_source:st.utm_source||'btr_tracker',utm_campaign:st.utm_campaign||''},extra||{}));}"
        "window.__btrTrack=pushEv;"
        "document.addEventListener('DOMContentLoaded',function(){"
        "pushEv('pricing_view',{page_path:window.location.pathname});"
        "document.querySelectorAll('a[href*=\"/feeds/\"],a[href*=\"listingrail.com\"]').forEach(function(a){"
        "try{var u=new URL(a.href,window.location.origin);"
        "if(st.gclid&&!u.searchParams.has('gclid')){u.searchParams.set('gclid',st.gclid);}"
        "if(!u.searchParams.has('ie_sid')){u.searchParams.set('ie_sid',st.session_id);}"
        "a.href=u.origin===window.location.origin?(u.pathname+u.search+u.hash):u.toString();"
        "a.addEventListener('click',function(){pushEv('checkout_start',{target_href:a.href});});"
        "}catch(_){}});"
        "document.querySelectorAll('a.dl').forEach(function(a){a.addEventListener('click',function(){pushEv('csv_download',{csv:a.getAttribute('href')});});});"
        "});}catch(_){}})();</script>"
    )


def head_html(title: str, desc: str, path: str, jsonld: list[dict], snap_date: str, indexable: bool) -> str:
    robots = "index,follow" if indexable else "noindex,follow"
    url = SITE + path
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<link rel="icon" href="/favicon.ico" sizes="32x32" />
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}" />
<meta name="robots" content="{robots}" />
<link rel="canonical" href="{esc(url)}" />
<meta property="og:type" content="article" />
<meta property="og:title" content="{esc(title)}" />
<meta property="og:description" content="{esc(desc)}" />
<meta property="og:url" content="{esc(url)}" />
<meta property="article:modified_time" content="{esc(snap_date)}" />
<meta name="color-scheme" content="light dark" />
<link rel="stylesheet" href="/rent-drops/style.css" />
<link rel="stylesheet" href="{BASE}btr.css" />
{attribution_head_html()}
{"".join(f'<script type="application/ld+json">{ld(o)}</script>' for o in jsonld)}
</head>
"""


def masthead(crumbs: list[tuple[str, str | None]], snap_date: str) -> str:
    trail = ' <span aria-hidden="true">/</span> '.join(
        f'<a href="{esc(h)}">{esc(t)}</a>' if h else f'<span aria-current="page">{esc(t)}</span>'
        for t, h in crumbs
    )
    return f"""<body>
<noscript><iframe src="https://www.googletagmanager.com/ns.html?id={GTM_ID}" height="0" width="0" style="display:none;visibility:hidden"></iframe></noscript>
<a class="skip" href="#main" data-qa-skip>Skip to content</a>
<header class="mast">
  <div class="wrap mast-row">
    <a class="brand" href="{BASE}"><span class="brand-mark" aria-hidden="true"></span>BTR Concession Tracker</a>
    <nav class="crumbs" aria-label="Breadcrumb">{trail}</nav>
    <span class="mast-date">Weekly snapshot <time datetime="{esc(snap_date)}">{fmt_date(snap_date)}</time></span>
  </div>
</header>
"""


def metro_nav_strip(metros: list[dict], active_slug: str | None) -> str:
    links = [
        f'<li><a href="{BASE}"{" aria-current=\"page\"" if active_slug is None else ""}>5-Metro Overview</a></li>'
    ]
    for m in metros:
        cur = ' aria-current="page"' if active_slug == m["slug"] else ""
        links.append(f'<li><a href="{BASE}{esc(m["slug"])}/"{cur}>{esc(m["city"])}, {esc(m["state"])}</a></li>')
    return f'<nav aria-label="Tracked BTR metros"><ul class="metro-strip">{"".join(links)}</ul></nav>'


def bedroom_section(m: dict) -> str:
    pub = [(b, m["bedrooms"][b]) for b in BEDS if (m["bedrooms"].get(b) or {}).get("published")]
    hi = max(e["headline_median"] for _, e in pub) * 1.03 if pub else 1.0
    lo = min(e["net_effective_median"] for _, e in pub) * 0.90 if pub else 0.0
    span = max(hi - lo, 1.0)
    scale = lambda v: max(0.0, min(1.0, (v - lo) / span))  # noqa: E731
    rows = []
    for b in BEDS:
        e = m["bedrooms"].get(b) or {"label": f"{b}BR", "n": 0, "n_communities": 0, "published": False}
        if e.get("published"):
            h, n = e["headline_median"], e["net_effective_median"]
            gap = h - n
            psf = f"${e['rent_per_sqft_median']:.2f}" if e.get("rent_per_sqft_median") else '<span class="na">n/a</span>'
            sq = f"{e['sqft_median']:,}" if e.get("sqft_median") else '<span class="na">n/a</span>'
            q = e.get("headline") or {}
            rng = f"{usd(q['p25'])} to {usd(q['p75'])}" if q.get("p25") else ""
            rows.append(
                f"<tr><th scope=\"row\">{esc(e['label'])}</th>"
                f"<td class=\"num\">{usd(h)}</td>"
                f"<td class=\"num strong\">{usd(n)}</td>"
                f"<td class=\"num cut\">{'-' + usd(gap) if gap >= 0.5 else '$0'}</td>"
                f"<td class=\"viz\" aria-hidden=\"true\"><span class=\"dumb\" style=\"--h:{scale(h):.4f};--n:{scale(n):.4f}\"><i class=\"dn\"></i><i class=\"dh\"></i></span></td>"
                f"<td class=\"num\">{psf}</td>"
                f"<td class=\"num\">{sq}</td>"
                f"<td class=\"num\">{e['n']:,} ({e.get('n_communities', 0)} comm.)</td>"
                f"<td class=\"rng\">{rng}</td></tr>"
            )
        else:
            nc = e.get("n_communities", 0)
            rows.append(
                f"<tr class=\"held\"><th scope=\"row\">{esc(e['label'])}</th>"
                f"<td colspan=\"7\" class=\"held-note\">Held: {e['n']} floor plan{'s' if e['n'] != 1 else ''} across {nc} communit{'y' if nc == 1 else 'ies'} in {esc(m['city'])}, below the 5-community median floor.</td>"
                f"<td class=\"num\">{e['n']:,}</td></tr>"
            )
    return f"""<section id="bedrooms" aria-labelledby="beds-h">
  <h2 id="beds-h">2BR–4BR BTR asking vs. net-effective rent in {esc(m['label'])}</h2>
  <p>Medians across {m['n_floor_plans']:,} active floor plans in {m['n_communities']} verified institutional BTR communities. Net-effective rent spreads each community's parsed move-in special over a 12-month lease.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="BTR bedroom rent table">
  <table class="beds">
    <thead><tr><th scope="col">Home size</th><th scope="col" class="num">Asking</th><th scope="col" class="num">Net-effective</th><th scope="col" class="num">Spread</th><th scope="col" class="viz"><span class="key"><i class="dn"></i>net <i class="dh"></i>asking</span></th><th scope="col" class="num">$/sq ft</th><th scope="col" class="num">Sq ft</th><th scope="col" class="num">Plans (n)</th><th scope="col">Middle half</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
"""


def operator_format_section(m: dict) -> str:
    op_rows = []
    for o in m.get("by_operator") or []:
        fw = f"{wk(o['median_free_weeks'])} wk" if o.get("median_free_weeks") else '<span class="na">—</span>'
        op_rows.append(
            f"<tr><th scope=\"row\">{esc(o['label'])}</th>"
            f"<td class=\"num\">{o['n_communities']}</td>"
            f"<td class=\"num strong\">{pct(o['share_pct'])}</td>"
            f"<td class=\"num\">{fw}</td>"
            f"<td class=\"num\">{usd(o['median_asking']) if o.get('median_asking') else 'n/a'}</td>"
            f"<td class=\"num\">{usd(o['median_net_effective']) if o.get('median_net_effective') else 'n/a'}</td></tr>"
        )
    fmt_cards = []
    for f in m.get("by_format") or []:
        hot = " hot" if (f.get("share_pct") or 0) >= 50 else ""
        fw_txt = f"Median {wk(f['median_free_weeks'])} weeks free" if f.get("median_free_weeks") else "No active free-time specials"
        fmt_cards.append(
            f'<div class="format-row{hot}">'
            f'<div class="format-head"><strong>{esc(f["label"])}</strong><span>{pct(f["share_pct"])} in concession</span></div>'
            f'<div class="meter" role="img" aria-label="{esc(f["label"])} {pct(f["share_pct"])}"><span style="width:{f["share_pct"]:.1f}%"></span></div>'
            f'<p class="format-meta">{f["n_communities"]} communities · {usd(f["median_asking"])} asking / {usd(f["median_net_effective"])} net-eff · {esc(fw_txt)}</p>'
            f"</div>"
        )
    sub_rows = []
    for s in m.get("by_submarket") or []:
        fw = f"{wk(s['median_free_weeks'])} wk" if s.get("median_free_weeks") else '<span class="na">—</span>'
        sub_rows.append(
            f"<tr><th scope=\"row\">{esc(s['label'])}</th>"
            f"<td class=\"num\">{s['n_communities']}</td>"
            f"<td class=\"num strong\">{pct(s['share_pct'])}</td>"
            f"<td class=\"num\">{fw}</td>"
            f"<td class=\"num\">{usd(s['median_net_effective']) if s.get('median_net_effective') else 'n/a'}</td></tr>"
        )
    return f"""<section id="operators" aria-labelledby="ops-h">
  <h2 id="ops-h">Operator, format, and submarket exposure in {esc(m['label'])}</h2>
  <p>Every registered community is tagged by institutional Operator/Brand, Property Format (Detached Cottage, Single-Family, Townhome), and BTR growth corridor.</p>
  <div class="split-grid">
    <div>
      <h3>By institutional operator / brand</h3>
      <div class="scroll" tabindex="0" role="region" aria-label="Operator breakdown">
      <table>
        <thead><tr><th scope="col">Operator / brand</th><th scope="col" class="num">Comm.</th><th scope="col" class="num">Concession %</th><th scope="col" class="num">Med. free</th><th scope="col" class="num">Ask</th><th scope="col" class="num">Net-eff</th></tr></thead>
        <tbody>{''.join(op_rows)}</tbody>
      </table>
      </div>
    </div>
    <div>
      <h3>By BTR property format</h3>
      <div class="format-cards">{''.join(fmt_cards)}</div>
    </div>
  </div>
  <h3 style="margin-top:28px;">By {esc(m['city'])} BTR submarket corridor</h3>
  <div class="scroll" tabindex="0" role="region" aria-label="Submarket breakdown">
  <table>
    <thead><tr><th scope="col">Submarket</th><th scope="col" class="num">Tracked communities</th><th scope="col" class="num">Concession share</th><th scope="col" class="num">Median free time</th><th scope="col" class="num">Median net-effective</th></tr></thead>
    <tbody>{''.join(sub_rows)}</tbody>
  </table>
  </div>
</section>
"""


def weekly_diffs_section(m: dict, snap_date: str) -> str:
    wd = m["weekly_diffs"]
    if wd.get("unlocked"):
        ev_rows = "".join(
            f"<li><strong>{esc(e['name'])}</strong> ({esc(e['operator_brand'])}, {esc(e['submarket'])}): "
            f"{esc(e['event'].replace('_', ' '))}"
            + (f" — {wk(e['free_weeks'])} weeks free" if e.get("free_weeks") else "")
            + "</li>"
            for e in (wd.get("events") or [])[:10]
        )
        ev_html = f'<ul class="highlights">{ev_rows}</ul>' if ev_rows else '<p class="note">No material concession step changes recorded this week.</p>'
        body = f"""<div class="diff-strip">
  <div class="diff-cell"><p class="diff-k">Increased special</p><p class="diff-v accent">{wd['increased_special']}</p></div>
  <div class="diff-cell"><p class="diff-k">Dropped special (burn-off)</p><p class="diff-v">{wd['dropped_special']}</p></div>
  <div class="diff-cell"><p class="diff-k">New heavy lease-up (4+ wk)</p><p class="diff-v accent">{wd['new_lease_up']}</p></div>
</div>
<p>Comparing {fmt_date(snap_date)} against {fmt_date(wd['prior_date'])}. Active concession streaks in {esc(m['city'])} average {wd['median_consecutive_weeks']:.1f} consecutive weeks (max {wd['max_consecutive_weeks']} weeks).</p>
{ev_html}"""
    else:
        nxt = next_monday(snap_date)
        body = f"""<ol class="weeks" style="grid-template-columns:repeat(2,minmax(0,1fr));max-width:340px;" aria-label="{wd['weeks_collected']} of {wd['weeks_needed']} weekly snapshots collected">
  <li class="on"><span>Week 1 baseline</span></li>
  <li><span>Week 2 diffs</span></li>
</ol>
<p>Week {wd['weeks_collected']} of {wd['weeks_needed']} baseline recorded on <time datetime="{esc(snap_date)}">{fmt_date(snap_date)}</time> across {m['n_communities']} verified {esc(m['city'])} BTR communities. Week-2+ diffs (<code>increased_special</code>, <code>dropped_special</code>, <code>new_lease_up</code>) and multi-week concession burn streaks unlock automatically on the Monday <time datetime="{esc(nxt)}">{fmt_date(nxt)}</time> snapshot—no synthetic changes are shown before Week 2.</p>"""
    return f"""<section id="weekly-diffs" aria-labelledby="diffs-h">
  <h2 id="diffs-h">Consecutive weeks in concession &amp; Week-2+ diffs</h2>
  {body}
</section>
"""


def sample_section(m: dict) -> str:
    rows = []
    for r in m["sample_rows"]:
        beds = f"{r['beds']}BR" if r.get("beds") not in ("", None) else "n/a"
        fw = f"{wk(r['free_weeks'])} wk" if r.get("free_weeks") not in ("", None) else '<span class="na">—</span>'
        spec = esc(r.get("concession_summary") or (r.get("concession_type") or "").replace("_", " ").replace("+", ", ")) or '<span class="na">none</span>'
        rows.append(
            f"<tr><td>{esc(r['community_name'])}</td>"
            f"<td>{esc(r['operator_brand'])}</td>"
            f"<td>{esc(r['property_format'])}</td>"
            f"<td>{esc(r['submarket'])}</td>"
            f"<td>{esc(beds)}</td>"
            f"<td class=\"num\">{usd(r['asking_rent'])}</td>"
            f"<td class=\"num strong\">{usd(r['net_effective_rent'])}</td>"
            f"<td class=\"num\">{fw}</td>"
            f"<td>{spec}</td>"
            f"<td class=\"num\">{r.get('consecutive_weeks_in_concession', 0)} wk</td></tr>"
        )
    csv_href = f"{CSV_BASE}{m['slug']}.csv"
    return f"""<section id="sample" aria-labelledby="sample-h">
  <h2 id="sample-h">Zero-login 25-row {esc(m['city'])} BTR CSV sample</h2>
  <p>{len(m['sample_rows'])} verified institutional BTR communities from the {fmt_date(m['snapshot_date'])} {esc(m['label'])} pull. Includes Operator/Brand, Property Format, Submarket, 2BR–4BR asking and net-effective rents, parsed specials, consecutive weeks in concession, and canonical Apartments.com URLs in the CSV—zero agent names, phones, emails, or raw JSON blobs. <a class="dl" href="{esc(csv_href)}">Download {esc(m['slug'])}.csv</a></p>
  <div class="scroll" tabindex="0" role="region" aria-label="BTR sample CSV rows">
  <table class="sample">
    <thead><tr><th scope="col">Community</th><th scope="col">Operator</th><th scope="col">Format</th><th scope="col">Submarket</th><th scope="col">Size</th><th scope="col" class="num">Asking</th><th scope="col" class="num">Net-eff</th><th scope="col" class="num">Free time</th><th scope="col">Parsed special</th><th scope="col" class="num">Streak</th></tr></thead>
    <tbody>{''.join(rows)}</tbody>
  </table>
  </div>
</section>
"""


def dscr_calculator_section(heading: str, intro: str, default_asking: int, default_weeks: float, presets: list[tuple[str, dict]]) -> str:
    btns = "".join(
        f'<button type="button" class="chip" data-preset="{esc(json.dumps(v))}">{esc(t)}</button>'
        for t, v in presets
    )
    return f"""<section class="calc" id="dscr-calculator" aria-labelledby="calc-h">
  <h2 id="calc-h">{esc(heading)}</h2>
  <p class="lede">{esc(intro)}</p>
  <form data-btr-dscr novalidate>
    <div class="calc-grid">
      <div class="calc-in">
        <label>Advertised monthly BTR rent <span class="in-pre"><span aria-hidden="true">$</span><input name="asking" inputmode="decimal" value="{default_asking}" autocomplete="off" /></span></label>
        <label>Community homes (units) <input name="units" inputmode="numeric" value="150" autocomplete="off" /></label>
        <label>Lease term (months) <input name="lease" inputmode="numeric" value="12" autocomplete="off" /></label>
        <label>Concession type
          <select name="kind">
            <option value="weeks" selected>Weeks free</option>
            <option value="months">Months free</option>
            <option value="dollars">Dollar amount off</option>
            <option value="none">No concession</option>
          </select>
        </label>
        <label>Concession amount <span class="in-post"><input name="amount" inputmode="decimal" value="{wk(default_weeks)}" autocomplete="off" /><span data-unit>weeks free</span></span></label>
        <label>Stabilized occupancy (%) <span class="in-post"><input name="occupancy" inputmode="decimal" value="93" autocomplete="off" /><span>%</span></span></label>
        <label>Operating expense ratio (%) <span class="in-post"><input name="opex" inputmode="decimal" value="38" autocomplete="off" /><span>%</span></span></label>
        <label>Construction / bridge loan <span class="in-pre"><span aria-hidden="true">$</span><input name="loan" inputmode="numeric" value="28000000" autocomplete="off" /></span></label>
        <label>Interest rate (%) <span class="in-post"><input name="rate" inputmode="decimal" value="6.5" autocomplete="off" /><span>%</span></span></label>
        <label class="full-span">Amortization years (0 = interest-only) <input name="amort" inputmode="numeric" value="30" autocomplete="off" /></label>
        <div class="chips" role="group" aria-label="Load a BTR underwriting preset">{btns}</div>
      </div>
      <div class="calc-out" aria-live="polite">
        <div class="dscr-head">
          <div>
            <p class="out-label">Year-1 lease-up DSCR</p>
            <p class="out-big" data-out="dscr-y1">&nbsp;</p>
          </div>
          <span class="dscr-status" data-out="covenant">Checking</span>
        </div>
        <div class="dscr-bar" data-dscr-bar aria-hidden="true"><span></span></div>
        <div class="dscr-legend" aria-hidden="true"><span>0.0x</span><span>1.15x min covenant</span><span>1.80x+</span></div>
        <dl class="out-list">
          <div><dt>Stabilized DSCR (0% concessions)</dt><dd data-out="dscr-stab"></dd></div>
          <div><dt>Concession DSCR drag</dt><dd data-out="dscr-delta"></dd></div>
          <div><dt>Year-1 net-effective rent</dt><dd data-out="net"></dd></div>
          <div><dt>Monthly concession discount</dt><dd data-out="discount"></dd></div>
          <div><dt>Year-1 NOI (after concessions)</dt><dd data-out="noi-y1"></dd></div>
          <div><dt>Stabilized NOI (zero concessions)</dt><dd data-out="noi-stab"></dd></div>
          <div><dt>Year-1 NOI concession burn</dt><dd data-out="noi-drag"></dd></div>
          <div><dt>Annual debt service</dt><dd data-out="ads"></dd></div>
          <div><dt>Max free time before 1.15x breach</dt><dd data-out="max-weeks"></dd></div>
          <div><dt>Year-2 renewal burn-off jump</dt><dd data-out="renewal"></dd></div>
        </dl>
        <p class="err" data-error role="alert" hidden></p>
      </div>
    </div>
    <noscript><p class="note">Enable JavaScript to run the DSCR stress model. Formula: Year-1 NOI = Stabilized EGI × (1 − concession % − OpEx %) ÷ Annual Debt Service.</p></noscript>
  </form>
</section>
"""


def comparison_section() -> str:
    return """<section id="compare" aria-labelledby="cmp-h">
  <h2 id="cmp-h">How BTR Concession Tracker compares to enterprise alternatives</h2>
  <p>Verified live pricing and product structure as of December 2026. Choose the tool that matches whether you need weekly public BTR concession feeds or full ownership/mortgage records.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Competitor comparison table">
  <table class="bench">
    <thead>
      <tr>
        <th scope="col">Platform</th>
        <th scope="col">Public pricing</th>
        <th scope="col">Refresh cadence</th>
        <th scope="col">BTR community registry</th>
        <th scope="col">Move-in concession parsing</th>
        <th scope="col">Zero-login CSV &amp; DSCR tool</th>
      </tr>
    </thead>
    <tbody>
      <tr class="ours">
        <th scope="row">BTR Concession Tracker</th>
        <td>Free weekly samples; $199 / $499 / $999 mo flat team feed (2 months free annual, zero seat fees)</td>
        <td>Weekly (Monday)</td>
        <td>Yes — verified institutional BTR communities tagged by Operator, Format &amp; Submarket</td>
        <td>Yes — strict regex (weeks free, % off, $ off, already-net guard) + consecutive-week streaks</td>
        <td>Yes — 25-row Excel CSV per metro + interactive DSCR burn-off calculator</td>
      </tr>
      <tr>
        <th scope="row">Yardi Matrix SFR/BTR</th>
        <td>Enterprise quote only ("Get in touch" / sales-gated)</td>
        <td>Monthly / periodic surveys</td>
        <td>Yes — national database (461k+ SFR units across 3,063 BTR communities)</td>
        <td>Survey-level national &amp; metro concession commentary</td>
        <td>No — enterprise portal login required</td>
      </tr>
      <tr>
        <th scope="row">Zonda Enterprise BTR</th>
        <td>Enterprise quote only ("Book a Demo" / "Contact Sales")</td>
        <td>Quarterly / monthly field research</td>
        <td>Yes — deep pipeline, land, and builder census database</td>
        <td>Project-level rent ranges; no weekly public concession burn feed</td>
        <td>No — enterprise contract required</td>
      </tr>
      <tr>
        <th scope="row">HelloData</th>
        <td>$300/mo per user Standard (5 saved surveys; add-ons extra); custom Portfolio per unit</td>
        <td>Daily scraped property websites</td>
        <td>Multifamily-first with BTR property coverage</td>
        <td>Yes — automated asking vs. effective rent trends</td>
        <td>No — account trial / per-seat pricing</td>
      </tr>
      <tr>
        <th scope="row">RentCast</th>
        <td>$0–$12/mo app (annual); $74 / $199 / $449 mo API</td>
        <td>Daily active listings &amp; AVMs</td>
        <td>No — scattered SFR homes &amp; ZIP averages, no institutional BTR registry</td>
        <td>No — asking rents &amp; AVMs only, zero concession parsing</td>
        <td>No — API key required</td>
      </tr>
    </tbody>
  </table>
  </div>
</section>
"""


def cta_section(campaign: str, headline: str) -> str:
    feeds = utm(FEEDS_URL + "#real-estate", "cta", campaign)
    lr = utm(LISTINGRAIL_PRICING, "cta", campaign)
    apify = utm(APIFY_ACTOR_URL, "cta", campaign)
    return f"""<section class="cta" id="get-data" aria-labelledby="cta-h">
  <h2 id="cta-h">{esc(headline)}</h2>
  <div class="cta-rows">
    <div class="cta-row primary">
      <div>
        <h3>Managed BTR Weekly Data Feed (Stripe)</h3>
        <p>Full weekly community-level CSV, JSON, Parquet, S3, or webhook feed across all 5 BTR metros with 2BR–4BR floor plans, parsed concessions, consecutive-week streaks, and Week-2+ burn-off diffs. <strong>$199 Starter, $499 Pro, or $999 Dedicated / month</strong> — flat team-wide license, zero seat fees, cancel anytime.</p>
        <p class="annual-note"><strong>2 months free on annual prepaid Stripe plans:</strong> $1,990/yr Starter · $4,990/yr Pro · $9,990/yr Dedicated.</p>
      </div>
      <a class="btn" href="{esc(feeds)}">See feed plans</a>
    </div>
    <div class="cta-row">
      <div>
        <h3>Listingrail Multi-Portal API</h3>
        <p>Query Apartments.com, Zumper, Redfin, and 15+ rental portals on demand via REST API or MCP. Free tier includes 250 listings/mo; $10, $49, or $149/mo paid.</p>
      </div>
      <a class="btn ghost" href="{esc(lr)}" rel="noopener">Listingrail pricing</a>
    </div>
    <div class="cta-row">
      <div>
        <h3>Apartments.com Rent Monitor (Apify)</h3>
        <p>Self-serve pay-per-run actor powering this tracker for custom BTR corridors and schedules, no monthly seat contract.</p>
      </div>
      <a class="btn ghost" href="{esc(apify)}" rel="noopener">Open on Apify</a>
    </div>
  </div>
</section>
"""


def method_section(method: dict) -> str:
    return f"""<section id="method" aria-labelledby="method-h">
  <h2 id="method-h">Method &amp; compliance boundaries</h2>
  <p class="label-strong">{esc(method['label'])}</p>
  <dl class="method">
    <div><dt>Verified BTR registry</dt><dd>{esc(method.get('registry_rule', ''))}</dd></div>
    <div><dt>Net-effective rent</dt><dd>{esc(method.get('net_effective_formula', ''))}</dd></div>
    <div><dt>Concession parsing</dt><dd>{esc(method.get('concession_value', ''))} {esc(method.get('already_net', ''))}</dd></div>
    <div><dt>2BR–4BR medians</dt><dd>{esc(method.get('bedroom_note', ''))}</dd></div>
    <div><dt>Weekly diffs &amp; streaks</dt><dd>{esc(method.get('weekly_diffs_note', ''))}</dd></div>
    <div><dt>DSCR stress model</dt><dd>{esc(method.get('dscr_note', ''))}</dd></div>
    <div><dt>Privacy &amp; antitrust guard</dt><dd>Zero non-public landlord rent-roll pooling, zero algorithmic rent-setting recommendations, and zero leasing-agent personal names, phone numbers, emails, or raw JSON blobs in any public page or CSV.</dd></div>
  </dl>
</section>
"""


def faq_html(qa: list[tuple[str, str]], heading: str) -> str:
    items = "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q, a in qa)
    return f"""<section id="faq" aria-labelledby="faq-h">
  <h2 id="faq-h">{esc(heading)}</h2>
  <div class="faq">{items}</div>
</section>
"""


def footer_html(snap: dict) -> str:
    return f"""<footer class="foot">
  <div class="wrap">
    <p>Sources: publicly advertised Build-to-Rent community listings captured <time datetime="{esc(snap['snapshot_date'])}">{fmt_date(snap['snapshot_date'])}</time> via <code>benthepythondev/apartments-com-rent-monitor</code>. Not affiliated with Apartments.com, Yardi, Zonda, HelloData, or RentCast. {esc(snap['method']['label'])}</p>
    <p><a href="{BASE}">All 5 BTR metros</a> · <a href="/rent-drops/">US Apartment Rent Drops</a> · <a href="/feeds/#real-estate">Managed Data Feeds</a> · <a href="/">Actor Catalog</a></p>
  </div>
</footer>
<script type="module" src="{BASE}dscr-calc.mjs"></script>
<script type="module" src="/rent-drops/calc.mjs"></script>
</body>
</html>
"""


# ------------------------------------------------------------------ JSON-LD builders
def dataset_ld(name: str, desc: str, url: str, snap: dict, csv_path: str | None, place: str, n_comms: int) -> dict:
    obj = {
        "@context": "https://schema.org",
        "@type": "Dataset",
        "name": name,
        "description": desc,
        "url": url,
        "dateModified": snap["snapshot_date"],
        "temporalCoverage": snap["snapshot_date"],
        "isAccessibleForFree": True,
        "creator": {"@type": "Organization", "name": "Listingrail", "url": "https://listingrail.com/"},
        "spatialCoverage": {"@type": "Place", "name": place},
        "measurementTechnique": (
            "Weekly polling of verified institutional Build-to-Rent communities via publicly advertised listings; "
            "strict move-in concession regex; 12-month net-effective rent amortization; zero agent PII."
        ),
        "variableMeasured": [
            "BTR concession share",
            "2BR-4BR asking rent",
            "2BR-4BR net-effective rent",
            "median weeks free",
            "consecutive weeks in concession",
        ],
        "size": f"{n_comms} verified institutional BTR communities",
    }
    if csv_path:
        obj["distribution"] = [
            {"@type": "DataDownload", "encodingFormat": "text/csv", "contentUrl": SITE + csv_path}
        ]
    return obj


def faq_ld(qa: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in qa
        ],
    }


def crumbs_ld(items: list[tuple[str, str]]) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name, "item": SITE + path}
            for i, (name, path) in enumerate(items)
        ],
    }


# ------------------------------------------------------------------ Page renderers
def render_hub_page(snap: dict, indexable: bool = True) -> str:
    d = snap["snapshot_date"]
    year = date.fromisoformat(d).year
    ms = snap["metros"]
    total_comms = sum(m["n_communities"] for m in ms)
    total_plans = sum(m["n_floor_plans"] for m in ms)
    total_ver = sum(m["concessions"]["n_verified"] for m in ms)
    share_all = (total_ver / total_comms * 100.0) if total_comms else 0.0
    fw_list = [m["concessions"]["median_free_weeks"] for m in ms if m["concessions"].get("median_free_weeks")]
    med_fw = sorted(fw_list)[len(fw_list) // 2] if fw_list else 6.0

    title = f"US Build-to-Rent (BTR) Concession Tracker — 5 Sunbelt Metros ({year})"
    desc = (
        f"Weekly BTR community concessions across {total_comms} verified single-family & cottage communities in "
        f"Phoenix, Dallas, Atlanta, Charlotte & Tampa ({pct(share_all)} offering specials). Free 25-row CSVs & DSCR calculator."
    )
    summary = hub_summary_text(snap)
    qa = hub_faq(snap)
    jsonld = [
        dataset_ld(
            f"US Build-to-Rent (BTR) Community Concession & Lease-Up Benchmark ({d})",
            summary,
            SITE + BASE,
            snap,
            None,
            "Phoenix, Dallas, Atlanta, Charlotte, and Tampa, United States",
            total_comms,
        ),
        faq_ld(qa),
        crumbs_ld([("Home", "/"), ("BTR Concession Tracker", BASE)]),
    ]

    ranked = sorted(ms, key=lambda m: (-(m["concessions"].get("share_pct") or 0.0), m["slug"]))
    metro_rows = []
    for m in ranked:
        c = m["concessions"]
        b3 = m["bedrooms"].get("3", {})
        b2 = m["bedrooms"].get("2", {})
        ask3 = b3["headline_median"] if b3.get("published") else (b2["headline_median"] if b2.get("published") else None)
        net3 = b3["net_effective_median"] if b3.get("published") else (b2["net_effective_median"] if b2.get("published") else None)
        share_val = c.get("share_pct") or 0.0
        fw_val = c.get("median_free_weeks")
        metro_rows.append(
            f'<tr data-metro="{esc(m["label"])}" data-share="{share_val}" data-fw="{fw_val or ""}" '
            f'data-ask="{ask3 or ""}" data-net="{net3 or ""}" data-comms="{m["n_communities"]}">'
            f'<th scope="row"><a href="{BASE}{esc(m["slug"])}/">{esc(m["label"])}</a></th>'
            f'<td class="num strong">{pct(share_val)}</td>'
            f'<td class="bar-cell" aria-hidden="true"><span class="mini" style="width:{share_val:.1f}%"></span></td>'
            f'<td class="num">{wk(fw_val) + " wk" if fw_val else "—"}</td>'
            f'<td class="num">{usd(ask3) if ask3 else "n/a"}</td>'
            f'<td class="num strong">{usd(net3) if net3 else "n/a"}</td>'
            f'<td class="num">{m["n_communities"]}</td>'
            f'<td><a class="dl" href="{CSV_BASE}{esc(m["slug"])}.csv">25-row CSV</a></td></tr>'
        )

    # Aggregate operator exposure across all 5 metros
    op_agg: dict[str, dict] = {}
    for m in ms:
        for o in m.get("by_operator") or []:
            lbl = o["label"]
            rec = op_agg.setdefault(lbl, {"n": 0, "conc": 0, "metros": set()})
            rec["n"] += o["n_communities"]
            rec["conc"] += o["n_concessions"]
            rec["metros"].add(m["city"])
    op_rows = []
    for lbl, r in sorted(op_agg.items(), key=lambda kv: (-kv[1]["n"], kv[0]))[:12]:
        sh = round(r["conc"] / r["n"] * 100.0, 1) if r["n"] else 0.0
        op_rows.append(
            f"<tr><th scope=\"row\">{esc(lbl)}</th>"
            f"<td class=\"num\">{r['n']}</td>"
            f"<td class=\"num strong\">{pct(sh)}</td>"
            f"<td>{esc(', '.join(sorted(r['metros'])))}</td></tr>"
        )

    # Default DSCR calculator rent from 3BR median across metros
    ask3_vals = [m["bedrooms"]["3"]["headline_median"] for m in ms if m["bedrooms"].get("3", {}).get("published")]
    default_ask = int(half_up(sorted(ask3_vals)[len(ask3_vals) // 2])) if ask3_vals else 2450
    presets = [
        ("5-Metro 3BR median", {"asking": default_ask, "units": 150, "kind": "weeks", "amount": wk(med_fw), "loan": 28000000, "rate": 6.5, "amort": 30}),
        ("8 weeks free lease-up", {"asking": default_ask, "units": 150, "kind": "weeks", "amount": 8, "loan": 30000000, "rate": 6.75, "amort": 30}),
        ("IO construction bridge", {"asking": default_ask, "units": 150, "kind": "weeks", "amount": 8, "loan": 30000000, "rate": 7.25, "amort": 0}),
        ("Stabilized (no special)", {"asking": default_ask, "units": 150, "kind": "none", "amount": 0, "loan": 28000000, "rate": 6.5, "amort": 30}),
    ]

    return (
        head_html(title, desc, BASE, jsonld, d, indexable=indexable)
        + masthead([("Home", "/"), ("BTR Concession Tracker", None)], d)
        + f"""<main id="main" class="wrap">
<article>
<div class="lead">
  <h1>US Build-to-Rent community concessions</h1>
  <p class="dateline">Snapshot <time datetime="{esc(d)}">{fmt_date(d)}</time> · {total_comms} verified institutional BTR communities ({total_plans:,} floor plans) across 5 Sunbelt metros · publicly advertised asks only</p>
  <div class="lead-grid">
    <p class="answer" id="summary">{esc(summary)}</p>
    <dl class="lead-facts">
      <div><dt>Offering a concrete special</dt><dd>{pct(share_all)}</dd></div>
      <div><dt>Typical free time</dt><dd>{wk(med_fw)} weeks</dd></div>
      <div><dt>Verified BTR communities</dt><dd>{total_comms:,}</dd></div>
      <div><dt>Zero-login CSV samples</dt><dd>125 rows (5 CSVs)</dd></div>
    </dl>
  </div>
  <div class="hero-actions">
    <a class="btn" href="{esc(utm(FEEDS_URL + '#real-estate', 'hero', 'btr-hub'))}">Start Weekly BTR Feed ($199/mo)</a>
    <a class="btn ghost" href="#dscr-calculator">Open DSCR Impact Calculator</a>
  </div>
  {metro_nav_strip(ms, None)}
</div>

<section id="metros" aria-labelledby="metros-h">
  <h2 id="metros-h">5-Metro Sunbelt BTR concession ledger</h2>
  <p>Click any column header to sort, open a metro page for 2BR–4BR spreads and operator exposure, or download the 25-row Excel-ready CSV directly.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Five metro BTR comparison table">
  <table class="hub" data-sortable>
    <thead>
      <tr>
        <th scope="col"><button type="button" data-key="metro" data-type="text">Metro</button></th>
        <th scope="col" class="num" aria-sort="descending"><button type="button" data-key="share" data-type="num">Concession %</button></th>
        <th scope="col" class="bar-cell" aria-hidden="true"></th>
        <th scope="col" class="num"><button type="button" data-key="fw" data-type="num">Med. free</button></th>
        <th scope="col" class="num"><button type="button" data-key="ask" data-type="num">3BR asking</button></th>
        <th scope="col" class="num"><button type="button" data-key="net" data-type="num">3BR net-eff</button></th>
        <th scope="col" class="num"><button type="button" data-key="comms" data-type="num">Communities</button></th>
        <th scope="col">Free CSV</th>
      </tr>
    </thead>
    <tbody>{''.join(metro_rows)}</tbody>
  </table>
  </div>
</section>

<section id="operators" aria-labelledby="ops-h">
  <h2 id="ops-h">Institutional BTR operators tracked across the 5 metros</h2>
  <p>Communities registered across Phoenix, Dallas, Atlanta, Charlotte, and Tampa by institutional operator/brand tag.</p>
  <div class="scroll" tabindex="0" role="region" aria-label="Cross-metro operator exposure">
  <table>
    <thead><tr><th scope="col">Operator / brand</th><th scope="col" class="num">Tracked communities</th><th scope="col" class="num">Concession share</th><th scope="col">Active metros</th></tr></thead>
    <tbody>{''.join(op_rows)}</tbody>
  </table>
  </div>
</section>

{faq_html(qa, "Questions BTR developers and lenders ask")}
</article>

{dscr_calculator_section(
    "BTR Lease-Up Concession & DSCR Impact Calculator",
    "Model how 4 to 12 weeks free during a Sunbelt Build-to-Rent lease-up compresses Year-1 Net Operating Income and Debt Service Coverage Ratio (DSCR) against a 1.15x lender covenant.",
    default_ask,
    med_fw,
    presets,
)}
{comparison_section()}
{cta_section("btr-hub", "Automate weekly 5-metro BTR concession tracking")}
{method_section(snap["method"])}
</main>
"""
        + footer_html(snap)
    )


def render_metro_page(m: dict, snap: dict, indexable: bool = True) -> str:
    d = snap["snapshot_date"]
    year = date.fromisoformat(d).year
    path = f"{BASE}{m['slug']}/"
    c = m["concessions"]
    best = _best_bed(m)
    b3 = m["bedrooms"].get("3", {})
    b2 = m["bedrooms"].get("2", {})
    ref_bed = b3 if b3.get("published") else (b2 if b2.get("published") else (best[1] if best else None))
    default_ask = int(half_up(ref_bed["headline_median"])) if ref_bed else 2400
    default_fw = float(c.get("median_free_weeks") or 6.0)

    title = f"{m['label']} Build-to-Rent (BTR) Concessions & Lease-Up ({year})"
    desc = (
        f"{m['label']} BTR tracker ({fmt_date(d)}): {pct(c['share_pct'])} of {m['n_communities']} verified institutional "
        f"BTR communities offer specials"
        + (f" (median {wk(c['median_free_weeks'])} wk free)" if c.get("median_free_weeks") else "")
        + (f"; {ref_bed['label']} {usd(ref_bed['headline_median'])} ask / {usd(ref_bed['net_effective_median'])} net-eff." if ref_bed else ".")
        + " Free 25-row CSV & DSCR calculator."
    )
    summary = metro_summary_text(m, d)
    qa = metro_faq(m, d)
    jsonld = [
        dataset_ld(
            f"{m['label']} Build-to-Rent (BTR) Community Concession & Asking Rent Dataset ({d})",
            summary,
            SITE + path,
            snap,
            m["sample_csv"],
            m["label"],
            m["n_communities"],
        ),
        faq_ld(qa),
        crumbs_ld([("Home", "/"), ("BTR Concession Tracker", BASE), (m["label"], path)]),
    ]

    lead_facts = [
        f"<div><dt>Offering a concrete special</dt><dd>{pct(c['share_pct'])}</dd></div>",
        f"<div><dt>Median free time</dt><dd>{wk(c['median_free_weeks']) + ' weeks' if c.get('median_free_weeks') else '—'}</dd></div>",
    ]
    if ref_bed:
        lead_facts.append(f"<div><dt>{esc(ref_bed['label'])} net-effective</dt><dd>{usd(ref_bed['net_effective_median'])}</dd></div>")
    lead_facts.append(f"<div><dt>Verified BTR communities</dt><dd>{m['n_communities']:,}</dd></div>")

    presets = []
    if b3.get("published"):
        presets.append((f"{m['city']} 3BR median", {"asking": int(half_up(b3["headline_median"])), "units": 150, "kind": "weeks", "amount": wk(default_fw), "loan": 28000000, "rate": 6.5, "amort": 30}))
    if b2.get("published"):
        presets.append((f"{m['city']} 2BR median", {"asking": int(half_up(b2["headline_median"])), "units": 150, "kind": "weeks", "amount": wk(default_fw), "loan": 25000000, "rate": 6.5, "amort": 30}))
    presets.append(("8 weeks free stress", {"asking": default_ask, "units": 150, "kind": "weeks", "amount": 8, "loan": 30000000, "rate": 6.75, "amort": 30}))
    presets.append(("IO bridge (0 amort)", {"asking": default_ask, "units": 150, "kind": "weeks", "amount": wk(default_fw), "loan": 30000000, "rate": 7.25, "amort": 0}))

    other_metros = "".join(
        f'<li><a href="{BASE}{esc(x["slug"])}/">{esc(x["label"])} BTR Tracker</a> <span>{pct(x["concessions"]["share_pct"])}</span></li>'
        for x in snap["metros"]
        if x["slug"] != m["slug"]
    )
    rent_drops_link = f"/rent-drops/{m['slug']}/"

    return (
        head_html(title, desc, path, jsonld, d, indexable=indexable)
        + masthead([("Home", "/"), ("BTR Tracker", BASE), (m["label"], None)], d)
        + f"""<main id="main" class="wrap">
<article>
<div class="lead">
  <h1>{esc(m['label'])} Build-to-Rent concessions</h1>
  <p class="dateline">Snapshot <time datetime="{esc(d)}">{fmt_date(d)}</time> · {m['n_communities']} verified institutional BTR communities ({m['n_floor_plans']:,} floor plans) · publicly advertised asking rents &amp; specials</p>
  <div class="lead-grid">
    <p class="answer" id="summary">{esc(summary)}</p>
    <dl class="lead-facts">{''.join(lead_facts)}</dl>
  </div>
  <div class="hero-actions">
    <a class="btn" href="{esc(utm(FEEDS_URL + '#real-estate', 'hero', m['slug']))}">Start Weekly BTR Feed ($199/mo)</a>
    <a class="btn ghost dl" href="{esc(CSV_BASE + m['slug'] + '.csv')}">Download 25-row {esc(m['city'])} CSV</a>
    <a class="btn ghost" href="#dscr-calculator">Run DSCR Calculator</a>
  </div>
  {metro_nav_strip(snap["metros"], m["slug"])}
</div>

{bedroom_section(m)}
{operator_format_section(m)}
{weekly_diffs_section(m, d)}
{sample_section(m)}
{faq_html(qa, f"{m['label']} BTR tracker questions")}
</article>

{dscr_calculator_section(
    f"{m['city']} BTR Lease-Up Concession & DSCR Impact Calculator",
    f"Pre-loaded with {m['label']} BTR median rents and move-in specials. Adjust unit count, concession weeks, operating expenses, and debt terms to test Year-1 NOI drag and lender DSCR coverage.",
    default_ask,
    default_fw,
    presets,
)}
{comparison_section()}
{cta_section(m["slug"], f"Automate weekly {m['label']} BTR concession feeds")}
{method_section(snap["method"])}

<nav class="near" aria-labelledby="near-h">
  <h2 id="near-h">Other tracked Sunbelt BTR metros</h2>
  <ul>{other_metros}</ul>
  <p><a href="{BASE}">Back to 5-Metro BTR Overview</a> · <a href="{esc(rent_drops_link)}">Compare with {esc(m['label'])} conventional apartments (/rent-drops/)</a></p>
</nav>
</main>
"""
        + footer_html(snap)
    )


def sitemap_xml(urls: list[str], snap_date: str) -> str:
    items = "\n".join(
        f"  <url>\n    <loc>{esc(u)}</loc>\n    <lastmod>{esc(snap_date)}</lastmod>\n    <changefreq>weekly</changefreq>\n  </url>"
        for u in urls
    )
    return '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + items + "\n</urlset>\n"


def build(
    snap: dict,
    out_dir: Path,
    sitemap_path: Path | None = None,
    strict_audit: bool = True,
    indexable: bool | None = None,
) -> tuple[list[Path], dict[str, list[str]]]:
    validate(snap)
    allow_index = INDEX if indexable is None else bool(indexable)
    rendered_by_url: dict[str, str] = {SITE + BASE: render_hub_page(snap, indexable=allow_index)}
    path_for_url: dict[str, Path] = {SITE + BASE: out_dir / "index.html"}

    for m in snap["metros"]:
        u = f"{SITE}{BASE}{m['slug']}/"
        rendered_by_url[u] = render_metro_page(m, snap, indexable=allow_index)
        path_for_url[u] = out_dir / m["slug"] / "index.html"

    for u, html_text in rendered_by_url.items():
        check_page_pii(html_text)

    audit_report = pseo_audit(rendered_by_url)
    failing = {u: probs for u, probs in audit_report.items() if probs}
    if failing and strict_audit:
        details = "; ".join(f"{u}: {', '.join(probs)}" for u, probs in failing.items())
        raise BuildError(f"pseo.audit() failed: {details}")

    # Downgrade any failing page to noindex,follow if strict_audit=False
    passing_urls: list[str] = []
    written: list[Path] = []
    for u, html_text in rendered_by_url.items():
        if audit_report[u]:
            html_text = html_text.replace(
                '<meta name="robots" content="index,follow" />',
                '<meta name="robots" content="noindex,follow" />',
                1,
            )
        else:
            passing_urls.append(u)
        dest = path_for_url[u]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html_text, encoding="utf-8")
        written.append(dest)

    if sitemap_path is not None and allow_index and passing_urls:
        sitemap_path.write_text(sitemap_xml(passing_urls, snap["snapshot_date"]), encoding="utf-8")
    return written, audit_report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--snapshot", type=Path, default=DEFAULT_SNAPSHOT)
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--sitemap", type=Path, default=DEFAULT_SITEMAP)
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--index", action="store_true", help="Emit index,follow and write sitemap (owned-host builds only)")
    ap.add_argument("--allow-audit-fail", action="store_true")
    args = ap.parse_args(argv)

    try:
        snap = load_snapshot(args.snapshot)
        if args.dry_run:
            hub_summary_text(snap)
            for m in snap["metros"]:
                metro_summary_text(m, snap["snapshot_date"])
            print(f"Dry run OK: {len(snap['metros']) + 1} pages from {args.snapshot} ({snap['snapshot_date']})")
            return 0
        paths, report = build(
            snap,
            args.out,
            sitemap_path=args.sitemap,
            strict_audit=not args.allow_audit_fail,
            indexable=True if args.index else None,
        )
    except BuildError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    passed = sum(1 for probs in report.values() if not probs)
    print(f"Built {len(paths)} BTR tracker pages under {args.out} ({passed}/{len(report)} passed pseo.audit())")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
