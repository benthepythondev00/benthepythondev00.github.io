(function () {
  'use strict';
  var R = window.MapRule;
  if (!R) return;
  var form = document.getElementById('rule-check-form');
  if (!form) return;
  var floorEl = document.getElementById('rc-floor');
  var priceEl = document.getElementById('rc-price');
  var stockEl = document.getElementById('rc-stock');
  var currencyEl = document.getElementById('rc-currency');
  var gapOut = document.getElementById('rc-gap');
  var signalOut = document.getElementById('rc-signal');
  var noteOut = document.getElementById('rc-note');
  var errorOut = document.getElementById('rc-error');

  function render() {
    var out = R.classify({
      sku: 'PRECHECK',
      competitor: 'PRECHECK',
      map_floor_usd: floorEl.value,
      rival_price_usd: priceEl.value,
      rival_in_stock: stockEl.value,
      currency: currencyEl.value
    });
    if (!out.ok) {
      gapOut.textContent = '-';
      signalOut.textContent = 'error';
      noteOut.textContent = 'Fix the inputs to classify this row.';
      errorOut.textContent = out.error;
      return;
    }
    errorOut.textContent = '';
    gapOut.textContent = String(out.gap);
    signalOut.textContent = out.signal;
    noteOut.textContent = out.note;
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
