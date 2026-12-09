// The report carries every figure finished by scripts/build_agency_client_reporting_pack.py. This
// script only swaps one prepared view for another: no arithmetic on a number the reader sees, so a
// screen cannot disagree with the CSV the pack shipped.
(function () {
  'use strict'

  var node = document.getElementById('kpi-data')
  if (!node) return
  var data
  try { data = JSON.parse(node.textContent) } catch (err) { data = null }
  if (!data || !data.views) return

  var select = document.getElementById('client')
  var bars = Array.prototype.slice.call(document.querySelectorAll('.bar'))
  var alerts = Array.prototype.slice.call(document.querySelectorAll('.alert'))
  var rows = Array.prototype.slice.call(document.querySelectorAll('#client-rows .row[data-client]'))
  var emptyAlerts = document.getElementById('alerts-empty')
  var emptyRows = document.getElementById('rows-empty')
  var search = document.getElementById('search')
  var segAll = document.getElementById('seg-all')
  var segHigh = document.getElementById('seg-high')
  var defs = document.getElementById('defs')
  var defsToggle = document.getElementById('defs-toggle')
  var copy = document.getElementById('copy')
  var current = 'all'
  var filter = 'all'

  function setText(key, value) {
    var el = document.querySelector('[data-k="' + key + '"]')
    if (el) el.textContent = value
  }

  function showView(name) {
    var view = data.views[name]
    if (!view) return
    current = name
    if (select) select.value = name
    setText('viewer', view.label)
    setText('finding', view.finding)
    setText('sub', view.note)
    setText('chart-cap', view.chart_caption)
    view.kpis.forEach(function (kpi, i) {
      setText('kpi' + i + 'v', kpi.value)
      setText('kpi' + i + 'n', kpi.note)
      var note = document.querySelector('[data-k="kpi' + i + 'n"]')
      if (note) {
        note.classList.toggle('bad', kpi.tone === 'bad')
        note.classList.toggle('good', kpi.tone === 'good')
      }
    })
    view.channels.forEach(function (channel, i) {
      setText('ch' + i + '.spend', channel.spend_label)
      setText('ch' + i + '.leads', channel.leads)
      setText('ch' + i + '.cpl', channel.cpl_label)
      setText('ch' + i + '.ctr', channel.ctr_label)
    })
    bars.forEach(function (bar) {
      var day = view.daily.filter(function (d) { return d.date === bar.getAttribute('data-date') })[0]
      if (!day) return
      bar.style.height = Math.max(day.height_pct, 0.8) + '%'
      bar.classList.toggle('is-current', Boolean(day.current))
      bar.classList.toggle('is-nodata', day.cpl === null)
      bar.setAttribute('title', day.cpl === null
        ? day.date + ': no leads recorded, spend ' + day.spend
        : day.date + ': cost per lead ' + day.cpl_label + ', ' + day.leads + ' leads')
    })
    var refline = document.getElementById('refline')
    if (refline) refline.style.bottom = view.ref_pct + '%'
    setText('ref-chip', view.ref_label)
    var axisTop = document.querySelector('[data-axis="top"]')
    var axisMid = document.querySelector('[data-axis="mid"]')
    if (axisTop) axisTop.textContent = view.axis_top_label
    if (axisMid) axisMid.textContent = view.axis_mid_label
    var alt = document.getElementById('bars-alt')
    if (alt) {
      alt.textContent = 'Cost per lead per day for ' + view.label + ': ' + view.daily.map(function (d) {
        return d.date.slice(-2) + ' ' + (d.cpl === null ? 'no leads' : d.cpl_label)
      }).join(', ') + '. ' + view.chart_caption + '.'
    }
    setText('seg-all', 'All ' + view.alert_counts.all)
    setText('seg-high', 'High ' + view.alert_counts.high)
    rows.forEach(function (row) {
      row.classList.toggle('is-selected', row.getAttribute('data-client') === name)
    })
    applyAlerts()
    applySearch()
  }

  function applyAlerts() {
    var shown = 0
    alerts.forEach(function (item) {
      var clientOk = current === 'all' || item.getAttribute('data-client') === current
      var severityOk = filter === 'all' || item.getAttribute('data-severity') === 'high'
      item.hidden = !(clientOk && severityOk)
      if (clientOk && severityOk) shown += 1
    })
    if (emptyAlerts) emptyAlerts.hidden = shown > 0
  }

  function applySearch() {
    if (!search) return
    var needle = search.value.trim().toLowerCase()
    var shown = 0
    rows.forEach(function (row) {
      var hit = !needle || row.getAttribute('data-client').toLowerCase().indexOf(needle) !== -1
      row.hidden = !hit
      if (hit) shown += 1
    })
    if (emptyRows) emptyRows.hidden = shown > 0
  }

  if (select) {
    select.addEventListener('change', function () { showView(select.value) })
  }
  rows.forEach(function (row) {
    var button = row.querySelector('.client-btn')
    if (button) {
      button.addEventListener('click', function () { showView(button.getAttribute('data-client')) })
    }
  })
  if (search) search.addEventListener('input', applySearch)
  if (segAll) {
    segAll.addEventListener('click', function () {
      filter = 'all'
      segAll.classList.add('is-on')
      segAll.setAttribute('aria-pressed', 'true')
      segHigh.classList.remove('is-on')
      segHigh.setAttribute('aria-pressed', 'false')
      applyAlerts()
    })
  }
  if (segHigh) {
    segHigh.addEventListener('click', function () {
      filter = 'high'
      segHigh.classList.add('is-on')
      segHigh.setAttribute('aria-pressed', 'true')
      segAll.classList.remove('is-on')
      segAll.setAttribute('aria-pressed', 'false')
      applyAlerts()
    })
  }
  if (defsToggle && defs) {
    defsToggle.addEventListener('click', function () {
      var open = defs.hidden
      defs.hidden = !open
      defsToggle.setAttribute('aria-expanded', open ? 'true' : 'false')
      defsToggle.textContent = open ? 'Hide the definitions' : 'How these numbers are worked out'
      if (open) defs.scrollIntoView({ block: 'nearest' })
    })
  }
  if (copy) {
    copy.addEventListener('click', function () {
      var view = data.views[current]
      var text = 'November 2026 client report, ' + view.label + '. '
        + view.kpis.map(function (kpi) { return kpi.label + ' ' + kpi.value + ' (' + kpi.note + ')' }).join('; ')
        + '. ' + view.alert_counts.all + ' alerts.'
      var done = function (label) {
        copy.textContent = label
        window.setTimeout(function () { copy.textContent = 'Copy summary' }, 1800)
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(function () { done('Copied') }, function () { done('Copy blocked') })
      } else {
        done('Copy blocked')
      }
    })
  }

  showView('all')
})()
