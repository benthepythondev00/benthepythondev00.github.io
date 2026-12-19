#!/usr/bin/env python3
"""Weekly 5-metro US Build-to-Rent (BTR) Community Concession & Lease-Up snapshot fetcher.

Polls verified institutional BTR communities registered in config/btr_communities.json across
Phoenix, Dallas, Atlanta, Charlotte, and Tampa via benthepythondev/apartments-com-rent-monitor
(reusing strict concession parsing & net-effective formulas from scripts/rent_drops_lib.py).

Red lines enforced:
- Never relies on blind outer-ring suburban ZIP queries: only publishes communities verified in
  config/btr_communities.json with real weekly snapshots.
- Strips all agent PII (names, phones, emails) and raw scraped blobs ([p-raw]).
- Writes:
    data/btr-tracker/latest.json           sanitized metro aggregates + 25-row samples
    data/btr-tracker/history/<date>.json   community_id -> numeric/concession history (no PII)
    data/btr-tracker/samples/<slug>.csv    25-row Excel-ready sanitized CSV sample per metro

Usage:
    python3 scripts/fetch_btr_tracker.py --dry-run
    python3 scripts/fetch_btr_tracker.py --cache-dir "$TMPDIR/btr-discovery"
    python3 scripts/fetch_btr_tracker.py                     # live Apify fetch
"""
from __future__ import annotations

import argparse
import concurrent.futures
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import btr_tracker_lib as B  # noqa: E402
import rent_drops_lib as R  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "config" / "btr_communities.json"
DEFAULT_OUT_DIR = ROOT / "data" / "btr-tracker"
APIFY_ACTOR_ID = "benthepythondev~apartments-com-rent-monitor"
DEFAULT_APIFY_TOKEN_PATHS = (
    Path("/home/paseo/.secrets/apify-read-token.txt"),
    Path("/home/paseo/.secrets/apify-token.txt"),
)


class FetchError(RuntimeError):
    pass


def load_apify_token() -> str:
    for env_name in ("APIFY_TOKEN", "APIFY_API_TOKEN"):
        val = os.environ.get(env_name, "").strip()
        if val:
            return val
    for p in DEFAULT_APIFY_TOKEN_PATHS:
        if p.is_file():
            val = p.read_text().strip()
            if val:
                return val
    raise SystemExit("ERROR: APIFY_TOKEN is not set and no Apify token file exists; nothing written.")


def load_registry(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not data.get("metros") or not data.get("communities"):
        raise ValueError(f"{path} is missing metros or communities")
    return data


def _apify_request(url: str, token: str, payload: dict | None = None, timeout: int = 75) -> dict | list:
    headers = {"Authorization": f"Bearer {token}"}
    data = None
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_metro_raw_from_apify(
    token: str,
    metro_slug: str,
    locations: list[str],
    max_results: int = 350,
    cache_dir: Path | None = None,
) -> list[dict]:
    """Fetch houses + townhomes search batches for a metro's verified BTR corridors via Apify."""
    combined: list[dict] = []
    for ptype in ("houses", "townhomes"):
        cache_file = (cache_dir / f"{metro_slug}__{ptype}.json") if cache_dir else None
        if cache_file and cache_file.is_file():
            items = json.loads(cache_file.read_text(encoding="utf-8"))
            if isinstance(items, list):
                combined.extend(items)
                continue

        run_inp = {
            "locations": locations[:50],
            "propertyType": ptype,
            "maxResults": max_results,
            "includeFloorPlans": True,
            "includeUnits": False,
        }
        last_err = None
        items = []
        for attempt in range(2):
            try:
                started = _apify_request(
                    f"https://api.apify.com/v2/acts/{APIFY_ACTOR_ID}/runs",
                    token,
                    payload=run_inp,
                    timeout=45,
                )["data"]
                run_id = started["id"]
                status = started["status"]
                dataset_id = started["defaultDatasetId"]
                for _ in range(8):
                    if status in ("SUCCEEDED", "FAILED", "ABORTED", "TIMED-OUT"):
                        break
                    polled = _apify_request(
                        f"https://api.apify.com/v2/actor-runs/{run_id}?waitForFinish=60",
                        token,
                        timeout=75,
                    )["data"]
                    status = polled["status"]
                    dataset_id = polled["defaultDatasetId"]
                if status != "SUCCEEDED":
                    raise FetchError(f"{metro_slug} {ptype}: actor run {run_id} ended with {status}")
                items = _apify_request(
                    f"https://api.apify.com/v2/datasets/{dataset_id}/items?limit=1000",
                    token,
                    timeout=60,
                )
                if not isinstance(items, list):
                    items = []
                if cache_file:
                    cache_file.parent.mkdir(parents=True, exist_ok=True)
                    cache_file.write_text(json.dumps(items), encoding="utf-8")
                break
            except Exception as exc:  # noqa: BLE001
                last_err = exc
                time.sleep(3 * (attempt + 1))
        else:
            raise FetchError(f"{metro_slug} {ptype}: {last_err}")
        combined.extend(items)
    return combined


def match_registered_communities(raw_items: list[dict], metro_regs: list[dict]) -> list[dict]:
    """Match raw actor items strictly to communities verified in config/btr_communities.json."""
    by_id: dict[str, dict] = {}
    by_url: dict[str, dict] = {}
    for reg in metro_regs:
        cid = B.canonical_apartments_id(reg.get("community_id") or reg.get("apartments_url") or "")
        if cid:
            by_id[cid] = reg
        u = str(reg.get("apartments_url") or "").strip().rstrip("/").lower()
        if u:
            by_url[u] = reg

    matched: dict[str, dict] = {}
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        cid = (
            B.canonical_apartments_id(item.get("listingId") or item.get("id") or "")
            or B.canonical_apartments_id(item.get("url") or "")
        )
        u = str(item.get("url") or "").strip().rstrip("/").lower()
        reg = by_id.get(cid) or by_url.get(u)
        if not reg:
            continue
        cleaned = B.clean_btr_listing(item, reg)
        if not cleaned:
            continue
        prev = matched.get(cleaned["community_id"])
        # Keep the richer record (more floor plans or verified concession) if seen in both houses & townhomes
        if prev is None or (len(cleaned["plans"]), cleaned["concession"]["verified"]) > (
            len(prev["plans"]),
            prev["concession"]["verified"],
        ):
            matched[cleaned["community_id"]] = cleaned

    # Deterministic order matching registry order
    out = []
    for reg in metro_regs:
        cid = B.canonical_apartments_id(reg.get("community_id") or reg.get("apartments_url") or "")
        if cid in matched:
            out.append(matched[cid])
    return out


def load_prior_history(history_dir: Path, today: str) -> dict[str, dict[str, dict]]:
    """Map prior ISO date -> {metro_slug: {community_id: history_record}}, excluding today."""
    out: dict[str, dict[str, dict]] = {}
    if not history_dir.is_dir():
        return out
    for p in sorted(history_dir.glob("*.json")):
        if p.stem >= today:
            continue
        try:
            out[p.stem] = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
    return out


def csv_text(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=B.BTR_CSV_FIELDS, lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({k: r.get(k, "") for k in B.BTR_CSV_FIELDS})
    return buf.getvalue()


def write_atomic(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)


def run_fetch(
    registry_path: Path,
    out_dir: Path,
    today: str,
    token: str | None = None,
    cache_dir: Path | None = None,
    workers: int = 3,
    min_per_metro: int = 25,
) -> dict:
    reg = load_registry(registry_path)
    metros_cfg = reg["metros"]
    comms_by_metro: dict[str, list[dict]] = {}
    for c in reg["communities"]:
        comms_by_metro.setdefault(c["metro_slug"], []).append(c)

    history_dir = out_dir / "history"
    samples_dir = out_dir / "samples"
    prior_all = load_prior_history(history_dir, today)

    def process_metro(mcfg: dict):
        slug = mcfg["slug"]
        m_regs = comms_by_metro.get(slug, [])
        raw_items = fetch_metro_raw_from_apify(
            token or "",
            slug,
            mcfg.get("btr_search_locations") or [mcfg["label"]],
            cache_dir=cache_dir,
        )
        matched = match_registered_communities(raw_items, m_regs)
        if len(matched) < min_per_metro:
            raise FetchError(
                f"{slug}: matched only {len(matched)}/{len(m_regs)} registered BTR communities (min {min_per_metro})"
            )
        prior_metro = {d: rec[slug] for d, rec in prior_all.items() if slug in rec}
        enriched_cfg = {**mcfg, "n_registered": len(m_regs)}
        return B.summarize_btr_metro(enriched_cfg, matched, today, prior_metro)

    results: dict[str, tuple[dict, dict]] = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, workers)) as pool:
        futs = {pool.submit(process_metro, m): m for m in metros_cfg}
        for fut in concurrent.futures.as_completed(futs):
            m = futs[fut]
            results[m["slug"]] = fut.result()
            rec = results[m["slug"]][0]
            print(
                f"{m['slug']:14s} matched={rec['n_communities']:3d}/{rec['n_registered']:3d} "
                f"plans={rec['n_floor_plans']:4d} conc={rec['concessions']['share_pct']}% "
                f"med_wk={rec['concessions']['median_free_weeks']}",
                flush=True,
            )

    kept_metros = []
    hist_today = {}
    for m in metros_cfg:
        rec, h = results[m["slug"]]
        kept_metros.append(rec)
        hist_today[m["slug"]] = h
        write_atomic(samples_dir / f"{m['slug']}.csv", csv_text(rec["sample_rows"]))

    now = datetime.now(timezone.utc)
    payload = {
        "generated_at": now.isoformat(timespec="seconds"),
        "snapshot_date": today,
        "iso_week": R.iso_week(today),
        "registry_version": reg.get("version", "1.0"),
        "registry_total_communities": len(reg["communities"]),
        "source_actor": "benthepythondev/apartments-com-rent-monitor",
        "method": B.BTR_METHOD,
        "metros": kept_metros,
    }
    write_atomic(history_dir / f"{today}.json", json.dumps(hist_today, separators=(",", ":"), sort_keys=True) + "\n")
    write_atomic(out_dir / "latest.json", json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return payload


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    ap.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    ap.add_argument("--cache-dir", type=Path, default=None, help="Read/write raw Apify responses outside git")
    ap.add_argument("--date", default=None, help="Override snapshot date (YYYY-MM-DD)")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--min-per-metro", type=int, default=25)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args(argv)

    reg = load_registry(args.config)
    counts: dict[str, int] = {}
    for c in reg["communities"]:
        counts[c["metro_slug"]] = counts.get(c["metro_slug"], 0) + 1

    if args.dry_run:
        print(f"Dry run: {len(reg['communities'])} verified BTR communities across {len(reg['metros'])} metros")
        for m in reg["metros"]:
            print(f"  /btr-tracker/{m['slug']}/  ({m['label']}): {counts.get(m['slug'], 0)} registered")
        return 0

    # If all metro caches already exist, no Apify token is strictly needed
    all_cached = bool(args.cache_dir) and all(
        (args.cache_dir / f"{m['slug']}__{pt}.json").is_file()
        for m in reg["metros"]
        for pt in ("houses", "townhomes")
    )
    token = None if all_cached else load_apify_token()
    today = args.date or datetime.now(timezone.utc).date().isoformat()
    try:
        payload = run_fetch(
            args.config,
            args.out_dir,
            today,
            token=token,
            cache_dir=args.cache_dir,
            workers=args.workers,
            min_per_metro=args.min_per_metro,
        )
    except FetchError as exc:
        print(f"ERROR: {exc}. Nothing written.", file=sys.stderr)
        return 1
    total_matched = sum(m["n_communities"] for m in payload["metros"])
    print(f"Done: {total_matched}/{payload['registry_total_communities']} BTR communities -> {args.out_dir / 'latest.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
