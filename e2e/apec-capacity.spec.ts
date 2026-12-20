import { test, expect as baseExpect } from '@playwright/test'
import { readFileSync, mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { execFileSync } from 'node:child_process'
import { join } from 'node:path'

// The iframe is fulfilled from an in-memory route; on a busy shared host its script can start after
// the default 5s assertion window, so give this spec's frame assertions more room.
const expect = baseExpect.configure({ timeout: 30_000 })

const url = 'https://benthepythondev.gumroad.com/tool-apec-jobs-ops-pack'
const offer = 'https://benthepythondev.gumroad.com/l/schtlh'
const sandbox = 'allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox'
const engine = process.env.APEC_PREVIEW
const params = 'utm_source=organic&utm_medium=tool&utm_campaign=review&utm_term=board&utm_content=one&gclid=qa'
function localBuild() {
  const dir = mkdtempSync(join(tmpdir(), 'apec-capacity-'))
  try {
    const file = join(dir, 'page.html')
    execFileSync('python3', ['tools/apec-jobs-ops-pack/build.py', '--output', file])
    return readFileSync(file, 'utf8')
  } finally {
    rmSync(dir, {recursive:true, force:true})
  }
}

for (const width of [1440, 390, 768, 320]) {
  test('weekly queue and export at ' + width, async ({ page }) => {
    const html = engine ? readFileSync(engine, 'utf8') : localBuild()
    const errors: string[] = []
    page.on('pageerror', error => errors.push(error.message))
    await page.setViewportSize({width,height:width < 560 ? 844 : 960})
    await page.route('**/*', route => {
      const current = route.request().url()
      if (current === url+'/landing/embed') {
        return route.fulfill({ contentType:'text/html; charset=utf-8', body:'<!doctype html><meta charset="utf-8"><body>'+html+'</body>', headers:{
          'Content-Security-Policy':"sandbox "+sandbox+"; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; connect-src 'none'"
        }})
      }
      if (current.startsWith(url+'?')) return route.fulfill({contentType:'text/html',body:
        '<style>body{margin:0}iframe{width:100%;height:100vh;display:block;border:0}</style><iframe sandbox="'+sandbox+'" src="'+url+'/landing/embed"></iframe>'})
      return route.abort()
    })
    await page.goto(url+'?'+params+'&unrelated=secret')
    const frame = page.frameLocator('iframe')
    const answer = frame.locator('#answer')
    await expect(answer).toHaveText('The queue clears in 6 weeks')
    await expect(frame.locator('#chart b')).toHaveText(['72','60','48','36','24','12','0'])
    const link = frame.locator('header a')
    await expect(link).toBeInViewport()
    const dest = new URL((await link.getAttribute('href'))!)
    expect(dest.origin+dest.pathname).toBe(offer)
    expect(Object.fromEntries(dest.searchParams)).toEqual({...Object.fromEntries(new URLSearchParams(params)),ref:"tool-apec-jobs-ops-pack"})
    const doc = frame.locator('body')
    const events = () => doc.evaluate(() => (window as any).dataLayer.map((x:any)=>x.event))
    expect(await events()).toEqual(['gtm.js'])
    expect(await doc.evaluate(()=>document.characterSet)).toBe('UTF-8')
    await doc.evaluate(() => document.fonts.ready.then(()=>true))
    await doc.evaluate(() => document.fonts.load('16px Plex'))
    await expect.poll(() => doc.evaluate(()=>document.fonts.check('16px Plex'))).toBeTruthy()
    expect(await doc.evaluate(()=>document.documentElement.scrollWidth <= innerWidth)).toBeTruthy()
    expect(JSON.parse((await frame.locator('script[type="application/ld+json"]').textContent())!)['@type']).toBe('WebApplication')
    if (process.env.APEC_SHOTS) {
      await page.screenshot({path:join(process.env.APEC_SHOTS,'review-'+width+'.png')})
    }
    if (process.env.APEC_SHOTS && width===390) {
      await frame.locator('figure').evaluate(el=>el.scrollIntoView({block:'start'}))
      await page.screenshot({path:join(process.env.APEC_SHOTS,'plan-390.png')})
    }
    await frame.locator('#target').click()
    await expect(frame.locator('#budget')).toHaveValue('216')
    await expect(answer).toHaveText('The queue clears in 4 weeks')
    await frame.locator('#budget').fill('108')
    await expect(answer).toHaveText('The backlog stays level')
    await frame.locator('#budget').fill('0')
    await expect(answer).toHaveText('The queue grows each week')
    await frame.locator('#minutes').fill('0')
    await expect(frame.locator('#error')).toBeVisible()
    await expect(frame.locator('#copy')).toBeDisabled()
    await frame.locator('#reset').click()
    await frame.locator('#copy').click()
    await expect(frame.locator('#csv')).toHaveValue(/1,72,18,30,60[\s\S]+6,12,18,30,0$/)
    expect(await events()).toEqual(['gtm.js','apec_forecast_first_use'])
    await frame.locator('#waiting').fill('99999')
    await frame.locator('#incoming').fill('99999')
    await frame.locator('#minutes').fill('1440')
    await expect(frame.locator('#csv')).toBeHidden()
    expect(await doc.evaluate(()=>document.documentElement.scrollWidth<=innerWidth)).toBeTruthy()
    expect(errors).toEqual([])
  })
}
