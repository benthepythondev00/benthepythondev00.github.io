(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.MapRule = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  function toBool(value) {
    return value === true || ['true', '1', 'yes'].indexOf(String(value || '').trim().toLowerCase()) !== -1;
  }

  function classify(input) {
    var sku = String((input && input.sku) || 'PRECHECK').trim();
    var competitor = String((input && input.competitor) || 'PRECHECK').trim();
    var currency = String((input && input.currency) || '').trim().toUpperCase();
    var floor = Number(input && input.map_floor_usd);
    var price = Number(input && input.rival_price_usd);
    if (!sku || !competitor || !currency || !isFinite(floor) || floor <= 0 || !isFinite(price) || price <= 0) {
      return {
        ok: false,
        error: 'Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd'
      };
    }
    var inStock = toBool(input && input.rival_in_stock);
    var gap = Number((price - floor).toFixed(2));
    if (gap === 0) gap = 0;
    var signal = !inStock ? 'rival_out_of_stock_opportunity' : (gap < 0 ? 'map_violation' : 'compliant_in_stock');
    var note = signal === 'map_violation'
      ? 'In stock and below the MAP floor.'
      : signal === 'rival_out_of_stock_opportunity'
        ? 'Rival is out of stock, so the stockout signal takes precedence over the price gap.'
        : 'In stock at or above the MAP floor.';
    return { ok: true, gap: gap, signal: signal, currency: currency, inStock: inStock, note: note };
  }

  function canonicalKey(header) {
    var h = String(header || '').trim().toLowerCase().replace(/[^a-z0-9]+/g, '_').replace(/^_+|_+$/g, '');
    if (h === 'sku') return 'sku';
    if (h === 'competitor') return 'competitor';
    if (h === 'currency') return 'currency';
    if (h.indexOf('map_floor') === 0) return 'map_floor_usd';
    if (h.indexOf('rival_price') === 0) return 'rival_price_usd';
    if (h.indexOf('rival_in_stock') === 0 || h === 'in_stock') return 'rival_in_stock';
    if (h.indexOf('map_gap') === 0) return 'map_gap_usd';
    if (h === 'signal') return 'signal';
    return h;
  }

  function parseCsv(text) {
    var lines = String(text || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').trim().split('\n');
    if (!lines.length || !lines[0]) return { rows: [], error: 'CSV is empty' };
    var headers = lines[0].split(',').map(canonicalKey);
    var required = ['sku', 'competitor', 'map_floor_usd', 'rival_price_usd', 'rival_in_stock', 'currency'];
    for (var i = 0; i < required.length; i++) {
      if (headers.indexOf(required[i]) === -1) return { rows: [], error: 'Missing column: ' + required[i] };
    }
    var rows = [];
    for (var line = 1; line < lines.length; line++) {
      if (!lines[line].trim()) continue;
      var cells = lines[line].split(',');
      var row = {};
      headers.forEach(function (h, idx) { row[h] = (cells[idx] || '').trim(); });
      var out = classify(row);
      if (!out.ok) return { rows: [], error: out.error };
      rows.push(row);
    }
    return { rows: rows, error: null };
  }

  return { toBool: toBool, classify: classify, parseCsv: parseCsv };
});
