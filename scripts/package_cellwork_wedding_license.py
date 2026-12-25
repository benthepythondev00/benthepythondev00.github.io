#!/usr/bin/env python3
"""Package the Cellwork Wedding Suite ZIP with a standalone LICENSE file and update Gumroad.

The paid archive is never committed to this public repository. By default (--build), this script
reads the live Gumroad ZIP (or a local --input-zip), verifies all 38 manifest artifacts in both
English and German folders, writes a deterministic repackaged ZIP into $TMPDIR (or --output-zip)
containing wedding-suite/LICENSE, and prints the verified hashes without mutating Gumroad.

Only --execute (run after approval) uploads the new ZIP to Gumroad via the v2 presign/PUT/complete
flow and updates the product description and file attachment for product 65w8VoIqle6-zyDntX0gGA==.
No price or published state is ever modified.

Usage:
  python3 scripts/package_cellwork_wedding_license.py --build
  python3 scripts/package_cellwork_wedding_license.py --execute
  python3 scripts/package_cellwork_wedding_license.py --check
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import tempfile
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import update_gumroad_listing as listing  # noqa: E402

API = "https://api.gumroad.com/v2"
PRODUCT_ID = listing.PRODUCTS["wedding"]["id"]
PRODUCT_URL = listing.WEDDING_URL
EXPECTED_PRICE_CENTS = listing.WEDDING_CENTS
ZIP_NAME = "cellwork-wedding-suite.zip"
LICENSE_SOURCE = ROOT / "products" / "cellwork-wedding-suite" / "LICENSE"
LICENSE_ZIP_ENTRY = "wedding-suite/LICENSE"
FIXED_ZIP_TIME = (2026, 12, 25, 0, 0, 0)
MANIFEST_PATHS = (
    "wedding-suite/en/manifest.json",
    "wedding-suite/de/manifest.json",
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    return sha256_bytes(path.read_bytes())


def _request(
    url: str,
    data: bytes | None = None,
    method: str | None = None,
    headers: dict[str, str] | None = None,
) -> tuple[int, dict, dict]:
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read()
            status, head = resp.status, dict(resp.headers)
    except urllib.error.HTTPError as exc:
        raw, status, head = exc.read(), exc.code, dict(exc.headers)
    try:
        body = json.loads(raw or b"{}")
    except ValueError:
        body = {"raw": raw[:300].decode("utf-8", "replace")}
    return status, body, head


def _form(pairs: list[tuple[str, str]]) -> bytes:
    return urllib.parse.urlencode(pairs).encode("utf-8")


def verify_zip_manifests(zip_path: Path) -> dict:
    """Verify ZIP integrity and every artifact hash listed in en/de manifest.json."""
    with zipfile.ZipFile(zip_path, "r") as zf:
        bad_entry = zf.testzip()
        if bad_entry is not None:
            raise ValueError(f"corrupt zip entry: {bad_entry}")
        names = set(zf.namelist())
        verified = 0
        mismatches: list[str] = []
        for mpath in MANIFEST_PATHS:
            if mpath not in names:
                mismatches.append(f"missing manifest: {mpath}")
                continue
            prefix = mpath.rsplit("/", 1)[0] + "/"
            manifest = json.loads(zf.read(mpath).decode("utf-8"))
            for item in manifest.get("artifacts", []):
                rel = item["relative_path"]
                full = prefix + rel
                if full not in names:
                    mismatches.append(f"missing artifact: {full}")
                    continue
                raw = zf.read(full)
                if len(raw) != int(item["size_bytes"]):
                    mismatches.append(f"size mismatch {full}: {len(raw)} != {item['size_bytes']}")
                    continue
                digest = sha256_bytes(raw)
                if digest != item["sha256"]:
                    mismatches.append(f"sha256 mismatch {full}: {digest} != {item['sha256']}")
                    continue
                verified += 1
        return {
            "entries": len(zf.namelist()),
            "manifestArtifactsVerified": verified,
            "manifestArtifactMismatches": len(mismatches),
            "mismatchDetails": mismatches,
            "hasLicense": LICENSE_ZIP_ENTRY in names,
            "licenseSha256": sha256_bytes(zf.read(LICENSE_ZIP_ENTRY)) if LICENSE_ZIP_ENTRY in names else None,
        }


def build_licensed_zip(
    input_zip: Path,
    output_zip: Path,
    license_path: Path = LICENSE_SOURCE,
) -> dict:
    """Copy every original entry from input_zip and add standalone wedding-suite/LICENSE."""
    if not input_zip.is_file():
        raise FileNotFoundError(f"input zip not found: {input_zip}")
    if not license_path.is_file():
        raise FileNotFoundError(f"license file not found: {license_path}")

    pre = verify_zip_manifests(input_zip)
    if pre["manifestArtifactMismatches"] != 0:
        raise ValueError(f"input zip failed manifest check: {pre['mismatchDetails']}")

    license_bytes = license_path.read_bytes()
    output_zip.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(input_zip, "r") as zin:
        original_infos = [
            info for info in zin.infolist()
            if info.filename != LICENSE_ZIP_ENTRY
        ]
        with zipfile.ZipFile(output_zip, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zout:
            for info in sorted(original_infos, key=lambda i: i.filename):
                data = zin.read(info.filename)
                clone = zipfile.ZipInfo(filename=info.filename, date_time=info.date_time)
                clone.compress_type = zipfile.ZIP_DEFLATED
                clone.external_attr = info.external_attr or (0o644 << 16)
                zout.writestr(clone, data)

            lic_info = zipfile.ZipInfo(filename=LICENSE_ZIP_ENTRY, date_time=FIXED_ZIP_TIME)
            lic_info.compress_type = zipfile.ZIP_DEFLATED
            lic_info.external_attr = 0o644 << 16
            zout.writestr(lic_info, license_bytes)

    post = verify_zip_manifests(output_zip)
    if post["manifestArtifactMismatches"] != 0:
        raise ValueError(f"output zip failed manifest check: {post['mismatchDetails']}")
    if not post["hasLicense"] or post["licenseSha256"] != sha256_bytes(license_bytes):
        raise ValueError("output zip license entry verification failed")

    return {
        "inputZip": str(input_zip),
        "inputBytes": input_zip.stat().st_size,
        "inputSha256": sha256_file(input_zip),
        "outputZip": str(output_zip),
        "outputBytes": output_zip.stat().st_size,
        "outputSha256": sha256_file(output_zip),
        "licenseEntry": LICENSE_ZIP_ENTRY,
        "licenseBytes": len(license_bytes),
        "licenseSha256": post["licenseSha256"],
        "entries": post["entries"],
        "manifestArtifactsVerified": post["manifestArtifactsVerified"],
        "manifestArtifactMismatches": post["manifestArtifactMismatches"],
    }


def download_live_zip(tok: str, dest: Path) -> tuple[dict, Path]:
    product = listing.get_product(tok, PRODUCT_ID)
    files = product.get("files") or []
    if not files:
        raise SystemExit("Gumroad product has no attached files")
    url = files[0].get("url") or files[0].get("download_url")
    if not url:
        raise SystemExit("Gumroad attached file has no download URL")
    dest.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(url, dest)
    return product, dest


def upload_zip(tok: str, path: Path) -> str:
    pre_status, pre, _ = _request(
        f"{API}/files/presign",
        _form([("access_token", tok), ("filename", ZIP_NAME), ("file_size", str(path.stat().st_size))]),
        "POST",
        {"content-type": "application/x-www-form-urlencoded"},
    )
    if not pre.get("success"):
        raise SystemExit(f"presign refused {path.name}: {pre.get('message') or pre_status}")
    parts: list[tuple[str, str]] = []
    raw = path.read_bytes()
    for part in pre.get("parts") or []:
        status, _, head = _request(part["presigned_url"], raw, "PUT")
        if status >= 400:
            raise SystemExit(f"upload part {part.get('part_number')} answered {status}")
        etag = (head.get("ETag") or head.get("etag") or "").strip('"')
        parts.append((str(part.get("part_number")), etag))
    if not parts:
        raise SystemExit(f"presign returned no parts for {path.name}")
    body = [("access_token", tok), ("upload_id", pre["upload_id"]), ("key", pre["key"])]
    for number, etag in parts:
        body += [("parts[][part_number]", number), ("parts[][etag]", etag)]
    status, done, _ = _request(
        f"{API}/files/complete",
        _form(body),
        "POST",
        {"content-type": "application/x-www-form-urlencoded"},
    )
    if not done.get("success") or not done.get("file_url"):
        raise SystemExit(f"complete refused {path.name}: {done.get('message') or done.get('error') or status}")
    return done["file_url"]


def check_live(tok: str, work_dir: Path) -> dict:
    product, downloaded = download_live_zip(tok, work_dir / "live-readback.zip")
    audit = verify_zip_manifests(downloaded)
    desc = product.get("description") or ""
    desc_problems = listing.verify(desc, "wedding", product.get("price") or 0)
    desc_problems += listing.price_problems(product, "wedding")
    expected_lic_sha = sha256_file(LICENSE_SOURCE)
    public_status = listing.http_status(PRODUCT_URL)
    files = product.get("files") or []

    checks = {
        "published": product.get("published") is True,
        "price_matches": product.get("price") == EXPECTED_PRICE_CENTS,
        "public_page_200": public_status == 200,
        "single_zip_attached": len(files) == 1 and files[0].get("name") == ZIP_NAME,
        "description_valid": len(desc_problems) == 0,
        "license_in_zip": bool(audit["hasLicense"]),
        "license_matches_repo": audit["licenseSha256"] == expected_lic_sha,
        "manifests_verified": audit["manifestArtifactsVerified"] == 38 and audit["manifestArtifactMismatches"] == 0,
    }
    return {
        "ok": all(checks.values()),
        "checks": checks,
        "descriptionProblems": desc_problems,
        "url": product.get("short_url") or PRODUCT_URL,
        "publicStatus": public_status,
        "priceCents": product.get("price"),
        "fileName": files[0].get("name") if files else None,
        "fileBytes": downloaded.stat().st_size,
        "fileSha256": sha256_file(downloaded),
        "entries": audit["entries"],
        "licenseSha256": audit["licenseSha256"],
        "manifestArtifactsVerified": audit["manifestArtifactsVerified"],
    }


def execute(tok: str, work_dir: Path) -> dict:
    problems = listing.verify(listing.WEDDING_DESCRIPTION, "wedding", EXPECTED_PRICE_CENTS)
    if problems:
        raise SystemExit(f"refusing to update Gumroad, description failed checks: {problems}")

    product, downloaded = download_live_zip(tok, work_dir / "live-before.zip")
    if product.get("published") is not True:
        raise SystemExit("refusing to update unpublished Gumroad product")
    if product.get("price") != EXPECTED_PRICE_CENTS:
        raise SystemExit(f"refusing to update: live price {product.get('price')} != {EXPECTED_PRICE_CENTS}")

    out_zip = work_dir / ZIP_NAME
    built = build_licensed_zip(downloaded, out_zip)
    file_url = upload_zip(tok, out_zip)

    body = [
        ("access_token", tok),
        ("description", listing.WEDDING_DESCRIPTION),
        ("files[][url]", file_url),
        ("files[][name]", ZIP_NAME),
    ]
    status, done, _ = _request(
        f"{API}/products/{urllib.parse.quote(PRODUCT_ID, safe='')}",
        _form(body),
        "PUT",
        {"content-type": "application/x-www-form-urlencoded"},
    )
    if not done.get("success"):
        raise SystemExit(f"Gumroad refused product update: {done.get('message') or status}")

    verified = check_live(tok, work_dir)
    if verified["fileSha256"] != built["outputSha256"]:
        raise SystemExit(
            f"live read-back SHA-256 mismatch: {verified['fileSha256']} != {built['outputSha256']}"
        )
    return {"built": built, "live": verified}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = ap.add_mutually_exclusive_group()
    mode.add_argument("--build", action="store_true", help="build and verify the licensed ZIP locally (no Gumroad write)")
    mode.add_argument("--execute", action="store_true", help="upload licensed ZIP and update Gumroad description")
    mode.add_argument("--check", action="store_true", help="read back live Gumroad page, copy, and ZIP hash")
    ap.add_argument("--input-zip", type=Path, help="optional local input ZIP for --build")
    ap.add_argument("--output-zip", type=Path, help="optional output ZIP path for --build")
    args = ap.parse_args(argv)

    tmp_root = Path(os.environ.get("TMPDIR") or tempfile.gettempdir()) / "cellwork-wedding-license"
    tmp_root.mkdir(parents=True, exist_ok=True)

    if args.check:
        res = check_live(listing.token(), tmp_root)
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 1

    if args.execute:
        res = execute(listing.token(), tmp_root)
        print(json.dumps(res, indent=2))
        return 0 if res["live"]["ok"] else 1

    # Default: --build (dry-run local packaging, no Gumroad write)
    in_zip = args.input_zip
    if in_zip is None:
        _, in_zip = download_live_zip(listing.token(), tmp_root / "live-input.zip")
    out_zip = args.output_zip or (tmp_root / ZIP_NAME)
    res = build_licensed_zip(in_zip, out_zip)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
