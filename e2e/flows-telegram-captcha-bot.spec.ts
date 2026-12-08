// The two visitor flows on /telegram-captcha-bot/: a member who answers the captcha, and one who
// stalls. Screenshots are named flow-<flow>-<width>.png because that is what the engine reads back.
import { expect, test, type Page } from '@playwright/test'
import path from 'node:path'

const PAGE = '/telegram-captcha-bot/'
const shots = process.env.SCREENSHOT_DIR || path.join('test-results', 'screens')

const frame = (page: Page) =>
  page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(() => r(null)))))

async function snap(page: Page, flow: string) {
  for (const [width, height] of [[1440, 900], [390, 844]] as const) {
    await page.setViewportSize({ width, height })
    await frame(page)
    const file = path.join(shots, `flow-${flow}-${width}.png`)
    for (let attempt = 1; ; attempt++) {
      // a loaded box can refuse a capture before the new viewport is composited
      try {
        await page.screenshot({ path: file })
        break
      } catch (e) {
        if (attempt === 4) throw e
        await page.waitForTimeout(300 * attempt)
        await frame(page)
      }
    }
  }
  await page.setViewportSize({ width: 1440, height: 900 })
}

async function answer(page: Page) {
  const question = await page.locator('#gate-question').innerText()
  const [left, right] = (question.match(/\d+/g) ?? []).map(Number)
  const values = await page.locator('#gate-answers button').allInnerTexts()
  return { answer: left + right, values }
}

let errors: string[] = []
test.beforeEach(async ({ page }) => {
  errors = []
  page.on('pageerror', (e) => errors.push(e.message))
  page.on('console', (m) => {
    if (m.type() === 'error') errors.push(m.text())
  })
})
test.afterEach(() => expect(errors).toEqual([]))

test('@live flow captcha solved: the member answers and posts', async ({ page }) => {
  await page.goto(PAGE)
  await expect(page.getByRole('heading', { level: 1 })).toContainText('One question')
  await page.getByRole('button', { name: 'Admit a new member' }).click()
  await expect(page.locator('#gate-state')).toHaveText('muted')

  const { answer: right, values } = await answer(page)
  await page.getByRole('button', { name: String(right), exact: true }).click()

  await expect(page.locator('#gate-state')).toHaveText('verified')
  await expect(page.locator('#gate-verdict')).toContainText('You are in')
  await expect(page.locator('#gate-verdict')).toContainText('Welcome message sent')
  for (const button of await page.locator('#gate-answers button').all()) {
    await expect(button).toBeDisabled()
  }
  expect(values).toContain(String(right))
  await snap(page, 'captcha-solved')
})

test('@live flow captcha removed: two wrong answers remove the member', async ({ page }) => {
  await page.goto(PAGE)
  await page.getByRole('button', { name: 'Admit a new member' }).click()

  const { answer: right, values } = await answer(page)
  const wrong = values.filter((value) => Number(value) !== right)
  expect(wrong).toHaveLength(3)

  await page.getByRole('button', { name: wrong[0], exact: true }).click()
  await expect(page.locator('#gate-tries')).toContainText('1 tries left')
  await page.getByRole('button', { name: wrong[1], exact: true }).click()

  await expect(page.locator('#gate-state')).toHaveText('removed')
  await expect(page.locator('#gate-verdict')).toContainText('Removed')
  await expect(page.locator('#gate-tries')).toHaveText('0 tries left')
  await expect(page.locator('#gate-log')).toContainText('captcha timeout')
  await snap(page, 'captcha-removed')
})
