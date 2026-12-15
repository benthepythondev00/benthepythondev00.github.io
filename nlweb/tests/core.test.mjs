import assert from "node:assert/strict";
import test from "node:test";

import { CATALOG } from "../functions/catalog.mjs";
import { ATTRIBUTION_QUERY, handleAsk, handleMcp, searchPacks, toSchemaPack } from "../functions/core.mjs";
import askHandler from "../functions/ask.mjs";
import mcpHandler from "../functions/mcp.mjs";

const ORIGIN = "https://factory-bundles-nlweb.netlify.app";

function askPost(body) {
  return askHandler(new Request(`${ORIGIN}/ask`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: typeof body === "string" ? body : JSON.stringify(body)
  }));
}

function mcpPost(body) {
  return mcpHandler(new Request(`${ORIGIN}/mcp`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: typeof body === "string" ? body : JSON.stringify(body)
  }));
}

test("catalog contains 13 attributed Gumroad packs and no GitHub Pages host", () => {
  assert.equal(CATALOG.count, 13);
  assert.equal(CATALOG.packs.length, 13);
  assert.equal(CATALOG.origin, ORIGIN);
  const slugs = new Set();
  for (const pack of CATALOG.packs) {
    assert.ok(!slugs.has(pack.slug), `duplicate slug ${pack.slug}`);
    slugs.add(pack.slug);
    assert.ok(pack.price_usd >= 49 && pack.price_usd <= 139, pack.name);
    assert.ok(pack.checkout_url.startsWith("https://benthepythondev.gumroad.com/l/"), pack.checkout_url);
    assert.ok(pack.checkout_url.includes(ATTRIBUTION_QUERY), pack.checkout_url);
    assert.ok(!JSON.stringify(pack).includes("benthepythondev00.github.io"), pack.name);
    assert.ok(pack.buyer_guide_url.startsWith("https://listingrail.com/packs/"), pack.buyer_guide_url);
  }
});

test("searchPacks matches natural language and honors budget filters", () => {
  const freight = searchPacks(CATALOG, { text: "freight broker carrier onboarding under $100" });
  assert.equal(freight.items[0].slug, "fmcsa-freight-broker-intake-pack");
  assert.ok(freight.items.every((p) => p.price_usd <= 100));

  const cheap = searchPacks(CATALOG, { text: "cheapest pack" });
  assert.equal(cheap.items[0].price_usd, 49);
  assert.equal(cheap.items[0].slug, "agency-client-kpi-alerting");

  const cheapEcom = searchPacks(CATALOG, { text: "cheapest ecommerce pack" });
  assert.equal(cheapEcom.items[0].slug, "ecommerce-competitor-pricing-sku-audit");

  const ecom = searchPacks(CATALOG, { text: "Shopify SKU pricing audit" });
  assert.equal(ecom.items[0].slug, "ecommerce-competitor-pricing-sku-audit");

  const capped = searchPacks(CATALOG, { text: "pack", maxPrice: 60, limit: 13 });
  assert.ok(capped.items.length > 0);
  assert.ok(capped.items.every((p) => p.price_usd <= 60));

  const none = searchPacks(CATALOG, { text: "quantum banana telemetry" });
  assert.equal(none.items.length, 0);
});

test("toSchemaPack produces Schema.org SoftwareApplication with offers and actions", () => {
  const pack = CATALOG.packs.find((p) => p.slug === "casa-it-ops");
  const schema = toSchemaPack(pack, CATALOG, ORIGIN);
  assert.equal(schema["@context"], "https://schema.org");
  assert.equal(schema["@type"], "SoftwareApplication");
  assert.equal(schema.offers["@type"], "Offer");
  assert.equal(schema.offers.price, "99");
  assert.equal(schema.offers.priceCurrency, "USD");
  assert.ok(schema.offers.url.includes("utm_source=nlweb"));
  assert.equal(schema.grounding.source, "https://listingrail.com/packs/casa-it-ops/");
  assert.ok(schema.actions.some((a) => a.name === "buy_pack" && a.protocol === "HTTP"));
  const detail = toSchemaPack(pack, CATALOG, ORIGIN, { detail: true });
  assert.equal(detail.subjectOf["@type"], "FAQPage");
  assert.ok(detail.subjectOf.mainEntity.length >= 3);
  assert.ok(detail.additionalProperty.some((p) => p.name === "workflow_nodes" && p.value === pack.workflow_nodes));
});

test("POST /ask returns NLWeb answer JSON with summary and typed results", async () => {
  const res = await askPost({ query: { text: "freight broker carrier onboarding under $100" } });
  assert.equal(res.status, 200);
  assert.match(res.headers.get("content-type"), /application\/json/);
  const body = await res.json();
  assert.equal(body._meta.response_type, "answer");
  assert.equal(body._meta.version, "0.55");
  assert.equal(body._meta.response_format, "conversational_search");
  assert.equal(body.results[0]["@type"], "SearchSummary");
  assert.ok(body.results[0].text.includes("Found 1 pack"));
  const items = body.results.filter((r) => r["@type"] === "SoftwareApplication");
  assert.equal(items.length, 1);
  assert.equal(items[0].identifier, "fmcsa-freight-broker-intake-pack");
  assert.notEqual(items[0]["@type"], "Product");
});

test("POST /ask supports mode list, chatgpt_app format, and SSE streaming", async () => {
  const listOnly = await (await askPost({ query: { text: "Casa.it" }, prefer: { mode: "list" } })).json();
  assert.ok(listOnly.results.every((r) => r["@type"] !== "SearchSummary"));

  const chatgpt = await (await askPost({ query: { text: "construction bid tracking" }, prefer: { response_format: "chatgpt_app" } })).json();
  assert.equal(chatgpt._meta.response_format, "chatgpt_app");
  assert.equal(chatgpt.content[0].type, "text");
  assert.equal(chatgpt.structuredData[0]["@type"], "SoftwareApplication");

  const stream = await askPost({ query: { text: "grant pipeline" }, prefer: { streaming: true } });
  assert.equal(stream.status, 200);
  assert.match(stream.headers.get("content-type"), /text\/event-stream/);
  const text = await stream.text();
  assert.ok(text.includes("event: start"));
  assert.ok(text.includes("event: result"));
  assert.ok(text.includes("event: complete"));
});

test("POST /ask handles elicitation, no results, and invalid requests", async () => {
  const vague = await (await askPost({ query: { text: "I need a pack" } })).json();
  assert.equal(vague._meta.response_type, "elicitation");
  assert.ok(vague.elicitation.questions.length >= 2);

  const noResults = await (await askPost({ query: { text: "quantum banana telemetry" } })).json();
  assert.equal(noResults._meta.response_type, "failure");
  assert.equal(noResults.error.code, "NO_RESULTS");

  const missing = await askPost({});
  assert.equal(missing.status, 400);
  assert.equal((await missing.json()).error.code, "INVALID_QUERY");

  const badFormat = await askPost({ query: { text: "casa" }, prefer: { response_format: "pdf" } });
  assert.equal(badFormat.status, 400);
  assert.equal((await badFormat.json()).error.code, "UNSUPPORTED_FORMAT");

  const badMode = await askPost({ query: { text: "casa" }, prefer: { mode: "telepathy" } });
  assert.equal(badMode.status, 400);
  assert.equal((await badMode.json()).error.code, "UNSUPPORTED_MODE");

  const malformed = await askPost("{not json");
  assert.equal(malformed.status, 400);
  assert.equal((await malformed.json()).error.code, "INVALID_QUERY");
});

test("GET /ask and GET /mcp answer 405 with Allow POST and OPTIONS answers 204", async () => {
  const askGet = await askHandler(new Request(`${ORIGIN}/ask`));
  assert.equal(askGet.status, 405);
  assert.match(askGet.headers.get("allow"), /POST/);
  const askOptions = await askHandler(new Request(`${ORIGIN}/ask`, { method: "OPTIONS" }));
  assert.equal(askOptions.status, 204);

  const mcpGet = await mcpHandler(new Request(`${ORIGIN}/mcp`));
  assert.equal(mcpGet.status, 405);
  assert.match(mcpGet.headers.get("allow"), /POST/);
  const mcpOptions = await mcpHandler(new Request(`${ORIGIN}/mcp`, { method: "OPTIONS" }));
  assert.equal(mcpOptions.status, 204);
});

test("MCP initialize, tools/list, and notifications behave per Streamable HTTP JSON-RPC", async () => {
  const init = await mcpPost({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-03-26", capabilities: {}, clientInfo: { name: "test", version: "1" } } });
  assert.equal(init.status, 200);
  const initBody = await init.json();
  assert.equal(initBody.result.protocolVersion, "2025-03-26");
  assert.equal(initBody.result.serverInfo.name, "factory-bundles-schema-mcp");
  assert.ok(initBody.result.capabilities.tools);

  const tools = await (await mcpPost({ jsonrpc: "2.0", id: 2, method: "tools/list" })).json();
  const names = tools.result.tools.map((t) => t.name);
  assert.deepEqual(names, ["search_packs", "get_pack", "list_packs", "recommend_pack"]);
  for (const tool of tools.result.tools) {
    assert.equal(tool.annotations.readOnlyHint, true);
    assert.equal(tool.inputSchema.type, "object");
  }

  const note = await mcpPost({ jsonrpc: "2.0", method: "notifications/initialized" });
  assert.equal(note.status, 202);
  assert.equal(await note.text(), "");

  const ping = await (await mcpPost({ jsonrpc: "2.0", id: 3, method: "ping" })).json();
  assert.deepEqual(ping.result, {});
});

test("MCP tools return typed Schema.org structuredContent", async () => {
  const search = await (await mcpPost({
    jsonrpc: "2.0", id: 4, method: "tools/call",
    params: { name: "search_packs", arguments: { query: "construction bid tracking", limit: 3 } }
  })).json();
  assert.equal(search.result.isError, false);
  assert.equal(search.result.structuredContent["@type"], "ItemList");
  assert.equal(search.result.structuredContent.itemListElement[0].item["@type"], "SoftwareApplication");
  assert.equal(search.result.structuredContent.itemListElement[0].item.identifier, "construction-takeoff-bid-tracking");
  assert.ok(search.result.content[0].text.includes("ItemList"));

  const detail = await (await mcpPost({
    jsonrpc: "2.0", id: 5, method: "tools/call",
    params: { name: "get_pack", arguments: { slug: "casa-it-ops" } }
  })).json();
  assert.equal(detail.result.structuredContent["@type"], "SoftwareApplication");
  assert.equal(detail.result.structuredContent.offers.price, "99");
  assert.ok(detail.result.structuredContent.additionalProperty.length > 3);

  const missing = await (await mcpPost({
    jsonrpc: "2.0", id: 6, method: "tools/call",
    params: { name: "get_pack", arguments: { slug: "not-a-real-pack" } }
  })).json();
  assert.equal(missing.result.isError, true);

  const all = await (await mcpPost({
    jsonrpc: "2.0", id: 7, method: "tools/call",
    params: { name: "list_packs", arguments: {} }
  })).json();
  assert.equal(all.result.structuredContent.numberOfItems, 13);
  const prices = all.result.structuredContent.itemListElement.map((li) => Number(li.item.offers.price));
  assert.deepEqual(prices, [...prices].sort((a, b) => a - b));

  const rec = await (await mcpPost({
    jsonrpc: "2.0", id: 8, method: "tools/call",
    params: { name: "recommend_pack", arguments: { goal: "track ecommerce competitor prices", budget_usd: 70 } }
  })).json();
  assert.equal(rec.result.isError, false);
  assert.ok(rec.result.structuredContent.numberOfItems >= 1);
  assert.ok(rec.result.structuredContent.itemListElement.every((li) => Number(li.item.offers.price) <= 70));
  assert.ok(rec.result.structuredContent.description.includes("Matched terms"));
});

test("MCP resources, errors, and malformed JSON", async () => {
  const list = await (await mcpPost({ jsonrpc: "2.0", id: 9, method: "resources/list" })).json();
  const uris = list.result.resources.map((r) => r.uri);
  assert.deepEqual(uris, ["factory-bundles://catalog", "factory-bundles://llms.txt"]);

  const read = await (await mcpPost({ jsonrpc: "2.0", id: 10, method: "resources/read", params: { uri: "factory-bundles://catalog" } })).json();
  assert.equal(JSON.parse(read.result.contents[0].text)["@type"], "ItemList");

  const llms = await (await mcpPost({ jsonrpc: "2.0", id: 11, method: "resources/read", params: { uri: "factory-bundles://llms.txt" } })).json();
  assert.ok(llms.result.contents[0].text.includes("curl -s https://factory-bundles-nlweb.netlify.app/ask"));

  const unknown = await (await mcpPost({ jsonrpc: "2.0", id: 12, method: "does/not/exist" })).json();
  assert.equal(unknown.error.code, -32601);

  const badTool = await (await mcpPost({ jsonrpc: "2.0", id: 13, method: "tools/call", params: { name: "nope" } })).json();
  assert.equal(badTool.error.code, -32602);

  const parse = await mcpPost("{not json");
  assert.equal(parse.status, 400);
  assert.equal((await parse.json()).error.code, -32700);

  const unknownResource = await (await mcpPost({ jsonrpc: "2.0", id: 14, method: "resources/read", params: { uri: "factory-bundles://nope" } })).json();
  assert.equal(unknownResource.error.code, -32602);
});
