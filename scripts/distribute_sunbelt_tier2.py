#!/usr/bin/env python3
"""Gate-enforced post-live distribution for Sunbelt Tier-2 submarket/ZIP pages.

Enforces the docs/pseo-rules.md Batch 1 rollout gate before any Batch 2 sitemap
submission or IndexNow ping can run:
  - Batch 1 (Austin, Phoenix, Denver, Dallas, Atlanta) must be live >= 14 days
  - Batch 1 must clear >= 50% Google Search Console indexing
  - Zero kill-switch triggers on Batch 1 or Batch 2
  - config/sunbelt_zips.json batches.2.indexable=true and RENT_DROPS_BATCH2_INDEX=1

When the gate is open and --apply is passed:
  1. Verifies robots.txt allows Googlebot, OAI-SearchBot, Claude-SearchBot, PerplexityBot
     and declares sitemap-sunbelt-tier2-submarkets.xml (no llms.txt additions per [p-llms]).
  2. Verifies sitemap-sunbelt-tier2-submarkets.xml covers all Batch 2 URLs.
  3. Runs scripts/site_index_check.py live checks on one URL per Tier-2 metro.
  4. Submits sitemap-sunbelt-tier2-submarkets.xml to Google Search Console (google-search-sa.json),
     Bing Webmaster API (bing-webmaster-key.txt), and IndexNow (api.indexnow.org/indexnow).

Dry-run by default: checks gate, robots.txt, llms.txt, and sitemap without mutating external services.

Usage:
  python3 scripts/distribute_sunbelt_tier2.py [--check-live-creds]
  RENT_DROPS_BATCH2_INDEX=1 python3 scripts/distribute_sunbelt_tier2.py --apply
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_rent_drops as B  # noqa: E402
import request_indexing as RI  # noqa: E402
import site_index_check as SIC  # noqa: E402

HOST = "benthepythondev00.github.io"
SITE_URL = f"https://{HOST}/"
SITEMAP_NAME = "sitemap-sunbelt-tier2-submarkets.xml"
SITEMAP_URL = f"{SITE_URL}{SITEMAP_NAME}"
INDEXNOW_KEY = "a3ab643955c6b2e0a81a1b27035a56ae"
INDEXNOW_ENDPOINT = "https://api.indexnow.org/indexnow"
SECRETS_DIR = Path("/home/paseo/.secrets")
DEFAULT_CONFIG = ROOT / "config" / "sunbelt_zips.json"
DEFAULT_ZIP_SNAPSHOT = ROOT / "data" / "rent-drops" / "zips" / "latest.json"
DEFAULT_ROBOTS = ROOT / "robots.txt"
DEFAULT_LLMS = ROOT / "llms.txt"
REQUIRED_BOTS = ("Googlebot", "OAI-SearchBot", "Claude-SearchBot", "PerplexityBot")
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def check_robots_crawlers(robots_txt: str, path_prefix: str = "/rent-drops/") -> dict:
    """Verify required search and AI-search crawlers are allowed and check sitemap declaration."""
    blocks: dict[str, dict[str, list[str]]] = {}
    current_agents: list[str] = []
    sitemaps: list[str] = []

    for raw_line in robots_txt.splitlines():
        line = raw_line.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, val = [part.strip() for part in line.split(":", 1)]
        low = key.lower()
        if low == "user-agent":
            if current_agents and any(
                blocks.get(a, {}).get("allow") or blocks.get(a, {}).get("disallow")
                for a in current_agents
            ):
                current_agents = []
            current_agents.append(val)
            blocks.setdefault(val, {"allow": [], "disallow": []})
        elif low == "allow":
            for agent in current_agents:
                blocks.setdefault(agent, {"allow": [], "disallow": []})["allow"].append(val)
        elif low == "disallow":
            for agent in current_agents:
                blocks.setdefault(agent, {"allow": [], "disallow": []})["disallow"].append(val)
        elif low == "sitemap":
            sitemaps.append(val)

    bot_results: dict[str, dict] = {}
    for bot in REQUIRED_BOTS:
        rules = blocks.get(bot) or blocks.get("*") or {"allow": [], "disallow": []}
        disallowed = any(
            d and (d == "/" or path_prefix.startswith(d))
            for d in rules["disallow"]
        )
        explicitly_allowed = any(
            a == "/" or path_prefix.startswith(a)
            for a in rules["allow"]
        )
        bot_results[bot] = {
            "explicit_block": bot in blocks,
            "allowed": not disallowed and (explicitly_allowed or not rules["disallow"]),
            "allow": rules["allow"],
            "disallow": rules["disallow"],
        }

    return {
        "all_bots_allowed": all(r["allowed"] for r in bot_results.values()),
        "bots": bot_results,
        "declared_sitemaps": sitemaps,
        "declares_tier2_sitemap": SITEMAP_URL in sitemaps,
    }


def check_no_llms_txt_batch2(llms_path: Path, submarkets: list[dict]) -> dict:
    """Confirm Batch 2 submarket URLs are not added to llms.txt (per [p-llms])."""
    if not llms_path.is_file():
        return {"ok": True, "llms_exists": False, "matches": []}
    text = llms_path.read_text(encoding="utf-8", errors="ignore")
    matches = []
    for sub in submarkets:
        if sub.get("batch") != 2:
            continue
        rel = f"/rent-drops/{sub['metro_slug']}/{sub['slug']}/"
        if rel in text:
            matches.append(rel)
    return {"ok": len(matches) == 0, "llms_exists": True, "matches": matches}


def expected_batch2_urls(zip_snap: dict) -> list[str]:
    """Return canonical URLs for all Batch 2 submarket pages."""
    urls = []
    for sub in zip_snap.get("submarkets") or []:
        if sub.get("batch") == 2:
            urls.append(f"{SITE_URL}rent-drops/{sub['metro_slug']}/{sub['slug']}/")
    return sorted(urls)


def check_batch2_gate(
    config_path: Path = DEFAULT_CONFIG,
    zip_snap_path: Path = DEFAULT_ZIP_SNAPSHOT,
    today: str | None = None,
    env_enabled: bool | None = None,
) -> dict:
    """Evaluate Batch 2 indexing eligibility against Batch 1 14-day / >=50% GSC gate."""
    cfg = json.loads(config_path.read_text(encoding="utf-8"))
    zip_snap = json.loads(zip_snap_path.read_text(encoding="utf-8"))
    batches = cfg.get("batches") or {}
    check_date = today or date.today().isoformat()
    if env_enabled is None:
        env_enabled = os.environ.get("RENT_DROPS_BATCH2_INDEX", "").strip() == "1"

    ok, reason = B.batch_indexing_allowed(2, batches, check_date, env_enabled=env_enabled)
    b1 = batches.get("1") or {}
    b2 = batches.get("2") or {}
    sub_urls = expected_batch2_urls(zip_snap)
    return {
        "gate_passed": ok,
        "reason": reason,
        "checked_date": check_date,
        "env_enabled": env_enabled,
        "batch1": {
            "indexable": bool(b1.get("indexable")),
            "live_date": b1.get("live_date"),
            "gsc_indexed_count": int(b1.get("gsc_indexed_count") or 0),
            "gsc_total_pages": int(b1.get("gsc_total_pages") or 0),
            "kill_switch_triggered": bool(b1.get("kill_switch_triggered")),
        },
        "batch2": {
            "indexable": bool(b2.get("indexable")),
            "sitemap": b2.get("sitemap") or SITEMAP_NAME,
            "kill_switch_triggered": bool(b2.get("kill_switch_triggered")),
            "submarket_count": len(sub_urls),
        },
    }


def audit_sitemap(sitemap_path: Path, expected_urls: list[str]) -> dict:
    """Verify sitemap-sunbelt-tier2-submarkets.xml exists and lists every Batch 2 URL."""
    if not sitemap_path.is_file():
        return {
            "exists": False,
            "ok": False,
            "url_count": 0,
            "missing_count": len(expected_urls),
            "extra_count": 0,
        }
    root = ET.parse(sitemap_path).getroot()
    found = sorted(
        el.text.strip()
        for el in root.findall("./sm:url/sm:loc", NS)
        if el.text and el.text.strip()
    )
    exp_set = set(expected_urls)
    found_set = set(found)
    missing = sorted(exp_set - found_set)
    extra = sorted(found_set - exp_set)
    return {
        "exists": True,
        "ok": len(missing) == 0 and len(extra) == 0 and len(found) == len(expected_urls),
        "url_count": len(found),
        "missing_count": len(missing),
        "extra_count": len(extra),
        "missing_sample": missing[:5],
        "extra_sample": extra[:5],
    }


def pick_metro_sample_urls(zip_snap: dict) -> list[str]:
    """Pick the first Batch 2 URL from each of the 5 Tier-2 metros for live audit."""
    seen: set[str] = set()
    urls: list[str] = []
    for sub in zip_snap.get("submarkets") or []:
        if sub.get("batch") != 2:
            continue
        metro = sub["metro_slug"]
        if metro not in seen:
            seen.add(metro)
            urls.append(f"{SITE_URL}rent-drops/{metro}/{sub['slug']}/")
    return urls


def audit_live_sample(
    urls: list[str],
    key: str = INDEXNOW_KEY,
    checker=SIC.check,
) -> dict:
    """Run site_index_check.check() on representative Batch 2 URLs."""
    results = [checker(url, key=key) for url in urls]
    passed = all(
        r.get("audit_passed") and (r.get("indexnow_key") or {}).get("served", False)
        for r in results
    )
    return {
        "ok": passed,
        "checked": len(results),
        "failures": [
            {"url": r["url"], "failing_checks": r.get("failing_checks", [])}
            for r in results
            if not r.get("audit_passed")
        ],
    }


def check_credentials_read_only(
    secrets_dir: Path = SECRETS_DIR,
    gsc_token_fn=RI._gsc_token,
    gsc_req_fn=RI._gsc_req,
    bing_req_fn=RI._bing_req,
) -> dict:
    """Read-only check that GSC service account and Bing Webmaster API key are valid."""
    out: dict = {}
    sa_path = secrets_dir / "google-search-sa.json"
    if sa_path.is_file():
        tok = gsc_token_fn()
        enc_site = urllib.parse.quote(SITE_URL, safe="")
        code, body = gsc_req_fn("GET", f"https://www.googleapis.com/webmasters/v3/sites/{enc_site}/sitemaps", tok)
        sitemaps = [s.get("path") for s in (body.get("sitemap") or []) if isinstance(s, dict)]
        out["gsc"] = {"present": True, "status": code, "ok": code == 200, "sitemaps": sitemaps}
    else:
        out["gsc"] = {"present": False, "ok": False}

    bing_path = secrets_dir / "bing-webmaster-key.txt"
    if bing_path.is_file():
        bkey = bing_path.read_text(encoding="utf-8").strip()
        code, body = bing_req_fn("GET", "GetUserSites", bkey)
        sites = [s.get("Url") for s in (body.get("d") or []) if isinstance(s, dict)]
        out["bing"] = {
            "present": True,
            "status": code,
            "ok": code == 200 and SITE_URL in sites,
            "has_root_site": SITE_URL in sites,
        }
    else:
        out["bing"] = {"present": False, "ok": False}
    return out


def submit_gsc_sitemap(
    sitemap_url: str = SITEMAP_URL,
    gsc_token_fn=RI._gsc_token,
    gsc_req_fn=RI._gsc_req,
) -> dict:
    tok = gsc_token_fn()
    enc_site = urllib.parse.quote(SITE_URL, safe="")
    enc_sm = urllib.parse.quote(sitemap_url, safe="")
    put_code, put_body = gsc_req_fn(
        "PUT",
        f"https://www.googleapis.com/webmasters/v3/sites/{enc_site}/sitemaps/{enc_sm}",
        tok,
    )
    get_code, get_body = gsc_req_fn(
        "GET",
        f"https://www.googleapis.com/webmasters/v3/sites/{enc_site}/sitemaps/{enc_sm}",
        tok,
    )
    return {
        "submitted": put_code in (200, 204),
        "put_status": put_code,
        "put_body": put_body,
        "readback_status": get_code,
        "readback": get_body,
    }


def submit_bing_sitemap(
    sitemap_url: str = SITEMAP_URL,
    secrets_dir: Path = SECRETS_DIR,
    bing_req_fn=RI._bing_req,
) -> dict:
    bkey = (secrets_dir / "bing-webmaster-key.txt").read_text(encoding="utf-8").strip()
    code, body = bing_req_fn("POST", "SubmitFeed", bkey, body={"siteUrl": SITE_URL, "feedUrl": sitemap_url})
    return {"submitted": code == 200, "status": code, "body": body}


def submit_indexnow_batch(
    urls: list[str],
    key: str = INDEXNOW_KEY,
    fetch=SIC.http_get,
    post=urllib.request.urlopen,
) -> dict:
    if not urls:
        return {"submitted": False, "reason": "empty url list"}
    probe = SIC.key_probe(urls[0], key, fetch)
    if not probe["served"]:
        return {
            "submitted": False,
            "reason": f"{probe['key_url']} returned {probe['status']}",
            "key_url": probe["key_url"],
        }
    payload = {
        "host": HOST,
        "key": key,
        "keyLocation": probe["key_url"],
        "urlList": urls,
    }
    req = urllib.request.Request(
        INDEXNOW_ENDPOINT,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json; charset=utf-8"},
        method="POST",
    )
    try:
        with post(req, timeout=30) as resp:
            return {
                "submitted": resp.status in (200, 202),
                "status": resp.status,
                "url_count": len(urls),
                "body": resp.read().decode("utf-8", errors="ignore")[:200],
            }
    except urllib.error.HTTPError as exc:
        return {
            "submitted": False,
            "status": exc.code,
            "url_count": len(urls),
            "body": exc.read().decode("utf-8", errors="ignore")[:200],
        }


def run_distribution(
    *,
    apply: bool = False,
    check_live_creds: bool = False,
    config_path: Path = DEFAULT_CONFIG,
    zip_snap_path: Path = DEFAULT_ZIP_SNAPSHOT,
    robots_path: Path = DEFAULT_ROBOTS,
    llms_path: Path = DEFAULT_LLMS,
    sitemap_dir: Path = ROOT,
    today: str | None = None,
    env_enabled: bool | None = None,
    live_checker=SIC.check,
    gsc_submitter=submit_gsc_sitemap,
    bing_submitter=submit_bing_sitemap,
    indexnow_submitter=submit_indexnow_batch,
) -> tuple[int, dict]:
    """Run all pre-submission checks and optionally execute GSC/Bing/IndexNow submissions."""
    zip_snap = json.loads(zip_snap_path.read_text(encoding="utf-8"))
    urls = expected_batch2_urls(zip_snap)
    gate = check_batch2_gate(config_path, zip_snap_path, today=today, env_enabled=env_enabled)
    robots = check_robots_crawlers(robots_path.read_text(encoding="utf-8"))
    llms = check_no_llms_txt_batch2(llms_path, zip_snap.get("submarkets") or [])
    sm_name = gate["batch2"]["sitemap"]
    sitemap = audit_sitemap(sitemap_dir / sm_name, urls)

    report: dict = {
        "mode": "apply" if apply else "dry-run",
        "gate": gate,
        "robots": robots,
        "llms_txt": llms,
        "sitemap": sitemap,
        "planned_sitemap_url": f"{SITE_URL}{sm_name}",
        "planned_url_count": len(urls),
        "submitted": False,
    }

    if check_live_creds:
        report["credentials"] = check_credentials_read_only()

    if not gate["gate_passed"]:
        report["refused_by_gate"] = True
        report["next_action"] = (
            "Wait for Batch 1 (Austin, Phoenix, Denver, Dallas, Atlanta) to clear >=14 days live "
            "and >=50% GSC indexing with zero kill-switch triggers, then set batches.2.indexable=true "
            "and run with RENT_DROPS_BATCH2_INDEX=1."
        )
        return (2 if apply else 0), report

    report["refused_by_gate"] = False
    if not apply:
        report["planned_actions"] = {
            "gsc_sitemap_put": f"{SITE_URL}{sm_name}",
            "bing_submit_feed": f"{SITE_URL}{sm_name}",
            "indexnow_url_count": len(urls),
        }
        ready = robots["all_bots_allowed"] and robots["declares_tier2_sitemap"] and llms["ok"] and sitemap["ok"]
        return (0 if ready else 1), report

    if not (robots["all_bots_allowed"] and robots["declares_tier2_sitemap"] and llms["ok"] and sitemap["ok"]):
        report["error"] = "pre-submission checks failed (robots/llms/sitemap)"
        return 1, report

    live_audit = audit_live_sample(pick_metro_sample_urls(zip_snap), checker=live_checker)
    report["live_audit"] = live_audit
    if not live_audit["ok"]:
        report["error"] = "live site_index_check failed for one or more Tier-2 metros"
        return 1, report

    gsc_res = gsc_submitter(f"{SITE_URL}{sm_name}")
    bing_res = bing_submitter(f"{SITE_URL}{sm_name}")
    idx_res = indexnow_submitter(urls)
    report["gsc"] = gsc_res
    report["bing"] = bing_res
    report["indexnow"] = idx_res
    report["submitted"] = bool(gsc_res.get("submitted") and bing_res.get("submitted") and idx_res.get("submitted"))
    return (0 if report["submitted"] else 1), report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="Submit sitemap and IndexNow once Batch-1 gate clears")
    ap.add_argument("--check-live-creds", action="store_true", help="Read-only check of GSC and Bing credentials")
    ap.add_argument("--today", help="Override ISO date for gate evaluation (YYYY-MM-DD)")
    args = ap.parse_args(argv)
    code, report = run_distribution(
        apply=args.apply,
        check_live_creds=args.check_live_creds,
        today=args.today,
    )
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
