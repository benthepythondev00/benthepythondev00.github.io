(function (global) {
  "use strict";

  const STORE_ORIGIN = "https://benthepythondev.gumroad.com";

  function formatMcpResult(payload) {
    return {
      content: [
        {
          type: "text",
          text: JSON.stringify(payload, null, 2),
        },
      ],
      structuredContent: payload,
    };
  }

  function normalizeText(value) {
    return String(value || "").trim().toLowerCase();
  }

  function filterCatalog(products, input) {
    const args = input || {};
    const q = normalizeText(args.query);
    const category = normalizeText(args.category || "all");
    const audience = normalizeText(args.audience || "all");
    const maxPrice =
      args.maxPriceUsd !== undefined && args.maxPriceUsd !== null && args.maxPriceUsd !== ""
        ? Number(args.maxPriceUsd)
        : null;

    return products.filter((item) => {
      if (category && category !== "all" && item.category !== category) {
        return false;
      }
      if (audience && audience !== "all" && !(item.audience || []).includes(audience)) {
        return false;
      }
      if (Number.isFinite(maxPrice) && item.priceUsd > maxPrice) {
        return false;
      }
      if (q) {
        const haystack = [
          item.title,
          item.summary,
          item.category,
          (item.audience || []).join(" "),
          (item.formats || []).join(" "),
          (item.tags || []).join(" "),
        ]
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(q)) return false;
      }
      return true;
    });
  }

  function findProduct(products, idOrSlug) {
    const needle = normalizeText(idOrSlug);
    if (!needle) return null;
    return (
      products.find(
        (p) => normalizeText(p.id) === needle || normalizeText(p.slug) === needle
      ) || null
    );
  }

  function recommendBundle(products, input) {
    const args = input || {};
    const audience = normalizeText(args.audience || "kids-4-8");
    const goal = normalizeText(args.goal || "");
    const budget =
      args.budgetUsd !== undefined && args.budgetUsd !== null && args.budgetUsd !== ""
        ? Number(args.budgetUsd)
        : null;

    let candidates = products.filter((p) => (p.audience || []).includes(audience));
    if (candidates.length === 0) {
      candidates = products.slice();
    }

    const scored = candidates.map((item) => {
      let score = 10;
      const text = `${item.title} ${item.summary} ${(item.tags || []).join(" ")}`.toLowerCase();
      if (goal) {
        for (const token of goal.split(/\s+/).filter((t) => t.length > 2)) {
          if (text.includes(token)) score += 6;
        }
      }
      if (item.compareAtUsd && (!Number.isFinite(budget) || item.priceUsd <= budget)) {
        score += 4;
      }
      if (Number.isFinite(budget) && item.priceUsd > budget) {
        score -= 100;
      }
      return { item, score };
    });

    scored.sort((a, b) => b.score - a.score || a.item.priceUsd - b.item.priceUsd);
    const eligible = scored.filter((s) => s.score > 0).slice(0, 3).map((s) => s.item);
    const picks = eligible.length > 0 ? eligible : scored.slice(0, 2).map((s) => s.item);

    const savingsNote = picks.some((p) => p.id === "cellwork-complete-3-suite")
      ? "Cellwork Complete 3-Suite Collection is $79 vs $97 bought separately (saves $18) and includes a 60-day guarantee."
      : "Every title is an instant digital download on benthepythondev.gumroad.com with no recurring subscription.";

    return {
      audience,
      goal: args.goal || null,
      budgetUsd: Number.isFinite(budget) ? budget : null,
      recommendationCount: picks.length,
      savingsNote,
      recommendations: picks.map((p) => ({
        id: p.id,
        title: p.title,
        priceUsd: p.priceUsd,
        formats: p.formats,
        gumroadUrl: p.gumroadUrl,
      })),
    };
  }

  function createToolDefinitions(catalog, hooks) {
    const products = catalog.products || [];
    const uiHooks = hooks || {};

    return [
      {
        name: "search_books_catalog",
        title: "Search Printable Books & Digital Suites Catalog",
        description:
          "Filter all 15 live printable activity books, spreadsheet suites, organizers, and developer kits by keyword, category, audience, or maximum USD price. Returns verified titles, prices, formats, and direct Gumroad checkout URLs.",
        annotations: {
          readOnlyHint: true,
          consequentialHint: false,
          untrustedContentHint: false,
        },
        inputSchema: {
          type: "object",
          properties: {
            query: {
              type: "string",
              description: "Free-text search across title, summary, formats, and tags.",
            },
            category: {
              type: "string",
              enum: ["all", "activity-books", "spreadsheets", "organizers", "developer-kits"],
              description: "Optional category filter.",
            },
            audience: {
              type: "string",
              enum: [
                "all",
                "kids-4-8",
                "adults-seniors",
                "families",
                "small-business",
                "parents",
                "teachers",
                "developers",
              ],
              description: "Optional audience filter.",
            },
            maxPriceUsd: {
              type: "number",
              minimum: 0,
              description: "Optional maximum price in USD.",
            },
          },
        },
        async execute(input) {
          const matches = filterCatalog(products, input);
          if (typeof uiHooks.onFilterApplied === "function") {
            uiHooks.onFilterApplied(input || {}, matches);
          }
          return formatMcpResult({
            totalMatched: matches.length,
            storeUrl: `${STORE_ORIGIN}/`,
            products: matches.map((p) => ({
              id: p.id,
              slug: p.slug,
              title: p.title,
              category: p.category,
              audience: p.audience,
              priceUsd: p.priceUsd,
              formats: p.formats,
              gumroadUrl: p.gumroadUrl,
            })),
          });
        },
      },
      {
        name: "get_book_details",
        title: "Get Book or Suite Details",
        description:
          "Return complete verified metadata for a single book, workbook, or digital suite by id or Gumroad slug.",
        annotations: {
          readOnlyHint: true,
          consequentialHint: false,
          untrustedContentHint: false,
        },
        inputSchema: {
          type: "object",
          properties: {
            idOrSlug: {
              type: "string",
              description: "Product id or Gumroad slug (e.g. 'jtjdk' or 'cellwork-all-three-suite').",
            },
          },
          required: ["idOrSlug"],
        },
        async execute(input) {
          const product = findProduct(products, input && input.idOrSlug);
          if (!product) {
            return formatMcpResult({
              found: false,
              error: `No product matched '${String((input && input.idOrSlug) || "")}'.`,
              availableSlugs: products.map((p) => p.slug),
            });
          }
          return formatMcpResult({
            found: true,
            product,
          });
        },
      },
      {
        name: "recommend_book_bundle",
        title: "Recommend Book or Suite Bundle",
        description:
          "Recommend the best-fit book(s) or bundle for a user's audience, goal, and optional USD budget, including bundle savings math when applicable.",
        annotations: {
          readOnlyHint: true,
          consequentialHint: false,
          untrustedContentHint: false,
        },
        inputSchema: {
          type: "object",
          properties: {
            audience: {
              type: "string",
              enum: ["kids-4-8", "adults-seniors", "families", "small-business", "developers"],
              description: "Primary recipient or buyer.",
            },
            goal: {
              type: "string",
              description: "What the buyer wants to accomplish.",
            },
            budgetUsd: {
              type: "number",
              minimum: 1,
              description: "Optional maximum total budget in USD.",
            },
          },
          required: ["audience"],
        },
        async execute(input) {
          return formatMcpResult(recommendBundle(products, input));
        },
      },
      {
        name: "generate_sample_maze",
        title: "Generate Verified Solvable Sample Maze",
        description:
          "Deterministically generate a solvable 1-page printable SVG maze with an optional answer key, render it into the page preview, and return grid dimensions, shortest solution path length, and attribution to the full Gumroad maze books.",
        annotations: {
          readOnlyHint: true,
          consequentialHint: false,
          untrustedContentHint: false,
        },
        inputSchema: {
          type: "object",
          properties: {
            difficulty: {
              type: "string",
              enum: ["easy", "medium", "senior-large-print"],
              description: "Preset grid size and corridor width.",
            },
            seed: {
              type: "integer",
              minimum: 1,
              maximum: 999999,
              description: "Deterministic integer seed.",
            },
            includeSolution: {
              type: "boolean",
              description: "Whether to overlay the verified shortest-path solution.",
            },
          },
        },
        async execute(input) {
          const gen = global.BooksMazeGenerator;
          if (!gen) {
            return formatMcpResult({ error: "Maze generator module not loaded." });
          }
          const result = gen.generateMazeData(input || {});
          if (typeof uiHooks.onMazeGenerated === "function") {
            uiHooks.onMazeGenerated(result);
          }
          const recBook = findProduct(products, result.recommendedBookId);
          return formatMcpResult({
            difficulty: result.difficulty,
            label: result.label,
            seed: result.seed,
            cols: result.cols,
            rows: result.rows,
            solvable: result.solvable,
            solutionLength: result.solutionLength,
            includeSolution: result.includeSolution,
            fullEditionUrl: recBook ? recBook.gumroadUrl : `${STORE_ORIGIN}/`,
            fullEditionTitle: recBook ? recBook.title : "Big Mazes for Kids Ages 4-8",
            svgByteLength: result.svg.length,
          });
        },
      },
      {
        name: "prepare_gumroad_checkout_link",
        title: "Prepare Verified Gumroad Checkout Link",
        description:
          "Build a verified https://benthepythondev.gumroad.com/l/... checkout URL for a chosen product with optional attribution parameters. Read-only URL builder: never submits payment automatically; the human user opens and confirms checkout on Gumroad.",
        annotations: {
          readOnlyHint: true,
          consequentialHint: false,
          untrustedContentHint: false,
        },
        inputSchema: {
          type: "object",
          properties: {
            idOrSlug: {
              type: "string",
              description: "Product id or Gumroad slug from search_books_catalog.",
            },
            utmSource: {
              type: "string",
              description: "Optional attribution source tag (default: 'webmcp').",
            },
          },
          required: ["idOrSlug"],
        },
        async execute(input) {
          const product = findProduct(products, input && input.idOrSlug);
          if (!product) {
            return formatMcpResult({
              found: false,
              error: `No product matched '${String((input && input.idOrSlug) || "")}'.`,
            });
          }
          const source = String((input && input.utmSource) || "webmcp").trim() || "webmcp";
          const checkoutUrl = global.BooksAttrib
            ? global.BooksAttrib.decorateGumroadUrl(product.gumroadUrl, {
                utm_source: source,
                utm_medium: "agent",
                utm_campaign: "books_webmcp",
              })
            : `${product.gumroadUrl}?utm_source=${encodeURIComponent(source)}&utm_medium=agent&utm_campaign=books_webmcp`;

          return formatMcpResult({
            found: true,
            id: product.id,
            title: product.title,
            priceUsd: product.priceUsd,
            checkoutUrl,
            requiresHumanConfirmation: true,
          });
        },
      },
    ];
  }

  async function registerAllWebMcpTools(catalog, hooks) {
    const tools = createToolDefinitions(catalog, hooks);
    const mc =
      (global.document && global.document.modelContext) ||
      (global.navigator && global.navigator.modelContext) ||
      null;
    const entryPoint =
      global.document && global.document.modelContext
        ? "document.modelContext"
        : global.navigator && global.navigator.modelContext
        ? "navigator.modelContext"
        : "fallback-only";

    const controller = new AbortController();
    const registeredNames = [];

    if (mc && typeof mc.registerTool === "function") {
      for (const tool of tools) {
        await mc.registerTool(tool, { signal: controller.signal });
        registeredNames.push(tool.name);
      }
    }

    const api = {
      spec: "w3c-webmcp/1.0",
      entryPoint,
      nativeSupported: Boolean(mc && typeof mc.registerTool === "function"),
      registeredNames,
      tools,
      abort() {
        controller.abort();
      },
      async invoke(name, input) {
        const tool = tools.find((t) => t.name === name);
        if (!tool) {
          throw new Error(`Unknown WebMCP tool: ${name}`);
        }
        return tool.execute(input || {});
      },
    };

    global.BooksWebMCP = api;
    return api;
  }

  global.BooksWebMCPLoader = {
    filterCatalog,
    findProduct,
    recommendBundle,
    createToolDefinitions,
    registerAllWebMcpTools,
  };
})(typeof window !== "undefined" ? window : globalThis);
