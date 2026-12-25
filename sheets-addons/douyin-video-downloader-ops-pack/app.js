(function () {
  var CANONICAL_ROWS = [
    { clip_id: 'CLIP-01', owner_permission: 'authorized', format: 'mp4', duration_sec: 45, export_status: 'ready' },
    { clip_id: 'CLIP-02', owner_permission: 'authorized', format: 'flv', duration_sec: 30, export_status: 'ready' },
    { clip_id: 'CLIP-03', owner_permission: 'unknown', format: 'mp4', duration_sec: 20, export_status: 'ready' }
  ];

  var EXTENDED_ROWS = [
    { clip_id: 'CLIP-01', owner_permission: 'authorized', format: 'mp4', duration_sec: 45, export_status: 'ready' },
    { clip_id: 'CLIP-02', owner_permission: 'authorized', format: 'flv', duration_sec: 30, export_status: 'ready' },
    { clip_id: 'CLIP-03', owner_permission: 'unknown', format: 'mp4', duration_sec: 20, export_status: 'ready' },
    { clip_id: 'CLIP-0004', owner_permission: 'authorized', format: 'mov', duration_sec: 120, export_status: 'completed' },
    { clip_id: 'CLIP-0005', owner_permission: 'authorized', format: 'mp4', duration_sec: 0, export_status: 'ready' },
    { clip_id: 'CLIP-0006', owner_permission: 'authorized', format: 'mp4', duration_sec: 55, export_status: 'pending' }
  ];

  var stateRows = CANONICAL_ROWS.map(function (r) { return Object.assign({}, r); });

  function render() {
    var tbody = document.getElementById('simBody');
    if (!tbody || typeof window.evaluateClipBatch !== 'function') return;

    var batch = window.evaluateClipBatch(stateRows);
    tbody.innerHTML = '';

    for (var i = 0; i < stateRows.length; i++) {
      var row = stateRows[i];
      var out = batch.results[i];
      var tr = document.createElement('tr');

      tr.innerHTML =
        '<td><code>' + escapeHtml(row.clip_id) + '</code></td>' +
        '<td><select aria-label="Owner permission for ' + escapeHtml(row.clip_id) + '" data-idx="' + i + '" data-field="owner_permission">' +
          opt('authorized', row.owner_permission) +
          opt('unknown', row.owner_permission) +
          opt('denied', row.owner_permission) +
        '</select></td>' +
        '<td><select aria-label="Format for ' + escapeHtml(row.clip_id) + '" data-idx="' + i + '" data-field="format">' +
          opt('mp4', row.format) +
          opt('mov', row.format) +
          opt('flv', row.format) +
          opt('webm', row.format) +
        '</select></td>' +
        '<td><input type="number" aria-label="Duration seconds for ' + escapeHtml(row.clip_id) + '" data-idx="' + i + '" data-field="duration_sec" value="' + escapeHtml(String(row.duration_sec)) + '" min="-10" max="7200"></td>' +
        '<td><select aria-label="Export status for ' + escapeHtml(row.clip_id) + '" data-idx="' + i + '" data-field="export_status">' +
          opt('ready', row.export_status) +
          opt('completed', row.export_status) +
          opt('pending', row.export_status) +
          opt('failed', row.export_status) +
        '</select></td>' +
        '<td><span class="status-chip status-' + out.checklist_status + '">' + out.checklist_status + '</span></td>' +
        '<td>' + (out.export_eligible ? 'TRUE' : 'FALSE') + '</td>' +
        '<td><code>' + escapeHtml(out.reason) + '</code></td>';

      tbody.appendChild(tr);
    }

    document.getElementById('statReady').textContent = String(batch.counts.export_ready);
    document.getElementById('statFormat').textContent = String(batch.counts.format_issue);
    document.getElementById('statBlocked').textContent = String(batch.counts.export_blocked);
    document.getElementById('statExcluded').textContent = String(batch.counts.excluded_unverified_rights);
  }

  function opt(val, current) {
    return '<option value="' + val + '"' + (val === current ? ' selected' : '') + '>' + val + '</option>';
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  function bindEvents() {
    var tbody = document.getElementById('simBody');
    if (tbody) {
      tbody.addEventListener('change', function (e) {
        var el = e.target;
        var idx = Number(el.getAttribute('data-idx'));
        var field = el.getAttribute('data-field');
        if (!isNaN(idx) && field && stateRows[idx]) {
          stateRows[idx][field] = field === 'duration_sec' ? Number(el.value) : el.value;
          render();
        }
      });
    }

    var btnReset = document.getElementById('btnCanonical');
    if (btnReset) {
      btnReset.addEventListener('click', function () {
        stateRows = CANONICAL_ROWS.map(function (r) { return Object.assign({}, r); });
        render();
      });
    }

    var btnExtended = document.getElementById('btnExtended');
    if (btnExtended) {
      btnExtended.addEventListener('click', function () {
        stateRows = EXTENDED_ROWS.map(function (r) { return Object.assign({}, r); });
        render();
      });
    }

    var btnCopy = document.getElementById('btnCopyFormula');
    if (btnCopy) {
      btnCopy.addEventListener('click', function () {
        var code = '=DOUYIN_AUDIT_RANGE(A2:E401)';
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(code).then(function () {
            btnCopy.textContent = 'Copied formula';
            setTimeout(function () { btnCopy.textContent = 'Copy formula'; }, 1800);
          });
        }
      });
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      bindEvents();
      render();
    });
  } else {
    bindEvents();
    render();
  }
})();
