/* Exact mirror of billingops.py change-review and invoice-reconciliation rules. */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.BillingReviewRule = factory();
  }
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  var REVIEW_ERROR = 'Require positive previous_value, metric_value and threshold_percent';
  var QUEUE_ERROR = 'Require positive invoice amount, 3-letter currency code and valid stage';
  var VALID_STAGES = {
    'Invoice Check': 'Invoice Check',
    'Provisioning': 'Provisioning',
    'Reconciled': 'Reconciled'
  };

  function roundHalfUp(num, decimals) {
    var factor = Math.pow(10, decimals);
    var sign = num < 0 ? -1 : 1;
    var scaled = Math.abs(num) * factor;
    return (sign * Math.floor(scaled + 0.5 + 1e-12)) / factor;
  }

  function formatNumber(num) {
    if (Object.is(num, -0) || num === 0) return '0';
    return String(Number(num.toFixed(2)));
  }

  function formatPercent(num) {
    var fixed = Math.abs(num) < 1e-12 ? '0.00' : num.toFixed(2);
    if (num > 0) return '+' + fixed + '%';
    return fixed + '%';
  }

  function evaluateChange(input) {
    var prevRaw = input.previous_value;
    var curr = Number(input.metric_value);
    var threshold = Number(input.threshold_percent === undefined ? 10 : input.threshold_percent);
    if (prevRaw === '' || prevRaw === null || prevRaw === undefined) {
      if (!Number.isFinite(curr) || curr <= 0 || !Number.isFinite(threshold) || threshold <= 0) {
        return { error: REVIEW_ERROR };
      }
      return {
        change_percent: null,
        change_display: '-',
        review_status: 'baseline',
        direction: 'baseline',
        material: false,
        note: 'First reading in series; add a next snapshot to evaluate percent change.'
      };
    }
    var prev = Number(prevRaw);
    if (
      !Number.isFinite(prev) || prev <= 0 ||
      !Number.isFinite(curr) || curr <= 0 ||
      !Number.isFinite(threshold) || threshold <= 0
    ) {
      return { error: REVIEW_ERROR };
    }
    var rawPct = ((curr - prev) / prev) * 100;
    var pct = roundHalfUp(rawPct, 2);
    if (Object.is(pct, -0)) pct = 0;
    var material = Math.abs(pct) >= threshold;
    var direction = pct > 0 ? 'increase' : (pct < 0 ? 'decrease' : 'flat');
    return {
      change_percent: pct,
      change_display: formatPercent(pct),
      change_number_str: formatNumber(pct),
      review_status: material ? 'material_change' : 'within_threshold',
      direction: direction,
      material: material,
      note: material
        ? 'Flagged at or above ' + formatNumber(threshold) + '% inclusive threshold; inspect payment retries and equal cohort window.'
        : 'Within ' + formatNumber(threshold) + '% inclusive threshold; no review flag triggered.'
    };
  }

  function evaluateInvoice(input) {
    var amount = Number(input.amount);
    var currency = String(input.currency || '').trim().toUpperCase();
    var stage = VALID_STAGES[String(input.stage || '').trim()];
    if (!Number.isFinite(amount) || amount <= 0 || !/^[A-Z]{3}$/.test(currency) || !stage) {
      return { error: QUEUE_ERROR };
    }
    var needsReview = stage === 'Invoice Check';
    var reviewAmount = needsReview ? roundHalfUp(amount, 2) : 0;
    var queueFlag = stage === 'Invoice Check'
      ? 'invoice_check'
      : (stage === 'Provisioning' ? 'provisioning_open' : 'reconciled');
    var note = stage === 'Invoice Check'
      ? 'Included in the ' + currency + ' open invoice queue; never summed with other currencies.'
      : (stage === 'Provisioning'
        ? 'Tracked in Provisioning Watch; excluded from open ' + currency + ' invoice totals.'
        : 'Reconciled; excluded from open invoice review.');
    return {
      currency: currency,
      stage: stage,
      review_amount: reviewAmount,
      review_display: currency + ' ' + reviewAmount.toLocaleString('en-US', { maximumFractionDigits: 2 }),
      queue_flag: queueFlag,
      needs_review: needsReview,
      note: note
    };
  }

  function parseCsv(text) {
    var lines = String(text || '').trim().split(/\r?\n/);
    if (lines.length < 2) return [];
    function splitLine(line) {
      var cols = [];
      var cur = '';
      var inQ = false;
      for (var i = 0; i < line.length; i++) {
        var ch = line[i];
        if (inQ) {
          if (ch === '"' && line[i + 1] === '"') { cur += '"'; i++; }
          else if (ch === '"') { inQ = false; }
          else { cur += ch; }
        } else if (ch === '"') {
          inQ = true;
        } else if (ch === ',') {
          cols.push(cur);
          cur = '';
        } else {
          cur += ch;
        }
      }
      cols.push(cur);
      return cols;
    }
    var headers = splitLine(lines[0]);
    var out = [];
    for (var r = 1; r < lines.length; r++) {
      if (!lines[r].trim()) continue;
      var vals = splitLine(lines[r]);
      var obj = {};
      for (var c = 0; c < headers.length; c++) {
        obj[headers[c]] = vals[c] === undefined ? '' : vals[c];
      }
      out.push(obj);
    }
    return out;
  }

  return {
    REVIEW_ERROR: REVIEW_ERROR,
    QUEUE_ERROR: QUEUE_ERROR,
    roundHalfUp: roundHalfUp,
    evaluateChange: evaluateChange,
    evaluateInvoice: evaluateInvoice,
    parseCsv: parseCsv
  };
});
