/* Renders the committed sample run in the hero inspector: filter the 19 accepted
   jobs, select one, and inspect the normalized JSON the CLI would write.
   Supports localized UI labels via window.JOB_OPS_I18N and custom JSON path via
   data-sample-url on #sample-list. */
(function (global) {
  "use strict";

  var DEFAULTS = {
    untitled: "(untitled job)",
    employerMissing: "employer not provided",
    notProvided: "not provided",
    remoteLabel: "remote",
    yes: "yes",
    no: "no",
    fields: {
      city: "City",
      region: "Region",
      remote: "Remote",
      fullTime: "Full time",
      salary: "Salary",
      published: "Published",
    },
    showing: "Showing {shown} of {total} accepted jobs",
    empty: "No sample jobs match this filter.",
    unavailableTitle: "Sample run unavailable",
    unavailableSub: "The committed sample_run.json could not load. The tables below carry the same numbers.",
  };

  var detail, list, search, count, jobs = [], selectedId = null, i18n = DEFAULTS;

  function loadI18n() {
    var custom = global.JOB_OPS_I18N;
    if (!custom || typeof custom !== "object") return DEFAULTS;
    var fields = {};
    var k;
    for (k in DEFAULTS.fields) {
      if (Object.prototype.hasOwnProperty.call(DEFAULTS.fields, k)) {
        fields[k] = (custom.fields && custom.fields[k]) ? custom.fields[k] : DEFAULTS.fields[k];
      }
    }
    return {
      untitled: custom.untitled || DEFAULTS.untitled,
      employerMissing: custom.employerMissing || DEFAULTS.employerMissing,
      notProvided: custom.notProvided || DEFAULTS.notProvided,
      remoteLabel: custom.remoteLabel || DEFAULTS.remoteLabel,
      yes: custom.yes || DEFAULTS.yes,
      no: custom.no || DEFAULTS.no,
      fields: fields,
      showing: custom.showing || DEFAULTS.showing,
      empty: custom.empty || DEFAULTS.empty,
      unavailableTitle: custom.unavailableTitle || DEFAULTS.unavailableTitle,
      unavailableSub: custom.unavailableSub || DEFAULTS.unavailableSub,
    };
  }

  function el(tag, className, text) {
    var node = global.document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function money(job) {
    return job.salary ? job.salary + " " + job.currency : i18n.notProvided;
  }

  function filtered() {
    var query = (search && search.value ? search.value : "").trim().toLowerCase();
    if (!query) return jobs;
    return jobs.filter(function (job) {
      return [job.job_id, job.title, job.employer, job.city, job.region, job.occupation]
        .join(" ")
        .toLowerCase()
        .indexOf(query) !== -1;
    });
  }

  function renderDetail(job) {
    if (!job) return;
    detail.textContent = "";
    detail.appendChild(el("h3", null, job.title || i18n.untitled));
    detail.appendChild(el("p", "sub", job.job_id + " / " + (job.employer || i18n.employerMissing)));

    var facts = el("dl", "insp-facts");
    [
      [i18n.fields.city, job.city || i18n.notProvided],
      [i18n.fields.region, job.region || i18n.notProvided],
      [i18n.fields.remote, job.remote ? i18n.yes : i18n.no],
      [i18n.fields.fullTime, job.full_time ? i18n.yes : i18n.no],
      [i18n.fields.salary, money(job)],
      [i18n.fields.published, job.published_at || i18n.notProvided],
    ].forEach(function (pair) {
      var wrap = el("div");
      wrap.appendChild(el("dt", null, pair[0]));
      wrap.appendChild(el("dd", null, pair[1]));
      facts.appendChild(wrap);
    });
    detail.appendChild(facts);
    detail.appendChild(el("pre", "insp-code", JSON.stringify(job, null, 2)));
  }

  function renderList() {
    if (!list) return;
    var rows = filtered();
    list.textContent = "";
    if (count) {
      count.textContent = i18n.showing
        .replace("{shown}", String(rows.length))
        .replace("{total}", String(jobs.length));
    }
    if (!rows.length) {
      list.appendChild(el("p", "insp-empty", i18n.empty));
      return;
    }
    if (!selectedId || !rows.some(function (job) { return job.job_id === selectedId; })) {
      selectedId = rows[0].job_id;
    }
    rows.forEach(function (job) {
      var button = el("button", "insp-row");
      button.type = "button";
      button.setAttribute("data-job-id", job.job_id);
      button.setAttribute("aria-pressed", job.job_id === selectedId ? "true" : "false");
      button.appendChild(el("span", "id", job.job_id));
      button.appendChild(el("span", "price", job.remote ? i18n.remoteLabel : job.city));
      button.appendChild(el("span", "meta", job.title || i18n.untitled));
      button.addEventListener("click", function () {
        selectedId = job.job_id;
        renderList();
        renderDetail(job);
      });
      list.appendChild(button);
    });
    var chosen = jobs.filter(function (job) { return job.job_id === selectedId; })[0];
    renderDetail(chosen);
  }

  function init() {
    i18n = loadI18n();
    detail = global.document.getElementById("inspector-detail");
    list = global.document.getElementById("sample-list");
    search = global.document.getElementById("sample-search");
    count = global.document.getElementById("sample-count");
    if (!detail || !list) return;
    if (search) search.addEventListener("input", renderList);
    var sampleUrl = list.getAttribute("data-sample-url") || "examples/sample_run.json";
    fetch(sampleUrl)
      .then(function (response) {
        if (!response.ok) throw new Error("HTTP " + response.status);
        return response.json();
      })
      .then(function (data) {
        jobs = Array.isArray(data.jobs) ? data.jobs : [];
        renderList();
      })
      .catch(function () {
        detail.textContent = "";
        detail.appendChild(el("h3", null, i18n.unavailableTitle));
        detail.appendChild(el("p", "sub", i18n.unavailableSub));
      });
  }

  global.JobOpsSample = { init: init };

  if (global.document) {
    if (global.document.readyState === "loading") {
      global.document.addEventListener("DOMContentLoaded", init);
    } else {
      init();
    }
  }
})(typeof window !== "undefined" ? window : globalThis);
