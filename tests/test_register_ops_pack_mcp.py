"""Checks the Ops Pack MCP registry/MCP.Directory publishing script and its
MCPB bundle, server.json and directory payload before any live call."""
from __future__ import annotations

import json
import re
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import register_ops_pack_mcp as reg

ROOT = Path(__file__).resolve().parents[1]


def sample_package():
    return {
        "name": "ops-pack-mcp",
        "version": "1.0.0",
        "keywords": ["mcp", "model-context-protocol", "n8n", "ops-pack"],
    }


def sample_tools():
    return [
        {"name": "list_ops_packs", "title": "List", "description": "List packs", "inputSchema": {}},
        {"name": "get_ops_pack", "description": "Get one pack", "inputSchema": {}},
        {"name": "recommend_ops_pack", "description": "Recommend a pack", "inputSchema": {}},
        {"name": "audit_csv_snapshot", "description": "Audit rows", "inputSchema": {}},
        {"name": "get_workflow_template", "description": "Get a template", "inputSchema": {}},
    ]


class RegisterOpsPackMcpTest(unittest.TestCase):
    def test_mcpb_manifest_is_valid(self):
        manifest = reg.build_manifest(sample_package(), sample_tools())
        self.assertEqual(reg.validate_mcpb_manifest(manifest), [])
        self.assertEqual(manifest["manifest_version"], "0.3")
        self.assertEqual(manifest["server"]["entry_point"], "server.mjs")
        self.assertEqual(manifest["server"]["mcp_config"]["args"], ["${__dirname}/server.mjs"])
        self.assertEqual([t["name"] for t in manifest["tools"]], [t["name"] for t in sample_tools()])
        self.assertEqual(set(manifest["tools"][0]), {"name", "description"})
        self.assertEqual(manifest["license"], "MIT")

    def test_server_manifest_fits_registry_rules(self):
        self.assertLessEqual(len(reg.DESCRIPTION), reg.DESCRIPTION_LIMIT)
        sha = "a" * 64
        server = reg.build_server_manifest(sha)
        self.assertEqual(reg.validate_server_manifest(server, expected_sha=sha), [])
        package = server["packages"][0]
        self.assertEqual(package["registryType"], "mcpb")
        self.assertEqual(package["identifier"], reg.ASSET_URL)
        self.assertEqual(package["fileSha256"], sha)
        self.assertEqual(package["transport"], {"type": "stdio"})
        self.assertIn("mcp", reg.ASSET_URL.lower())
        self.assertRegex(
            reg.ASSET_URL,
            r"^https://github\.com/[^/]+/[^/]+/releases/download/[^/]+/[^/]+$",
        )
        self.assertEqual(server["name"], "io.github.benthepythondev00/ops-pack-mcp")
        self.assertEqual(server["repository"]["url"], reg.REPO_URL)

    def test_server_manifest_flags_broken_npm_listing(self):
        broken = {
            "name": reg.SERVER_NAME,
            "description": "x" * 167,
            "repository": {"url": reg.REPO_URL},
            "version": "1.0.0",
            "packages": [{
                "registryType": "npm",
                "identifier": "github:benthepythondev00/ops-pack-mcp",
                "version": "1.0.0",
                "transport": {"type": "stdio"},
            }],
        }
        errors = reg.validate_server_manifest(broken)
        self.assertTrue(any("description is 167 chars" in e for e in errors))
        self.assertTrue(any("registryType must be mcpb" in e for e in errors))
        self.assertTrue(any("fileSha256" in e for e in errors))

    def test_bundle_is_deterministic_and_contains_runtime_files(self):
        with tempfile.TemporaryDirectory(dir=ROOT / ".scratch") as tmp:
            source = Path(tmp) / "source"
            (source / "data").mkdir(parents=True)
            for name in reg.BUNDLE_FILES:
                path = source / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(json.dumps({"name": name}) + "\n", encoding="utf-8")
            first = Path(tmp) / "first.mcpb"
            second = Path(tmp) / "second.mcpb"
            sha1, size1 = reg.build_bundle(source, first)
            sha2, size2 = reg.build_bundle(source, second)
            self.assertEqual((sha1, size1), (sha2, size2))
            self.assertEqual(first.read_bytes(), second.read_bytes())
            with zipfile.ZipFile(first) as archive:
                self.assertEqual(archive.namelist(), list(reg.BUNDLE_FILES))
                self.assertIn("manifest.json", archive.namelist())
                self.assertIn("server.mjs", archive.namelist())

    def test_text_bundle_matches_file_bundle_and_readme_update(self):
        manifest = reg.build_manifest(sample_package(), sample_tools())
        readme = "# Ops Pack MCP\n\n## Quick install\n\nnpx\n\n## Available MCP tools\n\n- list_ops_packs\n"
        updated = reg.update_readme(readme)
        self.assertEqual(reg.update_readme(updated), updated)
        self.assertIn(reg.README_BLOCK_START, updated)
        self.assertIn(reg.ASSET_URL, updated)
        self.assertLess(updated.index(reg.README_BLOCK_START), updated.index("## Available MCP tools"))
        files = {name: json.dumps({"name": name}) + "\n" for name in reg.BUNDLE_FILES if name != "manifest.json"}
        files["README.md"] = readme
        text_sha, _ = reg.bundle_bytes_from_text(files, manifest, readme)
        with tempfile.TemporaryDirectory(dir=ROOT / ".scratch") as tmp:
            source = Path(tmp) / "source"
            (source / "data").mkdir(parents=True)
            for name, body in files.items():
                path = source / name
                path.write_text(body, encoding="utf-8")
            (source / "manifest.json").write_text(
                json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            (source / "README.md").write_text(updated, encoding="utf-8")
            file_sha, _ = reg.build_bundle(source, Path(tmp) / "bundle.mcpb")
        self.assertEqual(text_sha, file_sha)

    def test_assess_state_detects_live_gaps_and_clear_state(self):
        live_server = {
            "description": "x" * 167,
            "packages": [{"registryType": "npm", "identifier": "github:benthepythondev00/ops-pack-mcp"}],
        }
        issues = reg.assess_state(live_server, False, [], 404, npm_status=404)
        joined = "\n".join(issues)
        self.assertIn("167 chars", joined)
        self.assertIn("not a public npm package", joined)
        self.assertIn("publish-registry.yml missing", joined)
        self.assertIn("not registered", joined)
        self.assertIn("not listed (HTTP 404)", joined)
        clear_server = reg.build_server_manifest("b" * 64)
        clear = reg.assess_state(
            clear_server,
            True,
            [{"name": reg.SERVER_NAME, "version": reg.VERSION, "_status": "active"}],
            200,
        )
        self.assertEqual(clear, [])

    def test_directory_payload_and_publish_workflow(self):
        payload = reg.directory_payload()
        self.assertEqual(payload["githubUrl"], "https://github.com/benthepythondev00/ops-pack-mcp")
        self.assertLessEqual(len(payload["description"]), 100)
        self.assertEqual(payload["email"], "benthepythondev@proton.me")
        self.assertNotIn("npmPackage", payload)
        workflow = reg.PUBLISH_WORKFLOW
        for token in ("id-token: write", "mcp-publisher login github-oidc",
                      "mcp-publisher validate server.json", "mcp-publisher publish --skip-existing",
                      "'server.json'"):
            self.assertIn(token, workflow)
        self.assertTrue(re.search(r"branches:\s*\[main\]", workflow))


if __name__ == "__main__":
    unittest.main()
