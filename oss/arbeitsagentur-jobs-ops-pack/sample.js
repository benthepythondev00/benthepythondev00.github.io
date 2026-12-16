/* Renders the committed sample run in the hero inspector: filter the 19 accepted
   jobs, select one, and inspect the normalized JSON the CLI would write. */
(function (global) {
  "use strict";

  var detail, list, search, count, jobs = [], selectedId = null;

  function el(tag, className, text) {
    var node = global.document.createElement(tag);
    if (className) node.className = className;
    if (text != null) node.textContent = text;
    return node;
  }

  function money(job) {
    return job.salary ? job.salary + " " + job.currency : "not provided";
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
    detail.appendChild(el("h3", null, job.title || "(untitled job)"));
    detail.appendChild(el("p", "sub", job.job_id + " / " + (job.employer || "employer not provided")));

    var facts = el("dl", "insp-facts");
    [
      ["City", job.city || "not provided"],
      ["Region", job.region || "not provided"],
      ["Remote", job.remote ? "yes" : "no"],
      ["Full time", job.full_time ? "yes" : "no"],
      ["Salary", money(job)],
      ["Published", job.published_at || "not provided"],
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
    if (count) count.textContent = "Showing " + rows.length + " of " + jobs.length + " accepted jobs";
    if (!rows.length) {
      list.appendChild(el("p", "insp-empty", "No sample jobs match this filter."));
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
      button.appendChild(el("span", "price", job.remote ? "remote" : job.city));
      button.appendChild(el("span", "meta", job.title || "(untitled job)"));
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
    detail = global.document.getElementById("inspector-detail");
    list = global.document.getElementById("sample-list");
    search = global.document.getElementById("sample-search");
    count = global.document.getElementById("sample-count");
    if (!detail || !list) return;
    if (search) search.addEventListener("input", renderList);
    fetch("examples/sample_run.json")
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
        detail.appendChild(el("h3", null, "Sample run unavailable"));
        detail.appendChild(el("p", "sub", "The committed sample_run.json could not load. The tables below carry the same numbers."));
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
