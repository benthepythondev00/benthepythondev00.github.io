/* First-party attribution (gclid + utm_*), interactive ROI calculator & CSV/n8n inspector */
(function () {
  'use strict';

  var ATTRIB_KEYS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var STORAGE_KEY = 'fb_saas_ob_attrib_v1';
  var PACK_PRICE = 89;
  var SAMPLE_ROWS = [{"id": "OB-1041", "entity_name": "Northstar Cloud Analytics", "metric_value": "1490.00", "currency": "USD", "captured_at": "2026-12-01T08:00:00Z", "stage": "Reconciled"}, {"id": "OB-1042", "entity_name": "Kestrel Logistics Software", "metric_value": "2850.00", "currency": "USD", "captured_at": "2026-12-02T08:00:00Z", "stage": "Provisioning"}, {"id": "OB-1043", "entity_name": "Rheinwerk Data GmbH", "metric_value": "1180.00", "currency": "EUR", "captured_at": "2026-12-03T08:00:00Z", "stage": "Invoice Check"}, {"id": "OB-1044", "entity_name": "Bramwell FinOps Ltd", "metric_value": "940.00", "currency": "GBP", "captured_at": "2026-12-04T08:00:00Z", "stage": "Reconciled"}, {"id": "OB-1045", "entity_name": "Helios Telemetry Inc", "metric_value": "3400.00", "currency": "USD", "captured_at": "2026-12-05T08:00:00Z", "stage": "Reconciled"}, {"id": "OB-1046", "entity_name": "AlpenGrid Systems AG", "metric_value": "2150.00", "currency": "EUR", "captured_at": "2026-12-06T08:00:00Z", "stage": "Provisioning"}, {"id": "OB-1047", "entity_name": "Cinder Robotics Corp", "metric_value": "4200.00", "currency": "USD", "captured_at": "2026-12-07T08:00:00Z", "stage": "Invoice Check"}, {"id": "OB-1048", "entity_name": "Thames Harbor Payroll", "metric_value": "1620.00", "currency": "GBP", "captured_at": "2026-12-08T08:00:00Z", "stage": "Reconciled"}];

  function captureAttribution() {
    var stored = {};
    try {
      stored = JSON.parse(localStorage.getItem(STORAGE_KEY) || '{}');
    } catch (e) {
      stored = {};
    }
    var params = new URLSearchParams(window.location.search);
    var changed = false;
    ATTRIB_KEYS.forEach(function (key) {
      var val = params.get(key);
      if (val && val.trim()) {
        stored[key] = val.trim();
        changed = true;
      }
    });
    if (changed) {
      try {
        localStorage.setItem(STORAGE_KEY, JSON.stringify(stored));
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(stored));
      } catch (e) {}
    }
    return stored;
  }

  function decorateCheckoutLinks(attrib) {
    var links = document.querySelectorAll('a[data-gumroad-checkout]');
    links.forEach(function (link) {
      try {
        var url = new URL(link.getAttribute('href'), window.location.href);
        ATTRIB_KEYS.forEach(function (key) {
          if (attrib[key]) {
            url.searchParams.set(key, attrib[key]);
          }
        });
        link.setAttribute('href', url.toString());
      } catch (e) {}
    });
  }

  function initTabs() {
    var tabs = Array.prototype.slice.call(document.querySelectorAll('[role="tab"]'));
    if (!tabs.length) return;
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        tabs.forEach(function (other) {
          var selected = other === tab;
          other.setAttribute('aria-selected', selected ? 'true' : 'false');
          var panelId = other.getAttribute('aria-controls');
          var panel = panelId ? document.getElementById(panelId) : null;
          if (panel) panel.hidden = !selected;
        });
      });
    });
  }

  function initRoiCalculator() {
    var hoursEl = document.getElementById('calc-hours');
    var rateEl = document.getElementById('calc-rate');
    var saasEl = document.getElementById('calc-saas');
    var accountsEl = document.getElementById('calc-accounts');
    if (!hoursEl || !rateEl || !saasEl || !accountsEl) return;

    var outHours = document.getElementById('out-hours');
    var outAnnual = document.getElementById('out-annual');
    var outPayback = document.getElementById('out-payback');
    var outNet = document.getElementById('out-net');
    var exportBtn = document.getElementById('btn-export-roi-csv');
    var statusEl = document.getElementById('calc-status');

    function compute() {
      var hrs = Math.max(0.5, parseFloat(hoursEl.value) || 0);
      var rate = Math.max(15, parseFloat(rateEl.value) || 0);
      var saas = Math.max(0, parseFloat(saasEl.value) || 0);
      var accts = Math.max(1, parseInt(accountsEl.value, 10) || 1);

      var annualHours = Math.round(hrs * 52);
      var annualLabor = annualHours * rate;
      var annualSaas = saas * 12;
      var totalAnnual = Math.round(annualLabor + annualSaas);
      var netYearOne = totalAnnual - PACK_PRICE;
      var dailySavings = totalAnnual / 365;
      var paybackDays = dailySavings > 0 ? Math.max(1, Math.ceil(PACK_PRICE / dailySavings)) : 365;

      if (outHours) outHours.textContent = annualHours.toLocaleString('en-US') + ' hrs/yr';
      if (outAnnual) outAnnual.textContent = '$' + totalAnnual.toLocaleString('en-US');
      if (outPayback) outPayback.textContent = paybackDays + ' days';
      if (outNet) outNet.textContent = '$' + netYearOne.toLocaleString('en-US');

      return {
        hrs: hrs, rate: rate, saas: saas, accts: accts,
        annualHours: annualHours, totalAnnual: totalAnnual,
        paybackDays: paybackDays, netYearOne: netYearOne
      };
    }

    [hoursEl, rateEl, saasEl, accountsEl].forEach(function (el) {
      el.addEventListener('input', compute);
    });

    if (exportBtn) {
      exportBtn.addEventListener('click', function () {
        var r = compute();
        var csv = [
          'metric,value,unit',
          'new_accounts_per_week,' + r.accts + ',accounts',
          'manual_ops_hours_per_week,' + r.hrs + ',hours',
          'ops_hourly_rate,' + r.rate + ',USD',
          'replaced_saas_monthly,' + r.saas + ',USD',
          'pack_one_time_price,' + PACK_PRICE + ',USD',
          'annual_hours_saved,' + r.annualHours + ',hours',
          'annual_gross_savings,' + r.totalAnnual + ',USD',
          'year_one_net_savings,' + r.netYearOne + ',USD',
          'estimated_payback,' + r.paybackDays + ',days'
        ].join('\n');
        var blob = new Blob([csv], { type: 'text/csv;charset=utf-8' });
        var a = document.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = 'saas-onboarding-billing-roi-estimate.csv';
        document.body.appendChild(a);
        a.click();
        a.remove();
        if (statusEl) statusEl.textContent = 'Downloaded saas-onboarding-billing-roi-estimate.csv.';
      });
    }

    compute();
  }

  function initSampleFilter() {
    var filterEl = document.getElementById('sample-currency-filter');
    var tbody = document.getElementById('sample-csv-body');
    var copyCsvBtn = document.getElementById('btn-copy-csv');
    var copyJsonBtn = document.getElementById('btn-copy-json');
    var statusEl = document.getElementById('inspector-status');
    if (!filterEl || !tbody) return;

    function renderRows() {
      var cur = filterEl.value;
      var rows = SAMPLE_ROWS.filter(function (row) {
        return cur === 'ALL' || row.currency === cur;
      });
      tbody.innerHTML = rows.map(function (row) {
        var tagCls = row.stage === 'Invoice Check' ? 'status-tag warn' : 'status-tag';
        return (
          '<tr>' +
          '<td><code>' + row.id + '</code></td>' +
          '<td>' + row.entity_name + '</td>' +
          '<td>' + row.metric_value + '</td>' +
          '<td><code>' + row.currency + '</code></td>' +
          '<td><code>' + row.captured_at + '</code></td>' +
          '<td><span class="' + tagCls + '">' + row.stage + '</span></td>' +
          '</tr>'
        );
      }).join('');
    }

    filterEl.addEventListener('change', renderRows);
    renderRows();

    if (copyCsvBtn) {
      copyCsvBtn.addEventListener('click', function () {
        var lines = ['id,entity_name,metric_value,currency,captured_at'];
        SAMPLE_ROWS.forEach(function (r) {
          lines.push([r.id, '"' + r.entity_name + '"', r.metric_value, r.currency, r.captured_at].join(','));
        });
        navigator.clipboard.writeText(lines.join('\n')).then(function () {
          if (statusEl) statusEl.textContent = 'Copied 8-row sample CSV excerpt to clipboard.';
        }).catch(function () {
          if (statusEl) statusEl.textContent = 'Clipboard unavailable in this browser context.';
        });
      });
    }

    if (copyJsonBtn) {
      copyJsonBtn.addEventListener('click', function () {
        var pre = document.getElementById('n8n-json-code');
        if (!pre) return;
        navigator.clipboard.writeText(pre.textContent || '').then(function () {
          if (statusEl) statusEl.textContent = 'Copied 3-node n8n workflow JSON structure.';
        }).catch(function () {
          if (statusEl) statusEl.textContent = 'Clipboard unavailable in this browser context.';
        });
      });
    }
  }

  function initPinCopyButtons() {
    document.querySelectorAll('[data-copy-pin]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var text = btn.getAttribute('data-copy-pin') || '';
        var orig = btn.textContent;
        navigator.clipboard.writeText(text).then(function () {
          btn.textContent = 'Copied pin copy';
          setTimeout(function () { btn.textContent = orig; }, 1800);
        }).catch(function () {});
      });
    });
  }

  function initCaptureWidget() {
    var slot = document.getElementById('ie-capture-slot');
    if (!slot) return;
    if (/^(localhost|127\.0\.0\.1|\[::1\])$/.test(window.location.hostname)) {
      return;
    }
    var script = document.createElement('script');
    script.src = '/api/public/capture/widget.js';
    script.async = true;
    script.setAttribute('data-source', 'saas-onboarding-billing-ops-pack');
    slot.appendChild(script);
  }

  var attrib = captureAttribution();
  decorateCheckoutLinks(attrib);
  initTabs();
  initRoiCalculator();
  initSampleFilter();
  initPinCopyButtons();
  initCaptureWidget();
})();
