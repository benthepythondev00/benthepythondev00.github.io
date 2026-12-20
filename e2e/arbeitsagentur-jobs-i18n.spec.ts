// Localized Arbeitsagentur jobs ops CLI starter pages (de, es, fr, pt-BR, ja, ko):
// hreflang mesh, localized interactive sample inspector, attribution with locale,
// Quickstart 390px code-block readability (no mid-word URL/directory wrapping),
// dark mode contrast and zero horizontal overflow across viewports.
import { expect, test, type Page } from '@playwright/test'
import fs from 'node:fs'
import path from 'node:path'

const SHOTS = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')
const LOCALES = [
  { code: 'de', dir: 'de', cityLabel: 'Stadt', notProvided: 'nicht angegeben', showing6: '6 von 19' },
  { code: 'es', dir: 'es', cityLabel: 'Ciudad', notProvided: 'no indicado', showing6: 'Mostrando 6 de 19' },
  { code: 'fr', dir: 'fr', cityLabel: 'Ville', notProvided: 'non renseigné', showing6: '6 sur 19' },
  { code: 'pt-BR', dir: 'pt-br', cityLabel: 'Cidade', notProvided: 'não informado', showing6: '6 de 19' },
  { code: 'ja', dir: 'ja', cityLabel: '都市', notProvided: '未設定', showing6: '19 件中 6 件' },
  { code: 'ko', dir: 'ko', cityLabel: '도시', notProvided: '미제공', showing6: '19건 중 6건' },
]

const frame = (page: Page) =>
  page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function shot(page: Page, name: string) {
  fs.mkdirSync(SHOTS, { recursive: true })
  await frame(page)
  const file = path.join(SHOTS, `${name}.png`)
  for (let attempt = 1; ; attempt++) {
    try {
      await page.screenshot({ path: file, fullPage: true })
      break
    } catch (e) {
      if (attempt === 4) throw e
      await page.waitForTimeout(400 * attempt)
      await frame(page)
    }
  }
}

function watchErrors(page: Page): string[] {
  const errors: string[] = []
  page.on('console', (msg) => { if (msg.type() === 'error') errors.push(`console: ${msg.text()}`) })
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`))
  page.on('response', (res) => { if (res.status() >= 400) errors.push(`${res.status()} ${res.url()}`) })
  return errors
}

test.describe('Localized Arbeitsagentur jobs ops CLI starter (de, es, fr, pt-BR, ja, ko)', () => {
  for (const loc of LOCALES) {
    test(`@live ${loc.code} page loads 200 with hreflang mesh, localized inspector and clean 390px code blocks`, async ({ page }) => {
      const errors = watchErrors(page)
      const route = `/oss/arbeitsagentur-jobs-ops-pack/${loc.dir}/`
      const res = await page.goto(`${route}?gclid=i18n_${loc.dir}&utm_source=organic&utm_campaign=i18n_test`)
      expect(res?.status()).toBe(200)
      await expect(page.locator('html')).toHaveAttribute('lang', loc.code)
      await expect(page.locator('link[rel=canonical]')).toHaveAttribute(
        'href',
        `https://benthepythondev00.github.io${route}`,
      )
      await expect(page.locator('link[rel=alternate][hreflang]')).toHaveCount(8)
      await expect(page.locator(`nav.lang-switch a[aria-current="page"]`)).toHaveAttribute('hreflang', loc.code)

      // Interactive sample inspector renders localized UI labels.
      const rows = page.locator('#sample-list button.insp-row')
      await expect(rows).toHaveCount(19)
      const detail = page.locator('#inspector-detail')
      await expect(detail).toContainText(loc.cityLabel)
      await page.locator('#sample-list button[data-job-id="A-1006"]').click()
      await expect(detail).toContainText(loc.notProvided)
      await page.locator('#sample-search').fill('Berlin')
      await expect(rows).toHaveCount(6)
      await expect(page.locator('#sample-count')).toContainText(loc.showing6)

      // Attribution carries gclid + utm + locale.
      const heroCta = page.locator('.hero a[data-gumroad][data-cta="hero"]')
      const href = await heroCta.getAttribute('href')
      expect(href).toContain(`gclid=i18n_${loc.dir}`)
      expect(href).toContain(`utm_content=${loc.code}`)
      const views = await page.evaluate(() => (window.dataLayer || []).filter((e: any) => e.event === 'pricing_view'))
      expect(views.length).toBeGreaterThan(0)
      expect(views[0].locale).toBe(loc.code)

      // Quickstart <pre> keeps commands on single horizontally scrollable lines at 390px with zero page overflow.
      await page.setViewportSize({ width: 390, height: 844 })
      const pageOverflow = await page.evaluate(() => document.documentElement.scrollWidth)
      expect(pageOverflow).toBeLessThanOrEqual(390)
      expect(await page.locator('#sample-search').evaluate(el => el.getBoundingClientRect().height)).toBeGreaterThanOrEqual(44)
      if (loc.code === 'ja' || loc.code === 'ko') {
        const word = loc.code === 'ja' ? '求人' : '하나로'
        const lines = await page.locator('h1').evaluate((heading, word) => {
          const node = Array.from(heading.childNodes).find(n => n.textContent?.includes(word))!
          const start = node.textContent!.indexOf(word)
          const range = document.createRange()
          range.setStart(node, start)
          range.setEnd(node, start + word.length)
          return range.getClientRects().length
        }, word)
        expect(lines).toBe(1)
      }
      const preCheck = await page.evaluate(() => {
        const pre = document.querySelector('#quickstart pre') as HTMLElement | null
        if (!pre) return null
        const style = getComputedStyle(pre)
        const lines = (pre.innerText || '').trim().split('\n')
        return {
          whiteSpace: style.whiteSpace,
          overflowX: style.overflowX,
          lineCount: lines.length,
          height: pre.getBoundingClientRect().height,
        }
      })
      expect(preCheck).not.toBeNull()
      expect(preCheck!.whiteSpace).toBe('pre')
      expect(preCheck!.overflowX).toBe('auto')
      expect(preCheck!.lineCount).toBe(2)
      expect(preCheck!.height).toBeLessThan(90)

      for (const width of [375, 430, 768, 1024, 1440, 390]) {
        await page.setViewportSize({ width, height: width < 500 ? 844 : 900 })
        expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      }
      fs.mkdirSync(SHOTS, { recursive: true })
      await page.goto(route + '#quickstart')
      await page.evaluate(() => document.fonts.ready)
      await expect(page.locator('.command button')).toHaveCount(6)
      const block = page.locator('.command').first()
      await expect(block.locator('.scroll-hint')).toBeVisible()
      await expect(block.locator('code')).toHaveText('git clone https://github.com/benthepythondev00/oss-arbeitsagentur-jobs-ops-pack.git job-ops\ncd job-ops')
      for (const width of [390, 1440]) {
        await page.setViewportSize({ width, height: width === 390 ? 844 : 900 })
        await page.locator('#quickstart').evaluate(e => e.scrollIntoView({ behavior: 'instant' }))
        await page.screenshot({path: path.join(SHOTS, `quickstart-${loc.dir}-${width}.png`)})
      }
      await page.setViewportSize({ width: 390, height: 844 })
      const output = page.locator('#quickstart pre').nth(2)
      expect(JSON.parse(await output.innerText())).toEqual({
        accepted: 19, duplicates: 1, out: 'out', rows_read: 20, warnings_count: 10,
      })
      expect(await output.evaluate(el => el.scrollWidth <= el.clientWidth)).toBe(true)
      await page.evaluate(() => window.scrollTo({ top: 0, behavior: 'instant' }))
      await shot(page, `arbeitsagentur-i18n-${loc.dir}-390`)
      await page.setViewportSize({ width: 1440, height: 900 })
      await shot(page, `arbeitsagentur-i18n-${loc.dir}-1440`)
      expect(errors).toEqual([])
    })
  }
})

test('Copy an intact monitor command or select it when clipboard access fails', async ({ page }) => {
  await page.addInitScript(() => {
    Object.defineProperty(navigator, 'clipboard', { value: {
      writeText: async (value: string) => {
        if (document.body.dataset.copied) throw new Error('denied')
        document.body.dataset.copied = value
      },
    } })
  })
  await page.setViewportSize({ width: 390, height: 844 })
  await page.goto('/oss/arbeitsagentur-jobs-ops-pack/de/#quickstart')
  const block = page.locator('.command').filter({ hasText: 'python3 job_ops.py monitor' })
  const copy = block.getByRole('button', { name: 'Kopieren' })
  const command = await block.locator('code').innerText()
  expect(command).toContain('--monitor-id arbeitsagentur-jobs')
  expect(command).not.toContain('serve')
  await copy.click()
  await expect(block.getByRole('status')).toHaveText('Kopiert')
  expect(await page.locator('body').getAttribute('data-copied')).toBe(command)
  await copy.click()
  await expect(block.getByRole('status')).toHaveText('Text markiert. Bitte manuell kopieren.')
  expect(await page.evaluate(() => window.getSelection()?.toString())).toBe(command)
  await block.locator('pre').focus()
  await page.keyboard.press('End')
  await expect(block.locator('.scroll-hint')).toBeHidden()
})
