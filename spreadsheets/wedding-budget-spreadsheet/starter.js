// Preserve the campaign that brought the reader here, including when storage is disabled.
const incoming = window.BooksAttrib.captureAttribution()
for (const link of document.querySelectorAll('a[data-buy]')) {
  const url = new URL(link.href)
  for (const key of window.BooksAttrib.TRACKED_KEYS) {
    if (incoming[key]) url.searchParams.set(key, incoming[key])
  }
  link.href = url.href
}

// Count each action once per page visit at the receiver. No cookies or query strings.
const product = 'cellwork-wedding-suite'
const visit = window.crypto?.randomUUID?.()
function record(step, step_order) {
  if (location.hostname !== 'listingrail.com' || !visit ||
      navigator.globalPrivacyControl || navigator.doNotTrack === '1') return
  fetch('https://income.146-59-68-85.nip.io/api/funnel/step', {
    method: 'POST', credentials: 'omit', referrerPolicy: 'no-referrer', keepalive: true,
    body: JSON.stringify({ product, session_id: visit, step, step_order })
  }).catch(() => {}) // The download is a plain link even when tracking is blocked.
}
record('landing', 1)

document.addEventListener('click', event => {
  const link = event.target.closest('a[download], a[data-buy], a[href="#sheets"]')
  if (!link) return
  const action = link.hasAttribute('download') ? 'starter_download'
    : link.hasAttribute('data-buy') ? 'suite_click' : 'sheets_instructions'
  record(action, action === 'suite_click' ? 3 : 2)
  const data = { event: action, product }
  if (link.hasAttribute('download')) data.file_name = link.pathname.split('/').pop()
  window.dataLayer.push(data)
})
