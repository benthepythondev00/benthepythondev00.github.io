(function () {
  'use strict';
  var R = window.FlipRule;
  if (!R) return;
  var form = document.getElementById('flip-check-form');
  if (!form) return;
  function val(id) {
    var el = document.getElementById(id);
    return el ? el.value : '';
  }
  var out = {
    expected: document.getElementById('fc-expected'),
    worst: document.getElementById('fc-worst'),
    verdict: document.getElementById('fc-verdict'),
    net: document.getElementById('fc-net'),
    hourly: document.getElementById('fc-hourly'),
    note: document.getElementById('fc-note'),
    error: document.getElementById('fc-error')
  };
  function money(n) { return (Math.round(n * 100) / 100).toFixed(2); }
  function render() {
    var input = {
      resale: val('fc-resale'), shipping: val('fc-ship'), fees: val('fc-fees'),
      shipping_packing: val('fc-sp'), parts: val('fc-parts'), hours: val('fc-hours'),
      rate: val('fc-rate'), reserve: val('fc-reserve'), target: val('fc-target'),
      asking: val('fc-asking'), paid: val('fc-paid'), sale: val('fc-sale'),
      channel: 'Reverb', breaker: document.getElementById('fc-breaker').checked
    };
    var result = R.evaluate(input);
    if (!result.ok) {
      out.expected.textContent = '-';
      out.worst.textContent = '-';
      out.verdict.textContent = 'error';
      out.verdict.className = 'verdict-out';
      out.net.textContent = '-';
      out.hourly.textContent = '-';
      out.note.textContent = 'Fix the inputs to run the max-buy math.';
      out.error.textContent = result.error;
      return;
    }
    out.error.textContent = '';
    out.expected.textContent = money(result.expected_max_buy);
    out.worst.textContent = money(result.worst_case_max_buy);
    out.verdict.textContent = result.verdict;
    out.verdict.className = 'verdict-out status-' + result.verdict.toLowerCase().replace(/_/g, '-');
    out.net.textContent = money(result.net_profit);
    out.hourly.textContent = money(result.effective_hourly);
    if (result.verdict === 'DEAL-BREAKER') {
      out.note.textContent = 'Structural deal-breaker checked: ceiling is zero. Stop and walk away.';
    } else if (result.verdict === 'BUY') {
      out.note.textContent = 'Asking price is at or below the worst-case ceiling.';
    } else if (result.verdict === 'NEGOTIATE') {
      out.note.textContent = 'Asking price is below the expected ceiling but above worst-case.';
    } else {
      out.note.textContent = 'Asking price is above the expected max buy.';
    }
  }
  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
