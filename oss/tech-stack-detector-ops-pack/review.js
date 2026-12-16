/* Renders the committed sample scan in the hero inspector: filter the 8 scanned
   sites, select one, and inspect its detected technologies with confidence,
   version, signal type and evidence. */
(function (global) {
  "use strict";

  var detail, list, search, count;
  var sites = [];
  var detections = [];
  var selectedDomain = null;

  function el(tag, className, text) {
    var node = global.document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function detectionsFor(domain) {
    return detections.filter(function (row) { return row.domain === domain; });
  }

  function filtered() {
    var query = (search && search.value ? search.value : "").trim().toLowerCase();
    if (!query) return sites;
    return sites.filter(function (site) {
      if (site.domain.toLowerCase().indexOf(query) !== -1) return true;
      return detectionsFor(site.domain).some(function (row) {
        return (row.technology + " " + row.category).toLowerCase().indexOf(query) !== -1;
      });
    });
  }

  function renderDetail(site) {
    if (!site) return;
    detail.textContent = "";
    detail.appendChild(el("h3", null, site.domain));
    detail.appendChild(el("p", "sub", site.technology_count + " technologies" + (site.status_code ? " / HTTP " + site.status_code : "")));
    var rows = detectionsFor(site.domain);
    if (!rows.length) {
      detail.appendChild(el("p", "sub", "No catalog signatures matched the signals in this snapshot."));
      return;
    }
    var container = el("div", "det-list");
    rows.forEach(function (row) {
      var item = el("div", "det-row");
      var head = el("div", "det-head");
      head.appendChild(el("strong", null, row.technology));
      head.appendChild(el("span", "det-tag", row.category));
      item.appendChild(head);
      var meta = row.confidence + " confidence";
      if (row.version) meta += " / v" + row.version;
      meta += " / " + row.detected_by + ": " + row.evidence;
      item.appendChild(el("span", "det-meta", meta));
      container.appendChild(item);
    });
    detail.appendChild(container);
  }

  function renderList() {
    if (!list) return;
    var rows = filtered();
    list.textContent = "";
    if (count) count.textContent = "Showing " + rows.length + " of " + sites.length + " scanned sites";
    if (!rows.length) {
      list.appendChild(el("p", "insp-empty", "No sample sites match this filter."));
      renderDetail(null);
      detail.textContent = "";
      detail.appendChild(el("h3", null, "No matching site"));
      detail.appendChild(el("p", "sub", "Clear the filter to inspect a scanned site."));
      return;
    }
    if (!selectedDomain || !rows.some(function (site) { return site.domain === selectedDomain; })) {
      selectedDomain = rows[0].domain;
    }
    rows.forEach(function (site) {
      var button = el("button", "insp-row");
      button.type = "button";
      button.setAttribute("data-domain", site.domain);
      button.setAttribute("aria-pressed", site.domain === selectedDomain ? "true" : "false");
      button.appendChild(el("span", "domain", site.domain));
      button.appendChild(el("span", "num", site.technology_count + " tools"));
      button.appendChild(el("span", "meta", site.technologies.slice(0, 4).join(", ")));
      button.addEventListener("click", function () {
        selectedDomain = site.domain;
        renderList();
        renderDetail(site);
      });
      list.appendChild(button);
    });
    var chosen = sites.filter(function (site) { return site.domain === selectedDomain; })[0];
    renderDetail(chosen);
  }

  function init() {
    detail = global.document.getElementById("inspector-detail");
    list = global.document.getElementById("sample-list");
    search = global.document.getElementById("sample-search");
    count = global.document.getElementById("sample-count");
    if (!detail || !list) return;
    if (search) search.addEventListener("input", renderList);
    fetch("sample_scan.json")
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        sites = data.report && Array.isArray(data.report.sites) ? data.report.sites : [];
        detections = Array.isArray(data.detections) ? data.detections : [];
        renderList();
      })
      .catch(function () {
        detail.textContent = "";
        detail.appendChild(el("h3", null, "Sample scan unavailable"));
        detail.appendChild(el("p", "sub", "The committed sample_scan.json could not load. The tables below carry the same numbers."));
      });
  }

  global.StackOpsSample = { init: init };

  if (global.document) {
    if (global.document.readyState === "loading") {
      global.document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }
})(typeof window !== "undefined" ? window : globalThis);
