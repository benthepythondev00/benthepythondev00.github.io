(function (root) {
  'use strict';
  function round2(n) {
    if (!isFinite(n)) return 0;
    var sign = n < 0 ? -1 : 1;
    var v = Math.round(Math.abs(n) * 100 + 1e-9) / 100;
    return sign * v === 0 ? 0 : sign * v;
  }
  function num(value) {
    if (value === null || value === undefined || String(value).trim() === '') return 0;
    var n = Number(value);
    return isFinite(n) ? n : NaN;
  }
  function channelFee(channel, resale, shipping) {
    var total = resale + shipping;
    if (channel === 'Reverb') {
      var selling = Math.max(0.50, Math.min(500, total * 0.05));
      return round2(selling + total * 0.0319 + 0.49);
    }
    if (channel === 'eBay') {
      return round2(total * 0.136 + (total > 10 ? 0.40 : 0.30));
    }
    if (channel === 'eBay Guitars & Basses') {
      return round2(total * 0.067 + (total > 10 ? 0.40 : 0.30));
    }
    if (channel === 'Local cash') return 0;
    return NaN;
  }
  function evaluate(input) {
    var fields = ['asking', 'resale', 'shipping', 'fees', 'shipping_packing', 'parts', 'hours', 'rate', 'reserve', 'target', 'paid', 'sale'];
    var v = {};
    for (var i = 0; i < fields.length; i += 1) {
      var key = fields[i];
      var n = num(input[key]);
      if (isNaN(n) || n < 0) {
        return { ok: false, error: 'Enter non-negative numbers for all cost fields and a resale target above 0.' };
      }
      v[key] = n;
    }
    if (v.resale <= 0) {
      return { ok: false, error: 'Enter non-negative numbers for all cost fields and a resale target above 0.' };
    }
    var fees = input.fees !== undefined && input.fees !== null && String(input.fees).trim() !== '' ? v.fees : channelFee(input.channel || 'Local cash', v.resale, v.shipping);
    if (isNaN(fees)) {
      return { ok: false, error: 'Choose a supported channel or enter marketplace fees.' };
    }
    var bench = round2(v.hours * v.rate);
    var expected = round2(v.resale + v.shipping - fees - v.shipping_packing - v.parts - bench - v.target);
    var worst = round2(expected - v.reserve);
    var breaker = !!input.breaker;
    var verdict;
    if (breaker) verdict = 'DEAL-BREAKER';
    else if (v.asking <= worst) verdict = 'BUY';
    else if (v.asking <= expected) verdict = 'NEGOTIATE';
    else verdict = 'WALK AWAY';
    var net = v.sale > 0 ? round2(v.sale + v.shipping - v.paid - fees - v.shipping_packing - v.parts) : 0;
    var hourly = v.sale > 0 && v.hours > 0 ? round2(net / v.hours) : 0;
    return {
      ok: true, fees: fees, bench_cost: bench, expected_max_buy: expected,
      worst_case_max_buy: worst, net_profit: net, effective_hourly: hourly,
      verdict: verdict, error: ''
    };
  }
  root.FlipRule = { evaluate: evaluate, round2: round2, channelFee: channelFee };
})(typeof window !== 'undefined' ? window : globalThis);
