(function () {
  'use strict';
  var KEEP = ['gclid', 'fbclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var COOKIE = 'ie_attr_vintage_audio_notion';
  var KEY = 'ie_attr_vintage_audio_notion';
  var TEMPLATE = 'vintage-audio-flip-ledger-notion-template';
  var PRODUCT = 'vintage-audio-flip-ledger';
  function clean(value, max) {
    return String(value || '').replace(/[\x00-\x1f\x7f]/g, '').slice(0, max || 150);
  }
  function readCookie(name) {
    var m = document.cookie.match(new RegExp('(?:^|; )' + name + '=([^;]*)'));
    return m ? decodeURIComponent(m[1]) : '';
  }
  function parse(raw) {
    try { var obj = JSON.parse(raw || ''); return obj && typeof obj === 'object' ? obj : null; } catch (_e) { return null; }
  }
  var stored = parse(readCookie(COOKIE)) || parse(localStorage.getItem(KEY)) || parse(sessionStorage.getItem(KEY)) || {};
  var params = new URLSearchParams(window.location.search);
  var incoming = {};
  KEEP.forEach(function (k) {
    var v = params.get(k);
    if (v) incoming[k] = clean(v);
  });
  var touch = Object.assign({}, stored, incoming);
  touch.landing_path = touch.landing_path || clean(window.location.pathname, 300);
  if (Object.keys(incoming).length || !stored.landing_path) {
    var serialized = JSON.stringify(touch);
    document.cookie = COOKIE + '=' + encodeURIComponent(serialized) + '; Path=/; Max-Age=2592000; SameSite=Lax';
    try { localStorage.setItem(KEY, serialized); } catch (_e) {}
    try { sessionStorage.setItem(KEY, serialized); } catch (_e) {}
  }
  function push(name, payload) {
    window.dataLayer = window.dataLayer || [];
    window.dataLayer.push(Object.assign({ event: name }, payload || {}));
  }
  push('template_view', Object.assign({ template: TEMPLATE, product: PRODUCT }, touch));
  document.querySelectorAll('a[data-gumroad-checkout]').forEach(function (link) {
    try {
      var u = new URL(link.href);
      KEEP.forEach(function (k) {
        if (touch[k] && !u.searchParams.has(k)) u.searchParams.set(k, touch[k]);
      });
      link.href = u.toString();
    } catch (_e) {}
    link.addEventListener('click', function () {
      push('checkout_start', Object.assign({
        cta: link.getAttribute('data-cta') || 'checkout',
        product: PRODUCT,
        price: 9,
        currency: 'USD',
        template: TEMPLATE
      }, touch));
    });
  });
})();
