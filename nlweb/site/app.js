(function () {
  "use strict";

  var TOUCH_KEY = "fb_touch";
  var TRACK_KEYS = ["gclid", "utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"];

  function readTouch() {
    try {
      return JSON.parse(localStorage.getItem(TOUCH_KEY) || "{}") || {};
    } catch (e) {
      return {};
    }
  }

  function captureTouch() {
    var params = new URLSearchParams(window.location.search);
    var touch = readTouch();
    var changed = false;
    TRACK_KEYS.forEach(function (key) {
      var value = params.get(key);
      if (value) {
        touch[key] = value;
        changed = true;
      }
    });
    if (changed) {
      try {
        localStorage.setItem(TOUCH_KEY, JSON.stringify(touch));
      } catch (e) {
        /* storage can be blocked; attribution still works for the current page */
      }
    }
    return touch;
  }

  function applyTouch(touch) {
    var links = document.querySelectorAll("a[data-checkout]");
    links.forEach(function (link) {
      try {
        var url = new URL(link.getAttribute("href"));
        if (touch.gclid) url.searchParams.set("gclid", touch.gclid);
        ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content"].forEach(function (key) {
          if (touch[key] && !url.searchParams.get(key)) url.searchParams.set(key, touch[key]);
        });
        link.setAttribute("href", url.toString());
      } catch (e) {
        /* leave the checked-in URL untouched */
      }
    });
  }

  function renderResult(payload, elapsedMs) {
    var meta = document.getElementById("response-meta");
    var out = document.getElementById("ask-output");
    if (!out) return;
    var type = payload && payload._meta && payload._meta.response_type;
    var count = payload && Array.isArray(payload.results)
      ? payload.results.filter(function (item) { return item && item["@type"] === "SoftwareApplication"; }).length
      : 0;
    if (meta) {
      if (type === "answer") meta.textContent = "200 OK, answer, " + count + " pack" + (count === 1 ? "" : "s") + ", " + elapsedMs + " ms";
      else if (type === "elicitation") meta.textContent = "200 OK, elicitation, " + elapsedMs + " ms";
      else if (type === "failure") meta.textContent = "200 OK, failure (" + (payload.error && payload.error.code) + "), " + elapsedMs + " ms";
      else meta.textContent = "Response, " + elapsedMs + " ms";
    }
    out.textContent = JSON.stringify(payload, null, 2);
  }

  function showError(message) {
    var meta = document.getElementById("response-meta");
    var out = document.getElementById("ask-output");
    if (meta) meta.textContent = "Request failed";
    if (out) out.textContent = message;
  }

  async function runQuery(text) {
    var meta = document.getElementById("response-meta");
    var out = document.getElementById("ask-output");
    if (!text || !text.trim()) return;
    if (meta) meta.textContent = "Sending request...";
    if (out) out.textContent = "Waiting for POST /ask...";
    var started = performance.now();
    try {
      var response = await fetch("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json", Accept: "application/json" },
        body: JSON.stringify({
          query: { text: text.trim() },
          prefer: { mode: "list, summarize", response_format: "conversational_search" }
        })
      });
      var payload = await response.json();
      renderResult(payload, Math.round(performance.now() - started));
      if (!response.ok && payload && payload._meta) {
        if (meta) meta.textContent = response.status + " " + (payload.error && payload.error.code ? payload.error.code : "error") + ", " + Math.round(performance.now() - started) + " ms";
      }
    } catch (error) {
      showError("Network error calling POST /ask: " + error.message);
    }
  }

  function init() {
    applyTouch(captureTouch());

    var form = document.getElementById("ask-form");
    var input = document.getElementById("ask-input");
    if (form && input) {
      form.addEventListener("submit", function (event) {
        event.preventDefault();
        runQuery(input.value);
      });
    }
    document.querySelectorAll(".sample").forEach(function (button) {
      button.addEventListener("click", function () {
        if (input) input.value = button.getAttribute("data-q") || "";
        runQuery(button.getAttribute("data-q") || "");
      });
    });
    var copy = document.getElementById("copy-json");
    if (copy) {
      copy.addEventListener("click", async function () {
        var out = document.getElementById("ask-output");
        if (!out) return;
        try {
          await navigator.clipboard.writeText(out.textContent || "");
          copy.textContent = "Copied";
          setTimeout(function () { copy.textContent = "Copy JSON"; }, 1200);
        } catch (e) {
          copy.textContent = "Select and copy";
        }
      });
    }
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
