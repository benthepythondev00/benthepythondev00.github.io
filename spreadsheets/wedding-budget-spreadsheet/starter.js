// Preserve the campaign that brought the reader here, including when storage is disabled.
const incoming = window.BooksAttrib.captureAttribution()
for (const link of document.querySelectorAll('a[data-buy]')) {
  const url = new URL(link.href)
  for (const key of window.BooksAttrib.TRACKED_KEYS) {
    if (incoming[key]) url.searchParams.set(key, incoming[key])
  }
  link.href = url.href
}

document.addEventListener('click', event => {
  const link = event.target.closest('a[download], a[data-buy], a[href="#sheets"]')
  if (!link) return
  const action = link.hasAttribute('download') ? 'starter_download'
    : link.hasAttribute('data-buy') ? 'suite_click' : 'sheets_instructions'
  const data = { event: action, product: "cellwork-wedding-suite" }
  if (link.hasAttribute("download")) data.file_name = link.pathname.split("/").pop()
  window.dataLayer.push(data)
})
