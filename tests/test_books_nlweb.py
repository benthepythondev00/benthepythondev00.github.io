import hashlib
import importlib.util
import io
import json
import os
import re
import socket
import subprocess
import sys
import time
import unittest
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOOKS = ROOT / "books"
NLWEB = BOOKS / "nlweb"
LIVE = "https://benthepythondev-books-nlweb.netlify.app"
UTM = "utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=books"


def load_script(name: str):
    path = ROOT / "scripts" / name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class BooksNlwebStaticTests(unittest.TestCase):
    def test_builder_check_clean(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_books_nlweb.py"), "--check"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "build_books_nlweb.py"), "--dry-run"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertIn("15 products", proc.stdout)

    def test_data_snapshot_matches_catalog_and_twins(self) -> None:
        catalog = json.loads((BOOKS / "catalog.json").read_text(encoding="utf-8"))
        data = json.loads((NLWEB / "data.json").read_text(encoding="utf-8"))
        self.assertEqual(data["meta"]["liveOrigin"], LIVE)
        self.assertEqual(data["meta"]["storeOrigin"], "https://benthepythondev.gumroad.com/")
        self.assertEqual(data["meta"]["attributionQuery"], UTM)
        self.assertEqual(len(data["products"]), 15)
        self.assertEqual(len(data["twins"]), 10)
        self.assertEqual(data["meta"]["productCount"], 15)
        by_id = {p["id"]: p for p in catalog["products"]}
        for product in data["products"]:
            source = by_id[product["id"]]
            self.assertEqual(product["title"], source["title"])
            self.assertEqual(product["priceUsd"], source["priceUsd"])
            self.assertEqual(product["gumroadUrl"], source["gumroadUrl"])
            self.assertTrue(product["gumroadUrl"].startswith("https://benthepythondev.gumroad.com/l/"))
            self.assertIn(product["schemaType"], {"Book", "CreativeWork", "SoftwareSourceCode"})
            self.assertIn(product["twinFile"], data["twins"])
            twin = data["twins"][product["twinFile"]]
            self.assertTrue(twin["markdownUrl"].startswith(f"{LIVE}/books/"))
            self.assertTrue(twin["text"].strip())

    def test_landing_page_seo_aeo_and_attribution(self) -> None:
        html = (NLWEB / "index.html").read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        self.assertIn('src="../attrib.js"', html)
        self.assertIn('href="../style.css"', html)
        self.assertIn(f'<link rel="canonical" href="{LIVE}/" />', html)
        self.assertIn("no api key", html.lower())
        title = re.search(r"<title>(.*?)</title>", html, re.S).group(1)
        desc = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
        self.assertGreaterEqual(len(title), 30)
        self.assertLessEqual(len(title), 60)
        self.assertGreaterEqual(len(desc), 120)
        self.assertLessEqual(len(desc), 160)

        scripts = re.findall(r'<script type="application/ld\+json">\s*(.*?)\s*</script>', html, re.S)
        self.assertEqual(len(scripts), 2)
        graph = json.loads(scripts[0])["@graph"]
        types = {node.get("@type") for node in graph}
        self.assertIn("WebSite", types)
        self.assertIn("SoftwareApplication", types)
        items = [node for node in graph if node.get("@type") == "ItemList"][0]
        self.assertEqual(items["numberOfItems"], 15)
        self.assertEqual(len(items["itemListElement"]), 15)
        faq = json.loads(scripts[1])
        self.assertEqual(faq["@type"], "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 5)

        catalog = json.loads((BOOKS / "catalog.json").read_text(encoding="utf-8"))
        for product in catalog["products"]:
            self.assertIn(product["gumroadUrl"] + "?" + UTM.replace("&", "&amp;"), html)
            self.assertIn(f'${product["priceUsd"]:.2f}', html)
        self.assertIn(f"{LIVE}/books/big-mazes-kids-4-8.md", html)
        self.assertNotIn("linear-gradient", (BOOKS / "style.css").read_text(encoding="utf-8").lower())

    def test_discovery_documents(self) -> None:
        llms = (NLWEB / "llms.txt").read_text(encoding="utf-8")
        agents = (NLWEB / "agents.md").read_text(encoding="utf-8")
        openapi = json.loads((NLWEB / "openapi.json").read_text(encoding="utf-8"))
        robots = (NLWEB / "robots.txt").read_text(encoding="utf-8")
        sitemap = (NLWEB / "sitemap.xml").read_text(encoding="utf-8")
        wellknown = json.loads((NLWEB / ".well-known" / "nlweb.json").read_text(encoding="utf-8"))
        self.assertIn(f"{LIVE}/ask", llms)
        self.assertIn(f"{LIVE}/mcp", llms)
        self.assertIn("15", llms)
        self.assertIn("POST /ask", agents)
        self.assertIn("POST /mcp", agents)
        self.assertIn("/ask", openapi["paths"])
        self.assertIn("/mcp", openapi["paths"])
        self.assertEqual(openapi["openapi"], "3.1.0")
        self.assertIn("Sitemap:", robots)
        self.assertIn(f"{LIVE}/", sitemap)
        self.assertEqual(wellknown["askUrl"], f"{LIVE}/ask")
        self.assertEqual(wellknown["mcpUrl"], f"{LIVE}/mcp")

    def test_deploy_dry_run_builds_six_function_archives(self) -> None:
        mod = load_script("deploy_books_nlweb.py")
        files = mod.build_static_files()
        zips = mod.build_function_zips()
        self.assertIn("/index.html", files)
        self.assertIn("/style.css", files)
        self.assertIn("/attrib.js", files)
        self.assertIn("/_redirects", files)
        self.assertEqual(len([k for k in files if k.startswith("/books/")]), 10)
        self.assertEqual(sorted(zips), ["ask", "await", "health", "mcp", "sites", "who"])
        self.assertIn(b"/ask /.netlify/functions/ask 200!", files["/_redirects"])
        for route, payload in zips.items():
            with zipfile.ZipFile(io.BytesIO(payload)) as zf:
                names = set(zf.namelist())
                self.assertEqual(names, {f"{route}.js", "core.cjs", "data.json"})
                self.assertIn(b"exports.handler", zf.read(f"{route}.js"))
        proc = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "deploy_books_nlweb.py"), "--dry-run"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        self.assertIn("functions: 6", proc.stdout)
        self.assertIn("site: benthepythondev-books-nlweb", proc.stdout)
        self.assertNotIn("LIVE OK", proc.stdout)


class BooksNlwebHttpTests(unittest.TestCase):
    proc: subprocess.Popen | None = None
    base: str = ""

    @classmethod
    def setUpClass(cls) -> None:
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        env = os.environ.copy()
        env.update(
            IE_DISABLE_FUNNEL_FORWARD="1",
            IE_FUNNEL_STEP_URL="http://127.0.0.1:9/qa-isolated",
            IE_PUBLIC_CAPTURE_URL="http://127.0.0.1:9/qa-isolated",
        )
        cls.proc = subprocess.Popen(
            ["node", str(NLWEB / "server.cjs"), "--host", "127.0.0.1", "--port", str(port)],
            cwd=str(ROOT),
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        cls.base = f"http://127.0.0.1:{port}"
        deadline = time.time() + 8
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"{cls.base}/health", timeout=1) as r:
                    if r.status == 200:
                        return
            except Exception:
                time.sleep(0.1)
        cls.tearDownClass()
        raise RuntimeError("NLWeb server did not start")

    @classmethod
    def tearDownClass(cls) -> None:
        if cls.proc:
            cls.proc.terminate()
            try:
                cls.proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                cls.proc.kill()
                cls.proc.wait(timeout=5)
            for stream in (cls.proc.stdout, cls.proc.stderr):
                if stream:
                    stream.close()
        cls.proc = None

    def request(self, path, method="GET", body=None, headers=None, raw_body=None):
        h = dict(headers or {})
        data = raw_body
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            h.setdefault("Content-Type", "application/json")
        req = urllib.request.Request(f"{self.base}{path}", data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, {k.lower(): v for k, v in r.headers.items()}, r.read().decode("utf-8")
        except urllib.error.HTTPError as e:
            return e.code, {k.lower(): v for k, v in e.headers.items()}, e.read().decode("utf-8")

    def test_health_who_sites_and_cors(self) -> None:
        status, headers, raw = self.request("/health")
        self.assertEqual(status, 200)
        body = json.loads(raw)
        self.assertEqual(body["status"], "healthy")
        self.assertEqual(body["products"], 15)
        self.assertEqual(body["nlwebVersion"], "0.55")
        self.assertEqual(headers.get("access-control-allow-origin"), "*")

        status, _, raw = self.request("/who")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["@type"], "WebAPI")

        status, _, raw = self.request("/sites")
        self.assertEqual(status, 200)
        sites = json.loads(raw)["sites"]
        self.assertEqual(sites[0]["id"], "books")
        self.assertEqual(sites[0]["productCount"], 15)
        self.assertEqual(sites[0]["mcpUrl"], f"{LIVE}/mcp")

        status, headers, _ = self.request("/ask", method="OPTIONS")
        self.assertEqual(status, 204)
        self.assertEqual(headers.get("access-control-allow-origin"), "*")

    def test_ask_json_schema_offers_attribution_and_filters(self) -> None:
        status, _, raw = self.request(
            "/ask",
            "POST",
            {"query": {"text": "printable maze book for kids under $10"}, "prefer": {"mode": "summarize"}},
        )
        self.assertEqual(status, 200)
        body = json.loads(raw)
        self.assertEqual(body["_meta"]["response_type"], "answer")
        self.assertEqual(body["_meta"]["version"], "0.55")
        self.assertEqual(body["_meta"]["response_format"], "conversational_search")
        self.assertTrue(body["query_id"])
        results = body["results"]
        self.assertGreaterEqual(len(results), 1)
        self.assertEqual(results[0]["@type"], "SearchSummary")
        product = results[1]
        self.assertEqual(product["@type"], "Book")
        self.assertIn("Mazes for Kids", product["name"])
        self.assertLessEqual(float(product["offers"]["price"]), 10.0)
        self.assertEqual(product["offers"]["priceCurrency"], "USD")
        buy = [a for a in product["actions"] if a["name"] == "buy_on_gumroad"][0]
        self.assertIn(UTM, buy["endpoint"])
        self.assertTrue(buy["endpoint"].startswith("https://benthepythondev.gumroad.com/l/"))
        self.assertTrue(product["grounding"]["url"].startswith(f"{LIVE}/books/"))
        self.assertNotIn("http://", raw)

        status, _, raw = self.request("/ask", "POST", {"query": {"text": "starter kit", "itemType": "SoftwareSourceCode"}})
        self.assertEqual(status, 200)
        results = json.loads(raw)["results"]
        self.assertEqual(len(results), 1)
        self.assertIn("Chrome Extension", results[0]["name"])

        status, _, raw = self.request(
            "/ask",
            "POST",
            {"query": {"text": "spreadsheet", "category": "spreadsheets"}, "limit": 2},
        )
        self.assertEqual(status, 200)
        results = json.loads(raw)["results"]
        self.assertEqual(len(results), 2)
        self.assertTrue(all(r["@type"] == "CreativeWork" for r in results))

    def test_ask_get_chatgpt_app_sse_and_failures(self) -> None:
        status, _, raw = self.request("/ask?query=large+print+mazes&limit=1")
        self.assertEqual(status, 200)
        body = json.loads(raw)
        self.assertEqual(len(body["results"]), 1)
        self.assertIn("Large Print", body["results"][0]["name"])

        status, _, raw = self.request(
            "/ask",
            "POST",
            {"query": {"text": "debt payoff spreadsheet"}, "prefer": {"response_format": "chatgpt_app"}},
        )
        self.assertEqual(status, 200)
        body = json.loads(raw)
        self.assertEqual(body["_meta"]["response_format"], "chatgpt_app")
        self.assertTrue(body["content"][0]["text"])
        self.assertTrue(body["structuredData"])
        self.assertNotIn("results", body)

        status, headers, raw = self.request(
            "/ask",
            "POST",
            {"query": {"text": "wedding budget spreadsheet"}, "prefer": {"streaming": True}},
            headers={"Accept": "text/event-stream"},
        )
        self.assertEqual(status, 200)
        self.assertTrue(headers.get("content-type", "").startswith("text/event-stream"))
        self.assertIn("event: start", raw)
        self.assertIn("event: result", raw)
        self.assertIn("event: complete", raw)
        events = re.findall(r"^event: (\w+)$", raw, re.M)
        self.assertEqual(events[0], "start")
        self.assertEqual(events[-1], "complete")

        status, _, raw = self.request("/ask", "POST", {"query": {"text": "martian recipes"}})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["_meta"]["response_type"], "failure")
        self.assertEqual(json.loads(raw)["error"]["code"], "NO_RESULTS")

        status, _, raw = self.request("/ask", "POST", {"query": {"text": ""}})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(raw)["error"]["code"], "INVALID_QUERY")

        status, _, raw = self.request("/ask", "POST", raw_body=b"{not json", headers={"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(raw)["error"]["code"], "INVALID_QUERY")

        status, _, raw = self.request("/ask", "POST", {"query": {"text": "book"}, "prefer": {"mode": "dream"}})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["error"]["code"], "UNSUPPORTED_MODE")

        status, _, raw = self.request("/ask", "POST", {"query": {"text": "book"}, "prefer": {"response_format": "xml"}})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["error"]["code"], "UNSUPPORTED_FORMAT")

        status, _, raw = self.request(
            "/ask",
            "POST",
            raw_body=b"x" * 1_090_000,
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(status, 413)

        status, _, raw = self.request("/await", "POST", {"promise_token": "tok", "action": "checkin"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["_meta"]["response_type"], "failure")
        status, _, raw = self.request("/await", "POST", {"action": "checkin"})
        self.assertEqual(status, 400)

    def test_mcp_handshake_tools_resources_and_prompts(self) -> None:
        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18"}},
        )
        self.assertEqual(status, 200)
        init = json.loads(raw)
        self.assertEqual(init["result"]["protocolVersion"], "2025-06-18")
        self.assertEqual(init["result"]["serverInfo"]["name"], "books-nlweb")
        self.assertIn("tools", init["result"]["capabilities"])

        status, _, raw = self.request("/mcp", "POST", {"jsonrpc": "2.0", "method": "notifications/initialized"})
        self.assertEqual(status, 202)
        self.assertEqual(raw, "")

        status, _, raw = self.request("/mcp", "POST", {"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(status, 200)
        tools = json.loads(raw)["result"]["tools"]
        self.assertEqual(
            [t["name"] for t in tools],
            ["ask", "await", "get_book", "list_books", "list_categories"],
        )
        for tool in tools:
            self.assertTrue(tool["annotations"]["readOnlyHint"])
            self.assertEqual(tool["inputSchema"]["type"], "object")

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {
                "jsonrpc": "2.0",
                "id": 3,
                "method": "tools/call",
                "params": {"name": "ask", "arguments": {"query": {"text": "wedding budget spreadsheet"}}},
            },
        )
        self.assertEqual(status, 200)
        result = json.loads(raw)["result"]
        self.assertFalse(result["isError"])
        self.assertEqual(result["structuredContent"]["_meta"]["response_type"], "answer")
        self.assertIn("Wedding", result["structuredContent"]["results"][0]["name"])
        self.assertEqual(json.loads(result["content"][0]["text"])["_meta"]["version"], "0.55")

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 4, "method": "tools/call", "params": {"name": "get_book", "arguments": {"slug": "fumlx"}}},
        )
        self.assertEqual(status, 200)
        book = json.loads(raw)["result"]["structuredContent"]["results"][0]
        self.assertIn("ClearLedger", book["name"])

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 5, "method": "tools/call", "params": {"name": "list_books", "arguments": {"category": "spreadsheets", "limit": 2}}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(len(json.loads(raw)["result"]["structuredContent"]["results"]), 2)

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 6, "method": "tools/call", "params": {"name": "list_categories", "arguments": {}}},
        )
        self.assertEqual(status, 200)
        cats = json.loads(raw)["result"]["structuredContent"]["categories"]
        self.assertEqual(len(cats), 4)
        self.assertEqual(sum(c["count"] for c in cats), 15)

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "await", "arguments": {"promise_token": "t", "action": "checkin"}}},
        )
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["result"]["structuredContent"]["_meta"]["response_type"], "failure")

        status, _, raw = self.request("/mcp", "POST", {"jsonrpc": "2.0", "id": 8, "method": "resources/list"})
        resources = json.loads(raw)["result"]["resources"]
        self.assertEqual({r["uri"] for r in resources}, {"books://catalog", "books://llms"})

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 9, "method": "resources/read", "params": {"uri": "books://catalog"}},
        )
        catalog = json.loads(json.loads(raw)["result"]["contents"][0]["text"])
        self.assertEqual(len(catalog["products"]), 15)

        status, _, raw = self.request(
            "/mcp",
            "POST",
            {"jsonrpc": "2.0", "id": 10, "method": "prompts/get", "params": {"name": "recommend_books", "arguments": {"audience": "parents", "budget": "20"}}},
        )
        self.assertEqual(status, 200)
        self.assertIn("parents", json.loads(raw)["result"]["messages"][0]["content"]["text"])

        status, _, raw = self.request("/mcp", "POST", {"jsonrpc": "2.0", "id": 11, "method": "nope"})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(raw)["error"]["code"], -32601)

        status, _, raw = self.request("/mcp", "POST", raw_body=b"{bad", headers={"Content-Type": "application/json"})
        self.assertEqual(status, 400)
        self.assertEqual(json.loads(raw)["error"]["code"], -32700)

    def test_netlify_handler_wrapper_works_offline(self) -> None:
        mod = load_script("deploy_books_nlweb.py")
        zips = mod.build_function_zips()
        with zipfile.ZipFile(io.BytesIO(zips["ask"])) as zf:
            self.assertEqual(set(zf.namelist()), {"ask.js", "core.cjs", "data.json"})
        node_code = r"""
const path = require('path');
const dir = process.argv[1];
const mod = require(path.join(dir, 'ask.js'));
mod.handler({httpMethod:'POST', headers:{'content-type':'application/json'}, body: JSON.stringify({query:{text:'large print mazes'}})}, {}).then((r) => {
  const body = JSON.parse(r.body);
  if (r.statusCode !== 200 || body._meta.response_type !== 'answer' || !body.results.length) { console.error(r); process.exit(1); }
  console.log('wrapper ok', body.results[0].name);
});
"""
        import tempfile

        scratch = ROOT / ".jobscratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=str(scratch)) as tmpdir:
            with zipfile.ZipFile(io.BytesIO(zips["ask"])) as zf:
                zf.extractall(tmpdir)
            proc = subprocess.run(
                ["node", "-e", node_code, tmpdir],
                capture_output=True,
                text=True,
                timeout=20,
                check=False,
                env={**os.environ, "IE_DISABLE_FUNNEL_FORWARD": "1"},
            )
            self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
            self.assertIn("wrapper ok", proc.stdout)


if __name__ == "__main__":
    unittest.main()
