// Day-0 attribution for the free calculators: keep gclid and the utm tags in this browser, pass them
// to the Gumroad checkout link, and mark the click in the data layer. Nothing leaves the browser
// before the buyer presses the buy button.
const KEYS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content']
const STORE = 'cellwork_attrib'

const kept = (() => {
  let stored = {}
  try { stored = JSON.parse(localStorage.getItem(STORE) || '{}') } catch {}
  let changed = false
  try {
    const params = new URLSearchParams(location.search)
    for (const key of KEYS) {
      const value = params.get(key)
      if (value) { stored[key] = value; changed = true }
    }
    if (changed) { stored.captured_at = new Date().toISOString(); localStorage.setItem(STORE, JSON.stringify(stored)) }
  } catch {}
  return stored
})()

const page = document.documentElement.getAttribute('data-page') || 'calculator'
window.dataLayer = window.dataLayer || []
window.dataLayer.push({ event: 'calculator_view', page, ...Object.fromEntries(KEYS.filter((k) => kept[k]).map((k) => [k, kept[k]])) })

for (const link of document.querySelectorAll('a[data-buy]')) {
  try {
    const url = new URL(link.href)
    for (const key of KEYS) if (kept[key] && !url.searchParams.has(key)) url.searchParams.set(key, kept[key])
    link.href = url.toString()
  } catch {}
  link.addEventListener('click', () => {
    window.dataLayer.push({ event: 'checkout_start', page, value: Number(link.getAttribute('data-buy')) || 0, currency: 'USD', ...Object.fromEntries(KEYS.filter((k) => kept[k]).map((k) => [k, kept[k]])) })
  })
}
