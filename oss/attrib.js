(function () {
  "use strict";

  // First-party attribution for the OSS starter pages: captures gclid and utm values
  // from the landing URL, stores them in sessionStorage and a first-party cookie, and
  // copies them onto outbound Gumroad checkout links.
  var KEYS = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "msclkid"];
  var STORE_KEY = "ie_oss_attr_v1";
  var COOKIE_NAME = "ie_oss_attr";

  function readCookie() {
    try {
      var parts = document.cookie ? document.cookie.split("; ") : [];
      for (var i = 0; i < parts.length; i++) {
        var pair = parts[i].split("=");
        if (pair[0] === COOKIE_NAME) {
          var parsed = JSON.parse(decodeURIComponent(pair.slice(1).join("=")));
          if (parsed && typeof parsed === "object") return parsed;
        }
      }
    } catch (e) {}
    return {};
  }

  function readState() {
    var out = readCookie();
    try {
      var raw = window.sessionStorage.getItem(STORE_KEY);
      if (raw) {
        var parsed = JSON.parse(raw);
        if (parsed && typeof parsed === "object") {
          Object.keys(parsed).forEach(function (k) {
            if (out[k] === undefined) out[k] = parsed[k];
          });
        }
      }
    } catch (e) {}
    return out;
  }

  function saveState(state) {
    try {
      window.sessionStorage.setItem(STORE_KEY, JSON.stringify(state));
    } catch (e) {}
    try {
      document.cookie = COOKIE_NAME + "=" + encodeURIComponent(JSON.stringify(state)) +
        "; path=/; max-age=7776000; SameSite=Lax";
    } catch (e) {}
  }

  function capture() {
    var state = readState();
    var changed = false;
    var params = new URLSearchParams(window.location.search || "");
    KEYS.forEach(function (key) {
      var value = params.get(key);
      if (value && value.trim()) {
        state[key] = value.trim().slice(0, 200);
        changed = true;
      }
    });
    if (changed) saveState(state);
    return state;
  }

  var attr = capture();
  window.dataLayer = window.dataLayer || [];
  window.dataLayer.push(Object.assign({
    event: "pricing_view",
    page: window.location.pathname,
    product: "b2b-recruiting-sourcing-ops-pack",
    price: 79,
    currency: "USD"
  }, attr));

  function decorateLink(link) {
    var base = link.getAttribute("data-base-href") || link.getAttribute("href");
    if (!base) return;
    link.setAttribute("data-base-href", base);
    try {
      var url = new URL(base, window.location.href);
      if (url.hostname !== "benthepythondev.gumroad.com") return;
      KEYS.forEach(function (key) {
        if (attr[key]) url.searchParams.set(key, attr[key]);
      });
      link.href = url.toString();
    } catch (e) {}
    link.addEventListener("click", function () {
      window.dataLayer = window.dataLayer || [];
      window.dataLayer.push(Object.assign({
        event: "checkout_start",
        cta: link.getAttribute("data-cta") || "cta",
        product: link.getAttribute("data-product") || "b2b-recruiting-sourcing-ops-pack",
        price: 79,
        currency: "USD"
      }, attr));
    });
  }

  function decorateAll() {
    var links = document.querySelectorAll('a[href^="https://benthepythondev.gumroad.com/"]');
    Array.prototype.forEach.call(links, decorateLink);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", decorateAll);
  } else {
    decorateAll();
  }

  window.IEAttrib = {
    keys: KEYS,
    get: function () { return attr; }
  };
})();
