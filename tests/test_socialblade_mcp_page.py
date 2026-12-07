"""The SocialBlade MCP page is the backlink a directory asks for (punkpeye/awesome-remote-mcp-servers PR
#6873) and the landing it links to, so the checks are about the contract the page claims: the live tool
names, the endpoint, valid JSON-LD, and one working link per place the server is listed."""
import json
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGE = ROOT / "socialblade-mcp.html"
GLAMA = "https://glama.ai/mcp/connectors/io.github.benthepythondev00/socialblade-creator-stats"
MCPIZE = "https://mcpize.com/mcp/socialblade-creator-stats"
ENDPOINT = "https://socialblade-creator-stats.mcpize.run"
TOOLS = ["get_creator_stats", "get_top_creators", "get_twitch_channels", "get_bluesky", "get_instagram_videos"]


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hrefs, self.external = [], []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag != "a" or not a.get("href"):
            return
        self.hrefs.append(a["href"])
        if a["href"].startswith("http") and not a["href"].startswith("https://benthepythondev00.github.io"):
            self.external.append(a)


class SocialBladeMcpPageTest(unittest.TestCase):
    def setUp(self):
        self.html = PAGE.read_text(encoding="utf-8")
        self.links = Links()
        self.links.feed(self.html)

    def test_page_and_its_links_exist(self):
        self.assertTrue(PAGE.is_file())
        for href in (GLAMA, MCPIZE, "https://github.com/punkpeye/awesome-remote-mcp-servers/pull/6873"):
            self.assertIn(href, self.links.hrefs, href)
        self.assertIn(ENDPOINT, self.html)
        for local in ("./index.html", "./index.html#mcp", "./favicon.ico"):
            self.assertTrue((ROOT / local.split("#")[0].removeprefix("./")).is_file(), local)

    def test_jsonld_is_valid_and_names_the_server(self):
        blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', self.html, re.S)
        self.assertEqual(len(blocks), 1)
        data = json.loads(blocks[0])
        types = [n.get("@type") for n in data["@graph"]]
        self.assertEqual(types, ["SoftwareApplication", "FAQPage"])
        app = data["@graph"][0]
        self.assertEqual(app["applicationCategory"], "DeveloperApplication")
        self.assertEqual([o["price"] for o in app["offers"]], ["0", "9", "29"])
        self.assertIn(GLAMA, app["sameAs"])
        self.assertGreaterEqual(len(data["@graph"][1]["mainEntity"]), 6)

    def test_page_states_the_live_contract(self):
        for tool in TOOLS:
            self.assertIn(tool, self.html)
        self.assertIn(ENDPOINT, self.html)
        self.assertIn("readOnlyHint", self.html)
        self.assertIn('claude mcp add --transport http --scope user socialblade-creator-stats', self.html)
        self.assertRegex(self.html, r"<title>[^<]{20,70}</title>")
        self.assertRegex(self.html, r'<meta name="description" content="[^"]{80,180}"')
        self.assertEqual(self.html.count("<h1>"), 1)
        self.assertIn('href="#main"', self.html)  # skip link before the content

    def test_off_site_links_open_safely(self):
        self.assertGreater(len(self.links.external), 5)
        for a in self.links.external:
            self.assertEqual(a.get("target"), "_blank", a["href"])
            self.assertIn("noopener", a.get("rel", ""), a["href"])

    def test_home_hub_and_llms_point_at_the_page(self):
        self.assertIn('href="./socialblade-mcp.html"', (ROOT / "index.html").read_text(encoding="utf-8"))
        self.assertIn("https://benthepythondev00.github.io/socialblade-mcp.html",
                      (ROOT / "llms.txt").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
