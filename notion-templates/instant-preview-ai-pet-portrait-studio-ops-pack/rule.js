(function (root, factory) {
  var api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.PrintTriageRule = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  var NOTE = 'Pixel dimensions only; no visual or print quality inferred.';
  var ERROR = 'Require order_id and positive print_width_in, print_height_in, min_ppi';

  function classify(row) {
    row = row || {};
    var orderId = String(row.order_id || '').trim();
    var pw = row.print_width_in === '' || row.print_width_in === null || row.print_width_in === undefined ? NaN : Number(row.print_width_in);
    var ph = row.print_height_in === '' || row.print_height_in === null || row.print_height_in === undefined ? NaN : Number(row.print_height_in);
    var minPpi = row.min_ppi === '' || row.min_ppi === null || row.min_ppi === undefined ? NaN : Number(row.min_ppi);
    if (!orderId || !Number.isFinite(pw) || pw <= 0 || !Number.isFinite(ph) || ph <= 0 || !Number.isFinite(minPpi) || minPpi <= 0) {
      return { ok: false, error: ERROR };
    }
    var presentFlag = row.image_present;
    var absentFlag = presentFlag === false || String(presentFlag).trim().toLowerCase() === 'false' || String(presentFlag).trim() === '0';
    var rawW = row.image_width_px;
    var rawH = row.image_height_px;
    var w = rawW === '' || rawW === null || rawW === undefined ? NaN : Number(rawW);
    var h = rawH === '' || rawH === null || rawH === undefined ? NaN : Number(rawH);
    if (absentFlag || !Number.isFinite(w) || !Number.isFinite(h) || w <= 0 || h <= 0) {
      return {
        ok: true,
        order_id: orderId,
        print_status: 'manual_review',
        reason: 'absent_image',
        effective_ppi: null,
        required_min_ppi: minPpi,
        note: NOTE
      };
    }
    var directPpi = Math.min(w / pw, h / ph);
    var rotatedPpi = Math.min(w / ph, h / pw);
    var effectivePpi = +Math.max(directPpi, rotatedPpi).toFixed(2);
    var ready = effectivePpi >= minPpi;
    return {
      ok: true,
      order_id: orderId,
      print_status: ready ? 'print_ready' : 'insufficient_resolution',
      reason: ready ? 'meets_dimension_threshold' : 'below_minimum_ppi',
      effective_ppi: effectivePpi,
      required_min_ppi: minPpi,
      note: NOTE
    };
  }

  function parseCsv(text) {
    var lines = String(text || '').replace(/\r\n/g, '\n').replace(/\r/g, '\n').split('\n').filter(function (line) { return line.trim() !== ''; });
    if (!lines.length) return { rows: [], error: 'Empty CSV' };
    var headers = lines[0].split(',').map(function (h) { return h.trim().toLowerCase(); });
    var required = ['order_id', 'image_present', 'image_width_px', 'image_height_px', 'print_width_in', 'print_height_in', 'min_ppi'];
    for (var i = 0; i < required.length; i++) {
      if (headers.indexOf(required[i]) === -1) return { rows: [], error: 'Missing column: ' + required[i] };
    }
    var rows = [];
    for (var r = 1; r < lines.length; r++) {
      var cells = lines[r].split(',');
      var row = {};
      for (var c = 0; c < headers.length; c++) row[headers[c]] = (cells[c] || '').trim();
      var out = classify(row);
      if (!out.ok) return { rows: rows, error: out.error };
      rows.push(out);
    }
    return { rows: rows, error: null };
  }

  return { classify: classify, parseCsv: parseCsv, NOTE: NOTE, ERROR: ERROR };
});
