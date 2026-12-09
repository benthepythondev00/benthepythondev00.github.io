#!/usr/bin/env python3
"""Replace the files and the tags on the live Agency Automated Client KPI & Alerting Pack after the fix ships.

The listing at https://benthepythondev.gumroad.com/l/vqblwh sold a 4.8 KB ZIP of 300 "Dev Data Record"
rows, a three-node n8n workflow whose every parameter was `{}`, a six-line Notion file, a calculator of
pasted numbers and a 12-line playbook. This writes the built pack and a tag set that describes what the
product actually is. It writes no title, no description and no price: the copy already promises the five
files the rebuilt pack now delivers, so the audit leaves the buyer-facing words alone.

Gumroad's API is a four-step file flow (presign -> PUT each part -> complete -> attach the returned url).

  python3 scripts/update_agency_client_reporting_pack.py            # dry run: what would be written
  python3 scripts/update_agency_client_reporting_pack.py --execute  # upload the ZIP, attach it, set the tags
  python3 scripts/update_agency_client_reporting_pack.py --check    # read-only: fail when the live product differs

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "products" / "agency-client-reporting-pack" / "files" / "agency-client-reporting-pack.zip"
API = "https://api.gumroad.com/v2"
PRODUCT_ID = "Jpw_9w_cEYuk_1r10oFmBA=="
TITLE = "Agency Automated Client KPI & Alerting Pack"
PRICE_CENTS = 4900
TAGS = ["agency reporting", "client kpi", "n8n workflow", "csv dataset", "marketing report"]
FILE_NAME = "agency-client-reporting-pack.zip"


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    return env.strip() if env else (Path.home() / ".secrets" / "gumroad-token.txt").read_text().strip()


def request(method: str, path: str, pairs: list[tuple[str, str]] | None = None) -> dict:
    """A urlencoded call to the Gumroad API; repeated keys (files[][name], tags[]) stay repeated."""
    data = None
    headers = {"Authorization": f"Bearer {token()}"}
    if pairs is not None:
        data = urllib.parse.urlencode(pairs).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=180) as response:
        return json.load(response)


def product() -> dict:
    return request("GET", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}")["product"]


def upload(path: Path) -> str:
    pre = request("POST", "/files/presign", [("filename", path.name), ("file_size", str(path.stat().st_size))])
    if not pre.get("success"):
        raise SystemExit(f"presign refused {path.name}: {pre.get('message')}")
    parts = []
    body = path.read_bytes()
    for part in pre.get("parts") or []:
        put = urllib.request.Request(part["presigned_url"], data=body, method="PUT")
        with urllib.request.urlopen(put, timeout=300) as response:
            etag = (response.headers.get("etag") or "").strip('"')
        parts.append((str(part.get("part_number")), etag))
    if not parts:
        raise SystemExit(f"presign gave no parts for {path.name}")
    pairs = [("upload_id", pre["upload_id"]), ("key", pre["key"])]
    for number, etag in parts:
        pairs += [("parts[][part_number]", number), ("parts[][etag]", etag)]
    done = request("POST", "/files/complete", pairs)
    if not done.get("file_url"):
        raise SystemExit(f"complete refused {path.name}: {done.get('message')}")
    return done["file_url"]


def write_pack(url: str) -> dict:
    return request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}",
                   [("files[][url]", url), ("files[][name]", FILE_NAME)])


def write_tags() -> dict:
    return request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}", [("tags[]", t) for t in TAGS])


def findings(live: dict) -> list[str]:
    out: list[str] = []
    if live.get("name") != TITLE:
        out.append(f"title is {live.get('name')!r}")
    if int(live.get("price") or 0) != PRICE_CENTS:
        out.append(f"price is {live.get('price')} cents, expected {PRICE_CENTS}")
    files = [f.get("name") for f in live.get("files") or []]
    if files != [FILE_NAME]:
        out.append(f"files are {files}, expected ['{FILE_NAME}']")
    else:
        size = int((live.get("files") or [{}])[0].get("size") or 0)
        want = ZIP_PATH.stat().st_size
        if size != want:
            out.append(f"the attached ZIP is {size} bytes, the built pack is {want}")
    if sorted(live.get("tags") or []) != sorted(TAGS):
        out.append(f"tags are {live.get('tags')}, expected {TAGS}")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--execute", action="store_true", help="upload and write the file and the tags")
    ap.add_argument("--check", action="store_true", help="read-only: exit 1 when the live product differs")
    args = ap.parse_args(argv)
    if not ZIP_PATH.is_file():
        raise SystemExit(f"no built pack at {ZIP_PATH}; run scripts/build_agency_client_reporting_pack.py")
    if args.check:
        bad = findings(product())
        print("PASS" if not bad else "FAIL")
        for finding in bad:
            print(f"  - {finding}")
        return 0 if not bad else 1
    if not args.execute:
        live = product()
        print(json.dumps({
            "would_replace": {"file": FILE_NAME, "bytes": ZIP_PATH.stat().st_size,
                              "live_file": [(f.get("name"), f.get("size")) for f in live.get("files") or []]},
            "would_set_tags": TAGS,
            "untouched": ["title", "description", "price", "cover"],
        }, indent=2))
        return 0
    attached = write_pack(upload(ZIP_PATH))
    if not attached.get("success"):
        raise SystemExit(f"attach refused: {attached.get('message')}")
    tagged = write_tags()
    if not tagged.get("success"):
        raise SystemExit(f"tags refused: {tagged.get('message')}")
    live = product()
    report = {"files": [(f.get("name"), f.get("size")) for f in live.get("files") or []],
              "tags": live.get("tags"), "findings": findings(live)}
    print(json.dumps(report, indent=2))
    return 0 if not report["findings"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
