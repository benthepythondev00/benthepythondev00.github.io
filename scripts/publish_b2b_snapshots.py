#!/usr/bin/env python3
"""Publish the free sample datasets to Hugging Face Datasets and Kaggle.

Dry run by default: it validates every package and reports which credential is present, without
uploading. With --apply it creates (or versions) each public listing, reads the URL back and writes
data/snapshots/published.json, which scripts/build_b2b_snapshots.py reads to link the pages. A
dataset is only linked from its page once that file holds a URL for it.

Credentials, never printed:
  Hugging Face  $HF_TOKEN or ~/.secrets/huggingface-token.txt   (write token, "Write" role)
  Kaggle        $KAGGLE_USERNAME + $KAGGLE_KEY or ~/.secrets/kaggle.json

Clients: pip install huggingface_hub kaggle six

    python3 scripts/publish_b2b_snapshots.py                 # validate, report, upload nothing
    python3 scripts/publish_b2b_snapshots.py --apply
    python3 scripts/publish_b2b_snapshots.py --apply --platform hf --only tech-job-postings
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS = Path.home() / ".secrets"
PUBLISHED = ROOT / "data" / "snapshots" / "published.json"
HF_URL = "https://huggingface.co/datasets/"
KAGGLE_URL = "https://www.kaggle.com/datasets/"

MANIFEST = [
    {"slug": "tech-job-postings", "license": "CC-BY-4.0"},
    {"slug": "dtc-product-prices", "license": "CC-BY-4.0"},
    {"slug": "saas-app-reviews", "license": "CC-BY-4.0"},
    {"slug": "rent-drops", "license": "CC0-1.0", "csv": "rent-drops-monthly.csv",
     "repo": "us-metro-apartment-concessions", "min_rows": 90},
    {"slug": "sunbelt-tier2-zips", "license": "CC0-1.0", "csv": "sunbelt-tier2-zips-monthly.csv",
     "min_rows": 40},
]


def token_file(name: str) -> str:
    path = SECRETS / name
    return path.read_text().strip() if path.exists() else ""


def hf_token() -> str:
    return os.environ.get("HF_TOKEN", "").strip() or token_file("huggingface-token.txt")


def kaggle_creds() -> tuple[str, str]:
    user = os.environ.get("KAGGLE_USERNAME", "").strip()
    key = os.environ.get("KAGGLE_KEY", "").strip()
    if user and key:
        return user, key
    path = SECRETS / "kaggle.json"
    if path.exists():
        data = json.loads(path.read_text())
        return str(data.get("username", "")).strip(), str(data.get("key", "")).strip()
    return "", ""


def package(slug: str, csv_name: str | None = None, min_rows: int = 500) -> dict:
    """Validate one dataset folder before anything is uploaded."""
    folder = ROOT / "datasets" / slug
    csv_path = folder / (csv_name or f"{slug}.csv")
    readme = folder / "README.md"
    meta_path = folder / "dataset-metadata.json"
    for path in (csv_path, readme, meta_path):
        if not path.exists():
            raise SystemExit(f"{slug}: missing {path.relative_to(ROOT)}")
    header = csv_path.read_text(encoding="utf-8").splitlines()[0].split(",")
    rows = len(csv_path.read_text(encoding="utf-8").splitlines()) - 1
    if rows < min_rows:
        raise SystemExit(f"{slug}: only {rows} rows, below its floor of {min_rows}")
    if len(header) < 5:
        raise SystemExit(f"{slug}: only {len(header)} columns")
    card = readme.read_text()
    front = card.split("---\n", 2)[1] if card.startswith("---\n") else ""
    if "license:" not in front:
        raise SystemExit(f"{slug}: Hugging Face card has no license line")
    if f"path: {csv_path.name}" not in front:
        raise SystemExit(f"{slug}: card data_files does not point at {csv_path.name}")
    meta = json.loads(meta_path.read_text())
    if not meta.get("title") or len(meta["title"]) > 50:
        raise SystemExit(f"{slug}: Kaggle title missing or longer than 50 characters")
    if len(meta.get("subtitle", "")) > 80:
        raise SystemExit(f"{slug}: Kaggle subtitle longer than 80 characters")
    return {"folder": folder, "csv": csv_path, "rows": rows, "columns": header, "meta": meta}


def upload_tree(folder: Path, csv_name: str) -> Path:
    """Copy the package into a temp folder, pinning the Kaggle id to the real owner."""
    tmp = Path(tempfile.mkdtemp(prefix="snapshot-upload-"))
    for path in folder.iterdir():
        if path.is_file():
            shutil.copy2(path, tmp / path.name)
    if csv_name not in {p.name for p in tmp.iterdir()}:
        raise SystemExit(f"package is missing {csv_name}")
    return tmp


def publish_hf(token: str, slug: str, folder: Path, csv_name: str, title: str) -> str:
    try:
        from huggingface_hub import HfApi
    except ImportError as exc:
        raise SystemExit("huggingface_hub is not installed: pip install huggingface_hub") from exc
    api = HfApi(token=token)
    owner = api.whoami(token=token)["name"]
    repo_id = f"{owner}/{slug}"
    tmp = upload_tree(folder, csv_name)
    try:
        api.create_repo(repo_id, repo_type="dataset", private=False, exist_ok=True)
        api.upload_folder(
            folder_path=str(tmp), repo_id=repo_id, repo_type="dataset",
            commit_message=f"{title}: free sample refresh",
        )
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    return f"{HF_URL}{repo_id}"


def publish_kaggle(user: str, key: str, slug: str, folder: Path, csv_name: str, note: str) -> str:
    config = Path(tempfile.mkdtemp(prefix="kaggle-config-"))
    (config / "kaggle.json").write_text(json.dumps({"username": user, "key": key}))
    (config / "kaggle.json").chmod(0o600)
    os.environ["KAGGLE_CONFIG_DIR"] = str(config)
    try:
        from requests.exceptions import HTTPError
        from kaggle.api.kaggle_api_extended import KaggleApi
    except ImportError as exc:
        shutil.rmtree(config, ignore_errors=True)
        raise SystemExit("kaggle is not installed: pip install kaggle six") from exc

    api = KaggleApi()
    api.authenticate()
    ref = f"{user}/{slug}"
    tmp = upload_tree(folder, csv_name)
    try:
        meta_path = tmp / "dataset-metadata.json"
        meta = json.loads(meta_path.read_text())
        meta["id"] = ref
        meta_path.write_text(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
        try:
            api.dataset_status(ref)
            exists = True
        except HTTPError as exc:
            if exc.response is not None and exc.response.status_code == 404:
                exists = False
            else:
                raise
        if exists:
            result = api.dataset_create_version(tmp, note, dir_mode="skip",
                                                ignore_patterns=["dataset-metadata.json"])
        else:
            result = api.dataset_create_new(tmp, public=True, dir_mode="skip",
                                            ignore_patterns=["dataset-metadata.json"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        shutil.rmtree(config, ignore_errors=True)
    status = str(getattr(result, "status", ""))
    if status.lower() != "ok":
        raise SystemExit(f"{slug}: kaggle upload failed: {getattr(result, 'error', status)}")
    return f"{KAGGLE_URL}{ref}"


def http_status(url: str) -> int:
    try:
        with urllib.request.urlopen(url, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as exc:
        return exc.code
    except urllib.error.URLError:
        return 0


def load_published() -> dict:
    if PUBLISHED.exists():
        return json.loads(PUBLISHED.read_text())
    return {}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--apply", action="store_true", help="upload; without it nothing leaves this machine")
    ap.add_argument("--platform", choices=("hf", "kaggle", "both"), default="both")
    ap.add_argument("--only", help="one dataset slug")
    args = ap.parse_args(argv)

    entries = [item for item in MANIFEST if not args.only or item["slug"] == args.only]
    if not entries:
        raise SystemExit(f"no dataset with slug {args.only}")

    checked = []
    for item in entries:
        info = package(item["slug"], item.get("csv"), item.get("min_rows", 500))
        checked.append((item, info))
        print(f"{item['slug']}: {info['rows']} rows, {len(info['columns'])} columns, "
              f"kaggle title {len(info['meta']['title'])} characters")

    hf = hf_token()
    user, key = kaggle_creds()
    print(f"hugging face token: {'present' if hf else 'missing'}")
    print(f"kaggle credential: {'present' if user and key else 'missing'}")
    wanted_hf = args.platform in ("hf", "both") and bool(hf)
    wanted_kaggle = args.platform in ("kaggle", "both") and bool(user and key)
    if not args.apply:
        print("dry run: nothing uploaded")
        return 0
    if not wanted_hf and not wanted_kaggle:
        raise SystemExit("nothing to publish: no credential for the selected platform")

    published = load_published()
    for item, info in checked:
        slug = item["slug"]
        csv_name = info["csv"].name
        entry = published.setdefault(slug, {})
        title = info["meta"]["title"]
        if wanted_hf:
            url = publish_hf(hf, info["meta"]["id"].split("/")[-1], info["folder"], csv_name, title)
            entry["hf"] = url
            entry["hf_http"] = http_status(url)
            print(f"{slug}: hugging face {url} ({entry['hf_http']})")
        if wanted_kaggle:
            url = publish_kaggle(user, key, slug, info["folder"], csv_name, f"{title}: free sample refresh")
            entry["kaggle"] = url
            entry["kaggle_http"] = http_status(url)
            print(f"{slug}: kaggle {url} ({entry['kaggle_http']})")
        entry["published_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    PUBLISHED.parent.mkdir(parents=True, exist_ok=True)
    PUBLISHED.write_text(json.dumps(published, indent=2, sort_keys=True) + "\n")
    print(f"wrote {PUBLISHED.relative_to(ROOT)}; rebuild the pages with scripts/build_b2b_snapshots.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
