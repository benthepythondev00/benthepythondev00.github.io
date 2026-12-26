// Shared across the localized buyer pages. No network calls.
(() => {
  "use strict";
  const key = "ie_b2b_enrichment_attr";
  const fields = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];
  const query = new URLSearchParams(location.search);
  const params = {};

  function savedParams() {
    try {
      const saved = JSON.parse(localStorage.getItem(key));
      if (saved && typeof saved === "object") return saved;
    } catch { /* Storage unavailable or invalid. */ }
    try {
      const cookie = document.cookie.split("; ").find(item => item.startsWith(key + "="));
      if (cookie) return JSON.parse(decodeURIComponent(cookie.slice(key.length + 1))) || {};
    } catch { /* Cookies unavailable or invalid. */ }
    return {};
  }

  const saved = savedParams();
  for (const field of fields) {
    const value = query.get(field) || saved[field];
    if (typeof value === "string" && value.trim()) params[field] = value.trim();
  }
  if (Object.keys(params).length) {
    const raw = JSON.stringify(params);
    try { localStorage.setItem(key, raw); } catch { /* Use cookie or memory. */ }
    try {
      document.cookie = key + "=" + encodeURIComponent(raw) +
        "; Path=/i18n-b2b-lead-enrichment-ops-pack/; Max-Age=7776000; SameSite=Lax";
    } catch { /* The current page still has params. */ }
  }

  const sessionKey = "ie_b2b_enrichment_session";
  let sessionId;
  try { sessionId = localStorage.getItem(sessionKey); } catch { /* Use memory. */ }
  if (!sessionId) {
    sessionId = window.crypto?.randomUUID?.() || Date.now() + "-" + Math.random().toString(36).slice(2);
    try { localStorage.setItem(sessionKey, sessionId); } catch { /* Use memory. */ }
  }
  window.IEAttrib = { get: () => ({ ...params }) };

  function emit(event, extra = {}) {
    window.dataLayer.push({
      event, session_id: sessionId, page: location.pathname, locale: document.documentElement.lang,
      product: "b2b-lead-enrichment-ops-pack", price: 129, currency: "USD", ...params, ...extra
    });
  }

  for (const link of document.querySelectorAll("a[data-gumroad]")) {
    const url = new URL(link.href);
    for (const [field, value] of Object.entries(params)) url.searchParams.set(field, value);
    link.href = url.href;
    link.addEventListener("click", () => emit("checkout_start", { cta: link.dataset.cta }));
  }
  emit("pricing_view");
})();
