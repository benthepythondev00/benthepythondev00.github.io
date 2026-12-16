/* Interactive UI Controller for SKU Pricing, Margin & MAP Audit Workbench
 * Depends on window.SkuAuditEngine (audit.js). Zero external libraries.
 */
(function () {
  'use strict';

  var E = window.SkuAuditEngine;
  if (!E) return;

  var KEEP_PARAMS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var STORAGE_KEY = 'ie_attr_tool_ecom';

  function captureAttribution() {
    var params = new URLSearchParams(window.location.search);
    var fromUrl = {};
    KEEP_PARAMS.forEach(function (k) {
      var val = params.get(k);
      if (val) fromUrl[k] = val;
    });
    try {
      if (Object.keys(fromUrl).length) {
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(fromUrl));
        sessionStorage.setItem('ie_attr', JSON.stringify(fromUrl));
      }
      var stored = JSON.parse(sessionStorage.getItem(STORAGE_KEY) || sessionStorage.getItem('ie_attr') || '{}');
      return Object.keys(fromUrl).length ? fromUrl : stored;
    } catch (_err) {
      return fromUrl;
    }
  }

  function pushEvent(name, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, payload || {}));
  }

  var attrib = captureAttribution();
  pushEvent('tool_view', Object.assign({ tool: 'tool-ecom-catalog-pricing-pack', product: 'ecom-catalog-pricing-pack', price: 59, currency: 'USD' }, attrib));

  document.querySelectorAll('a[data-cta]').forEach(function (link) {
    try {
      var u = new URL(link.href);
      Object.keys(attrib).forEach(function (k) {
        u.searchParams.set(k, attrib[k]);
      });
      link.href = u.toString();
    } catch (_err) {}
    link.addEventListener('click', function () {
      pushEvent(
        'checkout_start',
        Object.assign(
          {
            cta: link.getAttribute('data-cta'),
            tool: 'tool-ecom-catalog-pricing-pack',
            product: 'ecom-catalog-pricing-pack',
            price: 59,
            currency: 'USD'
          },
          attrib
        )
      );
    });
  });

  // Load canonical 24-row sample from inline <script id="sample-csv-data">
  var sampleEl = document.getElementById('sample-csv-data');
  var SAMPLE_CSV = sampleEl ? sampleEl.textContent.trim() : '';

  var state = {
    rows: [],
    view: 'all',
    query: '',
    marginFloor: 30,
    sourceLabel: '24-SKU generated sample'
  };

  var dom = {
    tbody: document.getElementById('ledger-body'),
    empty: document.getElementById('empty-state'),
    kpiTotal: document.getElementById('kpi-total'),
    kpiMap: document.getElementById('kpi-map'),
    kpiMapNote: document.getElementById('kpi-map-note'),
    kpiSqueeze: document.getElementById('kpi-squeeze'),
    kpiSqueezeNote: document.getElementById('kpi-squeeze-note'),
    kpiAvgMargin: document.getElementById('kpi-avg-margin'),
    kpiAvgGap: document.getElementById('kpi-avg-gap'),
    countAll: document.getElementById('count-all'),
    countMap: document.getElementById('count-map'),
    countSqueeze: document.getElementById('count-squeeze'),
    countRival: document.getElementById('count-rival'),
    countStock: document.getElementById('count-stock'),
    floorInput: document.getElementById('margin-floor-input'),
    searchInput: document.getElementById('sku-search'),
    simStatus: document.getElementById('sim-status'),
    btnSnapMap: document.getElementById('btn-snap-map'),
    btnLiftMargin: document.getElementById('btn-lift-margin'),
    btnResetSim: document.getElementById('btn-reset-sim'),
    btnAddRow: document.getElementById('btn-add-row'),
    btnExportCsv: document.getElementById('btn-export-csv'),
    btnCopyMd: document.getElementById('btn-copy-md'),
    btnPrint: document.getElementById('btn-print'),
    drawer: document.getElementById('import-drawer'),
    btnToggleImport: document.getElementById('btn-toggle-import'),
    btnUploadTrigger: document.getElementById('btn-upload-trigger'),
    btnCloseImport: document.getElementById('btn-close-import'),
    btnLoadSample: document.getElementById('btn-load-sample'),
    btnRunPaste: document.getElementById('btn-run-paste'),
    pasteInput: document.getElementById('csv-paste-input'),
    fileInput: document.getElementById('csv-file-input'),
    dropzone: document.getElementById('csv-dropzone'),
    importError: document.getElementById('import-error'),
    sourceBadge: document.getElementById('source-label'),
    toast: document.getElementById('toast')
  };

  var toastTimer = null;
  function showToast(msg) {
    if (!dom.toast) return;
    dom.toast.textContent = msg;
    dom.toast.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      dom.toast.hidden = true;
    }, 2800);
  }

  function escapeHtml(str) {
    return String(str || '')
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function formatMoney(n) {
    return Number.isFinite(n) ? '$' + n.toFixed(2) : '-';
  }

  function formatPct(n, signed) {
    if (!Number.isFinite(n)) return '-';
    var prefix = signed && n > 0 ? '+' : '';
    return prefix + n.toFixed(1) + '%';
  }

  function buildPriceRail(row) {
    var vals = [row.unit_cost_usd, row.our_price_usd, row.competitor_price_usd, row.map_price_usd].filter(Number.isFinite);
    if (!vals.length) return '<span class="prod-meta">-</span>';
    var maxV = Math.max.apply(null, vals) * 1.12;
    if (maxV <= 0) return '<span class="prod-meta">-</span>';
    var pct = function (v) {
      return Math.max(0, Math.min(100, (v / maxV) * 100)).toFixed(1) + '%';
    };
    var parts = ['<div class="price-rail" aria-hidden="true"><div class="rail-track"></div>'];
    if (Number.isFinite(row.unit_cost_usd)) {
      parts.push('<div class="rail-cost-bar" style="width:' + pct(row.unit_cost_usd) + '"></div>');
    }
    if (Number.isFinite(row.competitor_price_usd)) {
      parts.push('<div class="rail-rival-tick" style="left:' + pct(row.competitor_price_usd) + '"></div>');
    }
    if (Number.isFinite(row.map_price_usd)) {
      parts.push('<div class="rail-map-tick" style="left:' + pct(row.map_price_usd) + '"></div>');
    }
    if (Number.isFinite(row.our_price_usd)) {
      parts.push(
        '<div class="rail-our-dot' +
          (row.below_map_bool ? ' is-breach' : '') +
          '" style="left:' +
          pct(row.our_price_usd) +
          '"></div>'
      );
    }
    parts.push('</div>');
    return parts.join('');
  }

  function stockLabel(status) {
    if (status === 'low_stock') return '<span class="status-tag tag-warn">Low</span>';
    if (status === 'out_of_stock') return '<span class="status-tag tag-danger">OOS</span>';
    return '<span class="status-tag tag-neutral">In stock</span>';
  }

  function actionLabel(row) {
    if (row.below_map_bool) return '<span class="status-tag tag-danger">Raise to MAP</span>';
    if (row.margin_squeeze) return '<span class="status-tag tag-warn">Lift margin</span>';
    if (row.above_rival) return '<span class="status-tag tag-neutral">Review gap</span>';
    return '<span class="status-tag tag-ok">Hold</span>';
  }

  function render() {
    state.rows = state.rows.map(function (r) {
      return E.evaluateRow(r, state.marginFloor);
    });
    var summary = E.summarizeCatalog(state.rows, state.marginFloor);
    var visible = E.filterRows(state.rows, state.view, state.query);

    // Reconciled summary KPIs
    dom.kpiTotal.textContent = String(summary.totalSkus) + ' SKUs';
    dom.kpiMap.textContent = String(summary.belowMapCount);
    dom.kpiMapNote.textContent = summary.belowMapCount === 0
      ? 'Zero MAP breaches'
      : summary.belowMapCount + ' of ' + summary.totalSkus + ' below floor';

    dom.kpiSqueeze.textContent = String(summary.marginSqueezeCount);
    dom.kpiSqueezeNote.textContent = 'Below ' + summary.marginFloorPct + '% margin floor';

    dom.kpiAvgMargin.textContent = Number.isFinite(summary.avgMarginPct)
      ? summary.avgMarginPct.toFixed(1) + '%'
      : '-';
    dom.kpiAvgGap.textContent = Number.isFinite(summary.avgGapPct)
      ? (summary.avgGapPct > 0 ? '+' : '') + summary.avgGapPct.toFixed(1) + '% avg gap vs rival'
      : 'No competitor prices';

    // Tab counts
    dom.countAll.textContent = String(summary.totalSkus);
    dom.countMap.textContent = String(summary.belowMapCount);
    dom.countSqueeze.textContent = String(summary.marginSqueezeCount);
    dom.countRival.textContent = String(summary.aboveRivalCount);
    dom.countStock.textContent = String(summary.stockWatchCount);

    if (dom.sourceBadge) dom.sourceBadge.textContent = state.sourceLabel;

    // Simulation status readout
    if (summary.changedCount > 0) {
      var sign = summary.simUnitLiftUsd >= 0 ? '+' : '-';
      dom.simStatus.innerHTML =
        'Simulated: <strong>' +
        summary.changedCount +
        ' SKU' +
        (summary.changedCount === 1 ? '' : 's') +
        ' edited</strong> (' +
        sign +
        '$' +
        Math.abs(summary.simUnitLiftUsd).toFixed(2) +
        ' net unit margin delta)';
      dom.btnResetSim.disabled = false;
    } else {
      dom.simStatus.textContent = 'Edit any price cell or run a bulk simulation below.';
      dom.btnResetSim.disabled = true;
    }

    if (!visible.length) {
      dom.tbody.innerHTML = '';
      dom.empty.hidden = false;
      return;
    }

    dom.empty.hidden = true;
    var html = [];
    for (var i = 0; i < visible.length; i++) {
      var r = visible[i];
      var globalIndex = state.rows.indexOf(r);
      var changed = Number.isFinite(r.our_price_usd) &&
        Number.isFinite(r.base_our_price_usd) &&
        Math.abs(r.our_price_usd - r.base_our_price_usd) >= 0.005;
      var gapCls = !Number.isFinite(r.gap_pct)
        ? ''
        : r.gap_pct >= 5
          ? 'val-warn'
          : r.gap_pct < 0
            ? 'val-ok'
            : '';
      var marginCls = !Number.isFinite(r.margin_pct)
        ? ''
        : r.margin_squeeze
          ? 'val-danger'
          : 'val-ok';

      html.push(
        '<tr data-row-index="' +
          globalIndex +
          '" class="' +
          (changed ? 'row-modified' : '') +
          '">' +
          '<td><span class="sku-code">' + escapeHtml(r.sku) + '</span></td>' +
          '<td class="prod-cell"><span class="prod-name">' + escapeHtml(r.product_name) + '</span>' +
          '<span class="prod-meta">' + escapeHtml(r.category) + ' / ' + escapeHtml(r.competitor) + '</span></td>' +
          '<td class="num">' + formatMoney(r.competitor_price_usd) + '</td>' +
          '<td class="num"><input class="price-edit' +
            (changed ? ' is-changed' : '') +
            '" type="number" step="0.01" min="0" inputmode="decimal" aria-label="Our price for ' +
            escapeHtml(r.sku) +
            '" data-edit-price="' +
            globalIndex +
            '" value="' +
            (Number.isFinite(r.our_price_usd) ? r.our_price_usd.toFixed(2) : '') +
            '"></td>' +
          '<td class="num col-hide-sm">' + formatMoney(r.unit_cost_usd) + '</td>' +
          '<td class="num ' + gapCls + '">' + formatPct(r.gap_pct, true) + '</td>' +
          '<td class="num ' + marginCls + '">' + formatPct(r.margin_pct, false) + '</td>' +
          '<td class="num col-hide-sm">' + formatMoney(r.map_price_usd) + '</td>' +
          '<td>' +
            (r.below_map_bool
              ? '<span class="status-tag tag-danger">Yes (-$' + r.map_delta_usd.toFixed(2) + ')</span>'
              : '<span class="status-tag tag-neutral">No</span>') +
          '</td>' +
          '<td class="rail-cell col-hide-sm">' + buildPriceRail(r) + '</td>' +
          '<td class="col-hide-sm">' + stockLabel(r.stock_status) + '</td>' +
          '<td>' + actionLabel(r) + '</td>' +
        '</tr>'
      );
    }
    dom.tbody.innerHTML = html.join('');
  }

  function loadCsv(text, label) {
    var parsed = E.parseCatalogCsv(text, state.marginFloor);
    if (parsed.error) {
      dom.importError.textContent = parsed.error;
      dom.importError.hidden = false;
      return false;
    }
    dom.importError.hidden = true;
    state.rows = parsed.rows;
    state.sourceLabel = label || (parsed.rows.length + ' imported SKUs');
    state.view = 'all';
    setActiveTab('all');
    render();
    pushEvent('tool_audit_run', {
      tool: 'tool-ecom-catalog-pricing-pack',
      skus: parsed.rows.length,
      source: state.sourceLabel
    });
    return true;
  }

  function setActiveTab(view) {
    state.view = view;
    document.querySelectorAll('[data-filter-view]').forEach(function (btn) {
      btn.setAttribute('aria-pressed', btn.getAttribute('data-filter-view') === view ? 'true' : 'false');
    });
  }

  // Filter tabs
  document.querySelectorAll('[data-filter-view]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      setActiveTab(btn.getAttribute('data-filter-view'));
      render();
    });
  });

  // Reset filter button in empty state
  var btnClearFilters = document.getElementById('btn-clear-filters');
  if (btnClearFilters) {
    btnClearFilters.addEventListener('click', function () {
      state.query = '';
      dom.searchInput.value = '';
      setActiveTab('all');
      render();
    });
  }

  // Search & Margin Floor controls
  dom.searchInput.addEventListener('input', function () {
    state.query = dom.searchInput.value;
    render();
  });

  dom.floorInput.addEventListener('input', function () {
    var val = parseFloat(dom.floorInput.value);
    if (Number.isFinite(val) && val >= 0 && val <= 95) {
      state.marginFloor = val;
      render();
    }
  });

  // Inline price edits
  dom.tbody.addEventListener('change', function (e) {
    var target = e.target;
    if (!target || !target.hasAttribute('data-edit-price')) return;
    var idx = parseInt(target.getAttribute('data-edit-price'), 10);
    var nextVal = parseFloat(target.value);
    if (!Number.isFinite(idx) || !state.rows[idx] || !(nextVal > 0)) {
      render();
      return;
    }
    state.rows[idx] = E.evaluateRow(
      Object.assign({}, state.rows[idx], { our_price_usd: nextVal }),
      state.marginFloor
    );
    render();
  });

  // Bulk simulations
  dom.btnSnapMap.addEventListener('click', function () {
    var before = E.summarizeCatalog(state.rows, state.marginFloor).belowMapCount;
    state.rows = E.snapBelowMapToFloor(state.rows, state.marginFloor);
    render();
    showToast(before ? 'Snapped ' + before + ' below-MAP SKUs to their MAP floor.' : 'No below-MAP SKUs to adjust.');
  });

  dom.btnLiftMargin.addEventListener('click', function () {
    var before = E.summarizeCatalog(state.rows, state.marginFloor).marginSqueezeCount;
    state.rows = E.liftMarginToFloor(state.rows, state.marginFloor);
    render();
    showToast(
      before
        ? 'Lifted ' + before + ' low-margin SKUs to the ' + state.marginFloor + '% floor.'
        : 'All SKUs already meet the ' + state.marginFloor + '% margin floor.'
    );
  });

  dom.btnResetSim.addEventListener('click', function () {
    state.rows = E.resetSimulatedPrices(state.rows, state.marginFloor);
    render();
    showToast('Restored original catalog prices.');
  });

  dom.btnAddRow.addEventListener('click', function () {
    var n = state.rows.length + 1;
    var newRow = E.evaluateRow(
      {
        sku: 'NEW-' + String(1000 + n),
        product_name: 'Custom SKU ' + n,
        category: 'Custom',
        brand: 'Store',
        competitor: 'Primary Rival',
        competitor_price_usd: 29.0,
        our_price_usd: 27.5,
        unit_cost_usd: 15.0,
        map_price_usd: 28.0,
        stock_status: 'in_stock'
      },
      state.marginFloor
    );
    state.rows.unshift(newRow);
    setActiveTab('all');
    render();
    showToast('Added ' + newRow.sku + ' at top of ledger.');
  });

  // Import Drawer toggle
  function openImportDrawer() {
    dom.drawer.hidden = false;
    dom.btnToggleImport.setAttribute('aria-expanded', 'true');
  }

  function closeImportDrawer() {
    dom.drawer.hidden = true;
    dom.btnToggleImport.setAttribute('aria-expanded', 'false');
  }

  dom.btnToggleImport.addEventListener('click', function () {
    if (dom.drawer.hidden) openImportDrawer();
    else closeImportDrawer();
  });

  if (dom.btnUploadTrigger) {
    dom.btnUploadTrigger.addEventListener('click', function () {
      openImportDrawer();
      dom.fileInput.click();
    });
  }

  dom.btnCloseImport.addEventListener('click', closeImportDrawer);

  dom.btnLoadSample.addEventListener('click', function () {
    loadCsv(SAMPLE_CSV, '24-SKU generated sample');
    closeImportDrawer();
    showToast('Loaded 24-row generated sample dataset.');
  });

  dom.btnRunPaste.addEventListener('click', function () {
    var ok = loadCsv(dom.pasteInput.value, 'Pasted catalog (' + new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) + ')');
    if (ok) {
      closeImportDrawer();
      showToast('Audited ' + state.rows.length + ' pasted SKUs locally.');
    }
  });

  function handleFile(file) {
    if (!file) return;
    var reader = new FileReader();
    reader.onload = function () {
      var ok = loadCsv(String(reader.result || ''), file.name);
      if (ok) {
        closeImportDrawer();
        showToast('Audited ' + state.rows.length + ' SKUs from ' + file.name);
      }
    };
    reader.readAsText(file);
  }

  dom.fileInput.addEventListener('change', function () {
    handleFile(dom.fileInput.files && dom.fileInput.files[0]);
    dom.fileInput.value = '';
  });

  ['dragenter', 'dragover'].forEach(function (ev) {
    dom.dropzone.addEventListener(ev, function (e) {
      e.preventDefault();
      dom.dropzone.classList.add('is-dragover');
    });
  });

  ['dragleave', 'drop'].forEach(function (ev) {
    dom.dropzone.addEventListener(ev, function (e) {
      e.preventDefault();
      dom.dropzone.classList.remove('is-dragover');
    });
  });

  dom.dropzone.addEventListener('drop', function (e) {
    var file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
    handleFile(file);
  });

  // Exports
  dom.btnExportCsv.addEventListener('click', function () {
    var csv = E.toCsv(state.rows);
    var blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = 'sku-pricing-audit-enriched.csv';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
    pushEvent('tool_export', { tool: 'tool-ecom-catalog-pricing-pack', format: 'csv', rows: state.rows.length });
    showToast('Downloaded sku-pricing-audit-enriched.csv (' + state.rows.length + ' rows).');
  });

  dom.btnCopyMd.addEventListener('click', function () {
    var summary = E.summarizeCatalog(state.rows, state.marginFloor);
    var md = E.toMarkdownBrief(state.rows, summary);
    pushEvent('tool_export', { tool: 'tool-ecom-catalog-pricing-pack', format: 'markdown', rows: state.rows.length });
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(md).then(
        function () { showToast('Copied Markdown audit brief to clipboard.'); },
        function () { showToast('Markdown brief ready.'); }
      );
    } else {
      showToast('Markdown brief ready.');
    }
  });

  dom.btnPrint.addEventListener('click', function () {
    pushEvent('tool_export', { tool: 'tool-ecom-catalog-pricing-pack', format: 'print', rows: state.rows.length });
    window.print();
  });

  // ROI Payback Calculator
  var roiInputs = {
    skus: document.getElementById('roi-skus'),
    mins: document.getElementById('roi-mins'),
    rate: document.getElementById('roi-rate'),
    saas: document.getElementById('roi-saas')
  };
  var roiOut = {
    hours: document.getElementById('roi-hours'),
    value: document.getElementById('roi-value'),
    payback: document.getElementById('roi-payback'),
    savings: document.getElementById('roi-savings')
  };

  function renderRoi() {
    if (!roiInputs.skus) return;
    var res = E.computeRoi({
      skusPerMonth: roiInputs.skus.value,
      minsPerCheck: roiInputs.mins.value,
      hourlyRate: roiInputs.rate.value,
      packPrice: 59,
      saasMonthly: roiInputs.saas.value
    });
    roiOut.hours.textContent = res.hoursPerMonth.toFixed(1) + ' hrs / mo';
    roiOut.value.textContent = '$' + res.monthlyLaborValue.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    roiOut.payback.textContent = Number.isFinite(res.paybackDays) ? res.paybackDays + ' days' : 'n/a';
    roiOut.savings.textContent = '$' + res.firstYearVsSaas.toLocaleString('en-US', { minimumFractionDigits: 0, maximumFractionDigits: 0 }) + ' saved vs SaaS';
  }

  Object.keys(roiInputs).forEach(function (k) {
    if (roiInputs[k]) roiInputs[k].addEventListener('input', renderRoi);
  });

  // Boot
  loadCsv(SAMPLE_CSV, '24-SKU generated sample');
  renderRoi();
})();
