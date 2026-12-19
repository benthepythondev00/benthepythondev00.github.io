import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'

const store = 'https://benthepythondev.gumroad.com'
const path = store + '/expired-domain-price-checker'
const query = '?gclid=qa&utm_source=test&utm_medium=qa&utm_campaign=sample&utm_term=drop&utm_content=one&ignore=private'
const embed = path + '/landing/embed'

test('standalone checker works in the Gumroad iframe', async ({page}, testInfo) => {
  const file = process.env.CHECKER_PREVIEW || testInfo.outputPath('checker.html')
  if (!process.env.CHECKER_PREVIEW)
    execFileSync('python3',['scripts/expired_domain_checker.py','--offline','--output',file])
  const html = readFileSync(file,'utf8')
  const errors: string[] = []
  page.on('pageerror', e => errors.push(e.message))
  await page.setExtraHTTPHeaders({'X-IE-Probe':'1'})
  await page.route('**/*', route => {
    const url = route.request().url()
    if (url === path + query) return route.fulfill({contentType:'text/html', body:
      '<style>body{margin:0}iframe{border:0;width:100%;height:100vh;display:block}</style>' +
      '<iframe sandbox="allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox" src="'+embed+'"></iframe>'})
    if (url === embed) return route.fulfill({contentType:'text/html', body:'<!doctype html><meta charset="utf-8"><body>'+html,
      headers:{'Content-Security-Policy':"sandbox allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com; connect-src 'none'"}})
    if (process.env.CHECKER_PREVIEW && /^https:\/\/fonts\.(googleapis|gstatic)\.com\//.test(url)) return route.continue()
    return route.abort()
  })
  await page.goto(path+query)
  const frame = page.frameLocator('iframe')
  const count = frame.locator('#count')
  await expect(count).toHaveText('2 of 5 to review in USD')
  const href = new URL((await frame.locator('.offer').first().getAttribute('href'))!)
  expect(href.origin+href.pathname).toBe(store+'/l/yvjml')
  expect(Object.fromEntries(href.searchParams)).toEqual(Object.fromEntries([...new URLSearchParams(query)].slice(0,6)))
  expect(JSON.parse((await frame.locator('script[type="application/ld+json"]').textContent())!).url).toBe(path)
  for (const width of [1440,390,320,768]) {
    await page.setViewportSize({width,height:width===1440?900:844})
    await frame.locator("body").evaluate(async () => { await document.fonts.ready })
    const body = frame.locator('body')
    expect(await body.evaluate(el=>el.scrollWidth <= el.clientWidth)).toBe(true)
    if (process.env.CHECKER_SHOTS && width>=390) {
      await page.screenshot({path:process.env.CHECKER_SHOTS+'/'+width+'.png'})
    }
  }
  await frame.locator('#max').fill('64')
  await expect(count).toHaveText('1 of 5 to review in USD')
  await frame.locator('#only').check()
  await expect(frame.locator('.row')).toHaveCount(1)
  await frame.locator('summary').click()
  await frame.locator('#select').click()
  await expect(frame.locator('#notes')).toHaveValue(/loop\.example.*−20.00%/)
  await frame.locator('#drop').fill('21')
  await expect(frame.locator('.empty')).toBeVisible()
  await expect(frame.locator('#copy')).toBeHidden()
  await frame.locator('#edit').click()
  await frame.locator('#csv').fill('broken')
  await frame.locator('#apply').click()
  await expect(frame.locator('#error')).toContainText('headers')
  const csv = readFileSync('products/expired-domains-ops-pack/n8n/sample/sample_metric_snapshots.csv','utf8')
  await frame.locator('#csv').fill(csv.replaceAll('Example Expired Domain Alpha','<b>example</b>'))
  await frame.locator('#apply').click()
  await expect(frame.locator('.identity b')).toHaveCount(0)
  await frame.locator('#unit').selectOption('EUR')
  await expect(count).toHaveText('0 of 1 to review in EUR')
  await frame.locator('#unit').selectOption('USD')
  await expect(frame.locator('#max')).toHaveValue('64')
  await frame.locator('#edit').click()
  await frame.locator('#reset').click()
  await expect(count).toHaveText('2 of 5 to review in USD')
  await frame.locator('#email').fill('qa@example.invalid')
  await frame.getByRole('button',{name:'Subscribe'}).click()
  await expect(frame.locator('[data-gumroad-follow-message]')).toContainText('Gumroad store')
  await page.emulateMedia({colorScheme:'dark'})
  await page.setViewportSize({width:390,height:844})
  if (process.env.CHECKER_SHOTS) {
    await page.screenshot({path:process.env.CHECKER_SHOTS+'/dark.png'})
  }
  expect(errors).toEqual([])
})
