"""Snapshot every open GTA 6 clipping campaign listed on Content Rewards.

Reads the public discover API (no key, no login, read only), keeps the
campaigns whose own listing names GTA 6, GTA VI or Grand Theft Auto, and
writes a dated snapshot plus a CSV that the /gta-6-clipping-rates page is
built from.

Nothing is estimated. A campaign that is not in the API response is not on
the page.

Usage:
    python scripts/fetch_gta_clipping_rates.py --dry-run
    python scripts/fetch_gta_clipping_rates.py
"""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "data" / "gta-6-clipping-rates"
HISTORY_DIR = OUT_DIR / "history"
LATEST = OUT_DIR / "latest.json"
PAGE_CSV = ROOT / "gta-6-clipping-rates" / "campaigns.csv"

API = "https://contentrewards.com/api/campaign/campaigns/discover"
SOURCE_URL = "https://contentrewards.com/c/discover"
UA = "benthepythondev00-site/1.0 (+https://benthepythondev00.github.io/gta-6-clipping-rates)"
PAGE_LIMIT = 100
MAX_PAGES = 15
GTA = re.compile(r"\bGTA\b|grand theft auto", re.I)
GTA_NUMBERED = re.compile(r"\bGTA\s?(?:6|VI|V|III|IV)\b", re.I)

CSV_FIELDS = [
    "campaign", "run_by", "gta_named_in", "payout_type",
    "rate_usd_per_1k_min", "rate_usd_per_1k_max", "min_payout_usd",
    "cap_usd", "per_post_usd", "platforms", "budget_usd", "spent_usd",
    "budget_left_usd", "creators", "listed_at", "join_url",
]


def get(params: dict) -> dict:
    url = f"{API}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    last: Exception | None = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as answer:
                return json.load(answer)
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last = exc
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"campaign API failed after 3 tries: {last}")


def all_campaigns() -> list[dict]:
    """Every campaign the discover API serves, cursor paged."""
    rows: list[dict] = []
    params = {"collapseGroups": "true", "limit": PAGE_LIMIT, "view": "summary", "sortBy": "newest"}
    for page in range(MAX_PAGES):
        body = get(params)
        rows.extend(body.get("data") or [])
        cursor = (body.get("pagination") or {}).get("nextCursor")
        if not cursor:
            return rows
        params["cursor"] = cursor
    print(f"warning: stopped after {MAX_PAGES} pages", file=sys.stderr)
    return rows


def money(cents: int | None) -> float | None:
    return None if cents is None else round(cents / 100, 2)


def row_for(campaign: dict, checked_at: str) -> dict:
    """One table row, straight from the campaign record. No inference."""
    payouts = campaign.get("payouts") or []
    cpm = [p for p in payouts if p.get("payoutType") == "cpm" and p.get("rateCents")]
    per_post = [p for p in payouts if p.get("payoutType") == "perPost" and p.get("amountCents")]
    metrics = campaign.get("metrics") or {}
    spent = int(metrics.get("budgetSpentCents") or 0)
    total = int(campaign.get("budgetCents") or 0)
    name = (campaign.get("name") or "").strip()

    missing = [k for k in ("id", "name", "organizationName", "platforms") if not campaign.get(k)]
    if missing:
        raise ValueError(f"campaign {campaign.get('id')} missing {missing}")
    if not payouts:
        raise ValueError(f"campaign {campaign.get('id')} has no payout rows")

    return {
        "id": campaign["id"],
        "name": name,
        "run_by": campaign["organizationName"],
        "run_by_handle": campaign.get("organizationProfileHandle"),
        "verified": bool(campaign.get("organizationVerified")),
        "gta_named_in": "title" if GTA.search(name) else "brief",
        "gta_numbered": bool(GTA_NUMBERED.search(name + " " + (campaign.get("description") or ""))),
        "payout_type": campaign.get("payoutType"),
        "platforms": campaign.get("platforms") or [],
        "payouts": [
            {
                "platform": p.get("platform"),
                "payout_type": p.get("payoutType"),
                "rate_cents": p.get("rateCents"),
                "min_cents": p.get("minPayoutCents"),
                "max_cents": p.get("maxPayoutCents"),
                "amount_cents": p.get("amountCents"),
            }
            for p in payouts
        ],
        "rate_min_cents": min((p["rateCents"] for p in cpm), default=None),
        "rate_max_cents": max((p["rateCents"] for p in cpm), default=None),
        "min_payout_cents": min(
            (p["minPayoutCents"] for p in payouts if p.get("minPayoutCents") is not None), default=None
        ),
        "cap_cents": max(
            (p["maxPayoutCents"] for p in payouts if p.get("maxPayoutCents") is not None), default=None
        ),
        "per_post_cents": min((p["amountCents"] for p in per_post), default=None),
        "budget_cents": total,
        "spent_cents": spent,
        "left_cents": max(total - spent, 0),
        "progress_pct": round(int(metrics.get("budgetProgressBps") or 0) / 100, 1),
        "creators": int(metrics.get("creatorCount") or 0),
        "submissions": int(metrics.get("approvedSubmissionCount") or 0),
        "total_views": int(metrics.get("totalViews") or 0),
        "requires_application": bool(campaign.get("requiresApplication")),
        "listed_at": (campaign.get("listedAt") or campaign.get("createdAt") or "")[:10],
        "join_url": f"https://contentrewards.com/c/campaigns/{campaign['id']}",
        "checked_at": checked_at,
    }


def stats(rows: list[dict], scanned: int, checked_at: str) -> dict:
    rates = sorted((r["rate_max_cents"] for r in rows if r["rate_max_cents"]))
    median = None
    if rates:
        mid = len(rates) // 2
        median = rates[mid] if len(rates) % 2 else round((rates[mid - 1] + rates[mid]) / 2)
    platforms: dict[str, int] = {}
    for r in rows:
        for p in r["platforms"]:
            platforms[p] = platforms.get(p, 0) + 1
    low = [r["rate_min_cents"] for r in rows if r["rate_min_cents"]]
    return {
        "campaigns": len(rows),
        "named_in_title": sum(1 for r in rows if r["gta_named_in"] == "title"),
        "named_in_brief": sum(1 for r in rows if r["gta_named_in"] == "brief"),
        "median_rate_cents": median,
        "rate_floor_cents": min(low) if low else None,
        "rate_ceiling_cents": rates[-1] if rates else None,
        "rate_min_cents": rates[0] if rates else None,
        "rate_max_cents": rates[-1] if rates else None,
        "left_cents": sum(r["left_cents"] for r in rows),
        "budget_cents": sum(r["budget_cents"] for r in rows),
        "creators": sum(r["creators"] for r in rows),
        "requires_application": sum(1 for r in rows if r["requires_application"]),
        "platforms": dict(sorted(platforms.items(), key=lambda kv: -kv[1])),
        "scanned": scanned,
        "checked_at": checked_at,
    }


def build(now: datetime | None = None) -> tuple[dict, list[dict]]:
    checked_at = (now or datetime.now(timezone.utc)).replace(microsecond=0).isoformat().replace("+00:00", "Z")
    scanned = all_campaigns()
    rows = []
    skipped = 0
    for campaign in scanned:
        if campaign.get("status") != "active" or campaign.get("private"):
            continue
        haystack = f"{campaign.get('name') or ''} {campaign.get('description') or ''}"
        if not GTA.search(haystack):
            continue
        try:
            rows.append(row_for(campaign, checked_at))
        except ValueError as exc:
            print(f"skipped: {exc}", file=sys.stderr)
            skipped += 1
    if not rows:
        raise SystemExit("no GTA campaigns in the API response, refusing to write an empty snapshot")
    # Best rate first, then the most budget left; title matches ahead of brief matches.
    rows.sort(key=lambda r: (r["gta_named_in"] != "title", -(r["rate_max_cents"] or 0), -r["left_cents"]))
    snapshot = {
        "checked_at": checked_at,
        "source": "Content Rewards",
        "source_url": SOURCE_URL,
        "page_url": "https://benthepythondev00.github.io/gta-6-clipping-rates",
        "scanned": len(scanned),
        "skipped": skipped,
        "campaigns": rows,
        "stats": stats(rows, len(scanned), checked_at),
    }
    return snapshot, rows


def csv_rows(rows: list[dict]) -> list[dict]:
    out = []
    for r in rows:
        out.append({
            "campaign": r["name"],
            "run_by": r["run_by"],
            "gta_named_in": r["gta_named_in"],
            "payout_type": r["payout_type"],
            "rate_usd_per_1k_min": money(r["rate_min_cents"]),
            "rate_usd_per_1k_max": money(r["rate_max_cents"]),
            "min_payout_usd": money(r["min_payout_cents"]),
            "cap_usd": money(r["cap_cents"]),
            "per_post_usd": money(r["per_post_cents"]),
            "platforms": " ".join(r["platforms"]),
            "budget_usd": money(r["budget_cents"]),
            "spent_usd": money(r["spent_cents"]),
            "budget_left_usd": money(r["left_cents"]),
            "creators": r["creators"],
            "listed_at": r["listed_at"],
            "join_url": r["join_url"],
        })
    return out


def write(snapshot: dict, rows: list[dict]) -> None:
    LATEST.parent.mkdir(parents=True, exist_ok=True)
    HISTORY_DIR.mkdir(parents=True, exist_ok=True)
    PAGE_CSV.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(snapshot, indent=1, ensure_ascii=False) + "\n"
    LATEST.write_text(body, encoding="utf-8")
    HISTORY_DIR.joinpath(f"{snapshot['checked_at'][:10]}.json").write_text(body, encoding="utf-8")
    with PAGE_CSV.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        writer.writerows(csv_rows(rows))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    args = parser.parse_args()

    snapshot, rows = build()
    s = snapshot["stats"]
    print(f"scanned {s['scanned']} campaigns, kept {s['campaigns']} GTA rows "
          f"({s['named_in_title']} named in the title, {s['named_in_brief']} named in the brief)")
    print(f"median rate ${money(s['median_rate_cents'])}/1k, range "
          f"${money(s['rate_min_cents'])} to ${money(s['rate_max_cents'])}/1k")
    print(f"budget left ${money(s['left_cents']):,} of ${money(s['budget_cents']):,}, "
          f"{s['creators']:,} creators, platforms {s['platforms']}")
    for r in rows[:5]:
        print(f"  {r['name'][:58]:58} {r['run_by'][:22]:22} "
              f"${money(r['rate_max_cents'])}/1k left ${money(r['left_cents'])}")
    if snapshot["skipped"]:
        print(f"skipped {snapshot['skipped']} malformed rows", file=sys.stderr)
    if args.dry_run:
        print("dry run: nothing written")
        return 0
    write(snapshot, rows)
    print(f"wrote {LATEST.relative_to(ROOT)}, {HISTORY_DIR.relative_to(ROOT)}/{snapshot['checked_at'][:10]}.json, "
          f"{PAGE_CSV.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
