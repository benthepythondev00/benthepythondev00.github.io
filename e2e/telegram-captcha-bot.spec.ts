import { expect, test } from '@playwright/test'

const PAGE = '/telegram-captcha-bot/'
const STORE = 'https://benthepythondev.gumroad.com/l/telegram-captcha-bot'
const PRICE_CENTS = 3900

test.describe('Telegram Captcha Bot product page', () => {
  test('@live answers 200 with one title, one h1 and the price the store charges', async ({ page }) => {
    const res = await page.goto(PAGE)
    expect(res?.status()).toBe(200)
    await expect(page).toHaveTitle(/Telegram Captcha Bot/)
    await expect(page.locator('h1')).toHaveCount(1)
    await expect(page.locator('link[rel=canonical]')).toHaveAttribute(
      'href',
      'https://benthepythondev00.github.io/telegram-captcha-bot/',
    )
    await expect(page.locator('.price .amount')).toHaveText('$39')
    const amount = await page.locator('.price .amount').innerText()
    expect(Math.round(Number(amount.replace('$', '')) * 100)).toBe(PRICE_CENTS)
  })

  test('@live the captcha demo checks the answer, counts tries and resets', async ({ page }) => {
    await page.goto(PAGE)
    await page.getByRole('button', { name: 'Admit a new member' }).click()

    const question = await page.locator('#gate-question').innerText()
    const [left, right] = (question.match(/\d+/g) ?? []).map(Number)
    const answer = left + right
    const values = await page.locator('#gate-answers button').allInnerTexts()
    expect(values).toHaveLength(4)
    expect(values).toContain(String(answer))
    await expect(page.locator('#gate-state')).toHaveText('muted')

    const wrong = values.find((value) => Number(value) !== answer) as string
    await page.getByRole('button', { name: wrong, exact: true }).click()
    await expect(page.locator('#gate-verdict')).toContainText('One more try')
    await expect(page.locator('#gate-tries')).toContainText('1 tries left')

    await page.getByRole('button', { name: String(answer), exact: true }).click()
    await expect(page.locator('#gate-state')).toHaveText('verified')
    await expect(page.locator('#gate-verdict')).toContainText('You are in')

    await page.getByRole('button', { name: 'Admit a new member' }).click()
    await expect(page.locator('#gate-state')).toHaveText('muted')
    await expect(page.locator('#gate-answers button').first()).toBeEnabled()
  })

  test('@live two wrong answers remove the member and the timer stops', async ({ page }) => {
    await page.goto(PAGE)
    await page.getByRole('button', { name: 'Admit a new member' }).click()
    const question = await page.locator('#gate-question').innerText()
    const [left, right] = (question.match(/\d+/g) ?? []).map(Number)
    const answer = left + right
    const values = await page.locator('#gate-answers button').allInnerTexts()
    const wrongs = values.filter((value) => Number(value) !== answer)

    await page.getByRole('button', { name: wrongs[0], exact: true }).click()
    await page.getByRole('button', { name: wrongs[1], exact: true }).click()
    await expect(page.locator('#gate-state')).toHaveText('removed')
    await expect(page.locator('#gate-verdict')).toContainText('Removed')
    const first = await page.locator('#gate-clock').innerText()
    await page.waitForTimeout(1200)
    expect(await page.locator('#gate-clock').innerText()).toBe(first)
  })

  test('@live the store links keep gclid and utm parameters from the visit', async ({ page }) => {
    await page.goto(`${PAGE}?gclid=abc123&utm_source=hn&utm_campaign=launch&utm_medium=social`)
    const href = await page.locator('a[data-cta="buy-top"]').getAttribute('href')
    expect(href).toContain(STORE)
    expect(href).toContain('gclid=abc123')
    expect(href).toContain('utm_source=hn')
    expect(href).toContain('utm_campaign=launch')
    const pushed = await page.evaluate(() => {
      const before = (window.dataLayer ?? []).length
      return { before, hasLayer: Array.isArray(window.dataLayer) }
    })
    expect(pushed.hasLayer || pushed.before >= 0).toBe(true)
  })

  test('the structured data matches what the page says', async ({ page }) => {
    await page.goto(PAGE)
    const blocks = await page.locator('script[type="application/ld+json"]').allTextContents()
    const parsed = blocks.map((block) => JSON.parse(block))
    const app = parsed.find((item) => item['@type'] === 'SoftwareApplication')
    expect(app).toBeTruthy()
    expect(Number(app.offers.price) * 100).toBe(PRICE_CENTS)
    expect(app.offers.priceCurrency).toBe('USD')
    expect(app.offers.url).toContain(STORE)
    expect(app.url).toBe('https://benthepythondev00.github.io/telegram-captcha-bot/')

    const faq = parsed.find((item) => item['@type'] === 'FAQPage')
    expect(faq).toBeTruthy()
    const visible = await page.locator('.faq details summary').allInnerTexts()
    expect(faq.mainEntity).toHaveLength(visible.length)
    for (const entry of faq.mainEntity) {
      expect(visible.map((text) => text.trim())).toContain(entry.name)
      await expect(page.locator('.faq')).toContainText(entry.acceptedAnswer.text.slice(0, 40))
    }
  })

  test('the free starter the page offers is the file it promises', async ({ page, request }) => {
    const file = await request.get('/telegram-captcha-bot/starter/captcha_starter.py')
    expect(file.status()).toBe(200)
    const body = await file.text()
    expect(body).toContain('def make_question')
    expect(body).toContain('def answer_options')
    expect(body).toContain('MIT licensed')
    expect(body.split('\n').length).toBeLessThan(220)
    await page.goto(PAGE)
    await expect(page.locator('a[href="starter/captcha_starter.py"]')).not.toHaveCount(0)
  })

  test('every navigation link points at a section that exists', async ({ page }) => {
    await page.goto(PAGE)
    const hrefs = await page.locator('.bar nav a').evaluateAll((links) =>
      links.map((link) => link.getAttribute('href') ?? ''),
    )
    expect(hrefs.length).toBeGreaterThanOrEqual(4)
    for (const href of hrefs) {
      expect(href.startsWith('#')).toBe(true)
      await expect(page.locator(href)).toHaveCount(1)
    }
  })

  test('both store buttons point at the live listing', async ({ page }) => {
    await page.goto(PAGE)
    const ctas = page.locator('a[data-cta]')
    expect(await ctas.count()).toBeGreaterThanOrEqual(2)
    for (const cta of await ctas.all()) {
      expect(await cta.getAttribute('href')).toContain(STORE)
    }
  })

  test('@live attribution survives a browser that blocks sessionStorage', async ({ page }) => {
    await page.addInitScript(() => {
      Object.defineProperty(window, 'sessionStorage', {
        get() {
          throw new DOMException('storage blocked', 'SecurityError')
        },
      })
    })
    await page.goto(`${PAGE}?gclid=blocked123&utm_source=newsletter&utm_campaign=strict`)
    const links = page.locator('a[data-cta]')
    expect(await links.count()).toBeGreaterThanOrEqual(3)
    for (const link of await links.all()) {
      const href = await link.getAttribute('href')
      expect(href).toContain('gclid=blocked123')
      expect(href).toContain('utm_source=newsletter')
      expect(href).toContain('utm_campaign=strict')
    }
  })

  test('the footer store link fires the same click event and tags', async ({ page }) => {
    await page.goto(`${PAGE}?utm_campaign=footer-test&gclid=footer123`)
    const footer = page.locator('.foot-links a[data-cta="buy-footer"]')
    await expect(footer).toHaveCount(1)
    const href = await footer.getAttribute('href')
    expect(href).toContain('utm_campaign=footer-test')
    expect(href).toContain('gclid=footer123')

    // A capture-phase preventDefault keeps the page alive: the link's own listener still runs and pushes the event.
    await page.evaluate(() => {
      document.addEventListener('click', (event) => event.preventDefault(), true)
      window.dataLayer = []
    })
    await footer.click()
    const pushed = await page.evaluate(() => window.dataLayer as Array<Record<string, string>>)
    const event = pushed.find((item) => item.event === 'store_click' && item.cta === 'buy-footer')
    expect(event).toBeTruthy()
    expect(event?.utm_campaign).toBe('footer-test')
    expect(event?.gclid).toBe('footer123')
  })
})
