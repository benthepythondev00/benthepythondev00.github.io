// Shared NLWeb (v0.55) and Schema.org MCP logic for the Factory Bundles catalog.
// Pure functions only: no Node APIs, no network, no third-party dependencies.

export const NLWEB_VERSION = "0.55";
export const MCP_PROTOCOL_VERSIONS = ["2025-03-26", "2025-06-18", "2024-11-05"];
export const MCP_LATEST_PROTOCOL = "2025-03-26";
export const SERVER_NAME = "factory-bundles-schema-mcp";
export const SERVER_TITLE = "Factory Bundles B2B Ops Packs MCP Server";
export const SERVER_VERSION = "1.0.0";
export const ATTRIBUTION_QUERY = "utm_source=nlweb&utm_medium=agent_discovery&utm_campaign=factory_bundles";
export const STORE_ORIGIN = "https://benthepythondev.gumroad.com";

const STOPWORDS = new Set([
  "a", "about", "all", "an", "and", "any", "are", "as", "at", "be", "been", "best", "business",
  "businesses", "buy", "by", "can", "compare", "comparison", "could", "dive", "do", "does",
  "dollar", "dollars", "for", "from", "get", "good", "have", "help", "how", "i", "in", "is",
  "it", "its", "kit", "kits", "list", "looking", "me", "more", "most", "much", "my", "need",
  "no", "not", "of", "on", "one", "option", "options", "or", "pack", "packs", "please",
  "product", "products", "recommend", "recommendation", "recommendations", "show", "solution",
  "solutions", "someone", "suitable", "team", "teams", "tell", "that", "the", "there", "this",
  "to", "top", "two", "up", "use", "using", "usd", "versus", "vs", "want", "wants", "what",
  "which", "who", "will", "with", "would", "you", "your", "three",
  "above", "below", "budget", "max", "maximum", "minimum", "over", "under"
]);

const PRICE_SORT_WORDS = new Set(["cheap", "cheapest", "affordable", "lowest"]);

const SYNONYMS = {
  affordable: ["cheap"],
  car: ["cars", "vehicle", "automotive", "dealership"],
  cars: ["cars", "vehicle", "automotive", "dealership"],
  cheap: ["cheap"],
  cheapest: ["cheap"],
  contractor: ["construction", "takeoff", "estimator"],
  contractors: ["construction", "takeoff", "estimator"],
  crm: ["enrichment", "revops"],
  dealership: ["cars", "vehicle", "automotive"],
  enrichment: ["enrichment", "revops"],
  grant: ["grant", "federal", "sled"],
  grants: ["grant", "federal", "sled"],
  hiring: ["recruiting", "remote", "jobs"],
  influencer: ["creator", "ugc", "sponsorship"],
  italian: ["casa", "italy"],
  italy: ["casa", "italy"],
  job: ["jobs", "remote", "recruiting"],
  jobs: ["jobs", "remote", "recruiting"],
  logistics: ["freight", "fmcsa", "carrier"],
  lowest: ["cheap"],
  nonprofit: ["grant", "nonprofit"],
  ppc: ["paid", "search", "google"],
  property: ["casa", "real", "estate"],
  recruiting: ["recruiting", "ats", "sourcing"],
  seo: ["paid", "search", "google"],
  shipping: ["freight", "carrier", "fmcsa"],
  shopify: ["shopify", "ecommerce", "sku"],
  sponsorship: ["sponsorship", "creator", "ugc"],
  store: ["ecommerce", "shopify"],
  trucking: ["freight", "fmcsa", "carrier"],
  ugc: ["ugc", "creator", "sponsorship"]
};

const ALLOWED_FORMATS = new Set(["conversational_search", "chatgpt_app"]);
const ALLOWED_ITEM_TYPES = new Set([
  "softwareapplication", "application", "businessapplication", "product", "pack", "digitaldocument", "offer"
]);

export function corsHeaders() {
  return {
    "Access-Control-Allow-Origin": "*",
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Accept",
    "Access-Control-Max-Age": "86400"
  };
}

export function jsonResponse(status, payload, extraHeaders = {}) {
  return {
    status,
    headers: { "Content-Type": "application/json; charset=utf-8", ...corsHeaders(), ...extraHeaders },
    body: JSON.stringify(payload)
  };
}

export function attributedCheckoutUrl(pack) {
  const base = String(pack.gumroad_url || pack.gumroadUrl || "");
  if (!base) return "";
  const sep = base.includes("?") ? "&" : "?";
  return `${base}${sep}${ATTRIBUTION_QUERY}`;
}

export function tokenize(text) {
  return String(text || "")
    .toLowerCase()
    .replace(/&/g, " and ")
    .replace(/[^a-z0-9.+\-]+/g, " ")
    .split(/\s+/)
    .map((t) => t.replace(/^[.\-+]+|[.\-+]+$/g, ""))
    .filter((t) => t.length >= 2 && !STOPWORDS.has(t) && !PRICE_SORT_WORDS.has(t) && !/^\d+$/.test(t));
}

function expandTokens(tokens) {
  const out = [];
  const seen = new Set();
  const push = (t) => {
    if (t && t.length >= 2 && !STOPWORDS.has(t) && !PRICE_SORT_WORDS.has(t) && !/^\d+$/.test(t) && !seen.has(t)) {
      seen.add(t);
      out.push(t);
    }
  };
  for (const token of tokens) {
    push(token);
    for (const syn of SYNONYMS[token] || []) push(syn);
  }
  return out;
}

function hasToken(haystack, token) {
  if (!token) return false;
  let at = haystack.indexOf(token);
  while (at !== -1) {
    const before = at === 0 ? "" : haystack[at - 1];
    const after = at + token.length >= haystack.length ? "" : haystack[at + token.length];
    const beforeOk = !/[a-z0-9]/.test(before);
    if (beforeOk && !/[a-z0-9]/.test(after)) return true;
    if (beforeOk && after === "s" && !/[a-z0-9]/.test(haystack[at + token.length + 1] || "")) return true;
    at = haystack.indexOf(token, at + 1);
  }
  return false;
}

function parsePriceConstraint(text) {
  const s = String(text || "").toLowerCase();
  let maxPrice = null;
  let minPrice = null;
  const between = s.match(/between\s*\$?\s*(\d+(?:\.\d+)?)\s*(?:and|to|-)\s*\$?\s*(\d+(?:\.\d+)?)/);
  if (between) {
    minPrice = Number(between[1]);
    maxPrice = Number(between[2]);
  }
  if (maxPrice === null) {
    const m = s.match(/(?:under|less than|below|max(?:imum)?|up to|budget(?:\s+of)?|within)\s*\$?\s*(\d+(?:\.\d+)?)/)
      || s.match(/\$?\s*(\d+(?:\.\d+)?)\s*(?:dollars?)?\s*(?:or less|max(?:imum)?|budget)/);
    if (m) maxPrice = Number(m[1]);
  }
  if (minPrice === null) {
    const m = s.match(/(?:over|above|more than|at least|from)\s*\$?\s*(\d+(?:\.\d+)?)/);
    if (m) minPrice = Number(m[1]);
  }
  if (/\bfree\b/.test(s) && maxPrice === null) maxPrice = 0;
  return { minPrice, maxPrice };
}

function numberOrNull(value) {
  if (value === undefined || value === null || value === "") return null;
  const n = Number(value);
  return Number.isFinite(n) && n >= 0 ? n : null;
}

function parseQuery(catalog, queryObj) {
  const q = queryObj && typeof queryObj === "object" ? queryObj : {};
  const text = typeof q.text === "string" ? q.text : "";
  const lower = text.toLowerCase();
  const priceFromText = parsePriceConstraint(text);
  const maxPrice = numberOrNull(q.maxPrice ?? q.max_price ?? q.max_price_usd) ?? priceFromText.maxPrice;
  let minPrice = numberOrNull(q.minPrice ?? q.min_price ?? q.min_price_usd) ?? priceFromText.minPrice;
  const priceFilter = q.price;
  if (typeof priceFilter === "number" && Number.isFinite(priceFilter)) {
    // A bare numeric price is treated as a maximum budget.
    if (maxPrice === null) maxPrice = priceFilter;
  } else if (typeof priceFilter === "string") {
    const p = parsePriceConstraint(priceFilter);
    if (p.maxPrice !== null && maxPrice === null) maxPrice = p.maxPrice;
    if (p.minPrice !== null && minPrice === null) minPrice = p.minPrice;
  } else if (priceFilter && typeof priceFilter === "object") {
    if (maxPrice === null) maxPrice = numberOrNull(priceFilter.max ?? priceFilter.maxPrice);
    if (minPrice === null) minPrice = numberOrNull(priceFilter.min ?? priceFilter.minPrice);
  }
  const category = typeof q.category === "string" ? q.category.trim().toLowerCase() : "";
  const team = typeof q.team === "string" ? q.team.trim().toLowerCase() : "";
  const itemType = typeof q.itemType === "string" ? q.itemType.trim().toLowerCase() : "";
  const limit = Math.max(1, Math.min(catalog.packs.length, Number.isFinite(Number(q.limit)) ? Math.trunc(Number(q.limit)) : 5));
  const wantsCheapest = /\b(cheapest|cheap|affordable|lowest price|lowest-priced)\b/.test(lower);
  const tokens = expandTokens(tokenize(text));
  return { text, tokens, minPrice, maxPrice, category, team, itemType, limit, wantsCheapest };
}

function packSearchIndex(pack) {
  return {
    name: `${pack.name} ${pack.short_name}`.toLowerCase(),
    category: `${pack.category}`.toLowerCase(),
    keywords: (pack.keywords || []).join(" ").toLowerCase(),
    team: `${pack.team}`.toLowerCase(),
    summary: `${pack.headline} ${pack.summary}`.toLowerCase(),
    body: [
      pack.buyer_problem,
      pack.workflow_summary,
      ...(pack.deliverables || []),
      ...(pack.tradeoffs || []),
      ...(pack.faqs || []).flatMap((f) => [f[0], f[1]]),
      pack.csv_filename,
      pack.workflow_filename,
      ...(pack.notion_views || [])
    ].join(" ").toLowerCase()
  };
}

function scorePack(pack, idx, tokens, fullText) {
  let score = 0;
  const matched = new Set();
  if (fullText && fullText.length >= 4) {
    if (hasToken(idx.name, fullText)) score += 12;
    else if (hasToken(idx.keywords, fullText) || hasToken(idx.summary, fullText)) score += 6;
  }
  for (const token of tokens) {
    let best = 0;
    if (hasToken(idx.name, token)) best = 8;
    else if (hasToken(idx.keywords, token)) best = 6;
    else if (hasToken(idx.category, token)) best = 5;
    else if (hasToken(idx.team, token)) best = 4;
    else if (hasToken(idx.summary, token)) best = 2.5;
    else if (hasToken(idx.body, token)) best = 1.5;
    if (best > 0) {
      score += best;
      matched.add(token);
    }
  }
  return { score, matched: [...matched] };
}

export function searchPacks(catalog, queryObj) {
  const parsed = parseQuery(catalog, queryObj);
  if (parsed.itemType && !ALLOWED_ITEM_TYPES.has(parsed.itemType)) {
    return { ...parsed, items: [], matches: [] };
  }
  const fullText = parsed.text.toLowerCase().replace(/[^a-z0-9 .+\-]+/g, " ").trim();
  const scored = [];
  for (const pack of catalog.packs) {
    if (parsed.maxPrice !== null && pack.price_usd > parsed.maxPrice) continue;
    if (parsed.minPrice !== null && pack.price_usd < parsed.minPrice) continue;
    if (parsed.category) {
      const hay = `${pack.category} ${pack.name} ${pack.keywords.join(" ")}`.toLowerCase();
      if (!hay.includes(parsed.category)) continue;
    }
    if (parsed.team) {
      const hay = `${pack.team} ${pack.name} ${pack.keywords.join(" ")}`.toLowerCase();
      if (!hay.includes(parsed.team)) continue;
    }
    const idx = packSearchIndex(pack);
    const { score, matched } = scorePack(pack, idx, parsed.tokens, fullText);
    scored.push({ pack, score, matched });
  }

  const hasTokens = parsed.tokens.length > 0;
  let matches = scored.filter((entry) => !hasTokens || entry.score > 0);
  if (parsed.wantsCheapest) {
    matches.sort((a, b) => a.pack.price_usd - b.pack.price_usd || a.pack.name.localeCompare(b.pack.name));
  } else {
    matches.sort((a, b) => b.score - a.score || a.pack.price_usd - b.pack.price_usd || a.pack.name.localeCompare(b.pack.name));
  }
  const limited = matches.slice(0, parsed.limit);
  return { ...parsed, items: limited.map((m) => m.pack), matches: limited, totalMatches: matches.length };
}

export function toSchemaPack(pack, catalog, origin, { detail = false } = {}) {
  const checkout = attributedCheckoutUrl(pack);
  const guide = `${catalog.hubUrl}${pack.slug}/`;
  const base = {
    "@context": "https://schema.org",
    "@type": "SoftwareApplication",
    identifier: pack.slug,
    name: pack.name,
    alternateName: pack.short_name,
    applicationCategory: "BusinessApplication",
    applicationSubCategory: pack.category,
    operatingSystem: "n8n, Notion, Google Sheets, Microsoft Excel",
    description: pack.summary,
    url: guide,
    downloadUrl: checkout,
    sameAs: [pack.gumroad_url],
    fileSize: pack.zip_size,
    keywords: (pack.keywords || []).join(", "),
    softwareRequirements: "n8n (Cloud or self-hosted) and a Notion workspace for the blueprint; buyers supply their own third-party API credentials.",
    audience: { "@type": "BusinessAudience", audienceType: pack.team },
    offers: {
      "@type": "Offer",
      price: String(pack.price_usd),
      priceCurrency: "USD",
      availability: "https://schema.org/InStock",
      url: checkout,
      seller: { "@type": "Organization", name: "Factory Bundles", url: catalog.storeUrl }
    },
    featureList: pack.deliverables,
    isPartOf: { "@type": "ItemList", name: catalog.name, url: catalog.hubUrl },
    grounding: {
      source: guide,
      verified: catalog.version,
      storefront: catalog.storeUrl,
      gumroadUrl: pack.gumroad_url
    },
    actions: [
      {
        "@context": "https://schema.org",
        "@type": "BuyAction",
        name: "buy_pack",
        description: `Buy ${pack.name} on Gumroad for $${pack.price_usd} one-time.`,
        protocol: "HTTP",
        method: "GET",
        endpoint: checkout
      },
      {
        "@context": "https://schema.org",
        "@type": "ViewAction",
        name: "read_buyer_guide",
        description: `Read the free sample preview and buyer guide for ${pack.name}.`,
        protocol: "HTTP",
        method: "GET",
        endpoint: guide
      }
    ]
  };
  if (!detail) return base;
  return {
    ...base,
    additionalProperty: [
      { "@type": "PropertyValue", name: "price_usd", value: pack.price_usd },
      { "@type": "PropertyValue", name: "zip_size", value: pack.zip_size },
      { "@type": "PropertyValue", name: "csv_rows", value: pack.csv_rows },
      { "@type": "PropertyValue", name: "csv_filename", value: pack.csv_filename },
      { "@type": "PropertyValue", name: "csv_headers", value: pack.csv_headers.join(", ") },
      { "@type": "PropertyValue", name: "workflow_filename", value: pack.workflow_filename },
      { "@type": "PropertyValue", name: "workflow_nodes", value: pack.workflow_nodes },
      { "@type": "PropertyValue", name: "notion_views", value: pack.notion_views.join("; ") },
      { "@type": "PropertyValue", name: "tradeoffs", value: pack.tradeoffs.join(" | ") }
    ],
    subjectOf: {
      "@type": "FAQPage",
      mainEntity: pack.faqs.map(([q, a]) => ({
        "@type": "Question",
        name: q,
        acceptedAnswer: { "@type": "Answer", text: a }
      }))
    },
    sameAs: [pack.gumroad_url, guide],
  };
}

function buildSummary(result, catalog) {
  const items = result.items;
  if (!items.length) {
    return "No Factory Bundles pack matched that request. The catalog has 13 one-time B2B ops packs from $49 to $139; ask about a team, workflow, or budget to narrow it.";
  }
  const top = items.slice(0, 3).map((p) => `${p.name} ($${p.price_usd} one-time, ${p.workflow_nodes}-node n8n workflow, ${p.csv_rows.toLocaleString("en-US")}-row ${p.csv_filename})`);
  const label = result.text ? ` for "${result.text.trim()}"` : "";
  const count = items.length === 1 ? "1 pack" : `${items.length} packs`;
  return `Found ${count}${label}: ${top.join("; ")}. Each pack is an instant Gumroad download with a 60-day money-back guarantee; checkout links below carry attribution to ${catalog.storeUrl}.`;
}

function metaBlock(format, extra = {}) {
  return {
    response_type: "answer",
    response_format: format,
    version: NLWEB_VERSION,
    ...extra
  };
}

export function handleAsk(catalog, body, requestOrigin = catalog.origin) {
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return jsonResponse(400, failure("INVALID_QUERY", "Request body must be a JSON object with a query.text string."));
  }
  const query = body.query;
  if (!query || typeof query !== "object" || typeof query.text !== "string" || !query.text.trim()) {
    return jsonResponse(400, failure("INVALID_QUERY", "query.text is required and must be a non-empty string."));
  }
  const prefer = body.prefer && typeof body.prefer === "object" ? body.prefer : {};
  const format = typeof prefer.response_format === "string" && prefer.response_format ? prefer.response_format : "conversational_search";
  if (format === "chatgpt_app") {
    // supported below
  } else if (!ALLOWED_FORMATS.has(format)) {
    return jsonResponse(400, failure("UNSUPPORTED_FORMAT", `Unsupported response_format "${format}". Supported values: conversational_search, chatgpt_app.`));
  }
  const mode = typeof prefer.mode === "string" ? prefer.mode.toLowerCase() : "";
  if (mode) {
    const requested = mode.split(",").map((m) => m.trim()).filter(Boolean);
    const unsupported = requested.filter((m) => !["list", "summarize"].includes(m));
    if (unsupported.length) {
      return jsonResponse(400, failure("UNSUPPORTED_MODE", `Unsupported mode "${unsupported[0]}". Supported values: list, summarize.`));
    }
  }
  const actionOrigin = String(requestOrigin || catalog.origin || "").replace(/\/+$/, "");
  const result = searchPacks(catalog, query);

  // A short generic request gets an elicitation instead of a wall of 13 results.
  if (result.tokens.length === 0 && result.maxPrice === null && result.minPrice === null && !result.category && !result.team) {
    const generic = /^(i\s+)?(need|want|show|find|recommend|looking for)?\s*(a\s+|some\s+)?(pack|packs|help|something|options?|tools?)?[.!?]*$/i.test(query.text.trim());
    if (generic) {
      const payload = {
        _meta: { response_type: "elicitation", version: NLWEB_VERSION },
        elicitation: {
          text: "Tell me the team or workflow you want to automate, and I will return the matching Factory Bundles ops packs from the 13-pack catalog.",
          questions: [
            {
              id: "category",
              text: "Which kind of ops work is this for?",
              type: "single_select",
              options: [...new Set(catalog.packs.map((p) => p.category))].sort()
            },
            {
              id: "budget",
              text: "What is your maximum one-time budget in USD?",
              type: "number",
              default: 139
            },
            {
              id: "team",
              text: "Who will run it?",
              type: "free_text"
            }
          ]
        }
      };
      return jsonResponse(200, payload);
    }
  }

  if (result.items.length === 0) {
    return jsonResponse(200, failure("NO_RESULTS", `No Factory Bundles pack matched "${query.text.trim()}". Ask about a team, workflow, category, or budget from $49 to $139.`));
  }

  const wantsSummary = !mode || mode.split(",").map((m) => m.trim()).includes("summarize");
  const schemaItems = result.items.map((p) => toSchemaPack(p, catalog, actionOrigin));
  const summaryText = buildSummary(result, catalog);

  if (format === "chatgpt_app") {
    const payload = {
      _meta: metaBlock("chatgpt_app"),
      content: [{ type: "text", text: summaryText }],
      structuredData: schemaItems
    };
    return jsonResponse(200, payload);
  }

  const results = [];
  if (wantsSummary) results.push({ "@type": "SearchSummary", text: summaryText });
  results.push(...schemaItems);
  const payload = { _meta: metaBlock("conversational_search"), results };

  if (prefer.streaming === true) {
    const events = [];
    events.push(`event: start\ndata: ${JSON.stringify({ _meta: { ...payload._meta, streaming: true } })}\n\n`);
    results.forEach((item, index) => {
      events.push(`event: result\ndata: ${JSON.stringify({ index, item })}\n\n`);
    });
    events.push(`event: complete\ndata: ${JSON.stringify({ _meta: payload._meta })}\n\n`);
    return {
      status: 200,
      headers: { "Content-Type": "text/event-stream; charset=utf-8", "Cache-Control": "no-cache", ...corsHeaders() },
      body: events.join("")
    };
  }
  return jsonResponse(200, payload);
}

export function failure(code, message) {
  return {
    _meta: { response_type: "failure", version: NLWEB_VERSION },
    error: { code, message }
  };
}

function toolDefinitions(catalog) {
  const slugs = catalog.packs.map((p) => p.slug);
  return [
    {
      name: "search_packs",
      title: "Search Factory Bundles ops packs",
      description: "Search the 13 one-time B2B ops packs by natural-language need, category, team, or USD budget. Returns Schema.org SoftwareApplication items with prices, deliverables, buyer-guide URLs, and attributed Gumroad checkout links.",
      inputSchema: {
        type: "object",
        properties: {
          query: { type: "string", description: "Natural-language need, for example: freight broker carrier onboarding or Shopify SKU pricing audit." },
          category: { type: "string", description: "Optional partial category filter, for example: RevOps & Data, Construction, Ecommerce." },
          team: { type: "string", description: "Optional partial team filter, for example: agencies, recruiting, freight." },
          max_price_usd: { type: "number", minimum: 0, description: "Optional maximum one-time price in USD." },
          min_price_usd: { type: "number", minimum: 0, description: "Optional minimum one-time price in USD." },
          limit: { type: "integer", minimum: 1, maximum: 13, default: 5, description: "Maximum number of packs to return." }
        },
        additionalProperties: false
      },
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false }
    },
    {
      name: "get_pack",
      title: "Get one Factory Bundles pack",
      description: "Return the complete Schema.org SoftwareApplication record for one pack, including offers, deliverables, sample CSV schema, n8n workflow details, FAQPage, tradeoffs, buyer guide, and attributed Gumroad checkout URL.",
      inputSchema: {
        type: "object",
        properties: {
          slug: { type: "string", enum: slugs, description: "Pack slug from search_packs or list_packs." }
        },
        required: ["slug"],
        additionalProperties: false
      },
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false }
    },
    {
      name: "list_packs",
      title: "List all Factory Bundles ops packs",
      description: "List all 13 live Factory Bundles B2B ops packs as a Schema.org ItemList ordered by price, including category, team, price, workflow node count, sample CSV size, and checkout URL.",
      inputSchema: { type: "object", properties: {}, additionalProperties: false },
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false }
    },
    {
      name: "recommend_pack",
      title: "Recommend a Factory Bundles pack",
      description: "Recommend up to three packs for a stated goal, optional budget in USD, and optional team. Returns a Schema.org ItemList plus a short reason naming the matched terms.",
      inputSchema: {
        type: "object",
        properties: {
          goal: { type: "string", description: "What the buyer wants to automate or track." },
          budget_usd: { type: "number", minimum: 0, description: "Optional maximum one-time budget in USD." },
          team: { type: "string", description: "Optional team or role." }
        },
        required: ["goal"],
        additionalProperties: false
      },
      annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false }
    }
  ];
}

function itemList(catalog, items, name, origin, extra = {}) {
  return {
    "@context": "https://schema.org",
    "@type": "ItemList",
    name,
    numberOfItems: items.length,
    itemListElement: items.map((p, i) => ({
      "@type": "ListItem",
      position: i + 1,
      item: toSchemaPack(p, catalog, origin)
    })),
    ...extra
  };
}

function mcpToolResult(structured, text) {
  return {
    content: [{ type: "text", text: text || JSON.stringify(structured, null, 2) }],
    structuredContent: structured,
    isError: false
  };
}

function mcpToolError(message) {
  return {
    content: [{ type: "text", text: message }],
    isError: true
  };
}

function callTool(catalog, name, args, origin) {
  const a = args && typeof args === "object" && !Array.isArray(args) ? args : {};
  if (name === "search_packs") {
    if (a.query !== undefined && typeof a.query !== "string") return { error: "query must be a string" };
    if (a.limit !== undefined && (!Number.isInteger(a.limit) || a.limit < 1 || a.limit > 13)) return { error: "limit must be an integer from 1 to 13" };
    const res = searchPacks(catalog, {
      text: a.query || "",
      category: a.category,
      team: a.team,
      maxPrice: a.max_price_usd,
      minPrice: a.min_price_usd,
      limit: a.limit ?? 5
    });
    const structured = itemList(catalog, res.items, "Matching Factory Bundles ops packs", origin, {
      query: a.query || null
    });
    return { result: mcpToolResult(structured) };
  }
  if (name === "get_pack") {
    if (typeof a.slug !== "string" || !a.slug.trim()) return { error: "slug is required" };
    const pack = catalog.packs.find((p) => p.slug === a.slug.trim());
    if (!pack) return { result: mcpToolError(`No pack with slug "${a.slug}". Use list_packs to see all 13 slugs.`) };
    const structured = toSchemaPack(pack, catalog, origin, { detail: true });
    return { result: mcpToolResult(structured) };
  }
  if (name === "list_packs") {
    const sorted = [...catalog.packs].sort((x, y) => x.price_usd - y.price_usd || x.name.localeCompare(y.name));
    const structured = itemList(catalog, sorted, "All Factory Bundles B2B ops packs", origin);
    return { result: mcpToolResult(structured) };
  }
  if (name === "recommend_pack") {
    if (typeof a.goal !== "string" || !a.goal.trim()) return { error: "goal is required" };
    if (a.budget_usd !== undefined && (typeof a.budget_usd !== "number" || !Number.isFinite(a.budget_usd) || a.budget_usd < 0)) return { error: "budget_usd must be a non-negative number" };
    const res = searchPacks(catalog, {
      text: a.goal,
      maxPrice: a.budget_usd,
      team: a.team,
      limit: 3
    });
    if (!res.items.length) {
      return { result: mcpToolError(`No pack matched "${a.goal}". The catalog has 13 one-time packs from $49 to $139; try a broader goal or a higher budget.`) };
    }
    const structured = itemList(catalog, res.items, "Recommended Factory Bundles ops packs", origin, {
      description: `Matched terms: ${[...new Set(res.matches.flatMap((m) => m.matched))].join(", ") || "budget and team filters"}.`,
      query: a.goal
    });
    return { result: mcpToolResult(structured) };
  }
  return { unknownTool: true };
}

export function handleMcp(catalog, body, requestOrigin = catalog.origin) {
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return jsonResponse(400, { jsonrpc: "2.0", id: null, error: { code: -32600, message: "Invalid Request" } });
  }
  const hasId = Object.prototype.hasOwnProperty.call(body, "id");
  const id = hasId ? body.id : null;
  const method = typeof body.method === "string" ? body.method : "";
  const params = body.params && typeof body.params === "object" ? body.params : {};
  const origin = String(requestOrigin || catalog.origin || "https://factory-bundles-nlweb.netlify.app").replace(/\/+$/, "");

  // JSON-RPC notifications get no response body.
  if (!hasId && (method === "notifications/initialized" || method === "notifications/cancelled")) {
    return { status: 202, headers: { ...corsHeaders() }, body: "" };
  }
  const ok = (result) => jsonResponse(200, { jsonrpc: "2.0", id, result });
  const err = (code, message, status = 200) => jsonResponse(status, { jsonrpc: "2.0", id, error: { code, message } });

  if (!method) return err(-32600, "Invalid Request: method is required", 400);

  if (method === "initialize") {
    const requested = typeof params.protocolVersion === "string" ? params.protocolVersion : "";
    const protocolVersion = MCP_PROTOCOL_VERSIONS.includes(requested) ? requested : MCP_LATEST_PROTOCOL;
    return ok({
      protocolVersion,
      capabilities: { tools: { listChanged: false }, resources: { subscribe: false, listChanged: false } },
      serverInfo: { name: SERVER_NAME, title: SERVER_TITLE, version: SERVER_VERSION },
      instructions: "Search, compare, and buy 13 one-time B2B ops packs from Factory Bundles. Read-only tools return Schema.org JSON with attributed Gumroad checkout links."
    });
  }
  if (method === "ping") return ok({});
  if (method === "tools/list") return ok({ tools: toolDefinitions(catalog) });
  if (method === "tools/call") {
    const name = typeof params.name === "string" ? params.name : "";
    if (!name) return err(-32602, "Invalid params: tools/call requires params.name");
    const called = callTool(catalog, name, params.arguments, origin);
    if (called.unknownTool) return err(-32602, `Unknown tool: ${name}`);
    if (called.error) return err(-32602, `Invalid params: ${called.error}`);
    return ok(called.result);
  }
  if (method === "resources/list") {
    return ok({
      resources: [
        {
          uri: "factory-bundles://catalog",
          name: "Factory Bundles ops catalog",
          title: "All 13 Factory Bundles B2B ops packs",
          description: "Schema.org ItemList of all 13 packs with prices, deliverables, sample CSV rows, n8n workflow nodes, buyer-guide URLs, and attributed Gumroad checkout links.",
          mimeType: "application/json"
        },
        {
          uri: "factory-bundles://llms.txt",
          name: "Factory Bundles NLWeb guide",
          title: "NLWeb /ask and MCP usage guide",
          description: "Plain-text endpoints, curl examples, tool names, and pricing for the Factory Bundles NLWeb and MCP endpoints.",
          mimeType: "text/plain"
        }
      ]
    });
  }
  if (method === "resources/read") {
    const uri = typeof params.uri === "string" ? params.uri : "";
    if (uri === "factory-bundles://catalog") {
      const sorted = [...catalog.packs].sort((x, y) => x.price_usd - y.price_usd || x.name.localeCompare(y.name));
      const structured = itemList(catalog, sorted, "All Factory Bundles B2B ops packs", origin);
      return ok({ contents: [{ uri, mimeType: "application/json", text: JSON.stringify(structured, null, 2) }] });
    }
    if (uri === "factory-bundles://llms.txt") {
      return ok({ contents: [{ uri, mimeType: "text/plain", text: renderLlmsText(catalog, origin) }] });
    }
    return err(-32602, `Unknown resource: ${uri}`);
  }
  if (method === "prompts/list") return ok({ prompts: [] });
  return err(-32601, `Method not found: ${method}`);
}

export function renderLlmsText(catalog, origin = catalog.origin) {
  const lines = [
    "# Factory Bundles NLWeb and Schema.org MCP API",
    "",
    `> Conversational NLWeb endpoint (POST ${origin}/ask) and Schema.org MCP server (POST ${origin}/mcp) over ${catalog.packs.length} one-time B2B ops packs sold on Gumroad.`,
    "",
    `Storefront: ${catalog.storeUrl}`,
    `Buyer guides: ${catalog.hubUrl}`,
    `Landing page: ${origin}/`,
    `Verified: ${catalog.version}`,
    "",
    "## Endpoints",
    "",
    `- POST ${origin}/ask: NLWeb v0.55 conversational query. Send {"query":{"text":"..."}}. Optional filters: maxPrice, minPrice, category, team, limit. Optional prefer: {"response_format":"conversational_search"|"chatgpt_app","mode":"list, summarize","streaming":true}.`,
    `- POST ${origin}/mcp: MCP Streamable HTTP JSON-RPC server. Methods: initialize, tools/list, tools/call, resources/list, resources/read. Tools: search_packs, get_pack, list_packs, recommend_pack.`,
    "",
    "## Example requests",
    "",
    `curl -s ${origin}/ask -H 'Content-Type: application/json' -d '{"query":{"text":"freight broker carrier onboarding under $100"}}'`,
    "",
    `curl -s ${origin}/mcp -H 'Content-Type: application/json' -d '{"jsonrpc":"2.0","id":1,"method":"tools/call","params":{"name":"search_packs","arguments":{"query":"construction bid tracking","limit":3}}}'`,
    "",
    "## Packs",
    ""
  ];
  for (const p of catalog.packs) {
    lines.push(`- [${p.name}](${catalog.hubUrl}${p.slug}/): $${p.price_usd} one-time, ${p.category}, ${p.workflow_nodes}-node n8n workflow, ${p.csv_rows}-row ${p.csv_filename}. Checkout: ${attributedCheckoutUrl(p)}`);
  }
  lines.push("", "## Pricing and terms", "", "- Every pack is a one-time purchase in USD through Gumroad Merchant of Record, with a 60-day money-back guarantee stated on each listing.", "- Sample CSVs are structured test datasets for schema validation, not live scraped leads.", "- Buyers supply their own n8n instance and third-party API credentials.");
  return lines.join("\n") + "\n";
}
