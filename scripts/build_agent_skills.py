#!/usr/bin/env python3
"""Build the agent-skills catalog for the benthepythondev Apify Actors.

Every SKILL.md is generated from the live Apify API for the Actor named in
`config/agent_skills.json`: the title, description, input schema, the Actor's own
example input, its README output example and its current price. Nothing about an
Actor is hand-typed except the "when to use" line, so a stale price or a renamed
field cannot survive a rebuild.

Writes:
  skills/<name>/SKILL.md              one installable skill per Actor
  skills/<name>/metadata.json         build id, read date, schema digest (not installed by the CLI)
  skills/index.json                   the machine catalog
  skills/index.md                     markdown twin of the hub page
  .well-known/agent-skills/index.json discovery index used by `npx skills add <site>`
  .well-known/agent-skills/<name>/SKILL.md  the same skill at its discovery URL
  skills/index.html                   table rows between the skills:rows markers

Usage:
  python3 scripts/build_agent_skills.py --dry-run   # print the plan, write nothing
  python3 scripts/build_agent_skills.py             # write every file
  python3 scripts/build_agent_skills.py --check     # verify committed files match a fresh build

Token: APIFY_TOKEN, else ~/.secrets/apify-read-token.txt, else ~/.apify/auth.json.
"""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "agent_skills.json"
SITE = "https://benthepythondev00.github.io"
API = "https://api.apify.com/v2"
ROWS_START = "<!-- skills:rows:start -->"
STATS_START = "<!-- skills:stats:start -->"
STATS_END = "<!-- skills:stats:end -->"
ROWS_END = "<!-- skills:rows:end -->"


def token() -> str:
    if os.environ.get("APIFY_TOKEN"):
        return os.environ["APIFY_TOKEN"].strip()
    for p in (Path.home() / ".secrets" / "apify-read-token.txt", Path.home() / ".apify" / "auth.json"):
        if p.exists():
            raw = p.read_text().strip()
            if raw.startswith("{"):
                return json.loads(raw)["token"]
            if raw:
                return raw
    raise SystemExit("no Apify token: set APIFY_TOKEN")


def api(path: str) -> dict:
    sep = "&" if "?" in path else "?"
    url = f"{API}/{path}{sep}token={token()}"
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)["data"]


def money(value: float) -> str:
    """$2.50, $0.015, $0.00005: cents when the amount has them, more digits when it does not."""
    text = f"{value:.8f}".rstrip("0").rstrip(".")
    if "." not in text:
        text += ".00"
    elif len(text.split(".")[1]) == 1:
        text += "0"
    return f"${text}"


def current_pricing(actor: dict) -> dict | None:
    """The pricing entry in force now: the latest whose startedAt is not in the future."""
    infos = actor.get("pricingInfos") or []
    if not infos:
        return None
    now = datetime.now(timezone.utc).isoformat()
    past = [i for i in infos if (i.get("startedAt") or "") <= now]
    return max(past, key=lambda i: i.get("startedAt") or "") if past else min(
        infos, key=lambda i: i.get("startedAt") or "")


def event_price(ev: dict) -> float | None:
    price = ev.get("eventPriceUsd")
    if price is None:
        price = ((ev.get("eventTieredPricingUsd") or {}).get("FREE") or {}).get("tieredEventPriceUsd")
    return float(price) if price is not None else None


def price_parts(actor: dict) -> list[tuple[str, float | None]]:
    """(label, usd) per billed event, longest list first; None means priced per run."""
    info = current_pricing(actor)
    if not info:
        return []
    model = info.get("pricingModel")
    if model == "PRICE_PER_DATASET_ITEM":
        per = info.get("pricePerUnitUsd")
        return [("per dataset row", float(per) if per is not None else None)]
    events = (info.get("pricingPerEvent") or {}).get("actorChargeEvents") or {}
    labels = {"apify-actor-start": "per Actor start", "apify-default-dataset-item": "per result",
              "apify-dataset-item": "per result"}
    out = []
    for key, ev in events.items():
        label = labels.get(key) or (ev.get("eventTitle") or key).lower()
        out.append((label, event_price(ev)))
    return out


def price_line(actor: dict) -> str:
    parts = price_parts(actor)
    if not parts:
        return "no published price (the Pricing tab on the Actor page is authoritative)"
    if len(parts) == 1 and parts[0][1] is not None:
        return f"{money(parts[0][1])} {parts[0][0]}"
    if all(p is None for _, p in parts):
        return "charged per event; the Pricing tab on the Actor page lists the current amounts"
    return " + ".join(f"{money(p) if p is not None else 'an event fee'} {label}" for label, p in parts)


def price_example(actor: dict, rows: int = 1000) -> str:
    parts = price_parts(actor)
    if not parts:
        return ""
    per_row = next((p for label, p in parts if "row" in label or "result" in label), None)
    if per_row is None:
        return ""
    start = next((p for label, p in parts if "start" in label), None)
    total = per_row * rows + (start or 0)
    extra = f" plus one {money(start)} Actor start" if start else ""
    return f"{rows:,} rows cost about {money(total)}{extra} at the price read for this build."


def example_input(actor: dict) -> dict | None:
    body = (actor.get("exampleRunInput") or {}).get("body")
    if not body:
        return None
    try:
        value = json.loads(body)
    except ValueError:
        return None
    return value if isinstance(value, dict) else None


def schema_fields(build: dict, limit: int = 8) -> tuple[list[dict], int]:
    try:
        schema = json.loads(build.get("inputSchema") or "{}")
    except ValueError:
        return [], 0
    props = schema.get("properties") or {}
    required = set(schema.get("required") or [])
    rows = []
    for key, spec in props.items():
        if not isinstance(spec, dict) or not spec.get("description"):
            continue
        if not (key in required or "default" in spec or "prefill" in spec or spec.get("enum")):
            continue
        rows.append({"key": key, "spec": spec, "required": key in required})
    shown = rows[:limit]
    return shown, max(0, len(props) - len(shown))


def render_default(spec: dict) -> str:
    bits = []
    enum = spec.get("enum")
    if enum:
        shown = ", ".join(f"`{v}`" for v in enum[:6])
        bits.append("one of " + shown + (", ..." if len(enum) > 6 else ""))
    for key in ("default", "prefill"):
        if spec.get(key) not in (None, [], ""):
            val = spec[key]
            if isinstance(val, list):
                val = f"{len(val)} items" if len(val) > 3 else ", ".join(f"`{v}`" for v in val)
            elif isinstance(val, bool):
                val = "true" if val else "false"
            else:
                val = f"`{val}`"
            bits.append(f"default {val}")
            break
    lo, hi = spec.get("minimum"), spec.get("maximum")
    if lo is not None or hi is not None:
        bits.append(f"range {lo if lo is not None else ''}-{hi if hi is not None else ''}")
    if spec.get("unit"):
        bits.append(str(spec["unit"]))
    if spec.get("maxItems"):
        bits.append(f"at most {spec['maxItems']} items")
    if bits:
        return "; ".join(bits)
    return ""


DOC_HEADING = re.compile(r"output|what you get|you receive|sample row|what data does it extract|fields", re.I)
NOT_FIELDS = {"true", "false", "null", "json", "csv", "excel", "xlsx", "api", "mcp", "apify", "actor"}


def _json_keys(block: str) -> list[str]:
    try:
        value = json.loads(block.strip())
    except ValueError:
        return []
    if isinstance(value, dict):
        return list(value)
    if isinstance(value, list) and value and isinstance(value[0], dict):
        return list(value[0])
    return []


def output_fields(build: dict) -> list[str]:
    """Field names from the README section that documents the Actor's output, in its order.

    Reads the first JSON row it finds in that section, else the backticked field names its bullets
    list. A section that only names a result without an example yields no fields, which is better
    than guessing."""

    readme = build.get("readme") or ""
    for match in re.finditer(r"^(#{2,4})\s*([^\n]*)\n(.*?)(?=^\1?#{2,4}\s|\Z)", readme, re.M | re.S):
        if re.search(r"\binput", match.group(2), re.I) or not DOC_HEADING.search(match.group(2)):
            continue
        body = match.group(3)
        for block in re.findall(r"```json\s*(.*?)```", body, re.S):
            keys = _json_keys(block)
            if keys:
                return keys[:24]
        names = [n for n in re.findall(r"`([A-Za-z_][A-Za-z0-9_]{1,40})`", body)
                 if n.lower() not in NOT_FIELDS]
        if len(names) >= 4:
            seen, ordered = set(), []
            for n in names:
                if n not in seen:
                    seen.add(n)
                    ordered.append(n)
            return ordered[:24]
    return []


def trim(text: str, limit: int = 200) -> str:
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit]
    return cut[: cut.rfind(" ")].rstrip(",;:.") + "…"


def one_sentence(text: str, limit: int = 220) -> str:
    text = trim(text, limit)
    if text and not text.endswith((".", "!", "?")):
        text += "."
    return text


def short_desc(what: str, use: str, owner: str, actor: str, price: str) -> str:
    """One discovery line: what it returns, when to load it, what it costs. Agents match on this."""
    use_clause = use[0].lower() + use[1:] if use else use
    return f"{trim(what, 170)} Use when {trim(use_clause, 150)} Runs on Apify as {owner}/{actor} at {price}."


def version_of(build: dict) -> str:
    version = build.get("actVersion")
    if isinstance(version, dict):
        return str(version.get("versionNumber") or "?")
    return str(version or "?")


def cli_slug(owner: str, actor: str) -> str:
    return f"{owner}/{actor}"


def render_skill(cfg: dict, actor: dict, build: dict, spec: dict, today: str) -> str:
    owner = cfg["owner"]
    actor_name = spec["actor"]
    title = actor["title"]
    desc = one_sentence(actor.get("seoDescription") or actor.get("description") or title)
    price = price_line(actor)
    ex = example_input(actor)
    ex_json = json.dumps(ex, indent=2, ensure_ascii=False) if ex else "{}"
    rows, rest = schema_fields(build)
    out_fields = output_fields(build)
    store = f"https://apify.com/{owner}/{actor_name}"
    api_actor = f"{owner}~{actor_name}"
    cost = price_example(actor)

    table = "\n".join(
        f"| `{html.escape(r['key'])}` | {r['spec'].get('type', 'any')} | "
        f"{html.escape(render_default(r['spec'])) or ('required' if r['required'] else '')} | "
        f"{trim(r['spec'].get('description'), 170)} |"
        for r in rows
    ) or "| (no documented inputs with defaults) | | | |"

    parts = [
        "---",
        f"name: {spec['name']}",
        f"description: {json.dumps(short_desc(desc, spec['use'], owner, actor_name, price), ensure_ascii=False)}",
        "---",
        "",
        f"# {title}",
        "",
        desc,
        "",
        f"- Actor: [{owner}/{actor_name}]({store}?utm_source=agent-skill&utm_medium=skill-md)",
        f"- Build read: {build.get('buildNumber')} of version {version_of(build)}, {today}",
        f"- Price: {price}",
        "",
        "## When to use",
        "",
        spec["use"],
        "",
        f"Not for: {spec['notFor']}.",
        "",
        "## Run it",
        "",
        "Apify CLI (`npm install -g apify-cli`, then `apify login`, or set `APIFY_TOKEN`):",
        "",
        "```bash",
        f"apify call {cli_slug(owner, actor_name)} --input-file input.json",
        "```",
        "",
        "HTTP, one call, returns the dataset rows directly:",
        "",
        "```bash",
        f"curl -sS -X POST 'https://api.apify.com/v2/acts/{api_actor}/run-sync-get-dataset-items?token=$APIFY_TOKEN' \\",
        "  -H 'Content-Type: application/json' \\",
        f"  -d '{json.dumps(ex or {}, ensure_ascii=False)}'",
        "```",
        "",
        "The synchronous call gives up after 300 seconds. For a longer run, call "
        f"`POST /v2/acts/{api_actor}/runs`, keep the run's `defaultDatasetId` and read it when the run finishes.",
        "",
        "From an MCP client (Claude Code, Cursor, Codex) pointed at `https://mcp.apify.com`:",
        "",
        f"1. `fetch-actor-details` with `{{\"actor\": \"{owner}/{actor_name}\"}}` returns this input schema and the price.",
        "2. `call-actor` with the same input starts the run and returns its `datasetId`.",
        "3. `get-dataset-items` with that `datasetId` returns the rows.",
        "",
        "## Inputs",
        "",
        "The Actor's own example input, copied from its current build:",
        "",
        "```json",
        ex_json,
        "```",
        "",
        "| Input | Type | Default or range | What it does |",
        "| --- | --- | --- | --- |",
        table,
    ]
    if rest:
        parts += ["", f"{rest} further inputs are on the [Input tab]({store}?utm_source=agent-skill&utm_medium=skill-md#input)."]
    parts += ["", "## Output", ""]
    if out_fields:
        parts += [
            "Fields in the output example the Actor's README documents, in its order:",
            "",
            "`" + "`, `".join(out_fields) + "`",
            "",
        ]
    else:
        parts += ["The README documents the dataset on the Actor page; read it with the call below.", ""]
    parts += [
        "```bash",
        'curl -sS "https://api.apify.com/v2/datasets/$DATASET_ID/items?token=$APIFY_TOKEN&format=json&clean=true&limit=100" \\',
        "  -o rows.json",
        "```",
        "",
        "## Cost",
        "",
        f"{price}. {cost}",
        "",
        "## Attribution",
        "",
        f"- Actor: {store}?utm_source=agent-skill&utm_medium=skill-md",
        f"- New to Apify: {cfg['signup']} (affiliate link; the price you pay is unchanged)",
        f"- Managed feed with a free 25-row sample instead of running it yourself: {SITE}/feeds/",
        f"- Every skill in this catalog: {SITE}/skills/",
        "",
    ]
    return "\n".join(parts)


def render_metadata(cfg: dict, actor: dict, build: dict, spec: dict, skill_md: str, today: str) -> str:
    stats = actor.get("stats") or {}
    runs = (stats.get("publicActorRunStats30Days") or {})
    total = int(runs.get("TOTAL") or 0)
    ok = int(runs.get("SUCCEEDED") or 0)
    return json.dumps({
        "actor": f"{cfg['owner']}/{spec['actor']}",
        "actorId": actor.get("id"),
        "buildNumber": build.get("buildNumber"),
        "actVersion": version_of(build),
        "readAt": today,
        "users30d": stats.get("totalUsers30Days"),
        "runs30d": total,
        "successRate30d": round(100.0 * ok / total, 2) if total else None,
        "price": price_line(actor),
        "skillSha256": hashlib.sha256(skill_md.encode()).hexdigest(),
        "source": f"{API}/acts/{cfg['owner']}~{spec['actor']}/builds/default",
    }, indent=2) + "\n"


def render_row(skill: dict) -> str:
    q = html.escape
    fields = skill["outputFields"][:8]
    returns = ("<p class='s-fields'>Returns: <code>" + "</code>, <code>".join(q(f) for f in fields)
               + "</code>" + (", and more" if len(skill["outputFields"]) > len(fields) else "") + ".</p>"
               ) if fields else ""
    return f"""      <article class="skill" id="{q(skill['name'])}">
        <div class="s-head">
          <h3><code>{q(skill['name'])}</code></h3>
          <span class="s-price">{q(skill['price'])}</span>
        </div>
        <p class="s-actor">{q(skill['actor'])}</p>
        <p class="s-what">{q(skill['what'])}</p>
        {returns}
        <p class="s-cmd"><span>install</span><code>{q(skill['install'])}</code></p>
        <p><a class="out" href="https://apify.com/{q(skill['actor'])}?utm_source=skills&amp;utm_medium=hub" target="_blank" rel="noopener" data-qa-skip>Open the Actor on Apify</a></p>
      </article>"""


def build(entries: list[dict], today: str) -> dict[str, str]:
    files: dict[str, str] = {}
    catalog = []
    for entry in entries:
        cfg, skill_cfg, actor, build_obj = entry["cfg"], entry["spec"], entry["actor"], entry["build"]
        skill_md = render_skill(cfg, actor, build_obj, skill_cfg, today)
        name = skill_cfg["name"]
        files[f"skills/{name}/SKILL.md"] = skill_md
        files[f"skills/{name}/metadata.json"] = render_metadata(cfg, actor, build_obj, skill_cfg, skill_md, today)
        files[f".well-known/agent-skills/{name}/SKILL.md"] = skill_md
        desc = one_sentence(actor.get("seoDescription") or actor.get("description") or actor["title"])
        catalog.append({
            "name": name,
            "repo": cfg["repo"],
            "actor": f"{cfg['owner']}/{skill_cfg['actor']}",
            "title": actor["title"],
            "what": desc,
            "use": skill_cfg["use"],
            "notFor": skill_cfg["notFor"],
            "price": price_line(actor),
            "perRow": next((p for label, p in price_parts(actor) if "row" in label or "result" in label), None),
            "users30d": (actor.get("stats") or {}).get("totalUsers30Days") or 0,
            "runs30d": ((actor.get("stats") or {}).get("publicActorRunStats30Days") or {}).get("TOTAL") or 0,
            "outputFields": output_fields(build_obj),
            "install": f"npx skills add {cfg['repo']} --skill {name}",
            "skillUrl": f"{SITE}/skills/{name}/SKILL.md",
            "storeUrl": f"https://apify.com/{cfg['owner']}/{skill_cfg['actor']}",
            "digest": "sha256:" + hashlib.sha256(skill_md.encode()).hexdigest(),
        })
    catalog.sort(key=lambda row: (-row["users30d"], -row["runs30d"], row["name"]))
    files["skills/index.json"] = json.dumps({
        "source": "apify",
        "owner": entries[0]["cfg"]["owner"],
        "readAt": today,
        "count": len(catalog),
        "install": f"npx skills add {entries[0]['cfg']['repo']}",
        "discover": f"npx skills add {entries[0]['cfg']['site']}",
        "skills": catalog,
    }, indent=2, ensure_ascii=False) + "\n"
    files[".well-known/agent-skills/index.json"] = json.dumps({
        "$schema": "https://schemas.agentskills.io/discovery/0.2.0/schema.json",
        "skills": [
            {"name": s["name"], "type": "skill-md", "description": s["what"],
             "url": f"/.well-known/agent-skills/{s['name']}/SKILL.md", "digest": s["digest"]}
            for s in catalog
        ],
    }, indent=2, ensure_ascii=False) + "\n"
    files["skills/index.md"] = render_markdown(catalog, entries[0]["cfg"])
    files["skills/llms.txt"] = render_llms_txt(catalog, entries[0]["cfg"])
    page = (ROOT / "skills" / "index.html").read_text(encoding="utf-8")
    head, rest = page.split(ROWS_START, 1)
    _, tail = rest.split(ROWS_END, 1)
    files["skills/index.html"] = head + ROWS_START + "\n" + "\n".join(render_row(s) for s in catalog) + "\n" + ROWS_END + tail
    stats = render_stats(catalog)
    page = files["skills/index.html"]
    files["skills/index.html"] = page.split(STATS_START)[0] + STATS_START + stats + STATS_END + page.split(STATS_END, 1)[1]
    return files


def render_stats(catalog: list[dict]) -> str:
    runs = sum(int(s["runs30d"] or 0) for s in catalog)
    per_row = [s["perRow"] for s in catalog if s["perRow"]]
    cheapest = money(min(per_row)) if per_row else "per event"
    return (
        f"\n            <div><dt>skills</dt><dd>{len(catalog)}</dd></div>"
        f"\n            <div><dt>runs, last 30 days</dt><dd>{runs:,}</dd></div>"
        f"\n            <div><dt>cheapest row</dt><dd>{cheapest}</dd></div>\n          "
    )


def render_llms_txt(catalog: list[dict], cfg: dict) -> str:
    lines = [
        "# Agent skills for benthepythondev Apify Actors",
        "",
        f"> {len(catalog)} installable SKILL.md packages, one per production Apify Actor. Each file carries the",
        "> Actor's current input schema, its own example input, the output fields its README documents and the",
        "> price per row, read from the Apify API when the catalog was built.",
        "",
        f"Page: {SITE}/skills/",
        f"Markdown: {SITE}/skills/index.md",
        f"Machine catalog: {SITE}/skills/index.json",
        f"Discovery index: {SITE}/.well-known/agent-skills/index.json",
        "",
        "## Install",
        "",
        f"- `npx skills add {cfg['repo']}` for every skill from the GitHub repository",
        f"- `npx skills add {cfg['site']}` to install from this site's discovery index",
        "",
        "## Skills",
        "",
    ]
    for s in catalog:
        lines.append(f"- [{s['name']}]({s['skillUrl']}): {s['what']} Actor {s['storeUrl']}, {s['price']}.")
    lines += ["", f"Sign up for Apify: {cfg['signup']} (affiliate link; the price you pay is unchanged).", ""]
    return "\n".join(lines)


def render_markdown(catalog: list[dict], cfg: dict) -> str:
    lines = [
        "# Apify Actors as agent skills",
        "",
        f"{len(catalog)} skills, one per production Apify Actor from {cfg['owner']}. Each skill carries the",
        "Actor's current input schema, its own example input, the output fields its README documents and",
        "its price, read from the Apify API when the catalog was built.",
        "",
        "## Install",
        "",
        "```bash",
        f"npx skills add {cfg['repo']}          # from the GitHub repository",
        f"npx skills add {cfg['site']}   # from the discovery index on the site",
        "```",
        "",
        "## Skills",
        "",
    ]
    for s in catalog:
        lines += [f"### {s['name']}", "",
                  f"{s['what']}", "",
                  f"- Actor: {s['storeUrl']}",
                  f"- Price: {s['price']}",
                  f"- Install: `{s['install']}`",
                  f"- SKILL.md: {s['skillUrl']}",
                  f"- Use when: {s['use']}",
                  f"- Not for: {s['notFor']}.", ""]
    lines += ["New to Apify: " + cfg["signup"] + " (affiliate link; the price you pay is unchanged).", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    cfg = json.loads(CONFIG.read_text(encoding="utf-8"))
    today = date.today().isoformat()
    entries = []
    for spec in cfg["skills"]:
        actor = api(f"acts/{cfg['owner']}~{spec['actor']}")
        build_obj = api(f"acts/{cfg['owner']}~{spec['actor']}/builds/default")
        entries.append({"cfg": cfg, "spec": spec, "actor": actor, "build": build_obj})
        rows, _ = schema_fields(build_obj)
        print(f"{spec['name']:<32} build {build_obj.get('buildNumber')} v{version_of(build_obj)} "
              f"| {price_line(actor):<42} | {len(rows)} documented inputs, "
              f"{len(output_fields(build_obj))} output fields")
    files = build(entries, today)
    if args.dry_run:
        print(f"\ndry run: {len(files)} files would be written, nothing changed")
        for path, body in files.items():
            print(f"  {path:<58} {len(body):>6} bytes")
        return 0
    if args.check:
        changed = [p for p, body in files.items() if not (ROOT / p).exists() or (ROOT / p).read_text() != body]
        for path in changed:
            print(f"stale: {path}")
        print("up to date" if not changed else f"{len(changed)} files need a rebuild")
        return 0 if not changed else 1
    for path, body in files.items():
        target = ROOT / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(body, encoding="utf-8")
    print(f"\nwrote {len(files)} files for {len(entries)} skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
