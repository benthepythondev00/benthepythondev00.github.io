---
date: 2026-12-24
job: job_511cbf10ed4e40cb
repo: benthepythondev00.github.io
kind: portfolio
---
Registered the existing 15-pack Ops Pack MCP stdio server (ops-pack-mcp) for the official MCP Registry and MCP.Directory: added a deterministic script that packages an MCPB bundle, fixes the over-length/non-npm server.json, adds the OIDC publish workflow and submits the repo URL to MCP.Directory; dry run found 5 gaps (description 167 chars > 100, npm identifier not on npm, no publish workflow, not in registry, not in MCP.Directory).
Files: scripts/register_ops_pack_mcp.py, tests/test_register_ops_pack_mcp.py, changes/job_511cbf10ed4e40cb.md
Deploy: external benthepythondev00/ops-pack-mcp release + OIDC registry publish + MCP.Directory submission run after merge via `python3 scripts/register_ops_pack_mcp.py --apply`
Blocker: none; root README.md and llms.txt links are deferred behind open PRs #324 and #93
Next: run `python3 scripts/register_ops_pack_mcp.py --apply`, verify registry entry `io.github.benthepythondev00/ops-pack-mcp` is active and MCP.Directory accepted `https://github.com/benthepythondev00/ops-pack-mcp`
