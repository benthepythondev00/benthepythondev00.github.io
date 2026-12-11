(function (global) {
  "use strict";

  const STORAGE_KEY = "ie_books_attrib_v1";
  const TRACKED_KEYS = [
    "gclid",
    "utm_source",
    "utm_medium",
    "utm_campaign",
    "utm_term",
    "utm_content",
  ];

  function readSaved() {
    try {
      const raw = global.sessionStorage.getItem(STORAGE_KEY);
      if (!raw) return {};
      const parsed = JSON.parse(raw);
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (_) {
      return {};
    }
  }

  function writeSaved(params) {
    try {
      global.sessionStorage.setItem(STORAGE_KEY, JSON.stringify(params));
    } catch (_) {
      // Ignore storage failures in restricted contexts.
    }
  }

  function captureAttribution() {
    const saved = readSaved();
    const search = new URLSearchParams(global.location ? global.location.search : "");
    let updated = false;
    for (const key of TRACKED_KEYS) {
      const val = search.get(key);
      if (val && val.trim()) {
        saved[key] = val.trim().slice(0, 180);
        updated = true;
      }
    }
    if (updated) {
      writeSaved(saved);
    }
    return saved;
  }

  function decorateGumroadUrl(rawUrl, extra) {
    const url = new URL(rawUrl);
    if (url.hostname !== "benthepythondev.gumroad.com") {
      return rawUrl;
    }
    const stored = captureAttribution();
    const merged = Object.assign({}, stored, extra || {});
    for (const key of TRACKED_KEYS) {
      if (merged[key] && !url.searchParams.has(key)) {
        url.searchParams.set(key, String(merged[key]));
      }
    }
    return url.toString();
  }

  function decorateAllLinks(root) {
    const scope = root || global.document;
    if (!scope || !scope.querySelectorAll) return;
    const links = scope.querySelectorAll('a[href^="https://benthepythondev.gumroad.com/"]');
    for (const link of links) {
      const base = link.getAttribute("data-base-href") || link.getAttribute("href");
      if (!base) continue;
      link.setAttribute("data-base-href", base);
      link.setAttribute("href", decorateGumroadUrl(base));
    }
  }

  global.BooksAttrib = {
    TRACKED_KEYS,
    captureAttribution,
    decorateGumroadUrl,
    decorateAllLinks,
  };

  if (global.document) {
    if (global.document.readyState === "loading") {
      global.document.addEventListener("DOMContentLoaded", function () {
        captureAttribution();
        decorateAllLinks(global.document);
      });
    } else {
      captureAttribution();
      decorateAllLinks(global.document);
    }
  }
})(typeof window !== "undefined" ? window : globalThis);
