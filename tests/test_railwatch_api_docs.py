"""The RailWatch API reference is true, self-consistent and indexable.

Static checks run with no network: the OpenAPI file parses and covers exactly the documented endpoints,
the Markdown reference and the page agree with the spec and with each other, the Context7 config only uses
fields Context7 reads, and the page keeps the site's attribution and schema. The live checks (RAILWATCH_LIVE=1)
re-read https://alerts.listingrail.com/v1/verticals and the two documented error shapes and compare them with
what the pages claim, so the reference cannot drift from the service it documents.

    python3 tests/test_railwatch_api_docs.py
    RAILWATCH_LIVE=1 python3 tests/test_railwatch_api_docs.py
"""
from __future__ import annotations

import json
import os
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib import error, request

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "railwatch" / "index.html"
MD = ROOT / "railwatch" / "api.md"
AGENT_TXT = ROOT / "railwatch" / "llms.txt"
SPEC = ROOT / "railwatch" / "openapi-3.1.json"
CONTEXT = ROOT / "context7.json"
BASE = "https://alerts.listingrail.com"

# Fields Context7 reads from a repo-root context7.json (docs/library-owners). An unknown field is skipped
# silently by Context7, which is exactly the failure mode worth failing here.
CONTEXT7_FIELDS = {
    "$schema", "projectTitle", "description", "branch", "folders", "excludeFolders", "excludeFiles",
    "includeExtensions", "rules", "previousVersions", "disallow", "redirect", "url", "public_key",
}


def load_spec() -> dict:
    return json.loads(SPEC.read_text(encoding="utf-8"))


def operations(spec: dict) -> set[tuple[str, str]]:
    verbs = {"get", "post", "put", "patch", "delete"}
    return {(method.upper(), path)
            for path, item in spec["paths"].items()
            for method in item if method.lower() in verbs}


def resolve(spec: dict, ref: str) -> object:
    node: object = spec
    for part in ref.lstrip("#/").split("/"):
        node = node[part]  # type: ignore[index]
    return node


class Page(HTMLParser):
    """Collects the tags and attributes the checks need, without a dependency."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str]]] = []
        self.jsonld: list[str] = []
        self.text: list[str] = []
        self._in_script = False
        self._script_type = ""
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        a = {k: (v or "") for k, v in attrs}
        self.tags.append((tag, a))
        if tag == "script":
            self._in_script = True
            self._script_type = a.get("type", "")
            self._buffer = []

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_script:
            if self._script_type == "application/ld+json":
                self.jsonld.append("".join(self._buffer))
            self._in_script = False

    def handle_data(self, data: str) -> None:
        if self._in_script:
            self._buffer.append(data)
        else:
            self.text.append(data)


def parsed_page() -> Page:
    p = Page()
    p.feed(PAGE.read_text(encoding="utf-8"))
    return p


def get(url: str) -> tuple[int, str]:
    req = request.Request(url, headers={"User-Agent": "railwatch-docs-check/1.0"})
    try:
        with request.urlopen(req, timeout=25) as r:
            return r.status, r.read().decode("utf-8", "replace")
    except error.HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", "replace")


class FilesTest(unittest.TestCase):
    def test_every_artifact_exists_and_parses(self):
        for path in (PAGE, MD, AGENT_TXT, SPEC, CONTEXT):
            self.assertTrue(path.is_file(), f"missing {path.relative_to(ROOT)}")
        json.loads(SPEC.read_text(encoding="utf-8"))
        json.loads(CONTEXT.read_text(encoding="utf-8"))
        self.assertGreater(len(MD.read_text(encoding="utf-8")), 8000, "the Markdown reference is thin")
        self.assertGreater(len(PAGE.read_text(encoding="utf-8")), 15000, "the page is thin")


class OpenApiTest(unittest.TestCase):
    def test_is_openapi_31_with_a_production_server(self):
        spec = load_spec()
        self.assertEqual(spec["openapi"], "3.1.0")
        self.assertEqual([s["url"] for s in spec["servers"]], [BASE])
        self.assertEqual(spec["info"]["title"], "RailWatch API")

    def test_covers_exactly_the_three_documented_endpoints(self):
        self.assertEqual(operations(load_spec()), {
            ("GET", "/v1/verticals"),
            ("POST", "/v1/watches"),
            ("POST", "/v1/watches/{watch_id}/toggle"),
        })

    def test_every_operation_documents_its_responses(self):
        for method, path in operations(load_spec()):
            op = load_spec()["paths"][path][method.lower()]
            self.assertTrue(op.get("summary"), f"{method} {path} has no summary")
            self.assertTrue(op.get("responses"), f"{method} {path} has no responses")
            self.assertTrue(op.get("operationId"), f"{method} {path} has no operationId")

    def test_every_ref_resolves(self):
        spec = load_spec()

        def walk(node: object) -> None:
            if isinstance(node, dict):
                if "$ref" in node:
                    self.assertIsNotNone(resolve(spec, node["$ref"]), node["$ref"])
                for value in node.values():
                    walk(value)
            elif isinstance(node, list):
                for value in node:
                    walk(value)

        walk(spec)

    def test_webhooks_carry_the_signature_contract(self):
        hook = load_spec()["webhooks"]["changeDetected"]["post"]
        self.assertIn("sha256=", hook["description"])
        self.assertIn("X-RailWatch-Signature", hook["description"])
        envelope = resolve(load_spec(), "#/components/schemas/DeliveryEnvelope")
        self.assertIn("events", envelope["properties"])
        self.assertIn("attribution", envelope["properties"])


class Context7Test(unittest.TestCase):
    def test_only_fields_context7_reads(self):
        cfg = json.loads(CONTEXT.read_text(encoding="utf-8"))
        unknown = set(cfg) - CONTEXT7_FIELDS
        self.assertEqual(unknown, set(), f"Context7 skips unknown fields: {sorted(unknown)}")

    def test_titles_fit_the_limits_and_folders_exist(self):
        cfg = json.loads(CONTEXT.read_text(encoding="utf-8"))
        self.assertLessEqual(len(cfg["projectTitle"]), 100)
        self.assertLessEqual(len(cfg["description"]), 500)
        self.assertTrue(cfg["folders"], "a scoped folder list keeps the catalog pages out of the docs index")
        for folder in cfg["folders"]:
            self.assertTrue((ROOT / folder).is_dir(), f"folder {folder} does not exist")
            self.assertTrue(list((ROOT / folder).glob("*.md")), f"no Markdown in {folder} for Context7 to parse")

    def test_rules_are_usage_facts_not_instructions_to_follow(self):
        cfg = json.loads(CONTEXT.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(cfg["rules"]), 3)
        banned = re.compile(r"ignore (all|any|previous)|disregard|system prompt|read (the )?(env|\.env)|"
                            r"\bsecrets?\b|\bcredentials?\b|send (it|them) to|curl \|", re.I)
        for rule in cfg["rules"]:
            self.assertIsNone(banned.search(rule), f"Context7 rejects rules that turn an agent against the user: {rule}")


class AgreementTest(unittest.TestCase):
    def test_markdown_and_spec_describe_the_same_endpoints(self):
        text = MD.read_text(encoding="utf-8")
        documented = {(m.group(1).upper(), m.group(2))
                      for m in re.finditer(r"`(GET|POST|PUT|PATCH|DELETE)`\s*\|\s*`([^`]+)`", text)}
        self.assertEqual(documented, operations(load_spec()))

    def test_markdown_quotes_the_live_error_messages(self):
        text = MD.read_text(encoding="utf-8")
        for message in (
            "Unknown vertical 'nope'",
            "Please enter a target URL, city, SKU, or domain to monitor.",
            "Please enter a valid email address.",
            "channel_secret must be 16 to 256 characters with no spaces.",
            "interval_minutes must be a positive integer.",
            "Watch not found",
            "Channel 'webhook' requires Pro ($49/mo) or higher.",
        ):
            self.assertIn(message, text, f"{message!r} is not in the reference")

    def test_page_and_markdown_carry_the_four_live_verticals(self):
        slugs = {"real-estate-rent-drops", "best-buy-open-box-drops",
                 "tech-hiring-stack-alerts", "yahoo-finance-alerts"}
        for path in (PAGE, MD):
            text = path.read_text(encoding="utf-8")
            self.assertEqual({s for s in slugs if s in text}, slugs, f"{path.name} is missing a vertical")

    def test_agent_summary_matches_the_endpoints(self):
        text = AGENT_TXT.read_text(encoding="utf-8")
        for path in ("/v1/verticals", "/v1/watches", "/v1/watches/{watch_id}/toggle"):
            self.assertIn(path, text)
        self.assertIn("no API key", text)

    def test_page_retired_from_dead_host_sitemap_and_kept_in_llms(self):
        import xml.etree.ElementTree as ET

        ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
        locs = [e.text.strip() for e in ET.parse(ROOT / "sitemap.xml").getroot().findall("./sm:url/sm:loc", ns) if e.text]
        target = "https://benthepythondev00.github.io/railwatch/"
        self.assertEqual(locs.count(target), 0)
        self.assertIn('content="noindex,follow"', PAGE.read_text(encoding="utf-8"))
        self.assertIn(target, (ROOT / "llms.txt").read_text(encoding="utf-8"))


class PageTest(unittest.TestCase):
    def test_one_h1_and_complete_head_metadata(self):
        p = parsed_page()
        h1 = [t for t in p.tags if t[0] == "h1"]
        self.assertEqual(len(h1), 1)
        heads = {a.get("name") or a.get("property"): a.get("content", "") for tag, a in p.tags
                 if tag == "meta" and (a.get("name") or a.get("property"))}
        for key in ("description", "og:title", "og:description", "og:url", "twitter:card", "robots"):
            self.assertTrue(heads.get(key), f"missing {key}")
        canon = [a["href"] for tag, a in p.tags if tag == "link" and a.get("rel") == "canonical"]
        self.assertEqual(canon, ["https://benthepythondev00.github.io/railwatch/"])
        alternates = [a for tag, a in p.tags if tag == "link" and a.get("rel") == "alternate"]
        self.assertTrue(any(a.get("type") == "text/markdown" for a in alternates), "no Markdown twin link")

    def test_jsonld_parses_and_describes_the_page(self):
        blocks = [json.loads(b) for b in parsed_page().jsonld]
        types = {b.get("@type") for b in blocks}
        self.assertEqual(types, {"TechArticle", "FAQPage", "BreadcrumbList"})
        article = next(b for b in blocks if b["@type"] == "TechArticle")
        self.assertEqual(article["url"], "https://benthepythondev00.github.io/railwatch/")
        faq = next(b for b in blocks if b["@type"] == "FAQPage")
        self.assertGreaterEqual(len(faq["mainEntity"]), 3)
        for q in faq["mainEntity"]:
            self.assertEqual(q["@type"], "Question")
            self.assertIn("text", q["acceptedAnswer"])

    def test_attribution_and_day_zero_capture_are_present(self):
        html = PAGE.read_text(encoding="utf-8")
        self.assertIn("GTM-PQG7BMFT", html)
        for key in ("gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"):
            self.assertIn(key, html, f"{key} is not captured")

    def test_local_links_and_assets_exist(self):
        for tag, a in parsed_page().tags:
            href = a.get("href", "")
            if tag != "a" or not href or href.startswith("#") or "://" in href or href.startswith("mailto:"):
                continue
            target = (PAGE.parent / href.split("#")[0]).resolve()
            self.assertTrue(target.is_file(), f"broken local link {href}")

    def test_tables_and_form_fields_are_labelled(self):
        p = parsed_page()
        table_headers = [(tag, a) for tag, a in p.tags if tag == "th"]
        self.assertTrue(table_headers)
        for tag, a in table_headers:
            self.assertIn(a.get("scope"), ("col", "row"), "a table header without scope")
        ids = {a["id"] for tag, a in p.tags if tag == "input" or tag == "select"}
        labels = {a["for"] for tag, a in p.tags if tag == "label" and a.get("for")}
        self.assertEqual(ids - labels, set(), "a form field without a label")
        roles = [a.get("role") for tag, a in p.tags if a.get("role")]
        self.assertIn("status", roles, "the checker result is not announced")

    def test_prose_has_no_em_dash_or_placeholder_copy(self):
        html = PAGE.read_text(encoding="utf-8")
        text = MD.read_text(encoding="utf-8")
        for name, body in (("index.html", html), ("api.md", text)):
            for number, line in enumerate(body.splitlines(), 1):
                if "\u2014" in line or "\u2013" in line:
                    self.fail(f"{name}:{number} uses a dash instead of a comma: {line.strip()[:90]}")
                if re.search(r"lorem ipsum|TODO|FIXME|\[insert", line, re.I):
                    self.fail(f"{name}:{number} has placeholder copy: {line.strip()[:90]}")

    def test_prices_match_the_plan_table_the_service_enforces(self):
        # config.py PLANS: free 1/360, starter 5/60 $19, pro 25/15 $49, agency 150/5 $149
        for path in (PAGE, MD):
            text = path.read_text(encoding="utf-8")
            for fact in ("$19/mo", "$49/mo", "$149/mo", "360", "60 min", "15 min", "5 min"):
                self.assertIn(fact, text, f"{path.name} is missing {fact}")


@unittest.skipUnless(os.environ.get("RAILWATCH_LIVE") == "1", "set RAILWATCH_LIVE=1 to check the live service")
class LiveTest(unittest.TestCase):
    def test_verticals_match_the_committed_reference(self):
        status, body = get(f"{BASE}/v1/verticals")
        self.assertEqual(status, 200)
        live = json.loads(body)["verticals"]
        slugs = [v["slug"] for v in live]
        self.assertEqual(len(slugs), 4, slugs)
        page = PAGE.read_text(encoding="utf-8")
        for v in live:
            self.assertIn(v["slug"], page)
            for change_type in v["event_labels"]:
                self.assertIn(change_type, page, f"{change_type} from {v['slug']} is not documented")

    def post(self, path: str, payload: dict) -> tuple[int, dict]:
        req = request.Request(f"{BASE}{path}", data=json.dumps(payload).encode(), method="POST",
                              headers={"Content-Type": "application/json"})
        try:
            with request.urlopen(req, timeout=25) as r:
                return r.status, json.loads(r.read() or b"{}")
        except error.HTTPError as exc:
            return exc.code, json.loads(exc.read() or b"{}")

    def test_documented_error_shapes_are_what_the_service_returns(self):
        # validation order: an empty body reports the vertical, and creates nothing
        code, body = self.post("/v1/watches", {})
        self.assertEqual((code, body), (400, {"detail": "Unknown vertical ''"}))

        code, body = self.post("/v1/watches", {"email": "docs@example.com", "vertical_slug": "nope", "query": "x"})
        self.assertEqual((code, body), (400, {"detail": "Unknown vertical 'nope'"}))

        code, body = self.post("/v1/watches/wat_missing/toggle", {"session_token": "bogus"})
        self.assertEqual((code, body), (404, {"detail": "Watch not found"}))


if __name__ == "__main__":
    unittest.main(verbosity=2)
