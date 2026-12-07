"""Read the creators in config/stat-card-channels.json from SocialBlade into data/stat-card/channels.json.

One Apify run per batch of 10 profiles (the Actor caps a run at 20). A row is kept only
when its profile URL is the one asked for, so the Actor's default input rows and any
wrong-page redirect stay out. Every kept row keeps the numbers exactly as SocialBlade
published them plus the ~15 days of daily history the logged-out page shows.

Usage:
    APIFY_TOKEN=... python scripts/fetch_stat_card_channels.py
    APIFY_TOKEN=... python scripts/fetch_stat_card_channels.py --dry-run
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "stat-card-channels.json"
OUT = ROOT / "data" / "stat-card" / "channels.json"
ACTOR = "benthepythondev~socialblade-scraper"
SEGMENT = {"youtube": "handle", "tiktok": "user", "instagram": "user", "twitch": "user"}
BATCH = 10


def profile_url(platform: str, handle: str) -> str:
    return f"https://socialblade.com/{platform}/{SEGMENT[platform]}/{handle}"


def token() -> str:
    value = os.environ.get("APIFY_TOKEN", "").strip()
    if value:
        return value
    env = Path("/opt/income-engine/.env")
    if env.is_file():
        for line in env.read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("APIFY_TOKEN="):
                return line.split("=", 1)[1].strip()
    sys.exit("APIFY_TOKEN is not set")


def run_actor(urls: list[str], token_value: str) -> list[dict]:
    body = json.dumps({"profileUrls": [{"url": u} for u in urls], "includeHistory": "yes"}).encode()
    req = urllib.request.Request(
        f"https://api.apify.com/v2/acts/{ACTOR}/run-sync-get-dataset-items"
        f"?token={token_value}&format=json&timeout=300",
        data=body,
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=320) as response:
        return json.loads(response.read())


def path_of(url: str) -> str:
    return urlparse(url or "").path.rstrip("/").lower()


def clean(item: dict, platform: str, handle: str) -> dict | None:
    """Keep only the row that is the requested profile, with sane numbers."""
    if item.get("platform") != platform:
        return None
    if (item.get("username") or "").lower() != handle.lower():
        return None
    if path_of(item.get("profile_url", "")) != path_of(profile_url(platform, handle)):
        return None
    primary = "subscribers" if platform == "youtube" else "followers"
    if not item.get(primary):
        return None
    history = []
    for row in item.get("history") or []:
        value = row.get(primary)
        if row.get("date") and value:
            entry = {"date": row["date"][:10], "value": int(value)}
            if row.get("views"):
                entry["views"] = int(row["views"])
            history.append(entry)
    return {
        "platform": platform,
        "handle": item.get("username"),
        "display_name": (item.get("display_name") or item.get("username") or "").strip(),
        "url": profile_url(platform, handle),
        "primary": primary,
        "value": int(item[primary]),
        "views": int(item["views"]) if item.get("views") else None,
        "videos": int(item["videos"]) if item.get("videos") else None,
        "grade": item.get("grade"),
        "audience_rank": item.get("audience_rank"),
        "category_rank": item.get("category_rank"),
        "channel_type": item.get("channel_type"),
        "history": history,
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true", help="fetch and report, write nothing")
    parser.add_argument("--sleep", type=float, default=2.0, help="seconds between batches")
    args = parser.parse_args()

    config = json.loads(CONFIG.read_text(encoding="utf-8"))["channels"]
    token_value = token()
    wanted = {(c["platform"], c["handle"].lower()) for c in config}
    found: dict[tuple[str, str], dict] = {}

    for start in range(0, len(config), BATCH):
        batch = config[start:start + BATCH]
        urls = [profile_url(c["platform"], c["handle"]) for c in batch]
        rows = run_actor(urls, token_value)
        for item in rows:
            key = (item.get("platform"), (item.get("username") or "").lower())
            if key not in wanted or key in found:
                continue
            row = clean(item, *key)
            if row:
                found[key] = row
        print(f"batch {start}: {len(rows)} rows, {len(found)} kept so far", flush=True)
        if start + BATCH < len(config):
            time.sleep(args.sleep)

    missing = sorted(wanted - set(found))
    for platform, handle in missing:
        print(f"missing: {platform} {handle}", file=sys.stderr)
    if missing:
        print(f"{len(missing)} configured creators came back empty; keep the last good snapshot and look at the handle.",
              file=sys.stderr)
        return 1

    channels = [found[k] for k in sorted(found, key=lambda k: (k[0], k[1]))]
    payload = {
        "source": "SocialBlade public profile pages, read by the socialblade-scraper Apify Actor",
        "actor": "https://apify.com/benthepythondev/socialblade-scraper",
        "fetched_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "count": len(channels),
        "channels": channels,
    }
    if args.dry_run:
        for c in channels:
            print(f"{c['platform']:9} {c['handle']:16} {c['primary']}={c['value']:>12,} "
                  f"history={len(c['history']):2} grade={c['grade']}")
        print(f"dry run: {len(channels)} channels, would write {OUT.relative_to(ROOT)}")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(payload, indent=1) + "\n", encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}: {len(channels)} channels")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
