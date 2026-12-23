#!/usr/bin/env python3
"""Weekly Sunbelt submarket & ZIP apartment concession snapshot for /rent-drops/<metro>/<zip-slug>/.

Queries the Listingrail API (source=apartments-com, type=rent, limit=100) using bare 5-digit
ZIP codes from config/sunbelt_zips.json, enforces strict postal_code == target_zip filtering
(plus explicit 2-ZIP submarket clustering for core ZIPs below 60 properties), computes
Studio-3BR headline vs net-effective medians (n >= 20, co-living filtered), Submarket-vs-Metro
spreads against data/rent-drops/latest.json, Week-4 30-day rent-cut diffs, and sanitized
25-row Excel-ready ZIP CSV samples.

Nothing raw or PII-bearing is written: rows are rebuilt from whitelisted fields only ([p-raw]).

Usage:
    python3 scripts/fetch_sunbelt_zips.py --dry-run
    python3 scripts/fetch_sunbelt_zips.py --batch 2 --cache-dir "$TMPDIR/zip-cache"
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import io
import json
import os
import re
import statistics
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import rent_drops_lib as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config" / "sunbelt_zips.json"
DEFAULT_METRO_SNAPSHOT = ROOT / "data" / "rent-drops" / "latest.json"
DEFAULT_OUT_DIR = ROOT / "data" / "rent-drops" / "zips"
DEFAULT_KEY_PATH = Path("/home/paseo/.secrets/listingrail-feed-sample-key.txt")
API_URL = "https://listingrail.com/v1/listings/search"
MIN_EXACT_PROPERTIES = 60

CONTACT_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\(?\b\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}\b")

ZIP_CSV_FIELDS = [
    "zip",
    "property_name",
    "beds",
    "sqft",
    "asking_rent",
    "concession_text",
    "free_weeks",
    "net_effective_rent",
    "rent_per_sqft",
    "snapshot_date",
    "concession_verified",
    "concession_type",
    "already_net",
    "listing_id",
    "listing_url",
]


class FetchError(RuntimeError):
    pass


def load_key() -> str:
    k = os.environ.get("LISTINGRAIL_API_KEY", "").strip()
    if k:
        return k
    if DEFAULT_KEY_PATH.is_file():
        return DEFAULT_KEY_PATH.read_text().strip()
    raise SystemExit("ERROR: LISTINGRAIL_API_KEY is not set and no key file exists; nothing written.")


def sanitize_text(value: str, max_len: int = 80) -> str:
    """Strip any contact-like text (emails, phone numbers) and normalize whitespace."""
    text = " ".join(str(value or "").split())
    text = CONTACT_RE.sub("", text)
    text = " ".join(text.split())
    return text[:max_len]


def normalize_zip(postal_code) -> str:
    """Extract leading 5-digit US ZIP code or empty string."""
    m = re.match(r"^\s*(\d{5})", str(postal_code or ""))
    return m.group(1) if m else ""


def filter_exact_zip(rows: list[dict], target_zip: str, state: str) -> tuple[list[dict], dict]:
    """Clean Apartments.com rows and enforce strict postal_code == target_zip.

    Returns (exact_properties, stats) without ever blending neighboring ZIP codes.
    """
    z = normalize_zip(target_zip)
    if not z:
        raise ValueError(f"invalid 5-digit target_zip: {target_zip!r}")
    cleaned = [c for r in rows if (c := R.clean_apartments_property(r, state))]
    exact: list[dict] = []
    seen_ids: set[str] = set()
    neighbor_counts: dict[str, int] = {}
    for prop in cleaned:
        pz = normalize_zip(prop.get("zip"))
        if pz != z:
            if pz:
                neighbor_counts[pz] = neighbor_counts.get(pz, 0) + 1
            continue
        pid = prop.get("id") or ""
        if pid and pid in seen_ids:
            continue
        if pid:
            seen_ids.add(pid)
        prop["zip"] = z
        prop["name"] = sanitize_text(prop.get("name") or "", 80)
        prop["concession"]["matched"] = [sanitize_text(x, 60) for x in prop["concession"].get("matched") or [] if sanitize_text(x, 60)]
        exact.append(prop)
    n_raw = len(rows)
    n_cleaned = len(cleaned)
    n_exact = len(exact)
    n_neighbor = max(0, n_cleaned - n_exact)
    purity = round(n_exact / n_cleaned * 100, 1) if n_cleaned else 0.0
    top_neighbors = dict(sorted(neighbor_counts.items(), key=lambda kv: (-kv[1], kv[0]))[:4])
    return exact, {
        "zip": z,
        "n_raw": n_raw,
        "n_cleaned_in_state": n_cleaned,
        "n_exact": n_exact,
        "n_neighbor_dropped": n_neighbor,
        "exact_purity_pct": purity,
        "top_neighbor_zips_dropped": top_neighbors,
    }


def merge_cluster_properties(per_zip_props: list[tuple[str, list[dict]]]) -> tuple[list[dict], dict[str, int]]:
    """Combine exact-ZIP property lists for an explicit 1-ZIP or 2-ZIP submarket without double-counting ids."""
    merged: list[dict] = []
    seen_ids: set[str] = set()
    counts: dict[str, int] = {}
    for z, props in per_zip_props:
        added = 0
        for p in props:
            pid = p.get("id") or ""
            if pid and pid in seen_ids:
                continue
            if pid:
                seen_ids.add(pid)
            merged.append(p)
            added += 1
        counts[z] = added
    return merged, counts


def zip_sample_rows(apts: list[dict], snapshot_date: str, n: int = 25) -> list[dict]:
    """Deterministic sanitized 25-row Excel-ready ZIP sample (one floor plan per property, verified concessions first)."""
    pairs, _ = R.usable_plans(apts)
    first: dict[str, tuple[dict, dict]] = {}
    for p, fp in sorted(pairs, key=lambda x: (x[0]["id"], x[1]["beds"], x[1]["rent"])):
        first.setdefault(p["id"], (p, fp))
    rows: list[dict] = []
    for p, fp in sorted(first.values(), key=lambda x: (not x[0]["concession"]["verified"], -(x[0]["concession"]["free_weeks"] or 0.0), x[0]["id"])):
        c = p["concession"]
        matched_phrase = "; ".join(c.get("matched") or [])
        concession_text = sanitize_text(matched_phrase, 80) if c["verified"] else ""
        rows.append({
            "zip": p["zip"],
            "property_name": sanitize_text(p["name"], 80),
            "beds": fp["beds"],
            "sqft": int(fp["sqft"]) if fp["sqft"] else "",
            "asking_rent": int(round(fp["rent"])),
            "concession_text": concession_text,
            "free_weeks": c["free_weeks"] if c["free_weeks"] else "",
            "net_effective_rent": int(round(R.net_effective(fp["rent"], c))),
            "rent_per_sqft": round(fp["rent"] / fp["sqft"], 2) if fp["sqft"] else "",
            "snapshot_date": snapshot_date,
            "concession_verified": "yes" if c["verified"] else "no",
            "concession_type": "+".join(c["kinds"]),
            "already_net": ("yes" if c["already_net"] else "no") if c["verified"] else "",
            "listing_id": p["id"],
            "listing_url": p["url"],
        })
    # Fallback to property-level rows if a ZIP has <25 properties with floor plans
    if len(rows) < n:
        used_ids = {r["listing_id"] for r in rows}
        for p in sorted(apts, key=lambda x: (not x["concession"]["verified"], x["id"])):
            if len(rows) >= n:
                break
            if p["id"] in used_ids or p["coliving"]:
                continue
            c = p["concession"]
            concession_text = sanitize_text("; ".join(c.get("matched") or []), 80) if c["verified"] else ""
            rows.append({
                "zip": p["zip"],
                "property_name": sanitize_text(p["name"], 80),
                "beds": p["beds"] if p["beds"] is not None else "",
                "sqft": int(p["sqft"]) if p["sqft"] else "",
                "asking_rent": int(round(p["price"])),
                "concession_text": concession_text,
                "free_weeks": c["free_weeks"] if c["free_weeks"] else "",
                "net_effective_rent": int(round(R.net_effective(p["price"], c))),
                "rent_per_sqft": round(p["price"] / p["sqft"], 2) if p["sqft"] else "",
                "snapshot_date": snapshot_date,
                "concession_verified": "yes" if c["verified"] else "no",
                "concession_type": "+".join(c["kinds"]),
                "already_net": ("yes" if c["already_net"] else "no") if c["verified"] else "",
                "listing_id": p["id"],
                "listing_url": p["url"],
            })
    return rows[:n]


def compute_metro_spread(submarket_conc: dict, submarket_beds: dict, submarket_psf: float | None, parent_metro: dict) -> dict:
    """Compute Submarket-vs-Metro spreads against the parent metro row in data/rent-drops/latest.json."""
    mc = parent_metro.get("concessions") or {}
    m_share = mc.get("share_pct")
    s_share = submarket_conc.get("share_pct")
    share_pp = round(s_share - m_share, 1) if (s_share is not None and m_share is not None) else None

    m_fw = mc.get("median_free_weeks")
    s_fw = submarket_conc.get("median_free_weeks")
    fw_diff = round(s_fw - m_fw, 1) if (s_fw is not None and m_fw is not None) else None

    bed_spreads = {}
    for b in ("0", "1", "2", "3"):
        mb = (parent_metro.get("bedrooms") or {}).get(b) or {}
        sb = submarket_beds.get(b) or {}
        if mb.get("published") and sb.get("published"):
            ask_diff = round(sb["headline_median"] - mb["headline_median"], 2)
            ask_pct = round(ask_diff / mb["headline_median"] * 100, 1) if mb["headline_median"] else None
            net_diff = round(sb["net_effective_median"] - mb["net_effective_median"], 2)
            net_pct = round(net_diff / mb["net_effective_median"] * 100, 1) if mb["net_effective_median"] else None
            bed_spreads[b] = {
                "label": sb["label"],
                "submarket_headline": sb["headline_median"],
                "metro_headline": mb["headline_median"],
                "headline_diff_usd": ask_diff,
                "headline_diff_pct": ask_pct,
                "submarket_net_effective": sb["net_effective_median"],
                "metro_net_effective": mb["net_effective_median"],
                "net_effective_diff_usd": net_diff,
                "net_effective_diff_pct": net_pct,
            }
        else:
            bed_spreads[b] = None

    m_psf = parent_metro.get("rent_per_sqft_median")
    psf_diff = round(submarket_psf - m_psf, 3) if (submarket_psf is not None and m_psf is not None) else None
    return {
        "metro_slug": parent_metro["slug"],
        "metro_label": parent_metro["label"],
        "metro_snapshot_date": parent_metro["snapshot_date"],
        "metro_concession_share_pct": m_share,
        "submarket_concession_share_pct": s_share,
        "concession_share_spread_pp": share_pp,
        "metro_median_free_weeks": m_fw,
        "submarket_median_free_weeks": s_fw,
        "free_weeks_spread": fw_diff,
        "metro_rent_per_sqft": m_psf,
        "submarket_rent_per_sqft": submarket_psf,
        "rent_per_sqft_spread": psf_diff,
        "bedrooms": bed_spreads,
    }


def summarize_submarket(
    cfg_entry: dict,
    per_zip_raw: list[tuple[str, list[dict]]],
    parent_metro: dict,
    today: str,
    prior: dict[str, dict],
) -> tuple[dict, dict]:
    """Build a sanitized submarket aggregate record + history record from exact-ZIP raw responses."""
    state = cfg_entry["state"]
    per_zip_props: list[tuple[str, list[dict]]] = []
    zip_stats: list[dict] = []
    for z, raw_rows in per_zip_raw:
        exact, st = filter_exact_zip(raw_rows, z, state)
        per_zip_props.append((z, exact))
        zip_stats.append(st)

    apts, per_zip_counts = merge_cluster_properties(per_zip_props)
    beds, removed = R.bedroom_table(apts)
    conc = R.concession_summary(apts)
    hist = R.history_record(apts, [])
    all_psf = [fp["rent"] / fp["sqft"] for _, fp in R.usable_plans(apts)[0] if fp["sqft"]]
    psf_med = round(statistics.median(all_psf), 3) if len(all_psf) >= R.MIN_BUCKET_N else None
    zips = [normalize_zip(z) for z in cfg_entry["zips"]]
    is_cluster = len(zips) > 1
    zip_display = " + ".join(zips)
    full_label = f"{cfg_entry['name']} ({zip_display})"
    n_raw_total = sum(s["n_raw"] for s in zip_stats)
    n_cleaned_total = sum(s["n_cleaned_in_state"] for s in zip_stats)
    n_neighbor_total = sum(s["n_neighbor_dropped"] for s in zip_stats)
    purity_pct = round(len(apts) / n_cleaned_total * 100, 1) if n_cleaned_total else 0.0

    rec = {
        "batch": int(cfg_entry["batch"]),
        "metro_slug": cfg_entry["metro_slug"],
        "metro_label": parent_metro["label"],
        "city": cfg_entry["city"],
        "state": state,
        "slug": cfg_entry["slug"],
        "name": cfg_entry["name"],
        "label": full_label,
        "zips": zips,
        "zip_display": zip_display,
        "is_cluster": is_cluster,
        "cluster_reason": cfg_entry.get("cluster_reason"),
        "snapshot_date": today,
        "n_apartments_com": len(apts),
        "n_priced": len(apts),
        "n_floor_plans": sum(len(p["plans"]) for p in apts),
        "n_plans_removed_per_bed": removed,
        "exact_zip_filter": {
            "strict_postal_match": True,
            "per_zip_counts": per_zip_counts,
            "n_raw_returned": n_raw_total,
            "n_cleaned_in_state": n_cleaned_total,
            "n_neighbor_dropped": n_neighbor_total,
            "exact_purity_pct": purity_pct,
            "per_zip_stats": zip_stats,
        },
        "concessions": conc,
        "bedrooms": beds,
        "rent_per_sqft_median": psf_med,
        "metro_spread": compute_metro_spread(conc, beds, psf_med, parent_metro),
        "rent_cuts_30d": R.rent_cuts(today, hist, prior),
        "sample_rows": zip_sample_rows(apts, today, n=25),
        "sample_csv": f"/data/rent-drops/zips/samples/{cfg_entry['metro_slug']}__{cfg_entry['slug']}.csv",
    }
    return rec, hist


def api_search_zip(key: str, target_zip: str, limit: int, cache_dir: Path | None) -> list[dict]:
    z = normalize_zip(target_zip)
    cache = cache_dir / f"apartments-com__{z}.json" if cache_dir else None
    if cache and cache.is_file():
        return json.loads(cache.read_text()).get("listings") or []
    payload = json.dumps({"source": "apartments-com", "location": z, "type": "rent", "limit": limit}).encode()
    last = None
    for attempt in range(4):
        req = urllib.request.Request(
            API_URL,
            data=payload,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=240) as resp:
                body = resp.read().decode()
            data = json.loads(body)
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_text(body)
            return data.get("listings") or []
        except urllib.error.HTTPError as exc:
            last = exc
            if exc.code == 429:
                ra = exc.headers.get("Retry-After") if exc.headers else None
                wait = int(ra) if (ra and ra.isdigit()) else 10 * (attempt + 1)
                time.sleep(min(wait, 60))
            else:
                time.sleep(3 * (attempt + 1))
        except Exception as exc:  # noqa: BLE001
            last = exc
            time.sleep(3 * (attempt + 1))
    raise FetchError(f"apartments-com {z}: {last}")


def load_prior(history_dir: Path, today: str) -> dict[str, dict[str, dict]]:
    out: dict[str, dict[str, dict]] = {}
    if not history_dir.is_dir():
        return out
    for p in sorted(history_dir.glob("*.json")):
        if p.stem >= today:
            continue
        try:
            out[p.stem] = json.loads(p.read_text())
        except json.JSONDecodeError:
            continue
    by_week: dict[str, str] = {}
    for d in sorted(out):
        by_week[R.iso_week(d)] = d
    return {d: out[d] for d in by_week.values()}


def csv_text(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=ZIP_CSV_FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in ZIP_CSV_FIELDS})
    return buf.getvalue()


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text)
    tmp.replace(path)


def merge_batch_snapshot(
    existing: dict,
    processed_keys: set[str],
    kept: list[dict],
    skipped: list[dict],
    *,
    batch: int | None,
) -> tuple[list[dict], list[dict]]:
    """Merge one batch run into the committed snapshot without dropping other batches.

    A full run (batch is None) replaces every configured submarket; a single-batch run
    updates that batch in place and keeps the other batch's committed records intact.
    """
    kept_by_key = {f"{r['metro_slug']}/{r['slug']}": r for r in kept}
    merged: list[dict] = []
    seen: set[str] = set()
    for old in existing.get("submarkets") or []:
        key = f"{old['metro_slug']}/{old['slug']}"
        if key in processed_keys:
            rec = kept_by_key.get(key)
            if rec is not None:
                merged.append(rec)
                seen.add(key)
        elif batch is not None and int(old.get("batch", 0)) != batch:
            merged.append(old)
            seen.add(key)
    for rec in kept:
        key = f"{rec['metro_slug']}/{rec['slug']}"
        if key not in seen:
            merged.append(rec)
            seen.add(key)
    old_skipped = existing.get("skipped_below_floor") or []
    merged_skipped = [x for x in old_skipped if x["key"] not in processed_keys] + [
        x for x in skipped if x["key"] in processed_keys
    ]
    return merged, merged_skipped


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Fetch Sunbelt submarket & ZIP snapshots from Listingrail API.")
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--metro-snapshot", type=Path, default=DEFAULT_METRO_SNAPSHOT)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--cache-dir", type=Path, default=None, help="Store/reuse raw API JSON responses outside repo")
    ap.add_argument("--batch", type=int, default=None, help="Filter to a single batch number (e.g. 2)")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--date", default=None, help="Override snapshot date (YYYY-MM-DD)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    cfg = json.loads(args.config.read_text())
    min_exact = int(cfg.get("min_exact_properties", MIN_EXACT_PROPERTIES))
    entries = [s for s in cfg.get("submarkets") or [] if args.batch is None or int(s["batch"]) == args.batch]
    unique_zips = sorted({normalize_zip(z) for e in entries for z in e["zips"]})

    if args.dry_run:
        print(
            f"Dry run: {len(entries)} submarkets ({len(unique_zips)} unique bare 5-digit ZIP queries), "
            f"min_exact={min_exact}, batch={args.batch or 'all'}"
        )
        for e in entries:
            print(f"  [B{e['batch']}] /rent-drops/{e['metro_slug']}/{e['slug']}/  zips={e['zips']} ({e['name']})")
        return 0

    metro_snap = json.loads(args.metro_snapshot.read_text())
    metros_by_slug = {m["slug"]: m for m in metro_snap["metros"]}
    missing_metros = sorted({e["metro_slug"] for e in entries if e["metro_slug"] not in metros_by_slug})
    if missing_metros:
        print(f"ERROR: parent metros missing from {args.metro_snapshot}: {missing_metros}", file=sys.stderr)
        return 1

    key = load_key()
    now = datetime.now(timezone.utc)
    today = args.date or now.date().isoformat()
    if args.cache_dir:
        args.cache_dir.mkdir(parents=True, exist_ok=True)

    raw_by_zip: dict[str, list[dict]] = {}
    errors: dict[str, str] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        futs = {pool.submit(api_search_zip, key, z, args.limit, args.cache_dir): z for z in unique_zips}
        for fut in concurrent.futures.as_completed(futs):
            z = futs[fut]
            try:
                raw_by_zip[z] = fut.result()
            except FetchError as exc:
                errors[z] = str(exc)
                print(f"ZIP {z} FETCH FAILED: {exc}", file=sys.stderr, flush=True)
    if errors:
        print(f"ERROR: {len(errors)} ZIP fetches failed: {sorted(errors)}. Nothing written.", file=sys.stderr)
        return 1

    history_dir = args.out_dir / "history"
    samples_dir = args.out_dir / "samples"
    latest_path = args.out_dir / "latest.json"
    existing_snap: dict = {}
    if latest_path.is_file():
        try:
            existing_snap = json.loads(latest_path.read_text())
        except json.JSONDecodeError:
            existing_snap = {}
    prior_all = load_prior(history_dir, today)

    kept: list[dict] = []
    skipped: list[dict] = []
    hist_today: dict[str, dict] = {}
    processed_keys: set[str] = set()
    for e in entries:
        key_id = f"{e['metro_slug']}/{e['slug']}"
        processed_keys.add(key_id)
        per_zip_raw = [(normalize_zip(z), raw_by_zip[normalize_zip(z)]) for z in e["zips"]]
        prior = {d: rec[key_id] for d, rec in prior_all.items() if key_id in rec}
        rec, h = summarize_submarket(e, per_zip_raw, metros_by_slug[e["metro_slug"]], today, prior)
        if rec["n_apartments_com"] >= min_exact:
            kept.append(rec)
            hist_today[key_id] = h
            print(
                f"KEEP {key_id:44s} exact={rec['n_apartments_com']:3d} "
                f"plans={rec['n_floor_plans']:4d} conc={rec['concessions']['share_pct']}% "
                f"spread={rec['metro_spread']['concession_share_spread_pp']}pp",
                flush=True,
            )
        else:
            skipped.append({"key": key_id, "zips": e["zips"], "n_exact": rec["n_apartments_com"]})
            print(
                f"SKIP {key_id:44s} exact={rec['n_apartments_com']:3d} (< {min_exact})",
                file=sys.stderr,
                flush=True,
            )

    merged_submarkets, merged_skipped = merge_batch_snapshot(
        existing_snap, processed_keys, kept, skipped, batch=args.batch
    )

    for rec in kept:
        csv_name = f"{rec['metro_slug']}__{rec['slug']}.csv"
        write_atomic(samples_dir / csv_name, csv_text(rec["sample_rows"]))

    # Remove stale sample CSVs for submarkets no longer in the merged snapshot
    valid_csvs = {f"{rec['metro_slug']}__{rec['slug']}.csv" for rec in merged_submarkets}
    if samples_dir.is_dir():
        for f in samples_dir.glob("*.csv"):
            if f.name not in valid_csvs:
                f.unlink()

    payload = {
        "generated_at": now.isoformat(timespec="seconds"),
        "snapshot_date": today,
        "iso_week": R.iso_week(today),
        "metro_snapshot_date": metro_snap["snapshot_date"],
        "sources": ["apartments-com"],
        "min_exact_properties": min_exact,
        "batches": cfg.get("batches") or {},
        "method": {
            **R.METHOD,
            "exact_zip_rule": (
                "Each bare 5-digit ZIP is queried independently against Apartments.com and strictly filtered to "
                "postal_code == target_zip. Adjacent ZIPs returned by portal search are discarded. Core ZIPs below "
                f"{min_exact} exact properties are paired into explicitly labeled 2-ZIP submarket clusters."
            ),
            "submarket_vs_metro_spread": (
                "Submarket concession share, median free weeks, and Studio-3BR net-effective medians are compared "
                "directly against the parent metro snapshot in data/rent-drops/latest.json."
            ),
        },
        "skipped_below_floor": merged_skipped,
        "submarkets": merged_submarkets,
    }
    hist_path = history_dir / f"{today}.json"
    hist_all: dict = {}
    if hist_path.is_file():
        try:
            hist_all = json.loads(hist_path.read_text())
        except json.JSONDecodeError:
            hist_all = {}
    for key_id in processed_keys:
        if key_id not in hist_today:
            hist_all.pop(key_id, None)
    hist_all.update(hist_today)
    write_atomic(hist_path, json.dumps(hist_all, separators=(",", ":"), sort_keys=True) + "\n")
    write_atomic(args.out_dir / "latest.json", json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    print(f"Done: kept {len(kept)}/{len(entries)} submarkets (skipped {len(skipped)}) -> {latest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
