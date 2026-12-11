(function () {
  'use strict';

  // 1. First-party gclid + UTM capture persisted in cookie, sessionStorage, localStorage
  function clean(val, maxLen) {
    return String(val || '').replace(/[\x00-\x1f\x7f]/g, '').slice(0, maxLen);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parseJson(raw) {
    if (!raw) return null;
    try {
      var obj = JSON.parse(raw);
      return obj && typeof obj === 'object' ? obj : null;
    } catch (_) {
      return null;
    }
  }

  var touch = null;
  try {
    var existing = parseJson(readCookie('lr_touch')) ||
      parseJson(sessionStorage.getItem('lr_touch')) ||
      parseJson(localStorage.getItem('lr_touch'));
    var params = new URLSearchParams(location.search);
    var incoming = {};
    ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'].forEach(function (k) {
      if (params.get(k)) incoming[k] = clean(params.get(k), 100);
    });
    ['gclid', 'fbclid'].forEach(function (k) {
      if (params.get(k)) incoming[k] = clean(params.get(k), 150);
    });
    var hasPaid = !!(incoming.gclid || incoming.fbclid);
    var hasCampaign = !!(hasPaid || incoming.utm_campaign);
    var hadCampaign = !!(existing && (existing.gclid || existing.fbclid || existing.utm_campaign));
    if (!existing || hasPaid || (hasCampaign && !hadCampaign)) {
      touch = Object.assign({ landing_path: clean(location.pathname, 300) }, incoming);
      if (document.referrer) {
        try {
          if (new URL(document.referrer).host !== location.host) {
            touch.referrer = clean(document.referrer, 300);
          }
        } catch (_) {}
      }
      var serialized = JSON.stringify(touch);
      document.cookie = 'lr_touch=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
      try { sessionStorage.setItem('lr_touch', serialized); } catch (_) {}
      try { localStorage.setItem('lr_touch', serialized); } catch (_) {}
    } else {
      touch = existing;
    }
  } catch (_) {}

  // Propagate gclid + UTM parameters cleanly onto outbound Gumroad checkout URLs
  document.addEventListener('click', function (ev) {
    var link = ev.target && ev.target.closest ? ev.target.closest('a[data-gumroad-checkout]') : null;
    if (!link) return;
    try {
      var u = new URL(link.href);
      var t = touch || {};
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid'].forEach(function (k) {
        if (t[k] && !u.searchParams.has(k)) u.searchParams.set(k, t[k]);
      });
      if (!u.searchParams.has('utm_source')) u.searchParams.set('utm_source', 'listingrail_packs');
      if (!u.searchParams.has('utm_medium')) u.searchParams.set('utm_medium', 'owned_aeo');
      link.href = u.toString();
      if (window.dataLayer) {
        window.dataLayer.push({
          event: 'pack_checkout_click',
          pack_slug: link.getAttribute('data-pack-slug') || '',
          pack_price_usd: Number(link.getAttribute('data-pack-price') || 0),
          gclid: t.gclid || ''
        });
      }
    } catch (_) {}
  });

  // 2. Category filter on /packs/ index
  var filterBtns = document.querySelectorAll('[data-filter-cat]');
  var packRows = document.querySelectorAll('[data-pack-row]');
  var countEl = document.querySelector('[data-filter-count]');
  if (filterBtns.length && packRows.length) {
    filterBtns.forEach(function (btn) {
      btn.addEventListener('click', function () {
        var cat = btn.getAttribute('data-filter-cat');
        filterBtns.forEach(function (b) { b.setAttribute('aria-pressed', b === btn ? 'true' : 'false'); });
        var shown = 0;
        packRows.forEach(function (row) {
          var match = cat === 'all' || row.getAttribute('data-cat') === cat;
          row.classList.toggle('hidden', !match);
          if (match) shown += 1;
        });
        if (countEl) countEl.textContent = shown + ' of ' + packRows.length + ' packs shown';
      });
    });
  }

  // 3. Interactive Sample Inspector tabs (n8n JSON / Sample CSV / Notion / ROI Calculator)
  document.querySelectorAll('[data-inspector]').forEach(function (box) {
    var tabs = box.querySelectorAll('[role="tab"]');
    var panels = box.querySelectorAll('[role="tabpanel"]');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('aria-controls');
        tabs.forEach(function (t) { t.setAttribute('aria-selected', t === tab ? 'true' : 'false'); });
        panels.forEach(function (p) { p.hidden = p.id !== target; });
      });
    });
  });

  // 4. Copy buttons
  document.querySelectorAll('[data-copy-target]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var el = document.getElementById(btn.getAttribute('data-copy-target'));
      if (!el) return;
      var text = el.textContent || '';
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () {
          var prev = btn.textContent;
          btn.textContent = 'Copied';
          setTimeout(function () { btn.textContent = prev; }, 1600);
        });
      }
    });
  });

  // 5. Live ROI Payback Calculator
  document.querySelectorAll('[data-roi-calc]').forEach(function (calc) {
    var packPrice = Number(calc.getAttribute('data-pack-price') || 59);
    var hoursInput = calc.querySelector('[data-roi-hours]');
    var rateInput = calc.querySelector('[data-roi-rate]');
    var saasInput = calc.querySelector('[data-roi-saas]');
    var outMonthly = calc.querySelector('[data-out-monthly]');
    var outPayback = calc.querySelector('[data-out-payback]');
    var outYear1 = calc.querySelector('[data-out-year1]');

    function recalc() {
      var hrs = Math.max(0.5, Number(hoursInput.value) || 0);
      var rate = Math.max(10, Number(rateInput.value) || 0);
      var saas = Math.max(0, Number(saasInput.value) || 0);
      var monthlyVal = hrs * 4.33 * rate + saas;
      var paybackWeeks = packPrice / Math.max(1, (hrs * rate) + (saas / 4.33));
      var year1Net = (monthlyVal * 12) - packPrice;
      outMonthly.textContent = '$' + Math.round(monthlyVal).toLocaleString('en-US');
      outPayback.textContent = paybackWeeks < 1 ? '< 1 week' : paybackWeeks.toFixed(1) + ' wks';
      outYear1.textContent = '$' + Math.round(year1Net).toLocaleString('en-US');
    }

    [hoursInput, rateInput, saasInput].forEach(function (inp) {
      if (inp) inp.addEventListener('input', recalc);
    });
    recalc();
  });
})();
