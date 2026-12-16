/* Renders the committed sample change review: filter the 6 added, changed and
   closed roles, select one, and inspect the changed fields the CLI wrote. */
(function (global) {
  "use strict";

  var detail, list, search, count, changes = [], selectedId = null;

  function el(tag, className, text) {
    var node = global.document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function money(change) {
    return change.salary ? change.salary + " " + change.currency : "not provided";
  }

  function label(change) {
    return change.title || "(untitled role)";
  }

  function filtered() {
    var query = (search && search.value ? search.value : "").trim().toLowerCase();
    if (!query) return changes;
    return changes.filter(function (change) {
      return [change.job_id, change.title, change.employer, change.change_type]
        .join(" ")
        .toLowerCase()
        .indexOf(query) !== -1;
    });
  }

  function renderDetail(change) {
    if (!change) return;
    detail.textContent = "";
    detail.appendChild(el("h3", null, label(change)));
    detail.appendChild(el("p", "sub", change.job_id + " / " + change.change_type + " / " + (change.employer || "employer not provided")));

    var facts = el("dl", "insp-facts");
    [
      ["Country", change.country || "not provided"],
      ["City", change.city || "not provided"],
      ["Remote", change.remote ? "yes" : "no"],
      ["Visa sponsorship", change.visa_sponsorship ? "yes" : "no"],
      ["Salary", money(change)],
      ["Closes", change.closes_at || "not provided"],
    ].forEach(function (pair) {
      var wrap = el("div");
      wrap.appendChild(el("dt", null, pair[0]));
      wrap.appendChild(el("dd", null, pair[1]));
      facts.appendChild(wrap);
    });
    detail.appendChild(facts);

    var fields = Object.keys(change.changed_fields || {});
    if (fields.length) {
      var diff = el("ul", "insp-diff");
      fields.forEach(function (field) {
        var values = change.changed_fields[field];
        diff.appendChild(el("li", null, field + ": " + String(values.from) + " -> " + String(values.to)));
      });
      detail.appendChild(diff);
    } else {
      detail.appendChild(el("p", "insp-empty", "No field changes for this role."));
    }
    detail.appendChild(el("pre", "insp-code", JSON.stringify(change, null, 2)));
  }

  function renderList() {
    if (!list) return;
    var rows = filtered();
    list.textContent = "";
    if (count) count.textContent = "Showing " + rows.length + " of " + changes.length + " changes";
    if (!rows.length) {
      list.appendChild(el("p", "insp-empty", "No changes match this filter."));
      return;
    }
    if (!selectedId || !rows.some(function (change) { return change.job_id === selectedId; })) {
      selectedId = rows[0].job_id;
    }
    rows.forEach(function (change) {
      var button = el("button", "insp-row");
      button.type = "button";
      button.setAttribute("data-job-id", change.job_id);
      button.setAttribute("data-change-type", change.change_type);
      button.setAttribute("aria-pressed", change.job_id === selectedId ? "true" : "false");
      button.appendChild(el("span", "id", change.job_id));
      button.appendChild(el("span", "price", change.change_type));
      button.appendChild(el("span", "meta", label(change) + " @ " + (change.employer || "unknown employer")));
      button.addEventListener("click", function () {
        selectedId = change.job_id;
        renderList();
        renderDetail(change);
      });
      list.appendChild(button);
    });
    var chosen = rows.filter(function (change) { return change.job_id === selectedId; })[0];
    renderDetail(chosen);
  }

  function init() {
    detail = global.document.getElementById("inspector-detail");
    list = global.document.getElementById("sample-list");
    search = global.document.getElementById("sample-search");
    count = global.document.getElementById("sample-count");
    if (!detail || !list) return;
    if (search) search.addEventListener("input", renderList);
    fetch("examples/sample_review.json")
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        changes = Array.isArray(data.changes) ? data.changes : [];
        renderList();
      })
      .catch(function () {
        detail.textContent = "";
        detail.appendChild(el("h3", null, "Sample review unavailable"));
        detail.appendChild(el("p", "sub", "The committed sample_review.json could not load. The tables below carry the same numbers."));
      });
  }

  global.RelocateOpsSample = { init: init };

  if (global.document) {
    if (global.document.readyState === "loading") {
      global.document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }
})(typeof window !== "undefined" ? window : globalThis);
