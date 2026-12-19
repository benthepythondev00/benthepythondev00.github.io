"""Pure offline logic for the US Build-to-Rent (BTR) Community Concession & Lease-Up Tracker (/btr-tracker/).

Reuses strict concession regex parsing and net-effective rent formulas from scripts/rent_drops_lib.py.
Everything here is deterministic and offline so it can be unit-tested from fixtures without network access.

Red lines enforced here:
- Only communities registered in config/btr_communities.json are published (never blind suburban ZIP sweeps).
- Strict field whitelist: agent names, phone numbers, emails, and raw scraped blobs never leave this module ([p-raw]).
- Publicly advertised asking rents and move-in specials only (never private rent-roll pooling or algorithmic rent-setting advice).
- Week-2+ diffs stay locked (null) until at least 2 distinct ISO weeks of snapshots exist.
"""
from __future__ import annotations

import re
import statistics
from datetime import date

import rent_drops_lib as R

BTR_BEDS = ("1", "2", "3", "4")
BTR_CORE_BEDS = ("2", "3", "4")
BTR_BED_LABELS = {"1": "1BR", "2": "2BR", "3": "3BR", "4": "4BR"}
BTR_MIN_BUCKET_N = 5
DIFF_WEEKS_NEEDED = 2

VALID_FORMATS = ("Detached Cottage", "Single-Family", "Townhome")

CONTACT_RE = re.compile(
    r"[\w.+-]+@[\w-]+\.[\w.]+|\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b",
    re.I,
)

BTR_METHOD = {
    "label": (
        "Publicly advertised asking rents and move-in specials across verified institutional Build-to-Rent "
        "communities. Not signed lease transactions, not pooled private rent rolls, and not rent-setting or lending advice."
    ),
    "registry_rule": (
        "Every published row belongs to an institutional BTR community verified in config/btr_communities.json "
        "with a canonical Apartments.com URL, Operator/Brand tag, Property Format, and Submarket. Scattered individual "
        "houses and blind outer-ring suburban ZIP queries are excluded."
    ),
    "net_effective_formula": R.METHOD["net_effective_formula"],
    "concession_value": R.METHOD["concession_value"],
    "already_net": R.METHOD["already_net"],
    "bedroom_floor_n": BTR_MIN_BUCKET_N,
    "bedroom_note": (
        "2BR, 3BR, and 4BR (plus 1BR cottage) asking and net-effective medians are published only when at least "
        f"{BTR_MIN_BUCKET_N} distinct BTR communities post non-co-living floor plans for that bedroom size (equal community weight)."
    ),
    "weekly_diffs_note": (
        "Consecutive weeks in concession and Week-2+ diffs (increased_special, dropped_special, new_lease_up) "
        "compare identical community IDs across weekly Monday snapshots. Diff counts remain locked until 2 distinct "
        "ISO weeks exist."
    ),
    "dscr_note": (
        "Lease-up DSCR stress calculations amortize advertised specials over the modeled lease term and apply the "
        "resulting effective gross income drag against user-entered operating expenses and annual debt service."
    ),
}

BTR_CSV_FIELDS = [
    "community_id",
    "metro",
    "submarket",
    "community_name",
    "operator_brand",
    "property_format",
    "city",
    "state",
    "zip",
    "beds",
    "sqft",
    "asking_rent",
    "net_effective_rent",
    "rent_per_sqft",
    "concession_verified",
    "concession_type",
    "concession_summary",
    "free_weeks",
    "already_net",
    "consecutive_weeks_in_concession",
    "diff_status",
    "snapshot_date",
    "apartments_url",
]


def sanitize_text(value, max_len: int = 80) -> str:
    """Strip emails, phone numbers, and control whitespace from any text field ([p-raw])."""
    text = " ".join(str(value or "").split())
    text = CONTACT_RE.sub("", text)
    text = " ".join(text.split())
    return text[:max_len]


def canonical_apartments_id(url_or_id: str) -> str:
    """Extract canonical lowercase Apartments.com listing ID from a URL or ID string."""
    s = str(url_or_id or "").strip()
    if not s:
        return ""
    m = re.search(r"apartments\.com/[^/?#]+/([a-z0-9]+)/?(?:[?#].*)?$", s, re.I)
    if m:
        return m.group(1).lower()
    if re.fullmatch(r"[a-z0-9]{5,12}", s, re.I):
        return s.lower()
    return ""


def _num(v, lo: float, hi: float) -> float | None:
    if isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= float(v) <= hi:
        return float(v)
    return None


def clean_btr_listing(raw_item: dict, reg: dict) -> dict | None:
    """Sanitize one Apartments.com actor item matched to a verified registry community ([p-raw]).

    Accepts either direct Apify apartments-com-rent-monitor items or Listingrail-wrapped items.
    Drops all contact fields (phone, email, managementCompanyUrl, description, raw blobs).
    """
    if not isinstance(raw_item, dict) or not isinstance(reg, dict):
        return None
    raw_nested = raw_item.get("raw") if isinstance(raw_item.get("raw"), dict) else {}

    cid = (
        canonical_apartments_id(raw_item.get("listingId") or raw_item.get("id") or "")
        or canonical_apartments_id(raw_item.get("url") or "")
        or canonical_apartments_id(reg.get("community_id") or reg.get("apartments_url") or "")
    )
    if not cid:
        return None

    specials_src = raw_item.get("moveInSpecials")
    if specials_src is None:
        specials_src = raw_nested.get("moveInSpecials")
    conc = R.parse_concession(specials_src)
    conc["matched"] = [sanitize_text(x, 60) for x in conc.get("matched") or [] if sanitize_text(x, 60)]

    fp_list = raw_item.get("floorPlans")
    if fp_list is None:
        fp_list = raw_nested.get("floorPlans")

    plans: list[dict] = []
    seen = set()
    for fp in fp_list or []:
        if not isinstance(fp, dict):
            continue
        beds = fp.get("beds")
        rent = _num(fp.get("rentMin") if fp.get("rentMin") is not None else fp.get("rent"), 500, 30000)
        if not isinstance(beds, (int, float)) or isinstance(beds, bool) or beds < 0 or beds > 6 or rent is None:
            continue
        sqft = _num(fp.get("sqftMin") if fp.get("sqftMin") is not None else fp.get("sqft"), 350, 7500)
        pname = sanitize_text(fp.get("name") or f"{int(beds)}BR Plan", 60)
        if R.COLIVING_RE.search(pname):
            continue
        key = (pname, int(beds), rent, sqft)
        if key in seen:
            continue
        seen.add(key)
        plans.append({"plan": pname, "beds": int(beds), "rent": rent, "sqft": sqft})

    rent_min = _num(
        raw_item.get("rentMin") if raw_item.get("rentMin") is not None else raw_item.get("price"),
        500,
        30000,
    )
    if rent_min is None and plans:
        rent_min = min(fp["rent"] for fp in plans)
    if rent_min is None:
        return None

    # If the listing has top-level beds/rent/sqft but no floorPlans array, create one representative plan
    if not plans:
        beds_top = raw_item.get("bedsMin") if raw_item.get("bedsMin") is not None else raw_item.get("beds")
        if isinstance(beds_top, (int, float)) and not isinstance(beds_top, bool) and 1 <= int(beds_top) <= 6:
            sqft_top = _num(
                raw_item.get("sqftMin") if raw_item.get("sqftMin") is not None else raw_item.get("area"),
                350,
                7500,
            )
            plans.append({"plan": f"{int(beds_top)}BR Home", "beds": int(beds_top), "rent": rent_min, "sqft": sqft_top})

    url = str(reg.get("apartments_url") or raw_item.get("url") or "").strip()
    if not url.startswith("https://www.apartments.com/"):
        url = ""

    zip_code = str(raw_item.get("zip") or raw_item.get("postal_code") or reg.get("zip") or "").strip()[:10]
    m_zip = re.match(r"^(\d{5})", zip_code)
    zip_code = m_zip.group(1) if m_zip else ""

    fmt = str(reg.get("property_format") or "Single-Family").strip()
    if fmt not in VALID_FORMATS:
        fmt = "Single-Family"

    had_specials = bool(R._dedupe_specials(specials_src))
    return {
        "community_id": cid,
        "metro_slug": str(reg["metro_slug"]),
        "name": sanitize_text(reg.get("name") or raw_item.get("name") or raw_item.get("title") or "", 80),
        "operator_brand": sanitize_text(reg.get("operator_brand") or "Independent BTR", 48),
        "property_format": fmt,
        "submarket": sanitize_text(reg.get("submarket") or raw_item.get("city") or "", 48),
        "city": sanitize_text(raw_item.get("city") or reg.get("city") or "", 48),
        "state": sanitize_text(raw_item.get("state") or raw_item.get("region") or reg.get("state") or "", 4).upper(),
        "zip": zip_code,
        "rent_min": round(rent_min, 2),
        "sqft_min": _num(raw_item.get("sqftMin") or raw_item.get("area"), 350, 7500),
        "apartments_url": url,
        "had_specials": had_specials,
        "concession": conc,
        "plans": plans,
    }


def _quartiles(vals: list[float]) -> dict | None:
    if not vals:
        return None
    s = sorted(vals)
    n = len(s)
    return {
        "n": n,
        "p25": round(s[int(0.25 * (n - 1))], 2),
        "median": round(statistics.median(s), 2),
        "p75": round(s[int(0.75 * (n - 1))], 2),
    }


def bedroom_medians(communities: list[dict]) -> dict:
    """Compute 1BR-4BR asking vs net-effective medians across BTR communities (equal weight per community, n_communities >= 5)."""
    table = {}
    for b in BTR_BEDS:
        b_int = int(b)
        by_comm: dict[str, tuple[dict, list[dict]]] = {}
        total_plans = 0
        for c in communities:
            fps = [fp for fp in c["plans"] if fp["beds"] == b_int]
            if fps:
                by_comm[c["community_id"]] = (c, fps)
                total_plans += len(fps)
        n_comms = len(by_comm)
        entry = {
            "label": BTR_BED_LABELS[b],
            "n": total_plans,
            "n_communities": n_comms,
            "published": n_comms >= BTR_MIN_BUCKET_N,
        }
        if n_comms >= BTR_MIN_BUCKET_N:
            heads = [statistics.median(fp["rent"] for fp in fps) for _, fps in by_comm.values()]
            ners = [
                statistics.median(R.net_effective(fp["rent"], c["concession"]) for fp in fps)
                for c, fps in by_comm.values()
            ]
            psf = [
                statistics.median(fp["rent"] / fp["sqft"] for fp in fps if fp.get("sqft"))
                for _, fps in by_comm.values()
                if any(fp.get("sqft") for fp in fps)
            ]
            sqfts = [
                statistics.median(fp["sqft"] for fp in fps if fp.get("sqft"))
                for _, fps in by_comm.values()
                if any(fp.get("sqft") for fp in fps)
            ]
            entry.update({
                "headline_median": round(statistics.median(heads), 2),
                "net_effective_median": round(statistics.median(ners), 2),
                "headline": _quartiles(heads),
                "rent_per_sqft_median": round(statistics.median(psf), 3) if len(psf) >= BTR_MIN_BUCKET_N else None,
                "sqft_median": round(statistics.median(sqfts)) if sqfts else None,
            })
        table[b] = entry
    return table


def btr_concession_summary(communities: list[dict]) -> dict:
    n = len(communities)
    ver = [c for c in communities if c["concession"]["verified"]]
    with_text = sum(1 for c in communities if c["concession"]["verified"] or c.get("had_specials"))
    kinds: dict[str, int] = {}
    for c in ver:
        for k in c["concession"]["kinds"]:
            kinds[k] = kinds.get(k, 0) + 1
    fw = [c["concession"]["free_weeks"] for c in ver if c["concession"].get("free_weeks")]
    disc = [R.discount_pct(c["rent_min"], c["concession"]) for c in ver if not c["concession"].get("already_net")]
    disc = [d for d in disc if d > 0]
    return {
        "basis": "verified BTR communities",
        "n_communities": n,
        "n_with_specials_text": with_text,
        "n_verified": len(ver),
        "share_pct": round(len(ver) / n * 100, 1) if n else None,
        "kinds": kinds,
        "median_free_weeks": round(statistics.median(fw), 1) if fw else None,
        "max_free_weeks": round(max(fw), 1) if fw else None,
        "median_effective_discount_pct": round(statistics.median(disc), 2) if disc else None,
        "n_already_net": sum(1 for c in ver if c["concession"].get("already_net")),
    }


def _rep_plan(comm: dict) -> dict:
    """Pick the most representative BTR floor plan (prefer 3BR -> 2BR -> 4BR -> 1BR -> lowest rent)."""
    pref = {3: 0, 2: 1, 4: 2, 1: 3}
    plans = comm.get("plans") or []
    if plans:
        return min(plans, key=lambda fp: (pref.get(fp["beds"], 9), fp["rent"]))
    return {"plan": "Home", "beds": "", "rent": comm["rent_min"], "sqft": comm.get("sqft_min")}


def history_record(communities: list[dict]) -> dict[str, dict]:
    """Compact PII-free history record per community_id (numbers and booleans only)."""
    out: dict[str, dict] = {}
    for c in communities:
        conc = c["concession"]
        beds_min: dict[str, float] = {}
        for b in BTR_BEDS:
            vals = [fp["rent"] for fp in c["plans"] if fp["beds"] == int(b)]
            if vals:
                beds_min[b] = round(min(vals), 2)
        out[c["community_id"]] = {
            "rent_min": round(c["rent_min"], 2),
            "beds_min": beds_min,
            "concession_verified": bool(conc["verified"]),
            "free_weeks": conc.get("free_weeks"),
            "free_months_equiv": round(R.free_months_equiv(conc), 3) if conc["verified"] else 0.0,
            "dollar_off": conc.get("dollar_off"),
            "already_net": bool(conc.get("already_net")),
            "discount_pct": R.discount_pct(c["rent_min"], conc) if conc["verified"] else 0.0,
        }
    return out


def compute_weekly_tracking(
    today: str,
    communities: list[dict],
    prior_by_date: dict[str, dict[str, dict]],
) -> tuple[dict[str, dict], dict]:
    """Compute consecutive weeks in concession per community and Week-2+ diffs.

    prior_by_date maps earlier snapshot ISO date -> {community_id: history_record} for this metro.
    """
    # Deduplicate prior snapshots to one latest snapshot per distinct ISO week strictly before today's week
    today_week = R.iso_week(today)
    by_week: dict[str, str] = {}
    for d in sorted(prior_by_date):
        if d >= today:
            continue
        w = R.iso_week(d)
        if w == today_week:
            continue
        by_week[w] = d
    ordered_dates = [by_week[w] for w in sorted(by_week)]
    weeks_collected = len(ordered_dates) + 1
    unlocked = weeks_collected >= DIFF_WEEKS_NEEDED
    prev_date = ordered_dates[-1] if ordered_dates else None
    prev_map = prior_by_date[prev_date] if prev_date else {}

    per_comm: dict[str, dict] = {}
    inc_events: list[dict] = []
    drop_events: list[dict] = []
    new_lu_events: list[dict] = []

    for c in communities:
        cid = c["community_id"]
        conc = c["concession"]
        is_ver = bool(conc["verified"])
        fm_now = R.free_months_equiv(conc) if is_ver else 0.0
        disc_now = R.discount_pct(c["rent_min"], conc) if is_ver else 0.0
        fw_now = conc.get("free_weeks")

        # Count consecutive weeks in concession walking backward from today
        streak = 0
        if is_ver:
            streak = 1
            for d in reversed(ordered_dates):
                rec = prior_by_date[d].get(cid)
                if rec and rec.get("concession_verified"):
                    streak += 1
                else:
                    break

        diff_status = "baseline"
        if unlocked:
            prev = prev_map.get(cid)
            if prev is None:
                if is_ver and ((fw_now is not None and fw_now >= 4.0) or disc_now >= 7.0):
                    diff_status = "new_lease_up"
                    new_lu_events.append({
                        "community_id": cid,
                        "name": c["name"],
                        "operator_brand": c["operator_brand"],
                        "submarket": c["submarket"],
                        "event": "new_lease_up",
                        "free_weeks": fw_now,
                        "discount_pct": disc_now,
                    })
                else:
                    diff_status = "new_tracked"
            else:
                was_ver = bool(prev.get("concession_verified"))
                fm_prev = float(prev.get("free_months_equiv") or 0.0)
                disc_prev = float(prev.get("discount_pct") or 0.0)
                if was_ver and not is_ver:
                    diff_status = "dropped_special"
                    drop_events.append({
                        "community_id": cid,
                        "name": c["name"],
                        "operator_brand": c["operator_brand"],
                        "submarket": c["submarket"],
                        "event": "dropped_special",
                        "prev_free_weeks": prev.get("free_weeks"),
                    })
                elif not was_ver and is_ver:
                    if (fw_now is not None and fw_now >= 4.0) or disc_now >= 7.0:
                        diff_status = "new_lease_up"
                        new_lu_events.append({
                            "community_id": cid,
                            "name": c["name"],
                            "operator_brand": c["operator_brand"],
                            "submarket": c["submarket"],
                            "event": "new_lease_up",
                            "free_weeks": fw_now,
                            "discount_pct": disc_now,
                        })
                    else:
                        diff_status = "increased_special"
                        inc_events.append({
                            "community_id": cid,
                            "name": c["name"],
                            "operator_brand": c["operator_brand"],
                            "submarket": c["submarket"],
                            "event": "increased_special",
                            "prev_free_weeks": prev.get("free_weeks"),
                            "free_weeks": fw_now,
                        })
                elif was_ver and is_ver and (fm_now >= fm_prev + 0.25 or disc_now >= disc_prev + 1.5):
                    diff_status = "increased_special"
                    inc_events.append({
                        "community_id": cid,
                        "name": c["name"],
                        "operator_brand": c["operator_brand"],
                        "submarket": c["submarket"],
                        "event": "increased_special",
                        "prev_free_weeks": prev.get("free_weeks"),
                        "free_weeks": fw_now,
                    })
                else:
                    diff_status = "unchanged"

        per_comm[cid] = {
            "consecutive_weeks_in_concession": streak,
            "diff_status": diff_status,
        }

    streaks = [v["consecutive_weeks_in_concession"] for v in per_comm.values() if v["consecutive_weeks_in_concession"] > 0]
    diffs_summary = {
        "weeks_collected": weeks_collected,
        "weeks_needed": DIFF_WEEKS_NEEDED,
        "unlocked": unlocked,
        "prior_date": prev_date,
        "median_consecutive_weeks": round(statistics.median(streaks), 1) if streaks else 0.0,
        "max_consecutive_weeks": max(streaks) if streaks else 0,
        "increased_special": len(inc_events) if unlocked else None,
        "dropped_special": len(drop_events) if unlocked else None,
        "new_lease_up": len(new_lu_events) if unlocked else None,
        "events": (inc_events + new_lu_events + drop_events)[:15] if unlocked else [],
    }
    return per_comm, diffs_summary


def breakdown_by_key(communities: list[dict], key: str, top_n: int = 12) -> list[dict]:
    """Aggregate communities by operator_brand, property_format, or submarket."""
    groups: dict[str, list[dict]] = {}
    for c in communities:
        g = str(c.get(key) or "Other").strip() or "Other"
        groups.setdefault(g, []).append(c)
    rows = []
    for label, grp in groups.items():
        n = len(grp)
        ver = [c for c in grp if c["concession"]["verified"]]
        fw = [c["concession"]["free_weeks"] for c in ver if c["concession"].get("free_weeks")]
        ask = [c["rent_min"] for c in grp]
        ner = [R.net_effective(c["rent_min"], c["concession"]) for c in grp]
        rows.append({
            "label": label,
            "n_communities": n,
            "n_concessions": len(ver),
            "share_pct": round(len(ver) / n * 100, 1) if n else 0.0,
            "median_free_weeks": round(statistics.median(fw), 1) if fw else None,
            "median_asking": round(statistics.median(ask), 2) if ask else None,
            "median_net_effective": round(statistics.median(ner), 2) if ner else None,
        })
    rows.sort(key=lambda r: (-r["n_communities"], -r["share_pct"], r["label"]))
    return rows[:top_n]


def sample_rows(metro_label: str, communities: list[dict], tracking: dict[str, dict], snapshot_date: str, n: int = 25) -> list[dict]:
    """Deterministic 25-row Excel-ready CSV sample per metro (verified concessions first, no PII)."""
    ordered = sorted(
        communities,
        key=lambda c: (
            not c["concession"]["verified"],
            -(c["concession"].get("free_weeks") or 0.0),
            -R.discount_pct(c["rent_min"], c["concession"]),
            c["name"],
            c["community_id"],
        ),
    )
    out = []
    for c in ordered[:n]:
        fp = _rep_plan(c)
        conc = c["concession"]
        tr = tracking.get(c["community_id"], {})
        asking = float(fp["rent"])
        ner = R.net_effective(asking, conc)
        sqft = fp.get("sqft")
        out.append({
            "community_id": c["community_id"],
            "metro": metro_label,
            "submarket": c["submarket"],
            "community_name": c["name"],
            "operator_brand": c["operator_brand"],
            "property_format": c["property_format"],
            "city": c["city"],
            "state": c["state"],
            "zip": c["zip"],
            "beds": fp["beds"],
            "sqft": int(round(sqft)) if sqft else "",
            "asking_rent": int(round(asking)),
            "net_effective_rent": int(round(ner)),
            "rent_per_sqft": round(asking / sqft, 2) if sqft else "",
            "concession_verified": "yes" if conc["verified"] else "no",
            "concession_type": "+".join(conc["kinds"]),
            "concession_summary": "; ".join(conc.get("matched") or [])[:80],
            "free_weeks": conc["free_weeks"] if conc.get("free_weeks") else "",
            "already_net": ("yes" if conc.get("already_net") else "no") if conc["verified"] else "",
            "consecutive_weeks_in_concession": tr.get("consecutive_weeks_in_concession", 0),
            "diff_status": tr.get("diff_status", "baseline"),
            "snapshot_date": snapshot_date,
            "apartments_url": c["apartments_url"],
        })
    return out


def summarize_btr_metro(
    metro_cfg: dict,
    communities: list[dict],
    today: str,
    prior_by_date: dict[str, dict[str, dict]],
) -> tuple[dict, dict[str, dict]]:
    """Produce sanitized metro summary dict + compact history record."""
    tracking, diffs = compute_weekly_tracking(today, communities, prior_by_date)
    hist = history_record(communities)
    beds = bedroom_medians(communities)
    conc = btr_concession_summary(communities)
    all_psf = [
        fp["rent"] / fp["sqft"]
        for c in communities
        for fp in c["plans"]
        if fp.get("sqft")
    ]
    rows = sample_rows(metro_cfg["label"], communities, tracking, today, n=25)
    summary = {
        "slug": metro_cfg["slug"],
        "label": metro_cfg["label"],
        "city": metro_cfg["city"],
        "state": metro_cfg["state"],
        "snapshot_date": today,
        "n_registered": int(metro_cfg.get("n_registered") or len(communities)),
        "n_communities": len(communities),
        "n_floor_plans": sum(len(c["plans"]) for c in communities),
        "concessions": conc,
        "bedrooms": beds,
        "rent_per_sqft_median": round(statistics.median(all_psf), 3) if len(all_psf) >= BTR_MIN_BUCKET_N else None,
        "by_operator": breakdown_by_key(communities, "operator_brand", top_n=10),
        "by_format": breakdown_by_key(communities, "property_format", top_n=5),
        "by_submarket": breakdown_by_key(communities, "submarket", top_n=8),
        "weekly_diffs": diffs,
        "sample_rows": rows,
        "sample_csv": f"/data/btr-tracker/samples/{metro_cfg['slug']}.csv",
    }
    return summary, hist
