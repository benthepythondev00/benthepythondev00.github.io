/* Shared by the three Cellwork calculators: money formatting and the ad-click attribution the
   house pages keep (first-party localStorage, then on every Gumroad buy link). */
(function () {
  var ks = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  var stored = {};
  try {
    var p = new URLSearchParams(window.location.search);
    stored = JSON.parse(localStorage.getItem('cellwork_attrib') || '{}');
    var changed = false;
    ks.forEach(function (k) { var v = p.get(k); if (v) { stored[k] = v; changed = true; } });
    if (changed) {
      stored.captured_at = new Date().toISOString();
      localStorage.setItem('cellwork_attrib', JSON.stringify(stored));
    }
  } catch (e) { stored = {}; }

  function attributeLinks() {
    ks.forEach(function (k) {
      if (stored[k]) document.cookie = 'cellwork_' + k + '=' + encodeURIComponent(stored[k]) + '; max-age=7776000; path=/; SameSite=Lax';
    });
    document.querySelectorAll('a[data-buy]').forEach(function (a) {
      try {
        var u = new URL(a.href, window.location.origin);
        ks.forEach(function (k) { if (stored[k] && !u.searchParams.has(k)) u.searchParams.set(k, stored[k]); });
        a.href = u.toString();
      } catch (e) {}
    });
  }

  function money(n) {
    return new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 }).format(Math.round(n));
  }
  function value(id) {
    var el = document.getElementById(id);
    var v = el ? parseFloat(el.value) : NaN;
    return Number.isFinite(v) ? v : 0;
  }
  function set(id, text) {
    var el = document.getElementById(id);
    if (el) el.textContent = text;
  }

  window.CW = { money: money, value: value, set: set };
  window.__CELLWORK_ATTRIB__ = stored;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', attributeLinks);
  else attributeLinks();
})();
