(function () {
  'use strict';

  // First-party gclid and UTM capture persisted in cookie, sessionStorage and localStorage.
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

  // Forward captured gclid and UTM values to outbound Gumroad checkout links on click.
  document.addEventListener('click', function (ev) {
    var link = ev.target && ev.target.closest ? ev.target.closest('a[data-gumroad-checkout]') : null;
    if (!link) return;
    try {
      var u = new URL(link.href);
      var t = touch || {};
      ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid'].forEach(function (k) {
        if (t[k]) u.searchParams.set(k, t[k]);
      });
      link.href = u.toString();
      if (window.dataLayer) {
        window.dataLayer.push({
          event: 'checkout_click',
          pack_slug: link.getAttribute('data-pack-slug') || '',
          pack_price_usd: Number(link.getAttribute('data-pack-price') || 0),
          gclid: t.gclid || ''
        });
      }
    } catch (_) {}
  });
})();
