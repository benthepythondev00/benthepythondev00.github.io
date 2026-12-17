import { test, expect } from '@playwright/test'
import { execFileSync } from 'node:child_process'
import { readFileSync } from 'node:fs'
import { join } from 'node:path'

const url = 'https://benthepythondev.gumroad.com/tool-relocate-me-jobs-ops-pack'
const params = 'gclid=qa&utm_source=test&utm_medium=organic&utm_campaign=salary&utm_term=jobs&utm_content=sample'

for (const width of [1440, 390, 768]) {
  test('Gumroad salary review ' + width, async ({ page }, info) => {
    const file = process.env.RELOCATE_PREVIEW || info.outputPath('page.html')
    if (!process.env.RELOCATE_PREVIEW)
      execFileSync('python3', ['scripts/relocate_salary_page.py', '--build', '--output', file])
    const errors: string[] = []
    page.on('pageerror', e => errors.push(e.message))
    const height = width === 390 ? 844 : 960
    await page.setViewportSize({ width, height })
    await page.emulateMedia({ colorScheme: width === 768 ? 'dark' : 'light' })
    await page.route('**/*', route => {
      const request = route.request().url()
      if (request === url + '?' + params)
        return route.fulfill({ contentType: 'text/html', body: `<!doctype html><style>body{margin:0}iframe{display:block;width:100%;height:100vh;border:0}</style><iframe sandbox="allow-scripts allow-forms allow-popups allow-popups-to-escape-sandbox" src="${url}/landing/embed"></iframe>` })
      if (request === url + '/landing/embed')
        return route.fulfill({ contentType: 'text/html', body: readFileSync(file, 'utf8'),
          headers: { 'Content-Security-Policy': "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; font-src data:; connect-src 'none'" } })
      return route.abort()
    })
    await page.goto(url + '?' + params)
    const frame = page.frameLocator('iframe')
    const get = (s: string) => frame.locator(s)
    await expect(get('#count')).toHaveText('3 of 5 flagged')
    await expect(get('[data-buy]').first()).toHaveAttribute('href', 'https://benthepythondev.gumroad.com/l/pnjpnt?' + params)
    await get('main').evaluate(async () => { await document.fonts.ready })
    const capture = async (label: string) => {
      expect(await get('main').evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(width)
      const name = label + '-' + width + '.png'
      await page.screenshot({path: process.env.RELOCATE_SHOTS ? join(process.env.RELOCATE_SHOTS,name) : info.outputPath(name)})
    }
    await capture('review')
    await get('#limit').press('ArrowRight')
    await expect(get('#count')).toHaveText('2 of 5 flagged')
    await get('#flags').click()
    await expect(get('#rows .line')).toHaveCount(2)
    await get('#copy').click()
    await expect(get('#tsv')).toHaveValue(/NL-08.*-18\.18\nUS-32.*15\.00/)
    await get('#edit').click()
    await get('#input').fill('bad header')
    await get('#run').click()
    await expect(get('#error')).toContainText('header')
    await capture('edit')
    await get('#file').setInputFiles('products/relocate-me-jobs-ops-pack/n8n/sample/sample_metric_snapshots.csv')
    await expect(get('#input')).toHaveValue(/ROLE-001/)
    await get('#run').click()
    await get('#limit').press('ArrowLeft')
    await expect(get('#count')).toHaveText('2 of 3 flagged')
    await expect(get('#rows')).toContainText('-25.45%')
    await get('#reset').click()
    await expect(get('#count')).toHaveText('3 of 5 flagged')
    expect(errors).toEqual([])
  })
}
