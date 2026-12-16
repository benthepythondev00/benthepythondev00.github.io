/* Renders the committed sample run (from cl-ops on examples/sample_listings.csv)
   as an accessible row picker and detail panel. Data comes from #cl-sample-data. */
(function () {
  "use strict";

  var dataNode = document.getElementById("cl-sample-data");
  var list = document.getElementById("sample-list");
  var detail = document.getElementById("inspector-detail");
  if (!dataNode || !list || !detail) return;

  var data;
  try {
    data = JSON.parse(dataNode.textContent || "{}");
  } catch (_) {
    return;
  }
  var rows = Array.isArray(data.rows) ? data.rows : [];
  if (!rows.length) return;

  function money(value) {
    if (value == null || value === "") return "not available";
    var n = Number(value);
    if (!isFinite(n)) return String(value);
    return "$" + n.toLocaleString("en-US", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  function pct(value) {
    if (value == null) return "not compared";
    var n = Number(value);
    if (!isFinite(n)) return String(value);
    return (n > 0 ? "+" : "") + n.toFixed(1) + "%";
  }

  function esc(text) {
    return String(text == null ? "" : text)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function flagOf(row) {
    if (row.possible_scam) return { label: "possible scam", cls: "scam" };
    if (row.is_deal) return { label: "deal", cls: "deal" };
    return { label: "no flag", cls: "none" };
  }

  function renderDetail(row) {
    var flag = flagOf(row);
    var group = row.median_group || "no comparable group";
    var comps = data.median_groups && data.median_groups[group] ? data.median_groups[group].comps : null;
    var pctValue = row.price_vs_median_pct;
    var meter = "";
    if (pctValue != null && isFinite(Number(pctValue))) {
      var clamped = Math.max(-60, Math.min(20, Number(pctValue)));
      var pos = ((clamped + 60) / 80) * 100;
      var left = Math.min(50, pos);
      var width = Math.abs(pos - 50);
      var cls = Number(pctValue) < 0 ? "" : " up";
      meter =
        '<div class="meter" aria-hidden="true">' +
          '<div class="meter-track">' +
            '<span class="meter-zero"></span>' +
            '<span class="meter-fill' + cls + '" style="left:' + left.toFixed(1) + '%;width:' + width.toFixed(1) + '%"></span>' +
          '</div>' +
          '<div class="meter-labels"><span>-60%</span><span>median</span><span>+20%</span></div>' +
        '</div>';
    }

    var snippet = JSON.stringify({
      listing_id: row.listing_id,
      price: row.price,
      median_group: row.median_group,
      group_median: row.group_median,
      price_vs_median_pct: row.price_vs_median_pct,
      is_deal: row.is_deal,
      possible_scam: row.possible_scam,
      lead_score: row.lead_score,
    }, null, 2);

    detail.innerHTML =
      '<h3>' + esc(row.title || row.listing_id) + '</h3>' +
      '<p class="sub">' + esc(row.listing_id) + ', ' + esc(row.category) + ', ' + esc(row.neighborhood || "no neighborhood") + ', ' + esc(row.city || "no city") + '</p>' +
      '<dl class="insp-facts">' +
        '<div><dt>Price</dt><dd>' + esc(money(row.price)) + '</dd></div>' +
        '<div><dt>Median</dt><dd>' + esc(row.group_median != null ? money(row.group_median) : "no median") + '</dd></div>' +
        '<div><dt>Vs median</dt><dd>' + esc(pct(row.price_vs_median_pct)) + '</dd></div>' +
        '<div><dt>Lead score</dt><dd>' + esc(row.lead_score) + ' / 100</dd></div>' +
        '<div style="grid-column:1 / -1"><dt>Median group</dt><dd>' + esc(group) + (comps != null ? ' (' + comps + ' comps)' : '') + '</dd></div>' +
      '</dl>' +
      meter +
      '<p class="sub" style="margin-bottom:6px"><span class="tag ' + flag.cls + '">' + flag.label + '</span></p>' +
      '<pre class="insp-code" aria-label="Normalized listing JSON">' + esc(snippet) + '</pre>';
  }

  var buttons = [];
  function select(id) {
    var chosen = null;
    for (var i = 0; i < rows.length; i++) {
      if (rows[i].listing_id === id) chosen = rows[i];
    }
    if (!chosen) return;
    for (var j = 0; j < buttons.length; j++) {
      buttons[j].setAttribute("aria-pressed", buttons[j].getAttribute("data-id") === id ? "true" : "false");
    }
    renderDetail(chosen);
  }

  rows.forEach(function (row) {
    var flag = flagOf(row);
    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "insp-row";
    btn.setAttribute("data-id", row.listing_id);
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML =
      '<span class="id">' + esc(row.listing_id) + '</span>' +
      '<span class="price">' + esc(money(row.price)) + '</span>' +
      '<span class="meta"><span class="tag ' + flag.cls + '">' + flag.label + '</span>' +
      '<span>' + esc(row.price_vs_median_pct != null ? pct(row.price_vs_median_pct) : "score " + row.lead_score) + '</span></span>';
    btn.addEventListener("click", function () { select(row.listing_id); });
    list.appendChild(btn);
    buttons.push(btn);
  });

  var initial = "CL-1006";
  var hasInitial = rows.some(function (row) { return row.listing_id === initial; });
  select(hasInitial ? initial : rows[0].listing_id);
})();
