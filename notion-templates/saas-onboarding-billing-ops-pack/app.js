(function () {
  'use strict';
  if (!window.BillingReviewRule) return;
  var Rule = window.BillingReviewRule;

  // Mode tabs
  var tabs = document.querySelectorAll('.mode-tab');
  var panels = document.querySelectorAll('.mode-panel');
  tabs.forEach(function (tab) {
    tab.addEventListener('click', function () {
      var target = tab.getAttribute('aria-controls');
      tabs.forEach(function (t) {
        t.setAttribute('aria-selected', t === tab ? 'true' : 'false');
      });
      panels.forEach(function (p) {
        p.hidden = p.id !== target;
      });
    });
  });

  // 1. Change-review live checker
  var changeForm = document.getElementById('change-check-form');
  if (changeForm) {
    var prevEl = document.getElementById('cc-prev');
    var currEl = document.getElementById('cc-curr');
    var thrEl = document.getElementById('cc-threshold');
    var outPct = document.getElementById('cc-pct');
    var outStatus = document.getElementById('cc-status');
    var outDir = document.getElementById('cc-dir');
    var outNote = document.getElementById('cc-note');
    var outErr = document.getElementById('cc-error');

    function updateChange() {
      var res = Rule.evaluateChange({
        previous_value: prevEl.value.trim(),
        metric_value: currEl.value.trim(),
        threshold_percent: thrEl.value.trim()
      });
      if (res.error) {
        outPct.textContent = '-';
        outStatus.textContent = 'needs_data_check';
        outDir.textContent = 'invalid_input';
        outNote.textContent = 'Fix non-positive numbers before importing into n8n or Notion.';
        outErr.textContent = res.error;
        return;
      }
      outErr.textContent = '';
      outPct.textContent = res.change_display;
      outStatus.textContent = res.review_status;
      outDir.textContent = res.direction;
      outNote.textContent = res.note;
    }

    changeForm.addEventListener('input', updateChange);
    changeForm.addEventListener('change', updateChange);
    updateChange();
  }

  // 2. Onboarding invoice queue live checker
  var queueForm = document.getElementById('queue-check-form');
  if (queueForm) {
    var amtEl = document.getElementById('qc-amount');
    var curEl = document.getElementById('qc-currency');
    var stgEl = document.getElementById('qc-stage');
    var qRev = document.getElementById('qc-review');
    var qFlag = document.getElementById('qc-flag');
    var qNote = document.getElementById('qc-note');
    var qErr = document.getElementById('qc-error');

    function updateQueue() {
      var res = Rule.evaluateInvoice({
        amount: amtEl.value.trim(),
        currency: curEl.value,
        stage: stgEl.value
      });
      if (res.error) {
        qRev.textContent = '-';
        qFlag.textContent = 'invalid_input';
        qNote.textContent = 'Enter a positive invoice amount, 3-letter currency and valid stage.';
        qErr.textContent = res.error;
        return;
      }
      qErr.textContent = '';
      qRev.textContent = res.review_display;
      qFlag.textContent = res.queue_flag;
      qNote.textContent = res.note;
    }

    queueForm.addEventListener('input', updateQueue);
    queueForm.addEventListener('change', updateQueue);
    updateQueue();
  }
})();
