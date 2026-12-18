
;(() => {
  const byId = id => document.getElementById(id)
  const fields = [...document.querySelectorAll('.inputs input')]
  const tags = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content']
  const store = 'https://benthepythondev.gumroad.com'
  const campaign = new URLSearchParams(location.search)
  if (document.referrer && window !== parent) {
    const source = new URL(document.referrer)
    if (source.origin === store && source.pathname === '/tool-apec-jobs-ops-pack') {
      for (const key of tags) if (!campaign.has(key) && source.searchParams.has(key)) campaign.set(key, source.searchParams.get(key))
    }
  }
  // An opaque iframe can deny storage. Keep the current visit usable in that case.
  let saved = new URLSearchParams()
  const keyName = 'apec_review_campaign'
  try { saved = new URLSearchParams(localStorage.getItem(keyName) || '') } catch {}
  if (tags.some(key => campaign.get(key))) {
    saved = new URLSearchParams()
    for (const key of tags) if (campaign.get(key)) saved.set(key, campaign.get(key).slice(0, 256))
    try { localStorage.setItem(keyName, saved.toString()) } catch {}
  }
  const layer = window.dataLayer = window.dataLayer || []
  layer.push({ 'gtm.start': Date.now(), event: 'gtm.js' })
  const track = event => layer.push({ event, tool: 'tool-apec-jobs-ops-pack' })
  for (const link of document.querySelectorAll('.offer')) {
    const url = new URL(link.href)
    for (const key of tags) if (saved.get(key)) url.searchParams.set(key, saved.get(key))
    if (!url.searchParams.has('utm_source')) url.searchParams.set('utm_source', 'apec_review_capacity')
    url.searchParams.set('ref', 'tool-apec-jobs-ops-pack')
    link.href = url.href
    link.addEventListener('click', () => track('apec_offer_click'))
  }

  let first = true
  let plan
  const fmt = number => number.toLocaleString('en-US')
  function render(userAction) {
    byId('feedback').textContent = ''
    byId('csv').hidden = true
    byId('csv').value = ''
    const bad = fields.find(field => !field.validity.valid)
    byId('copy').disabled = !!bad
    byId('error').hidden = !bad
    document.querySelector('figure').hidden = !!bad
    byId('target').hidden = !!bad
    if (bad) {
      byId('error').textContent = bad.labels[0].textContent + ': enter a whole number from ' + bad.min + ' to ' + bad.max + '.'
      byId('answer').textContent = 'Check the workload'
      byId('pace').textContent = byId('advice').textContent = ''
      return
    }
    const input = Object.fromEntries(fields.map(field => [field.id, field.valueAsNumber]))
    plan = forecast(input)
    const { capacity, spare, clear, target, weeks } = plan
    byId('answer').textContent = clear === null ? (spare < 0 ? 'The queue grows each week' : 'The backlog stays level')
      : clear === 0 ? 'No backlog expected' : 'The queue clears in ' + fmt(clear) + (clear === 1 ? ' week' : ' weeks')
    byId('pace').textContent = 'Weekly capacity: ' + fmt(capacity) + (capacity === 1 ? ' review. ' : ' reviews. ') +
      (spare < 0 ? 'Short by ' + fmt(-spare) + ' per week.' : fmt(spare) + ' available for the backlog.')
    const values = [input.waiting, ...weeks.map(w => w.remaining)]
    const max = Math.max(1, ...values)
    byId('chart').replaceChildren(...values.map((n, i) => {
      const col = document.createElement('li')
      const bar = document.createElement('span')
      const count = document.createElement('b')
      const label = document.createElement('span')
      count.textContent = fmt(n)
      bar.className = 'bar'
      bar.style.height = (n / max * 70) + '%'
      label.textContent = i ? 'W' + i : 'Now'
      col.append(count, bar, label)
      return col
    }))
    byId('chart').classList.toggle('large', max >= 10000)
    const extra = target - input.budget
    byId('advice').textContent = extra > 0 ? 'Add ' + fmt(extra) + ' min/week to finish within 4 weeks.'
      : 'Your budget covers the four-week goal. Minimum: ' + fmt(target) + ' min/week.'
    byId('target').hidden = extra <= 0
    byId('target').textContent = 'Use ' + fmt(target) + ' min/week'
    if (userAction && first) { first = false; track('apec_forecast_first_use') }
  }

  fields.forEach(field => field.addEventListener('input', () => render(true)))
  byId('target').addEventListener('click', () => {
    byId('budget').value = plan.target
    render(true)
    byId('budget').focus({ preventScroll: true })
  })
  byId('reset').addEventListener('click', () => {
    for (const field of fields) field.value = field.defaultValue
    render(false)
  })
  byId('copy').addEventListener('click', async () => {
    const output = scheduleCSV(plan.weeks)
    try {
      await navigator.clipboard.writeText(output)
      byId('feedback').textContent = 'Six weeks copied.'
    } catch {
      const box = byId('csv')
      box.value = output
      box.hidden = false
      box.focus()
      box.select()
      byId('feedback').textContent = 'Copy the selected rows below.'
    }
    if (first) { first = false; track('apec_forecast_first_use') }
  })
  render(false)
})()
