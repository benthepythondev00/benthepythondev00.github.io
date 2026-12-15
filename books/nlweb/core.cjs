'use strict';

/**
 * NLWeb v0.55 + Schema.org MCP implementation for Ben's books catalog.
 * Zero dependencies; runs under Node 18+ and inside a single Netlify function.
 */

const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');

const NLWEB_VERSION = '0.55';
const SERVER_NAME = 'books-nlweb';
const SERVER_VERSION = '1.0.0';
const DEFAULT_LIMIT = 15;
const MAX_LIMIT = 50;
const MAX_BODY_BYTES = 1_000_000;
const MAX_QUERY_CHARS = 1000;
const MCP_PROTOCOL_VERSIONS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05'];

const SITE_ALIASES = new Set([
  'books',
  'benthepythondev',
  'benthepythondev.gumroad.com',
  'benthepythondev00.github.io',
  'benthepythondev-books-nlweb.netlify.app',
]);

const STOPWORDS = new Set([
  'a', 'an', 'and', 'are', 'as', 'at', 'be', 'by', 'can', 'do', 'does', 'for',
  'from', 'get', 'give', 'how', 'i', 'in', 'is', 'it', 'me', 'my', 'of', 'on',
  'or', 'please', 'show', 'that', 'the', 'this', 'to', 'want', 'what', 'which',
  'who', 'with', 'you', 'your', 'need', 'find', 'list', 'some', 'any', 'have',
  'has', 'about', 'tell', 'looking', 'look', 'search', 'see',
]);

const BROAD_TOKENS = new Set([
  'book', 'books', 'product', 'products', 'catalog', 'catalogue', 'everything',
  'all', 'titles', 'title', 'items', 'item', 'available', 'buy', 'purchase',
  'gumroad', 'download', 'downloads', 'digital', 'store', 'storefront', 'shop',
]);

const SYNONYMS = {
  kid: ['kids', 'children', 'child', 'young', 'ages'],
  kids: ['kid', 'children', 'child', 'young'],
  child: ['kids', 'children', 'kid'],
  children: ['kids', 'kid', 'child'],
  maze: ['mazes', 'labyrinth', 'puzzle', 'puzzles'],
  mazes: ['maze', 'labyrinth', 'puzzle', 'puzzles'],
  puzzle: ['puzzles', 'maze', 'mazes', 'activity'],
  puzzles: ['puzzle', 'maze', 'mazes', 'activity'],
  coloring: ['colouring', 'mandala', 'mandalas', 'color'],
  colouring: ['coloring', 'mandala', 'mandalas', 'colour'],
  mandala: ['mandalas', 'coloring', 'colour', 'coloring book'],
  mandalas: ['mandala', 'coloring', 'colour'],
  printable: ['print', 'pdf', 'home', 'download'],
  print: ['printable', 'pdf'],
  large: ['senior', 'seniors', 'elderly', 'easy', 'bold'],
  senior: ['seniors', 'large', 'elderly', 'easy'],
  seniors: ['senior', 'large', 'elderly', 'easy'],
  budget: ['finance', 'money', 'spending', 'expenses', 'planner', 'spreadsheet'],
  finance: ['budget', 'money', 'debt', 'spreadsheet', 'ledger'],
  money: ['finance', 'budget', 'debt', 'spreadsheet'],
  debt: ['snowball', 'avalanche', 'payoff', 'finance', 'budget'],
  snowball: ['debt', 'payoff', 'avalanche'],
  wedding: ['bride', 'groom', 'budget', 'vendor', 'planning'],
  bookkeeping: ['trade', 'contractor', 'business', 'ledger', 'invoice', 'tax'],
  trade: ['bookkeeping', 'contractor', 'business', 'shop'],
  contractor: ['trade', 'bookkeeping', 'business'],
  business: ['trade', 'bookkeeping', 'contractor', 'small'],
  spreadsheet: ['excel', 'sheets', 'google', 'workbook', 'template'],
  excel: ['spreadsheet', 'sheets', 'workbook'],
  sheets: ['spreadsheet', 'excel', 'google'],
  google: ['sheets', 'spreadsheet'],
  estate: ['emergency', 'organizer', 'will', 'death', 'die', 'legacy'],
  emergency: ['estate', 'organizer', 'binder', 'legacy'],
  organizer: ['estate', 'emergency', 'planner', 'binder', 'kit'],
  will: ['estate', 'legacy', 'organizer'],
  death: ['estate', 'emergency', 'legacy', 'organizer'],
  die: ['death', 'estate', 'legacy', 'emergency'],
  chrome: ['extension', 'mv3', 'manifest', 'browser', 'stripe', 'cws'],
  extension: ['chrome', 'mv3', 'browser', 'starter'],
  mv3: ['chrome', 'extension', 'manifest', 'starter'],
  stripe: ['licensing', 'license', 'chrome', 'starter'],
  license: ['licensing', 'stripe', 'chrome'],
  licensing: ['license', 'stripe', 'chrome'],
  starter: ['kit', 'template', 'chrome', 'extension', 'developer'],
  kit: ['starter', 'template', 'developer'],
  developer: ['developer-kits', 'chrome', 'extension', 'starter'],
  bundle: ['collection', 'suite', 'complete', 'all'],
  workbook: ['spreadsheet', 'suite', 'pdf'],
  planner: ['spreadsheet', 'organizer', 'suite'],
  gift: ['present', 'kids', 'book'],
  teacher: ['classroom', 'school', 'kids', 'activity'],
  classroom: ['teacher', 'school', 'kids', 'activity'],
  cheap: ['affordable', 'budget', 'inexpensive'],
  cheapest: ['cheap'],
  affordable: ['cheap', 'budget'],
};

function loadEngine(dataPath) {
  const p = dataPath || path.join(__dirname, 'data.json');
  const data = JSON.parse(fs.readFileSync(p, 'utf8'));
  return createEngine(data);
}

function createEngine(data) {
  if (!data || !Array.isArray(data.products) || !data.meta) {
    throw new Error('invalid NLWeb books data');
  }
  const categoryLabels = new Map();
  for (const c of data.categories || []) categoryLabels.set(c.id, c.label);
  const docs = data.products.map((product) => {
    const twin = (data.twins || {})[product.twinFile] || {};
    const detail = stripMarkdown(twin.text || '');
    return {
      product,
      twin,
      fields: {
        title: tokenize(product.title),
        summary: tokenize(product.summary),
        tags: tokenize((product.tags || []).join(' ')),
        audience: tokenize((product.audience || []).join(' ')),
        category: tokenize(`${product.category} ${categoriesLabel(categoryLabels, product.category)}`),
        formats: tokenize((product.formats || []).join(' ')),
        detail: tokenize(detail),
      },
      detailText: detail,
    };
  });
  return { data, docs, categoryLabels };
}

function categoriesLabel(map, id) {
  return map.get(id) || id || '';
}

function stripMarkdown(text) {
  return String(text)
    .replace(/```[\s\S]*?```/g, ' ')
    .replace(/[#>*_`\-\[\]()|]/g, ' ')
    .replace(/https?:\/\/\S+/g, ' ')
    .replace(/\s+/g, ' ')
    .trim();
}

function tokenize(text) {
  const out = [];
  for (const raw of String(text || '').toLowerCase().match(/[a-z0-9]+/g) || []) {
    if (STOPWORDS.has(raw)) continue;
    out.push(stem(raw));
  }
  return out;
}

function stem(word) {
  if (word.length > 4 && word.endsWith('ies')) return `${word.slice(0, -3)}y`;
  for (const suffix of ['ings', 'ing', 'ers', 'er', 'ed', 'es', 's']) {
    if (word.endsWith(suffix) && word.length - suffix.length >= 3) {
      return word.slice(0, -suffix.length);
    }
  }
  return word;
}

function expandToken(token) {
  const forms = new Set([token]);
  const raw = token.endsWith('s') ? token.slice(0, -1) : token;
  forms.add(raw);
  for (const key of [token, raw]) {
    const list = SYNONYMS[key];
    if (list) {
      for (const item of list) {
        for (const piece of String(item).split(/\s+/)) forms.add(stem(piece));
      }
    }
  }
  return forms;
}

function parseMaxPrice(request, text) {
  const query = request.query || {};
  let value = query.maxPriceUsd ?? query.maxPrice ?? request.maxPriceUsd ?? request.maxPrice;
  if (value !== undefined && value !== null && value !== '') {
    const n = Number(value);
    if (!Number.isFinite(n) || n <= 0) throw invalidQuery('maxPriceUsd must be a positive number');
    return n;
  }
  const price = query.price ?? request.price;
  if (typeof price === 'number') {
    if (!Number.isFinite(price) || price <= 0) throw invalidQuery('price must be a positive number');
    return price;
  }
  if (typeof price === 'string') {
    const m = price.match(/(\d+(?:\.\d+)?)/);
    if (m) return Number(m[1]);
  }
  const patterns = [
    /(?:under|below|less than|up to|max(?:imum)?|cheaper than|no more than|within)\s*\$?\s*(\d+(?:\.\d+)?)/i,
    /\$\s*(\d+(?:\.\d+)?)\s*(?:or less|max|budget|limit)?/i,
    /(\d+(?:\.\d+)?)\s*(?:dollars?|usd)\s*(?:or less|max|budget)?/i,
  ];
  for (const re of patterns) {
    const m = String(text || '').match(re);
    if (m) return Number(m[1]);
  }
  return null;
}

function normalizeRequest(raw) {
  if (raw === null || typeof raw !== 'object' || Array.isArray(raw)) {
    throw invalidQuery('Request body must be a JSON object');
  }
  const query = raw.query;
  let queryObj;
  if (typeof query === 'string') {
    queryObj = { text: query };
  } else if (query && typeof query === 'object' && !Array.isArray(query)) {
    queryObj = query;
  } else {
    queryObj = {};
  }
  const text = typeof queryObj.text === 'string' ? queryObj.text.trim() : '';
  if (!text) throw invalidQuery('query.text is required');
  if (text.length > MAX_QUERY_CHARS) {
    const err = new Error(`query.text exceeds ${MAX_QUERY_CHARS} characters`);
    err.code = 'TOKEN_LIMIT';
    throw err;
  }
  return { raw, query: { ...queryObj, text } };
}

function invalidQuery(message) {
  const err = new Error(message);
  err.code = 'INVALID_QUERY';
  return err;
}

function failure(code, message) {
  return {
    _meta: { response_type: 'failure', version: NLWEB_VERSION },
    error: { code, message },
  };
}

function normalizeLimit(value) {
  if (value === undefined || value === null || value === '') return DEFAULT_LIMIT;
  const n = Number(value);
  if (!Number.isInteger(n) || n < 1) throw invalidQuery('limit must be a positive integer');
  return Math.min(n, MAX_LIMIT);
}

function parseModes(prefer, raw) {
  const value = prefer.mode ?? raw.mode;
  if (value === undefined || value === null || value === '') return ['list'];
  const modes = String(value).split(',').map((m) => m.trim()).filter(Boolean);
  if (!modes.length) return ['list'];
  for (const m of modes) {
    if (!['list', 'summarize', 'generate'].includes(m)) {
      const err = new Error(`Unsupported mode: ${m}`);
      err.code = 'UNSUPPORTED_MODE';
      throw err;
    }
  }
  return modes;
}

function parseFormat(prefer, raw) {
  const value = prefer.response_format ?? raw.response_format ?? 'conversational_search';
  if (!['conversational_search', 'chatgpt_app'].includes(value)) {
    const err = new Error(`Unsupported response_format: ${value}`);
    err.code = 'UNSUPPORTED_FORMAT';
    throw err;
  }
  return value;
}

function filterMatches(engine, request, text, maxPrice) {
  const q = request.query;
  const raw = request.raw;
  const category = q.category ?? raw.category;
  const audience = q.audience ?? raw.audience;
  const itemType = q.itemType ?? raw.itemType;
  const site = q.site ?? raw.site;
  if (site !== undefined && site !== null && site !== '' && !SITE_ALIASES.has(String(site).toLowerCase())) {
    return { items: [], site: String(site), unknownSite: true };
  }
  const tokens = tokenize(text);
  const expanded = new Set();
  for (const t of tokens) for (const form of expandToken(t)) expanded.add(form);
  const broad = tokens.length > 0 && tokens.every((t) => BROAD_TOKENS.has(t) || BROAD_TOKENS.has(t.endsWith('s') ? t.slice(0, -1) : t));
  const lowerText = ` ${text.toLowerCase()} `;
  const scored = [];
  for (const doc of engine.docs) {
    const p = doc.product;
    if (category && String(p.category).toLowerCase() !== String(category).toLowerCase()) continue;
    if (itemType && String(p.schemaType).toLowerCase() !== String(itemType).toLowerCase()) continue;
    if (audience) {
      const wanted = String(audience).toLowerCase();
      const hasAudience = (p.audience || []).some((a) => String(a).toLowerCase() === wanted);
      if (!hasAudience) continue;
    }
    if (maxPrice !== null && Number(p.priceUsd) > maxPrice) continue;

    let score = broad ? 1 : 0;
    const fieldWeights = [
      ['title', 8],
      ['tags', 4],
      ['summary', 3],
      ['audience', 2],
      ['category', 2],
      ['formats', 2],
      ['detail', 1],
    ];
    for (const token of expanded) {
      for (const [field, weight] of fieldWeights) {
        const list = doc.fields[field];
        if (!list.length) continue;
        const count = list.filter((x) => x === token).length;
        if (count) score += weight * (1 + Math.log(count));
      }
    }
    if (!broad) {
      const titleLower = ` ${p.title.toLowerCase()} `;
      if (lowerText.length > 2 && titleLower.includes(lowerText)) score += 12;
      if (lowerText.length > 2 && String(p.summary).toLowerCase().includes(text.toLowerCase())) score += 4;
      const tagBlob = (p.tags || []).join(' ').toLowerCase();
      if (tagBlob.includes(text.toLowerCase())) score += 4;
    }
    if (score > 0) scored.push({ doc, score });
  }
  const wantsCheap = /\b(cheap|cheapest|lowest price|affordable|budget)\b/i.test(text);
  scored.sort((a, b) => {
    if (b.score !== a.score) return b.score - a.score;
    if (wantsCheap) return Number(a.doc.product.priceUsd) - Number(b.doc.product.priceUsd);
    return 0;
  });
  return { items: scored.map((s) => s.doc), site: site || 'books', unknownSite: false };
}

function categoryLabelFor(engine, category) {
  return engine.categoryLabels.get(category) || category;
}

function productResult(engine, doc) {
  const { data } = engine;
  const p = doc.product;
  const gumroad = p.gumroadUrl;
  const checkout = `${gumroad}${gumroad.includes('?') ? '&' : '?'}${data.meta.attributionQuery}`;
  const liveMd = doc.twin.markdownUrl || `${data.meta.liveOrigin}/books/${p.twinFile}`;
  const result = {
    '@context': 'https://schema.org',
    '@type': p.schemaType,
    name: p.title,
    description: p.summary,
    url: gumroad,
    identifier: p.id,
    sku: p.slug,
    category: categoryLabelFor(engine, p.category),
    keywords: (p.tags || []).join(', '),
    fileFormat: (p.formats || []).join(', '),
    audience: {
      '@type': 'Audience',
      audienceType: (p.audience || []).join(', '),
    },
    offers: {
      '@type': 'Offer',
      price: Number(p.priceUsd).toFixed(2),
      priceCurrency: 'USD',
      availability: 'https://schema.org/InStock',
      url: gumroad,
      seller: {
        '@type': 'Organization',
        name: 'Ben (benthepythondev)',
        url: data.meta.storeOrigin,
      },
    },
    grounding: {
      '@type': 'CreativeWork',
      url: liveMd,
      isBasedOn: data.meta.catalogUrl,
      dateModified: data.meta.verifiedDate,
    },
    actions: [
      {
        '@context': 'https://schema.org',
        '@type': 'BuyAction',
        name: 'buy_on_gumroad',
        description: 'Open the Gumroad listing for human-confirmed checkout',
        protocol: 'HTTP',
        method: 'GET',
        endpoint: checkout,
      },
      {
        '@context': 'https://schema.org',
        '@type': 'ViewAction',
        name: 'read_details',
        description: 'Read full product details, setup steps and FAQ',
        protocol: 'HTTP',
        method: 'GET',
        endpoint: liveMd,
      },
    ],
  };
  if (p.schemaType === 'Book') result.bookFormat = 'https://schema.org/EBook';
  return result;
}

function summaryText(results) {
  const names = results.slice(0, 3).map((r) => r.name);
  const prices = results.map((r) => Number(r.offers.price)).filter((n) => Number.isFinite(n));
  const min = prices.length ? Math.min(...prices) : null;
  const max = prices.length ? Math.max(...prices) : null;
  const count = results.length;
  const noun = count === 1 ? 'title' : 'titles';
  const list = names.length > 1 ? `${names.slice(0, -1).join(', ')} and ${names[names.length - 1]}` : names[0];
  let text = `Found ${count} matching ${noun} in Ben's books catalog. Top matches: ${list}.`;
  if (min !== null) {
    text += min === max ? ` Price: $${min.toFixed(2)} one time on Gumroad.` : ` Prices range from $${min.toFixed(2)} to $${max.toFixed(2)}, one time on Gumroad.`;
  }
  return text;
}

function handleAsk(engine, rawRequest) {
  const started = Date.now();
  try {
    const request = normalizeRequest(rawRequest);
    const prefer = request.raw.prefer && typeof request.raw.prefer === 'object' ? request.raw.prefer : {};
    if (request.raw.prefer !== undefined && (request.raw.prefer === null || typeof request.raw.prefer !== 'object' || Array.isArray(request.raw.prefer))) {
      throw invalidQuery('prefer must be an object');
    }
    const modes = parseModes(prefer, request.raw);
    const responseFormat = parseFormat(prefer, request.raw);
    const limit = normalizeLimit(prefer.limit ?? request.raw.limit);
    const maxPrice = parseMaxPrice(request.raw, request.query.text);
    const { items, site, unknownSite } = filterMatches(engine, request, request.query.text, maxPrice);
    const queryId = crypto.randomBytes(12).toString('hex');
    if (unknownSite || !items.length) {
      const message = unknownSite
        ? `No site named ${site}. This endpoint covers ${engine.data.meta.siteName}.`
        : 'No matching titles found in the books catalog.';
      return {
        status: 200,
        body: {
          query_id: queryId,
          ...failure('NO_RESULTS', message),
        },
      };
    }
    const selected = items.slice(0, limit);
    const results = selected.map((doc) => productResult(engine, doc));
    if (modes.includes('summarize') || modes.includes('generate')) {
      let text = summaryText(results);
      if (modes.includes('generate')) text += ' This answer is deterministic retrieval from the catalog snapshot; no external model was called.';
      results.unshift({ '@context': 'https://schema.org', '@type': 'SearchSummary', text });
    }
    const processingTime = Date.now() - started;
    const meta = {
      response_type: 'answer',
      response_format: responseFormat,
      version: NLWEB_VERSION,
      processing_time_ms: processingTime,
      session_context: { site: 'books', query_id: queryId },
    };
    if (responseFormat === 'chatgpt_app') {
      const text = summaryText(results.filter((r) => r['@type'] !== 'SearchSummary'));
      return {
        status: 200,
        body: {
          query_id: queryId,
          _meta: meta,
          content: [{ type: 'text', text }],
          structuredData: results.filter((r) => r['@type'] !== 'SearchSummary'),
        },
      };
    }
    return {
      status: 200,
      body: {
        query_id: queryId,
        _meta: meta,
        results,
      },
    };
  } catch (err) {
    const code = err && err.code ? err.code : 'INVALID_QUERY';
    return { status: code === 'INVALID_QUERY' ? 400 : 200, body: failure(code, err.message || 'Invalid request') };
  }
}

function handleAwait(engine, rawRequest) {
  try {
    if (rawRequest === null || typeof rawRequest !== 'object' || Array.isArray(rawRequest)) {
      return { status: 400, body: failure('INVALID_QUERY', 'Request body must be a JSON object') };
    }
    const token = rawRequest.promise_token;
    const action = rawRequest.action;
    if (typeof token !== 'string' || !token.trim()) {
      return { status: 400, body: failure('INVALID_QUERY', 'promise_token is required') };
    }
    if (!['checkin', 'cancel'].includes(action)) {
      return { status: 400, body: failure('INVALID_QUERY', 'action must be checkin or cancel') };
    }
    return { status: 200, body: failure('INVALID_QUERY', 'No pending promise exists for that token; all books queries resolve immediately.') };
  } catch (err) {
    return { status: 200, body: failure('INTERNAL_ERROR', err.message || 'Internal error') };
  }
}

function handleWho(engine) {
  const { data } = engine;
  return {
    '@context': 'https://schema.org',
    '@type': 'WebAPI',
    name: "Ben's Books NLWeb",
    description: "NLWeb v0.55 /ask and Schema.org MCP /mcp endpoints for 15 live printable books, spreadsheet suites, organizers, and developer kits.",
    url: `${data.meta.liveOrigin}/`,
    documentation: `${data.meta.liveOrigin}/agents.md`,
    version: SERVER_VERSION,
    nlwebVersion: NLWEB_VERSION,
    provider: {
      '@type': 'Person',
      name: 'Ben (benthepythondev)',
      url: data.meta.storeOrigin,
    },
  };
}

function handleSites(engine) {
  const { data } = engine;
  return {
    sites: [
      {
        id: 'books',
        name: data.meta.siteName,
        url: `${data.meta.liveOrigin}/`,
        description: '15 live Gumroad printable books, spreadsheet suites, organizers and developer kits.',
        askUrl: `${data.meta.liveOrigin}/ask`,
        mcpUrl: `${data.meta.liveOrigin}/mcp`,
        productCount: data.products.length,
      },
    ],
  };
}

function handleHealth(engine) {
  const { data } = engine;
  return {
    status: 'healthy',
    service: SERVER_NAME,
    version: SERVER_VERSION,
    nlwebVersion: NLWEB_VERSION,
    products: data.products.length,
    verifiedDate: data.meta.verifiedDate,
  };
}

function getBookByKey(engine, key) {
  const needle = String(key || '').trim().toLowerCase();
  if (!needle) return null;
  return engine.docs.find((d) => d.product.id.toLowerCase() === needle || d.product.slug.toLowerCase() === needle) || null;
}

function listCatalogResults(engine, args) {
  const filters = args && typeof args === 'object' ? args : {};
  let docs = engine.docs.slice();
  if (filters.category) {
    docs = docs.filter((d) => String(d.product.category).toLowerCase() === String(filters.category).toLowerCase());
  }
  if (filters.audience) {
    docs = docs.filter((d) => (d.product.audience || []).some((a) => String(a).toLowerCase() === String(filters.audience).toLowerCase()));
  }
  if (filters.maxPriceUsd !== undefined && filters.maxPriceUsd !== null && filters.maxPriceUsd !== '') {
    const n = Number(filters.maxPriceUsd);
    if (!Number.isFinite(n) || n <= 0) throw invalidQuery('maxPriceUsd must be a positive number');
    docs = docs.filter((d) => Number(d.product.priceUsd) <= n);
  }
  const limit = normalizeLimit(filters.limit);
  return docs.slice(0, limit);
}

const MCP_TOOLS = [
  {
    name: 'ask',
    description: 'Natural-language search over 15 live printable books, spreadsheet suites, organizers and developer kits. Returns NLWeb v0.55 Schema.org JSON results with Gumroad checkout links.',
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object',
      properties: {
        query: {
          type: 'object',
          description: 'The query object containing text and optional Schema.org filters',
          properties: {
            text: { type: 'string' },
            site: { type: 'string' },
            itemType: { type: 'string', enum: ['Book', 'CreativeWork', 'SoftwareSourceCode'] },
            category: { type: 'string', enum: ['activity-books', 'spreadsheets', 'organizers', 'developer-kits'] },
            audience: { type: 'string' },
            maxPriceUsd: { type: 'number' },
            price: { type: ['string', 'number'] },
          },
          required: ['text'],
        },
        context: { type: 'object', description: 'Conversational context such as prev, text and memory' },
        prefer: {
          type: 'object',
          properties: {
            streaming: { type: 'boolean' },
            response_format: { type: 'string', enum: ['conversational_search', 'chatgpt_app'] },
            mode: { type: 'string', description: 'Comma-separated modes: list, summarize, generate' },
          },
        },
        meta: { type: 'object' },
      },
      required: ['query'],
    },
  },
  {
    name: 'await',
    description: 'Check or cancel an NLWeb promise token. Books queries resolve immediately, so no pending promises remain.',
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object',
      properties: {
        promise_token: { type: 'string' },
        action: { type: 'string', enum: ['checkin', 'cancel'] },
        meta: { type: 'object' },
      },
      required: ['promise_token', 'action'],
    },
  },
  {
    name: 'get_book',
    description: 'Fetch one book, spreadsheet suite, organizer or developer kit by catalog id or Gumroad slug.',
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object',
      properties: {
        id: { type: 'string', description: 'Catalog id' },
        slug: { type: 'string', description: 'Gumroad product slug' },
      },
    },
  },
  {
    name: 'list_books',
    description: 'List catalog titles filtered by category, audience or maximum price.',
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
    inputSchema: {
      type: 'object',
      properties: {
        category: { type: 'string', enum: ['activity-books', 'spreadsheets', 'organizers', 'developer-kits'] },
        audience: { type: 'string' },
        maxPriceUsd: { type: 'number' },
        limit: { type: 'integer', minimum: 1, maximum: MAX_LIMIT },
      },
    },
  },
  {
    name: 'list_categories',
    description: 'List the catalog categories with product counts and price ranges.',
    annotations: { readOnlyHint: true, destructiveHint: false, idempotentHint: true, openWorldHint: false },
    inputSchema: { type: 'object', properties: {} },
  },
];

const MCP_RESOURCES = [
  {
    uri: 'books://catalog',
    name: 'Books catalog JSON',
    description: 'Verified snapshot of all 15 live products with prices, Gumroad URLs and Markdown twin URLs.',
    mimeType: 'application/json',
  },
  {
    uri: 'books://llms',
    name: 'Books llms.txt',
    description: 'Agent discovery index for the books catalog and NLWeb endpoints.',
    mimeType: 'text/plain',
  },
];

const MCP_PROMPTS = [
  {
    name: 'recommend_books',
    description: 'Recommend books or suites from the catalog using the ask tool.',
    arguments: [
      { name: 'audience', description: 'Who the books are for, for example kids ages 4-8 or small business owners', required: false },
      { name: 'budget', description: 'Maximum budget in USD', required: false },
    ],
  },
];

function mcpJsonRpcError(id, code, message) {
  return { jsonrpc: '2.0', id: id === undefined ? null : id, error: { code, message } };
}

function mcpToolResult(response) {
  return {
    content: [{ type: 'text', text: JSON.stringify(response) }],
    structuredContent: response,
    isError: false,
  };
}

function handleMcpRpc(engine, body) {
  if (Array.isArray(body)) {
    const responses = [];
    for (const item of body) {
      const r = handleMcpRpc(engine, item);
      if (r) responses.push(r);
    }
    return responses.length ? responses : null;
  }
  if (!body || typeof body !== 'object' || body.jsonrpc !== '2.0' || typeof body.method !== 'string') {
    return mcpJsonRpcError(body && body.id, -32600, 'Invalid JSON-RPC request');
  }
  const id = body.id;
  const isNotification = id === undefined || id === null;
  const method = body.method;
  const params = body.params && typeof body.params === 'object' ? body.params : {};

  if (method === 'notifications/initialized' || (method === 'notifications/cancelled' && isNotification)) {
    return null;
  }

  try {
    if (method === 'initialize') {
      const requested = String(params.protocolVersion || '');
      const protocolVersion = MCP_PROTOCOL_VERSIONS.includes(requested) ? requested : '2025-06-18';
      return {
        jsonrpc: '2.0',
        id,
        result: {
          protocolVersion,
          capabilities: {
            tools: { listChanged: false },
            resources: { subscribe: false, listChanged: false },
            prompts: { listChanged: false },
          },
          serverInfo: {
            name: SERVER_NAME,
            title: "Ben's Books NLWeb MCP",
            version: SERVER_VERSION,
          },
          instructions: 'Use ask with query.text for natural-language search over 15 live Gumroad books, spreadsheet suites, organizers and developer kits. Results include Schema.org offers and attributed checkout links. No API key is required.',
        },
      };
    }
    if (method === 'ping') {
      return { jsonrpc: '2.0', id, result: {} };
    }
    if (method === 'tools/list') {
      return { jsonrpc: '2.0', id, result: { tools: MCP_TOOLS } };
    }
    if (method === 'tools/call') {
      const name = String(params.name || '');
      const args = params.arguments && typeof params.arguments === 'object' ? params.arguments : {};
      if (name === 'ask') {
        const r = handleAsk(engine, args);
        const resp = r.body;
        return { jsonrpc: '2.0', id, result: mcpToolResult(resp) };
      }
      if (name === 'await') {
        const r = handleAwait(engine, args);
        return { jsonrpc: '2.0', id, result: mcpToolResult(r.body) };
      }
      if (name === 'get_book') {
        const key = args.id || args.slug;
        if (!key) {
          return { jsonrpc: '2.0', id, result: { content: [{ type: 'text', text: 'id or slug is required' }], isError: true } };
        }
        const doc = getBookByKey(engine, key);
        if (!doc) {
          const resp = failure('NO_RESULTS', `No title found for ${key}`);
          return { jsonrpc: '2.0', id, result: mcpToolResult(resp) };
        }
        const resp = {
          _meta: { response_type: 'answer', version: NLWEB_VERSION },
          results: [productResult(engine, doc)],
        };
        return { jsonrpc: '2.0', id, result: mcpToolResult(resp) };
      }
      if (name === 'list_books') {
        const docs = listCatalogResults(engine, args);
        const resp = {
          _meta: { response_type: 'answer', version: NLWEB_VERSION },
          results: docs.map((doc) => productResult(engine, doc)),
        };
        return { jsonrpc: '2.0', id, result: mcpToolResult(resp) };
      }
      if (name === 'list_categories') {
        const out = [];
        for (const cat of engine.data.categories || []) {
          const items = engine.docs.filter((d) => d.product.category === cat.id).map((d) => d.product);
          const prices = items.map((p) => Number(p.priceUsd));
          out.push({
            id: cat.id,
            label: cat.label,
            count: items.length,
            minPriceUsd: prices.length ? Math.min(...prices) : null,
            maxPriceUsd: prices.length ? Math.max(...prices) : null,
          });
        }
        return { jsonrpc: '2.0', id, result: mcpToolResult({ categories: out }) };
      }
      return { jsonrpc: '2.0', id, error: { code: -32602, message: `Unknown tool: ${name}` } };
    }
    if (method === 'resources/list') {
      return { jsonrpc: '2.0', id, result: { resources: MCP_RESOURCES } };
    }
    if (method === 'resources/read') {
      const uri = String(params.uri || '');
      if (uri === 'books://catalog') {
        return {
          jsonrpc: '2.0',
          id,
          result: {
            contents: [
              {
                uri,
                mimeType: 'application/json',
                text: JSON.stringify({ meta: engine.data.meta, categories: engine.data.categories, products: engine.data.products }),
              },
            ],
          },
        };
      }
      if (uri === 'books://llms') {
        const text = `# Ben's Books NLWeb\n\n> NLWeb v0.55 /ask and Schema.org MCP /mcp endpoints for 15 live books, spreadsheet suites, organizers and developer kits.\n\n- Ask endpoint: ${engine.data.meta.liveOrigin}/ask\n- MCP endpoint: ${engine.data.meta.liveOrigin}/mcp\n- Markdown guide: ${engine.data.meta.liveOrigin}/agents.md\n- Storefront: ${engine.data.meta.storeOrigin}\n`;
        return { jsonrpc: '2.0', id, result: { contents: [{ uri, mimeType: 'text/plain', text }] } };
      }
      return { jsonrpc: '2.0', id, error: { code: -32602, message: `Unknown resource: ${uri}` } };
    }
    if (method === 'prompts/list') {
      return { jsonrpc: '2.0', id, result: { prompts: MCP_PROMPTS } };
    }
    if (method === 'prompts/get') {
      const name = String(params.name || '');
      if (name !== 'recommend_books') {
        return { jsonrpc: '2.0', id, error: { code: -32602, message: `Unknown prompt: ${name}` } };
      }
      const args = params.arguments && typeof params.arguments === 'object' ? params.arguments : {};
      const audience = args.audience ? ` for ${args.audience}` : '';
      const budget = args.budget ? ` under $${args.budget}` : '';
      return {
        jsonrpc: '2.0',
        id,
        result: {
          description: 'Recommend books from the catalog using the ask tool.',
          messages: [
            {
              role: 'user',
              content: {
                type: 'text',
                text: `Use the ask tool to find books${audience}${budget} in Ben's catalog. Return the top matches with prices and the Gumroad checkout link for each title.`,
              },
            },
          ],
        },
      };
    }
    return { jsonrpc: '2.0', id, error: { code: -32601, message: `Method not found: ${method}` } };
  } catch (err) {
    return mcpJsonRpcError(id, -32603, err.message || 'Internal error');
  }
}

function wantsStreaming(rawRequestBody, headers) {
  if (rawRequestBody && typeof rawRequestBody === 'object') {
    const prefer = rawRequestBody.prefer && typeof rawRequestBody.prefer === 'object' ? rawRequestBody.prefer : {};
    if (prefer.streaming === true || rawRequestBody.streaming === true) return true;
  }
  const accept = String((headers && (headers.accept || headers.Accept)) || '').toLowerCase();
  return accept.includes('text/event-stream');
}

function toSse(response) {
  if (!response || !response._meta || response._meta.response_type !== 'answer') {
    return null;
  }
  const meta = { ...response._meta, streaming: true };
  const lines = [];
  lines.push('event: start');
  lines.push(`data: ${JSON.stringify({ _meta: meta })}`);
  lines.push('');
  const items = response.results || response.structuredData || [];
  items.forEach((item, index) => {
    lines.push('event: result');
    lines.push(`data: ${JSON.stringify({ index, item })}`);
    lines.push('');
  });
  lines.push('event: complete');
  lines.push(`data: ${JSON.stringify({ _meta: { ...response._meta, processing_time_ms: response._meta.processing_time_ms } })}`);
  lines.push('');
  return `${lines.join('\n')}\n`;
}

const BASE_HEADERS = {
  'access-control-allow-origin': '*',
  'access-control-allow-methods': 'GET, POST, OPTIONS',
  'access-control-allow-headers': 'Content-Type, Accept, MCP-Protocol-Version, Authorization, X-IE-Probe',
  'access-control-max-age': '600',
  'x-content-type-options': 'nosniff',
};

function jsonResponse(status, body, extraHeaders) {
  return {
    status,
    headers: {
      ...BASE_HEADERS,
      'content-type': 'application/json; charset=utf-8',
      'cache-control': 'no-store',
      ...(extraHeaders || {}),
    },
    body: JSON.stringify(body),
  };
}

function parseJsonBody(bodyText) {
  if (bodyText === undefined || bodyText === null || bodyText === '') return {};
  if (typeof bodyText === 'object') return bodyText;
  if (Buffer.byteLength(bodyText, 'utf8') > MAX_BODY_BYTES) {
    const err = new Error('Request body too large');
    err.code = 'TOKEN_LIMIT';
    err.status = 413;
    throw err;
  }
  try {
    return JSON.parse(bodyText);
  } catch (_) {
    const err = new Error('Malformed JSON body');
    err.code = 'INVALID_QUERY';
    err.status = 400;
    throw err;
  }
}

function routeRequest(engine, options) {
  const route = String(options.route || '').replace(/^\/+|\/+$/g, '').toLowerCase();
  const method = String(options.method || 'GET').toUpperCase();
  const headers = options.headers || {};
  if (method === 'OPTIONS') {
    return { status: 204, headers: { ...BASE_HEADERS }, body: '' };
  }
  try {
    if (route === 'health') {
      if (!['GET', 'HEAD'].includes(method)) return jsonResponse(405, { error: 'method not allowed' }, { allow: 'GET, HEAD' });
      return jsonResponse(200, handleHealth(engine));
    }
    if (route === 'who') {
      if (!['GET', 'POST', 'HEAD'].includes(method)) return jsonResponse(405, { error: 'method not allowed' }, { allow: 'GET, POST' });
      return jsonResponse(200, handleWho(engine));
    }
    if (route === 'sites') {
      if (!['GET', 'HEAD'].includes(method)) return jsonResponse(405, { error: 'method not allowed' }, { allow: 'GET, HEAD' });
      return jsonResponse(200, handleSites(engine));
    }
    if (route === 'ask') {
      if (!['GET', 'POST'].includes(method)) return jsonResponse(405, failure('INVALID_QUERY', 'Use GET or POST for /ask'), { allow: 'GET, POST' });
      let raw;
      if (method === 'GET') {
        const qs = options.query || {};
        raw = {
          query: { text: qs.query || qs.q || qs.text || '' },
          limit: qs.limit,
          mode: qs.mode,
          response_format: qs.response_format,
          streaming: String(qs.streaming || '').toLowerCase() === 'true' || undefined,
        };
        for (const key of ['site', 'itemType', 'category', 'audience', 'maxPriceUsd', 'price']) {
          if (qs[key] !== undefined && qs[key] !== '') raw.query[key] = qs[key];
        }
      } else {
        raw = parseJsonBody(options.body);
      }
      const r = handleAsk(engine, raw);
      const streaming = wantsStreaming(raw, headers) && r.body && r.body._meta && r.body._meta.response_type === 'answer';
      if (streaming) {
        const sse = toSse(r.body);
        return {
          status: r.status,
          headers: {
            ...BASE_HEADERS,
            'content-type': 'text/event-stream; charset=utf-8',
            'cache-control': 'no-cache',
          },
          body: sse,
        };
      }
      return jsonResponse(r.status, r.body);
    }
    if (route === 'await') {
      if (method !== 'POST') return jsonResponse(405, failure('INVALID_QUERY', 'Use POST for /await'), { allow: 'POST' });
      const raw = parseJsonBody(options.body);
      const r = handleAwait(engine, raw);
      return jsonResponse(r.status, r.body);
    }
    if (route === 'mcp') {
      if (method !== 'POST') return jsonResponse(405, { jsonrpc: '2.0', id: null, error: { code: -32600, message: 'Use POST for /mcp' } }, { allow: 'POST' });
      let raw;
      try {
        raw = parseJsonBody(options.body);
      } catch (err) {
        const status = err.status || 400;
        return jsonResponse(status, { jsonrpc: '2.0', id: null, error: { code: -32700, message: 'Parse error: invalid JSON' } });
      }
      const result = handleMcpRpc(engine, raw);
      if (result === null) {
        return { status: 202, headers: { ...BASE_HEADERS, 'cache-control': 'no-store' }, body: '' };
      }
      return jsonResponse(200, result);
    }
    return jsonResponse(404, failure('NO_RESULTS', `Unknown route: /${route}`));
  } catch (err) {
    const status = err && err.status ? err.status : 500;
    const code = err && err.code ? err.code : 'INTERNAL_ERROR';
    if (route === 'mcp') {
      return jsonResponse(status, { jsonrpc: '2.0', id: null, error: { code: -32700, message: err.message || 'Invalid request' } });
    }
    return jsonResponse(status, failure(code, err.message || 'Internal error'));
  }
}

function createNetlifyHandler(route, dataPath) {
  const engine = loadEngine(dataPath);
  return async function handler(event) {
    const headers = event.headers || {};
    let body = event.body || '';
    if (event.isBase64Encoded && body) {
      body = Buffer.from(body, 'base64').toString('utf8');
    }
    const resp = routeRequest(engine, {
      route,
      method: event.httpMethod || 'GET',
      headers,
      body,
      query: event.queryStringParameters || {},
    });
    return {
      statusCode: resp.status,
      headers: { ...resp.headers, 'content-length': String(Buffer.byteLength(resp.body || '', 'utf8')) },
      body: resp.body || '',
    };
  };
}

module.exports = {
  NLWEB_VERSION,
  SERVER_NAME,
  SERVER_VERSION,
  loadEngine,
  createEngine,
  handleAsk,
  handleAwait,
  handleWho,
  handleSites,
  handleHealth,
  handleMcpRpc,
  routeRequest,
  wantsStreaming,
  toSse,
  createNetlifyHandler,
  _internals: { tokenize, expandToken, parseMaxPrice, normalizeRequest, filterMatches, productResult },
};
