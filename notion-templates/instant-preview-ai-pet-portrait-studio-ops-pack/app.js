(function () {
  'use strict';
  var R = window.PrintTriageRule;
  if (!R) return;
  var form = document.getElementById('rule-check-form');
  if (!form) return;
  var presentEl = document.getElementById('rc-present');
  var widthEl = document.getElementById('rc-width');
  var heightEl = document.getElementById('rc-height');
  var pwEl = document.getElementById('rc-pw');
  var phEl = document.getElementById('rc-ph');
  var minEl = document.getElementById('rc-minppi');
  var ppiOut = document.getElementById('rc-ppi');
  var statusOut = document.getElementById('rc-status');
  var reasonOut = document.getElementById('rc-reason');
  var noteOut = document.getElementById('rc-note');
  var errorOut = document.getElementById('rc-error');

  function render() {
    var out = R.classify({
      order_id: 'PRECHECK',
      image_present: presentEl.value,
      image_width_px: widthEl.value,
      image_height_px: heightEl.value,
      print_width_in: pwEl.value,
      print_height_in: phEl.value,
      min_ppi: minEl.value
    });
    if (!out.ok) {
      ppiOut.textContent = '-';
      statusOut.textContent = 'error';
      reasonOut.textContent = '-';
      noteOut.textContent = 'Fix the inputs to classify this order.';
      errorOut.textContent = out.error;
      return;
    }
    errorOut.textContent = '';
    ppiOut.textContent = out.effective_ppi === null ? '-' : String(out.effective_ppi);
    statusOut.textContent = out.print_status;
    reasonOut.textContent = out.reason;
    noteOut.textContent = out.note;
  }

  form.addEventListener('input', render);
  form.addEventListener('change', render);
  form.addEventListener('submit', function (event) { event.preventDefault(); render(); });
  render();
})();
