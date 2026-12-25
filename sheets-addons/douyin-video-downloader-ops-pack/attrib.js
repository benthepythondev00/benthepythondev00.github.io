(function () {
  var KEYS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var STORAGE_KEY = 'ie_sheets_addon_attrib_v1';

  function readSaved() {
    try {
      var raw = window.localStorage.getItem(STORAGE_KEY);
      return raw ? JSON.parse(raw) : {};
    } catch (_) {
      return {};
    }
  }

  function saveAttrib(data) {
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(data));
    } catch (_) {}
  }

  function capture() {
    var params = new URLSearchParams(window.location.search);
    var saved = readSaved();
    var changed = false;
    for (var i = 0; i < KEYS.length; i++) {
      var k = KEYS[i];
      var val = params.get(k);
      if (val) {
        saved[k] = val;
        changed = true;
      }
    }
    if (changed) saveAttrib(saved);
    return saved;
  }

  function decorateOutboundLinks(attrib) {
    var links = document.querySelectorAll('a[data-offer-link]');
    for (var i = 0; i < links.length; i++) {
      var a = links[i];
      try {
        var url = new URL(a.href);
        if (!url.searchParams.get('utm_source')) {
          url.searchParams.set('utm_source', attrib.utm_source || 'google_workspace_sheets_addon');
        }
        if (!url.searchParams.get('utm_medium')) {
          url.searchParams.set('utm_medium', attrib.utm_medium || 'install_page');
        }
        if (!url.searchParams.get('utm_campaign')) {
          url.searchParams.set('utm_campaign', attrib.utm_campaign || 'factory_bundles');
        }
        if (attrib.gclid) url.searchParams.set('gclid', attrib.gclid);
        if (attrib.utm_term) url.searchParams.set('utm_term', attrib.utm_term);
        if (attrib.utm_content) url.searchParams.set('utm_content', attrib.utm_content);
        a.href = url.toString();
      } catch (_) {}
    }
  }

  var captured = capture();
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      decorateOutboundLinks(captured);
    });
  } else {
    decorateOutboundLinks(captured);
  }
})();
