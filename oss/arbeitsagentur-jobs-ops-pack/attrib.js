/* First-party ad attribution for the job-ops starter page: capture gclid and utm_*
   on arrival, keep the latest touch in localStorage plus a cookie fallback, and append
   the saved values to every outbound Gumroad and guide CTA marked with data-attrib.
   Also emits pricing_view and checkout_start events to dataLayer. */
(function (global) {
  "use strict";

  var STORAGE_KEY = "ie_jobops_attr";
  var COOKIE_KEY = "ie_jobops_attr";
  var SESSION_KEY = "ie_jobops_session";
  var TRACKED_KEYS = [
    "gclid",
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
  ];

  function readCookie() {
    try {
      var parts = global.document.cookie ? global.document.cookie.split("; ") : [];
      for (var i = 0; i < parts.length; i++) {
        var pair = parts[i].split("=");
        if (pair[0] === COOKIE_KEY) {
          return JSON.parse(decodeURIComponent(pair.slice(1).join("=")));
        }
      }
    } catch (_) {
      // Ignore unreadable or malformed cookie values.
    }
    return {};
  }

  function readSaved() {
    var saved = {};
    try {
      var raw = global.localStorage.getItem(STORAGE_KEY);
      if (raw) saved = JSON.parse(raw);
    } catch (_) {
      saved = {};
    }
    if (!saved || typeof saved !== "object" || !Object.keys(saved).length) {
      saved = readCookie();
    }
    return saved && typeof saved === "object" ? saved : {};
  }

  function writeSaved(params) {
    try {
      global.localStorage.setItem(STORAGE_KEY, JSON.stringify(params));
    } catch (_) {
      // Storage can be blocked; the cookie below is the fallback.
    }
    try {
      global.document.cookie =
        COOKIE_KEY + "=" + encodeURIComponent(JSON.stringify(params)) +
        ";path=/;max-age=7776000;SameSite=Lax";
    } catch (_) {
      // Cookie writes can also be blocked; the in-memory object still decorates this page.
    }
  }

  function captureAttribution(search) {
    var saved = readSaved();
    var query = new URLSearchParams(search != null ? search : (global.location ? global.location.search : ""));
    var changed = false;
    for (var i = 0; i < TRACKED_KEYS.length; i++) {
      var key = TRACKED_KEYS[i];
      var value = query.get(key);
      if (value && value.trim()) {
        saved[key] = value.trim().slice(0, 180);
        changed = true;
      }
    }
    if (changed) writeSaved(saved);
    return saved;
  }

  function decorateUrl(rawUrl, stored) {
    var url = new URL(rawUrl);
    var attrs = stored || captureAttribution();
    for (var i = 0; i < TRACKED_KEYS.length; i++) {
      var key = TRACKED_KEYS[i];
      if (attrs[key]) url.searchParams.set(key, String(attrs[key]));
    }
    return url.toString();
  }

  function decorateAllLinks(root) {
    var scope = root || global.document;
    if (!scope || !scope.querySelectorAll) return;
    var stored = captureAttribution();
    var links = scope.querySelectorAll("a[data-attrib]");
    for (var i = 0; i < links.length; i++) {
      var link = links[i];
      var base = link.getAttribute("data-base-href") || link.getAttribute("href");
      if (!base) continue;
      link.setAttribute("data-base-href", base);
      link.setAttribute("href", decorateUrl(base, stored));
    }
  }

  function sessionId() {
    var id = null;
    try {
      id = global.localStorage.getItem(SESSION_KEY);
      if (!id) {
        id = (global.crypto && global.crypto.randomUUID)
          ? global.crypto.randomUUID()
          : "s-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);
        global.localStorage.setItem(SESSION_KEY, id);
      }
    } catch (_) {
      id = "s-" + Date.now().toString(36);
    }
    return id;
  }

  function emit(eventName, extra) {
    if (!global.dataLayer) global.dataLayer = [];
    var payload = {
      event: eventName,
      session_id: sessionId(),
      page: "arbeitsagentur-jobs-ops-pack",
      locale: (global.document && global.document.documentElement && global.document.documentElement.lang) || "en",
    };
    var attrs = captureAttribution();
    for (var key in attrs) {
      if (Object.prototype.hasOwnProperty.call(attrs, key)) payload[key] = attrs[key];
    }
    if (extra) {
      for (var name in extra) {
        if (Object.prototype.hasOwnProperty.call(extra, name)) payload[name] = extra[name];
      }
    }
    global.dataLayer.push(payload);
  }

  function init() {
    captureAttribution();
    decorateAllLinks(global.document);
    emit("pricing_view", { product: "arbeitsagentur-jobs-ops-pack", price: 99, currency: "USD" });
    var links = global.document.querySelectorAll("a[data-gumroad]");
    for (var i = 0; i < links.length; i++) {
      links[i].addEventListener("click", function () {
        emit("checkout_start", {
          cta: this.getAttribute("data-cta") || "gumroad",
          product: "arbeitsagentur-jobs-ops-pack",
          price: 99,
          currency: "USD",
        });
      });
    }
  }

  global.JobOpsAttrib = {
    TRACKED_KEYS: TRACKED_KEYS,
    captureAttribution: captureAttribution,
    decorateUrl: decorateUrl,
    decorateAllLinks: decorateAllLinks,
    sessionId: sessionId,
  };

  if (global.document) {
    if (global.document.readyState === "loading") {
      global.document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }
})(typeof window !== "undefined" ? window : globalThis);
