#!/usr/bin/env python3
"""Replace the files and the tags on the live PropTech Rental Deal & Comps Ops Pack after the fix ships.

The listing at https://benthepythondev.gumroad.com/l/pulrzq sold a 6.6 KB ZIP of 500 invented rows
("Proptech Real Estate Record 1"), a three-line Notion "blueprint", a calculator with no formulas and
an n8n skeleton with empty node parameters. This writes the built pack, the clean tag set and the new
cover to the same product. It writes no title, no description and no price: the copy already promises
what the rebuilt pack now is, so the quality audit leaves the buyer-facing words alone.

Gumroad's API is a four-step file flow (presign -> PUT each part -> complete -> attach the returned
url), and its own presigned urls cannot be used as the cover, so the cover is attached by public url.

  python3 scripts/update_proptech_deal_ops_pack.py            # dry run: what would be written
  python3 scripts/update_proptech_deal_ops_pack.py --execute  # upload the ZIP, attach it, set tags + cover
  python3 scripts/update_proptech_deal_ops_pack.py --check    # read-only: fail when the live product differs

Token: GUMROAD_TOKEN, else ~/.secrets/gumroad-token.txt. Never printed.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP_PATH = ROOT / "products" / "proptech-deal-ops-pack" / "files" / "proptech-deal-ops-pack.zip"
COVER = ROOT / "covers" / "proptech-deal-ops-pack.png"
API = "https://api.gumroad.com/v2"
PRODUCT_ID = "1RdSuUWPNCkAMQO-Q6BhcA=="
TITLE = "PropTech Rental Deal & Comps Ops Pack"
PRICE_CENTS = 7900
TAGS = ["proptech", "real estate", "rental comps", "n8n workflow", "csv dataset"]
COVER_PUBLIC_URL = "https://benthepythondev00.github.io/covers/proptech-deal-ops-pack.png"
FILE_NAME = "proptech-deal-ops-pack.zip"


def token() -> str:
    env = os.environ.get("GUMROAD_TOKEN")
    if env:
        return env.strip()
    return (Path.home() / ".secrets" / "gumroad-token.txt").read_text().strip()


def request(method: str, path: str, pairs: list[tuple[str, str]] | None = None) -> dict:
    """A urlencoded call to the Gumroad API; repeated keys (files[][url], tags[]) stay repeated."""
    data = None
    headers = {"Authorization": f"Bearer {token()}"}
    if pairs is not None:
        data = urllib.parse.urlencode(pairs).encode()
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)


def product() -> dict:
    return request("GET", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}")["product"]


def upload(path: Path) -> str:
    pre = request("POST", "/files/presign", [("filename", path.name), ("file_size", str(path.stat().st_size))])
    if not pre.get("success"):
        raise SystemExit(f"presign refused {path.name}: {pre.get('message')}")
    parts = []
    body = path.read_bytes()  # a 32 KB pack is one part; the verified flow sends the bytes once per part
    for part in pre.get("parts") or []:
        put = urllib.request.Request(part["presigned_url"], data=body, method="PUT")
        with urllib.request.urlopen(put, timeout=300) as r:
            etag = (r.headers.get("etag") or "").strip('"')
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


def write_cover(url: str) -> dict:
    return request("PUT", f"/products/{urllib.parse.quote(PRODUCT_ID, safe='')}", [("cover_url", url)])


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
    ap.add_argument("--execute", action="store_true", help="upload and write the files, tags and cover")
    ap.add_argument("--check", action="store_true", help="read-only: exit 1 when the live product differs")
    args = ap.parse_args(argv)
    if not ZIP_PATH.is_file():
        raise SystemExit(f"no built pack at {ZIP_PATH}; run scripts/build_proptech_deal_ops_pack.py")
    if COVER.is_file() and (args.execute or not args.check):
        try:
            with urllib.request.urlopen(COVER_PUBLIC_URL, timeout=30) as r:
                size = int(r.headers.get("content-length") or 0)
        except Exception as e:  # noqa: BLE001 - the cover must be public before Gumroad can fetch it
            raise SystemExit(f"the cover is not public yet at {COVER_PUBLIC_URL} ({e}); deploy main first, then run this again")
        if size != COVER.stat().st_size:
            raise SystemExit(f"{COVER_PUBLIC_URL} serves {size} bytes, the committed cover is {COVER.stat().st_size}; deploy main first")
    if args.check:
        bad = findings(product())
        print("PASS" if not bad else "FAIL")
        for f in bad:
            print(f"  - {f}")
        return 0 if not bad else 1
    if not args.execute:
        live = product()
        print(json.dumps({
            "would_replace": {"file": FILE_NAME, "bytes": ZIP_PATH.stat().st_size,
                              "live_file": [(f.get("name"), f.get("size")) for f in live.get("files") or []]},
            "would_set_tags": TAGS,
            "would_set_cover": COVER_PUBLIC_URL if COVER.is_file() else None,
        }, indent=2))
        return 0
    url = upload(ZIP_PATH)
    attached = write_pack(url)
    if not attached.get("success"):
        raise SystemExit(f"attach refused: {attached.get('message')}")
    tagged = write_tags()
    if not tagged.get("success"):
        raise SystemExit(f"tags refused: {tagged.get('message')}")
    covered = write_cover(COVER_PUBLIC_URL) if COVER.is_file() else {}
    live = product()
    report = {
        "uploaded_bytes": ZIP_PATH.stat().st_size,
        "files": [(f.get("name"), f.get("size")) for f in live.get("files") or []],
        "tags": live.get("tags"),
        "cover": (covered.get("product") or {}).get("cover_url") or None,
        "findings": findings(live),
    }
    print(json.dumps(report, indent=2))
    return 0 if not report["findings"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
