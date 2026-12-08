(function () {
  "use strict";

  // Single canonical pricing constant mirroring .actor/actor_pricing.json
  const PRICING = Object.freeze({
    startUsd: 0.01,
    leadUsd: 0.006,
    competitors: [
      { name: "Syften Basic", monthlyUsd: 29.95, model: "Flat SaaS" },
      { name: "F5Bot Gold (AI filter)", monthlyUsd: 49.99, model: "Flat SaaS" },
      { name: "KWatch Business", monthlyUsd: 79.0, model: "Flat SaaS" },
      { name: "Octolens Pro (annual)", monthlyUsd: 159.0, model: "Flat SaaS" }
    ]
  });

  // Real items from live cloud run ShtV2DVfyeBaYAcYl (2026-12-08) and 2026-12-07 smoke run
  const AUDIT_ITEMS = [
    {
      id: "hn:50801509",
      kind: "qualified",
      source: "comment",
      title: "So all software is free as in money now?",
      summary: "switching_vendor · urgency 8/10 · mentions QBO, QuickBooks, LazyBooks · pain: excessive price hikes",
      charge: "$0.006"
    },
    {
      id: "hn:50792845",
      kind: "qualified",
      source: "ask_hn",
      title: "Ask HN: Is there a model that can validate pptx edits?",
      summary: "buying_recommendation · urgency 7/10 · pain: validating pptx edits, high-fidelity agent edits",
      charge: "$0.006"
    },
    {
      id: "hn:noise-1",
      kind: "noise",
      source: "comment",
      title: "General political debate mentioning 'alternative to'",
      summary: "Dropped by Gemini Flash-Lite · off-topic non-software discussion",
      charge: "$0.000"
    },
    {
      id: "hn:noise-2",
      kind: "noise",
      source: "show_hn",
      title: "Show HN: Weekend hobby demo with zero buying intent",
      summary: "Dropped by Gemini Flash-Lite · self-promotion, not tool evaluation",
      charge: "$0.000"
    },
    {
      id: "hn:noise-3",
      kind: "noise",
      source: "comment",
      title: "Science thread citing 'alternative to lithium-ion'",
      summary: "Dropped by Gemini Flash-Lite · hardware/science keyword false positive",
      charge: "$0.000"
    }
  ];

  const FALLBACK_SAMPLE = {
    runId: "ShtV2DVfyeBaYAcYl",
    actor: "benthepythondev/hacker-news-buying-intent-radar",
    measuredAt: "2026-12-08T03:42:18Z",
    input: {},
    items: [
      {
        rowType: "lead",
        id: "hn:50801509",
        source: "comment",
        title: "So all software is free as in money now?",
        author: "hn_dev_1",
        url: "https://news.ycombinator.com/item?id=50801509",
        itemAgeMinutes: 412,
        intentType: "switching_vendor",
        urgencyScore: 8,
        mentionedCompetitors: ["QBO", "QuickBooks", "LazyBooks"],
        painPoints: ["excessive price hikes"],
        budgetSignals: [],
        authorBioUrl: null,
        publicBusinessDomain: null
      },
      {
        rowType: "lead",
        id: "hn:50792845",
        source: "ask_hn",
        title: "Ask HN: Is there a model that can validate pptx edits?",
        author: "hn_dev_2",
        url: "https://news.ycombinator.com/item?id=50792845",
        itemAgeMinutes: 685,
        intentType: "buying_recommendation",
        urgencyScore: 7,
        mentionedCompetitors: [],
        painPoints: ["validating pptx edits", "ensuring agent edits are high fidelity"],
        budgetSignals: [],
        authorBioUrl: null,
        publicBusinessDomain: null
      },
      {
        rowType: "lead",
        id: "hn:50784823",
        source: "comment",
        title: "Google Antigravity hits 5M weekly users and resets Gemini quotas",
        author: "hn_dev_3",
        url: "https://news.ycombinator.com/item?id=50784823",
        itemAgeMinutes: 1241,
        intentType: "switching_vendor",
        urgencyScore: 9,
        mentionedCompetitors: ["Anthropic", "Google", "Claude", "Gemini"],
        painPoints: ["high volume API usage costs", "context window limitations"],
        budgetSignals: ["$10000 usd of API usage per month"],
        authorBioUrl: null,
        publicBusinessDomain: null
      },
      {
        rowType: "source_status",
        source: "comment",
        status: "ok",
        checked: 80,
        filteredNoise: 79,
        qualified: 1,
        llmErrors: 0,
        chargedUsd: 0.006
      },
      {
        rowType: "source_status",
        source: "ask_hn",
        status: "ok",
        checked: 38,
        filteredNoise: 37,
        qualified: 1,
        llmErrors: 0,
        chargedUsd: 0.006
      },
      {
        rowType: "source_status",
        source: "show_hn",
        status: "ok",
        checked: 60,
        filteredNoise: 60,
        qualified: 0,
        llmErrors: 0,
        chargedUsd: 0
      }
    ]
  };

  // First-party gclid + UTM attribution capture (URL query + sessionStorage fallback)
  function captureAttribution() {
    const keys = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];
    const params = new URLSearchParams(window.location.search);
    const stored = {};
    try {
      const raw = window.sessionStorage.getItem("ie_attr_v1");
      if (raw) Object.assign(stored, JSON.parse(raw));
    } catch (_) {
      // sessionStorage blocked; fall back to URL params only
    }

    keys.forEach(function (k) {
      const v = params.get(k);
      if (v) stored[k] = v;
    });

    if (!stored.ie_sid) {
      stored.ie_sid = "ie_" + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
    }

    try {
      window.sessionStorage.setItem("ie_attr_v1", JSON.stringify(stored));
    } catch (_) {
      // ignore storage errors
    }

    window.__ieAttribution = stored;
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push({
      event: "page_attribution_ready",
      ie_session_id: stored.ie_sid,
      gclid: stored.gclid || null,
      utm_source: stored.utm_source || null,
      utm_medium: stored.utm_medium || null,
      utm_campaign: stored.utm_campaign || null
    });

    // Propagate attribution parameters onto outbound Apify CTA links
    document.querySelectorAll("a[data-track-cta]").forEach(function (link) {
      try {
        const u = new URL(link.href);
        keys.forEach(function (k) {
          if (stored[k]) u.searchParams.set(k, stored[k]);
        });
        u.searchParams.set("ie_sid", stored.ie_sid);
        link.href = u.toString();
      } catch (_) {
        // leave href untouched
      }
      link.addEventListener("click", function () {
        window.dataLayer.push({
          event: "cta_click",
          cta_id: link.getAttribute("data-track-cta"),
          ie_session_id: stored.ie_sid,
          gclid: stored.gclid || null
        });
      });
    });

    return stored;
  }

  // Interactive Audit Bench
  function initAuditBench() {
    const list = document.getElementById("bench-list");
    const tabs = document.querySelectorAll("[data-bench-filter]");
    if (!list || !tabs.length) return;

    function render(filter) {
      const visible = AUDIT_ITEMS.filter(function (item) {
        return filter === "all" || item.kind === filter;
      });
      list.innerHTML = visible
        .map(function (item) {
          const isNoise = item.kind === "noise";
          const tagClass = isNoise ? "noise" : "qualified";
          const tagLabel = isNoise ? "Dropped · $0" : "Qualified · " + item.charge;
          return (
            '<li class="bench-row' + (isNoise ? " is-noise" : "") + '">' +
            '<div><p class="bench-row-title">' + escapeHtml(item.title) + "</p>" +
            '<p class="bench-row-sub">' + escapeHtml(item.source) + " · " + escapeHtml(item.summary) + "</p></div>" +
            '<span class="status-tag ' + tagClass + '">' + escapeHtml(tagLabel) + "</span>" +
            "</li>"
          );
        })
        .join("");
    }

    tabs.forEach(function (btn) {
      btn.addEventListener("click", function () {
        tabs.forEach(function (b) {
          b.setAttribute("aria-selected", b === btn ? "true" : "false");
        });
        render(btn.getAttribute("data-bench-filter") || "all");
      });
    });

    render("all");
  }

  // Sample JSON Explorer
  function initSampleExplorer() {
    const pre = document.getElementById("json-output");
    const sourceSel = document.getElementById("filter-source");
    const statusToggle = document.getElementById("toggle-status");
    const copyBtn = document.getElementById("copy-json-btn");
    if (!pre || !sourceSel || !statusToggle) return;

    let sampleData = FALLBACK_SAMPLE;

    function renderJson() {
      const source = sourceSel.value;
      const includeStatus = statusToggle.checked;
      const filtered = sampleData.items.filter(function (row) {
        if (!includeStatus && row.rowType === "source_status") return false;
        if (source !== "all" && row.source !== source) return false;
        return true;
      });
      pre.textContent = JSON.stringify(filtered, null, 2);
    }

    sourceSel.addEventListener("change", renderJson);
    statusToggle.addEventListener("change", renderJson);

    if (copyBtn) {
      copyBtn.addEventListener("click", function () {
        const text = pre.textContent || "";
        const markDone = function (label) {
          copyBtn.textContent = label;
          window.setTimeout(function () {
            copyBtn.textContent = "Copy JSON";
          }, 1500);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(
            function () { markDone("Copied"); },
            function () { markDone("JSON ready"); }
          );
        } else {
          markDone("JSON ready");
        }
      });
    }

    renderJson();

    fetch("./sample-output.json")
      .then(function (r) {
        return r.ok ? r.json() : null;
      })
      .then(function (data) {
        if (data && Array.isArray(data.items)) {
          sampleData = data;
          renderJson();
        }
      })
      .catch(function () {
        // keep inline fallback sample
      });
  }

  // Monthly Cost Calculator (derived strictly from PRICING constant)
  function initCostCalculator(attr) {
    const runsInput = document.getElementById("calc-runs");
    const leadsInput = document.getElementById("calc-leads");
    const runsVal = document.getElementById("calc-runs-val");
    const leadsVal = document.getElementById("calc-leads-val");
    const ppeOut = document.getElementById("calc-ppe-total");
    const savingsOut = document.getElementById("calc-savings");
    const tablePpeCell = document.getElementById("table-ppe-price");
    if (!runsInput || !leadsInput || !ppeOut || !savingsOut) return;

    function update() {
      const runs = Number(runsInput.value) || 30;
      const leads = Number(leadsInput.value) || 100;
      const total = runs * PRICING.startUsd + leads * PRICING.leadUsd;
      const syftenSave = Math.max(0, PRICING.competitors[0].monthlyUsd - total);

      if (runsVal) runsVal.textContent = runs + " runs";
      if (leadsVal) leadsVal.textContent = leads + " leads";
      ppeOut.textContent = "$" + total.toFixed(2);
      savingsOut.textContent = "$" + syftenSave.toFixed(2);
      if (tablePpeCell) tablePpeCell.textContent = "$" + total.toFixed(2) + "/mo";
    }

    runsInput.addEventListener("input", update);
    leadsInput.addEventListener("input", update);
    update();

    // Emit pricing_view once when calculator enters viewport
    if ("IntersectionObserver" in window) {
      const calcSection = document.getElementById("cost-math");
      if (calcSection) {
        let fired = false;
        const obs = new IntersectionObserver(function (entries) {
          if (!fired && entries.some(function (e) { return e.isIntersecting; })) {
            fired = true;
            window.dataLayer = window.dataLayer || [];
            window.dataLayer.push({
              event: "pricing_view",
              ie_session_id: attr.ie_sid,
              gclid: attr.gclid || null
            });
            obs.disconnect();
          }
        }, { threshold: 0.2 });
        obs.observe(calcSection);
      }
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  document.addEventListener("DOMContentLoaded", function () {
    const attr = captureAttribution();
    initAuditBench();
    initSampleExplorer();
    initCostCalculator(attr);
  });
})();
