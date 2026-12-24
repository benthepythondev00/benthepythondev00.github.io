#!/usr/bin/env python3
"""Register the Ops Pack MCP server in the official MCP Registry and MCP.Directory.

The public repo benthepythondev00/ops-pack-mcp already serves all 15 flagship
packs through 5 stdio tools. The official registry rejects its current
server.json (description over 100 chars, and an npm registryType whose
identifier is not on npm). This script packages the server as an MCPB bundle,
attaches it to a GitHub release, rewrites server.json to use the MCPB package,
adds the GitHub OIDC publish workflow, and submits the repo to MCP.Directory.

Usage:
  python3 scripts/register_ops_pack_mcp.py --dry-run
  python3 scripts/register_ops_pack_mcp.py --apply

The dry run is read-only. Nothing outside this repo changes until --apply.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REPO = "benthepythondev00/ops-pack-mcp"
REPO_URL = f"https://github.com/{REPO}"
RAW_BASE = f"https://raw.githubusercontent.com/{REPO}/main/"
SERVER_NAME = "io.github.benthepythondev00/ops-pack-mcp"
VERSION = "1.0.0"
TAG = "v1.0.0"
ASSET_NAME = "ops-pack-mcp.mcpb"
ASSET_URL = f"https://github.com/{REPO}/releases/download/{TAG}/{ASSET_NAME}"
WORKFLOW_PATH = ".github/workflows/publish-registry.yml"
DESCRIPTION = "MIT MCP server for 15 Ops Packs: browse packs, export n8n/Make templates, run offline audits."
DESCRIPTION_LIMIT = 100
TITLE = "Ops Pack MCP: n8n & Make Workflow Starters and Offline Snapshot Audits"
WEBSITE_URL = "https://benthepythondev00.github.io/packs/"
EMAIL = "benthepythondev@proton.me"
SCHEMA_URL = "https://static.modelcontextprotocol.io/schemas/2025-12-11/server.schema.json"
REGISTRY_SEARCH = (
    "https://registry.modelcontextprotocol.io/v0/servers"
    f"?search={urllib.parse.quote('ops-pack-mcp')}&limit=20"
)
DIRECTORY_SUBMIT = "https://mcp.directory/api/submit-server"
DIRECTORY_PAGE = "https://mcp.directory/servers/ops-pack-mcp"
USER_AGENT = "benthepythondev00-ops-pack-mcp-register/1.0"

PUBLISH_WORKFLOW = """name: Publish to the MCP Registry

on:
  push:
    branches: [main]
    paths:
      - 'server.json'
  workflow_dispatch:

jobs:
  publish:
    runs-on: ubuntu-latest
    permissions:
      id-token: write
      contents: read
    steps:
      - uses: actions/checkout@v4
      - name: Install mcp-publisher
        run: curl -sL https://github.com/modelcontextprotocol/registry/releases/download/v1.8.42/mcp-publisher_linux_amd64.tar.gz | tar xz mcp-publisher
      - name: Sign in with this repository's identity
        run: ./mcp-publisher login github-oidc
      - name: Validate and publish server.json
        run: |
          ./mcp-publisher validate server.json
          ./mcp-publisher publish --skip-existing
"""

README_BLOCK_START = "<!-- registry-mcpb:start -->"
README_BLOCK_END = "<!-- registry-mcpb:end -->"
README_BLOCK = f"""{README_BLOCK_START}
## Install from the official MCP Registry (MCPB)

- Official MCP Registry name: `{SERVER_NAME}`
- One-click local install: download [{ASSET_NAME}]({ASSET_URL}) and open it in Claude Desktop or another MCPB-compatible client.
- Registry lookup: {REGISTRY_SEARCH}
{README_BLOCK_END}"""

BUNDLE_FILES = (
    "manifest.json",
    "server.mjs",
    "tools.json",
    "package.json",
    "README.md",
    "LICENSE",
    "data/catalog.json",
    "data/workflows.json",
)


class RegisterError(RuntimeError):
    pass


def http_request(url: str, *, method: str = "GET", payload: dict | None = None,
                 timeout: int = 20) -> tuple[int, bytes]:
    headers = {"User-Agent": USER_AGENT, "Accept": "application/json, text/plain, */*"}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.status, resp.read()
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read()
    except urllib.error.URLError as exc:
        raise RegisterError(f"{method} {url} failed: {exc}") from exc


def fetch_text(url: str) -> str | None:
    status, body = http_request(url)
    if status == 404:
        return None
    if status != 200:
        raise RegisterError(f"GET {url} returned HTTP {status}")
    return body.decode("utf-8")


def fetch_repo_state() -> dict:
    files: dict[str, str | None] = {}
    for name in (*BUNDLE_FILES, WORKFLOW_PATH):
        files[name] = fetch_text(RAW_BASE + name)
    server_text = fetch_text(RAW_BASE + "server.json")
    if server_text is None:
        raise RegisterError(f"{RAW_BASE}server.json was not found")
    files["server.json"] = server_text
    missing = [name for name in BUNDLE_FILES if not name == "manifest.json" and files[name] is None]
    if missing:
        raise RegisterError(f"missing files in {REPO}: {', '.join(missing)}")
    return files


def build_manifest(package: dict, tools: list[dict]) -> dict:
    keywords = []
    for word in [*package.get("keywords", []), "mcpb", "ops-packs"]:
        if word and word not in keywords:
            keywords.append(word)
    return {
        "manifest_version": "0.3",
        "name": "ops-pack-mcp",
        "display_name": "Ops Pack MCP Server",
        "version": VERSION,
        "description": DESCRIPTION,
        "long_description": (
            "Zero-dependency MIT MCP stdio server for browsing 15 high-AOV Ops Packs "
            "($99-$149 one-time), exporting importable n8n and Make.com starter templates, "
            "and running offline CSV/JSON snapshot audits. Every pack includes a buyer "
            "guide and a direct Gumroad checkout link."
        ),
        "author": {"name": "benthepythondev00", "url": "https://github.com/benthepythondev00"},
        "repository": {"type": "git", "url": f"{REPO_URL}.git"},
        "homepage": WEBSITE_URL,
        "documentation": f"{REPO_URL}#readme",
        "support": f"{REPO_URL}/issues",
        "server": {
            "type": "node",
            "entry_point": "server.mjs",
            "mcp_config": {
                "command": "node",
                "args": ["${__dirname}/server.mjs"],
            },
        },
        "tools": [{"name": t["name"], "description": t["description"]} for t in tools],
        "keywords": keywords,
        "license": "MIT",
        "compatibility": {
            "platforms": ["darwin", "win32", "linux"],
            "runtimes": {"node": ">=18.0.0"},
        },
    }


def validate_mcpb_manifest(manifest: dict) -> list[str]:
    errors = []
    for field in ("manifest_version", "name", "version", "description", "author", "server"):
        if not manifest.get(field):
            errors.append(f"manifest missing {field}")
    if manifest.get("manifest_version") != "0.3":
        errors.append("manifest_version must be 0.3")
    server = manifest.get("server") or {}
    if server.get("type") != "node" or server.get("entry_point") != "server.mjs":
        errors.append("manifest server must run server.mjs with node")
    config = server.get("mcp_config") or {}
    if config.get("command") != "node" or "${__dirname}/server.mjs" not in (config.get("args") or []):
        errors.append("manifest mcp_config must launch ${__dirname}/server.mjs")
    tools = manifest.get("tools") or []
    if not tools or any(set(t) != {"name", "description"} for t in tools):
        errors.append("manifest tools must each contain only name and description")
    if len(tools) != 5:
        errors.append(f"manifest has {len(tools)} tools, expected 5")
    return errors


def build_server_manifest(file_sha256: str, package_version: str = VERSION) -> dict:
    return {
        "$schema": SCHEMA_URL,
        "name": SERVER_NAME,
        "title": TITLE,
        "description": DESCRIPTION,
        "repository": {"url": REPO_URL, "source": "github"},
        "websiteUrl": WEBSITE_URL,
        "version": package_version,
        "packages": [
            {
                "registryType": "mcpb",
                "identifier": ASSET_URL,
                "version": package_version,
                "fileSha256": file_sha256,
                "transport": {"type": "stdio"},
            }
        ],
    }


def validate_server_manifest(server: dict, expected_sha: str | None = None) -> list[str]:
    errors = []
    description = str(server.get("description") or "")
    if not description:
        errors.append("server.json description is missing")
    elif len(description) > DESCRIPTION_LIMIT:
        errors.append(
            f"server.json description is {len(description)} chars; registry limit is {DESCRIPTION_LIMIT}"
        )
    if server.get("name") != SERVER_NAME:
        errors.append(f"server.json name must be {SERVER_NAME}")
    if server.get("repository", {}).get("url") != REPO_URL:
        errors.append(f"server.json repository.url must be {REPO_URL}")
    if not server.get("version"):
        errors.append("server.json version is missing")
    packages = server.get("packages") or []
    if len(packages) != 1:
        errors.append("server.json must contain one package")
    for index, package in enumerate(packages):
        if package.get("registryType") != "mcpb":
            errors.append(
                f"packages[{index}] registryType must be mcpb (was {package.get('registryType')})"
            )
        if package.get("identifier") != ASSET_URL:
            errors.append(f"packages[{index}] identifier must be {ASSET_URL}")
        if "registryBaseUrl" in package:
            errors.append(f"packages[{index}] must not set registryBaseUrl for mcpb")
        sha = str(package.get("fileSha256") or "")
        if not re.fullmatch(r"[a-f0-9]{64}", sha):
            errors.append(f"packages[{index}] fileSha256 must be 64 lowercase hex chars")
        elif expected_sha and sha != expected_sha:
            errors.append(f"packages[{index}] fileSha256 does not match built bundle")
        if package.get("transport", {}).get("type") != "stdio":
            errors.append(f"packages[{index}] transport.type must be stdio")
    return errors


def update_readme(readme: str) -> str:
    if README_BLOCK_START in readme and README_BLOCK_END in readme:
        start = readme.index(README_BLOCK_START)
        end = readme.index(README_BLOCK_END) + len(README_BLOCK_END)
        return readme[:start] + README_BLOCK + readme[end:]
    marker = "## Available MCP tools"
    if marker in readme:
        head, tail = readme.split(marker, 1)
        return f"{head.rstrip()}\n\n{README_BLOCK}\n\n{marker}{tail}"
    return readme.rstrip() + "\n\n" + README_BLOCK + "\n"


def build_bundle(source: Path, destination: Path) -> tuple[str, int]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in BUNDLE_FILES:
            path = source / name
            if not path.is_file():
                raise RegisterError(f"bundle source missing {name}")
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if name == "server.mjs" else 0o644
            info.external_attr = (0o100000 | mode) << 16
            archive.writestr(info, path.read_bytes())
    data = destination.read_bytes()
    return hashlib.sha256(data).hexdigest(), len(data)


def bundle_bytes_from_text(files: dict[str, str], manifest: dict, readme: str) -> tuple[str, int]:
    texts = dict(files)
    texts["manifest.json"] = json.dumps(manifest, indent=2, ensure_ascii=False) + "\n"
    texts["README.md"] = update_readme(readme)
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in BUNDLE_FILES:
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            mode = 0o755 if name == "server.mjs" else 0o644
            info.external_attr = (0o100000 | mode) << 16
            archive.writestr(info, texts[name].encode("utf-8"))
    data = buffer.getvalue()
    return hashlib.sha256(data).hexdigest(), len(data)


def registry_entries() -> list[dict]:
    status, body = http_request(REGISTRY_SEARCH)
    if status != 200:
        raise RegisterError(f"registry search returned HTTP {status}")
    data = json.loads(body)
    entries = []
    for row in data.get("servers", []):
        server = row.get("server", {})
        if server.get("name") == SERVER_NAME:
            meta = (row.get("_meta") or {}).get("io.modelcontextprotocol.registry/official") or {}
            entries.append({**server, "_status": meta.get("status", "unknown")})
    return entries


def active_registry_entry() -> dict | None:
    for entry in registry_entries():
        if entry.get("version") == VERSION and entry.get("_status") == "active":
            return entry
    return None


def directory_listed() -> tuple[bool, int]:
    status, body = http_request(DIRECTORY_PAGE)
    return (status == 200 and "ops-pack-mcp" in body.decode("utf-8", "ignore").lower(), status)


def npm_package_status(identifier: str) -> int:
    url = "https://registry.npmjs.org/" + urllib.parse.quote(identifier, safe="")
    return http_request(url, method="HEAD")[0]


def assess_state(server: dict, workflow_present: bool, registry: list[dict],
                 directory_status: int, npm_status: int | None = None) -> list[str]:
    issues = []
    description = str(server.get("description") or "")
    if len(description) > DESCRIPTION_LIMIT:
        issues.append(
            f"server.json description is {len(description)} chars; registry limit is {DESCRIPTION_LIMIT} (HTTP 422)"
        )
    for index, package in enumerate(server.get("packages") or []):
        if package.get("registryType") == "npm":
            identifier = package.get("identifier", "")
            if identifier.startswith("github:") or npm_status == 404:
                issues.append(
                    f"server.json packages[{index}] registryType=npm identifier={identifier} "
                    "is not a public npm package (HTTP 404)"
                )
    if not workflow_present:
        issues.append(f"{WORKFLOW_PATH} missing; no OIDC publish workflow")
    if not any(e.get("version") == VERSION and e.get("_status") == "active" for e in registry):
        issues.append(f"official MCP Registry: {SERVER_NAME} v{VERSION} is not registered")
    if directory_status != 200:
        issues.append(f"MCP.Directory: not listed (HTTP {directory_status})")
    return issues


def directory_payload() -> dict:
    return {
        "githubUrl": REPO_URL,
        "description": DESCRIPTION,
        "email": EMAIL,
    }


def run(cmd: list[str], *, cwd: Path | None = None, check: bool = True,
        timeout: int = 180) -> subprocess.CompletedProcess:
    result = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    if check and result.returncode != 0:
        raise RegisterError(
            f"command failed ({result.returncode}): {' '.join(cmd)}\n"
            f"{result.stdout[-1500:]}\n{result.stderr[-1500:]}"
        )
    return result


def work_root() -> Path:
    root = Path(os.environ.get("IE_REGISTER_WORK_DIR") or (ROOT / ".scratch"))
    root.mkdir(parents=True, exist_ok=True)
    return root


def wait_for_workflow_run(head_sha: str, wait_seconds: int) -> dict:
    deadline = time.monotonic() + wait_seconds
    while True:
        result = run(["gh", "run", "list", "--repo", REPO, "--workflow", "publish-registry.yml",
                      "--limit", "10", "--json", "databaseId,status,conclusion,headSha,url"])
        runs = json.loads(result.stdout or "[]")
        match = next((r for r in runs if r.get("headSha") == head_sha), None)
        if match and match.get("status") == "completed":
            if match.get("conclusion") != "success":
                log = run(["gh", "run", "view", str(match["databaseId"]), "--repo", REPO,
                           "--log-failed"], check=False)
                raise RegisterError(
                    f"registry publish workflow {match.get('url')} failed: "
                    f"{match.get('conclusion')}\n{(log.stdout or log.stderr)[-2000:]}"
                )
            return match
        if time.monotonic() >= deadline:
            state = match.get("status") if match else "not listed"
            raise RegisterError(
                f"registry publish workflow did not finish within {wait_seconds}s ({state})"
            )
        time.sleep(5)


def verify_registry(wait_seconds: int = 60) -> dict:
    deadline = time.monotonic() + wait_seconds
    while True:
        entry = active_registry_entry()
        if entry:
            return entry
        if time.monotonic() >= deadline:
            raise RegisterError(f"{SERVER_NAME} v{VERSION} is not active in the official registry")
        time.sleep(3)


def apply_changes(wait_seconds: int) -> dict:
    work = work_root() / f"apply-{int(time.time())}"
    clone = work / REPO.split("/")[1]
    work.mkdir(parents=True)
    run(["git", "clone", "--depth", "1", f"{REPO_URL}.git", str(clone)])

    package = json.loads((clone / "package.json").read_text(encoding="utf-8"))
    tools = json.loads((clone / "tools.json").read_text(encoding="utf-8"))["tools"]
    manifest = build_manifest(package, tools)
    manifest_errors = validate_mcpb_manifest(manifest)
    if manifest_errors:
        raise RegisterError("invalid MCPB manifest: " + "; ".join(manifest_errors))

    (clone / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    workflow = clone / WORKFLOW_PATH
    workflow.parent.mkdir(parents=True, exist_ok=True)
    workflow.write_text(PUBLISH_WORKFLOW, encoding="utf-8")
    readme_path = clone / "README.md"
    readme_path.write_text(update_readme(readme_path.read_text(encoding="utf-8")), encoding="utf-8")

    run(["git", "add", "manifest.json", WORKFLOW_PATH, "README.md"], cwd=clone)
    run(["git", "commit", "-m", "chore: add MCPB manifest and registry publish workflow"], cwd=clone)
    run(["git", "push", "origin", "HEAD:main"], cwd=clone)

    bundle_path = work / ASSET_NAME
    sha256, bundle_size = build_bundle(clone, bundle_path)

    release_exists = run(["gh", "release", "view", TAG, "--repo", REPO], check=False).returncode == 0
    if release_exists:
        run(["gh", "release", "upload", TAG, str(bundle_path), "--repo", REPO, "--clobber"])
    else:
        run(["gh", "release", "create", TAG, str(bundle_path), "--repo", REPO,
             "--title", f"Ops Pack MCP {TAG}",
             "--notes", f"MCPB bundle for {SERVER_NAME}. Install in Claude Desktop or any MCPB-compatible client."])

    server = build_server_manifest(sha256)
    server_errors = validate_server_manifest(server, expected_sha=sha256)
    if server_errors:
        raise RegisterError("invalid server.json: " + "; ".join(server_errors))
    (clone / "server.json").write_text(
        json.dumps(server, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    run(["git", "add", "server.json"], cwd=clone)
    run(["git", "commit", "-m", "fix: publish Ops Pack MCP MCPB package in server.json"], cwd=clone)
    run(["git", "push", "origin", "HEAD:main"], cwd=clone)
    head_sha = run(["git", "rev-parse", "HEAD"], cwd=clone).stdout.strip()

    workflow_run = wait_for_workflow_run(head_sha, wait_seconds)
    entry = verify_registry()

    listed, page_status = directory_listed()
    submission = None
    if not listed:
        status, body = http_request(DIRECTORY_SUBMIT, method="POST", payload=directory_payload())
        text = body.decode("utf-8", "ignore")
        try:
            submission = json.loads(text)
        except json.JSONDecodeError:
            submission = {"raw": text[:500]}
        if status >= 400:
            lowered = text.lower()
            if "already" not in lowered and "exist" not in lowered:
                raise RegisterError(f"MCP.Directory submission returned HTTP {status}: {text[:500]}")
        listed, page_status = directory_listed()
    return {
        "repo": REPO_URL,
        "bundle": {"url": ASSET_URL, "bytes": bundle_size, "sha256": sha256},
        "workflow_run": workflow_run.get("url"),
        "registry": {"name": entry.get("name"), "version": entry.get("version"),
                     "status": entry.get("_status"), "packages": entry.get("packages")},
        "directory": {"page": DIRECTORY_PAGE, "status": page_status, "listed": listed,
                      "submission": submission},
    }


def dry_run() -> dict:
    files = fetch_repo_state()
    package = json.loads(files["package.json"])
    tools = json.loads(files["tools.json"])["tools"]
    catalog = json.loads(files["data/catalog.json"])
    manifest = build_manifest(package, tools)
    manifest_errors = validate_mcpb_manifest(manifest)
    if manifest_errors:
        raise RegisterError("invalid MCPB manifest: " + "; ".join(manifest_errors))
    sha256, bundle_size = bundle_bytes_from_text(files, manifest, files["README.md"])
    server_errors = validate_server_manifest(build_server_manifest(sha256), expected_sha=sha256)
    if server_errors:
        raise RegisterError("planned server.json is invalid: " + "; ".join(server_errors))

    current_server = json.loads(files["server.json"])
    workflow_present = files.get(WORKFLOW_PATH) is not None
    npm_status = None
    for package_entry in current_server.get("packages") or []:
        if package_entry.get("registryType") == "npm":
            npm_status = npm_package_status(package_entry.get("identifier", ""))
            break
    registry = registry_entries()
    listed, directory_status = directory_listed()
    issues = assess_state(current_server, workflow_present, registry, directory_status, npm_status)
    return {
        "mode": "dry-run",
        "repo": REPO_URL,
        "packs": len(catalog.get("packs", [])),
        "tools": len(tools),
        "server_name": SERVER_NAME,
        "version": VERSION,
        "planned_bundle": {"url": ASSET_URL, "bytes": bundle_size, "sha256": sha256},
        "current_issues": issues,
        "planned_actions": [
            f"commit manifest.json, {WORKFLOW_PATH} and README registry section to {REPO}",
            f"create GitHub release {TAG} with {ASSET_NAME}",
            f"update server.json to registryType=mcpb with fileSha256 {sha256[:12]}...",
            "let GitHub OIDC workflow validate and publish to the official MCP Registry",
            f"POST {REPO_URL} to {DIRECTORY_SUBMIT}",
        ],
        "needs_change": bool(issues),
        "registry_existing": [e.get("name") for e in registry],
        "directory_listed": listed,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--dry-run", action="store_true", help="read-only plan and validation (default)")
    mode.add_argument("--apply", action="store_true", help="apply the external repo, release and submissions")
    parser.add_argument("--wait-seconds", type=int, default=240,
                        help="max wait for the registry publish workflow and readback")
    args = parser.parse_args(argv)
    try:
        report = apply_changes(args.wait_seconds) if args.apply else dry_run()
    except RegisterError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
