// node --test tests/*.mjs
// The three Cellwork calculators, held against values worked out by hand from the suites' own
// spreadsheet tabs. If a formula here changes, the free page and the paid workbook stop agreeing,
// which is the bug these tests exist to catch.
import test from 'node:test'
import assert from 'node:assert/strict'
import { estimate, snowball, wedding, round2 } from '../calculators/calc.js'

// 03_Estimate_Calc, the suite's sample row
const SAMPLE_JOB = { materials: 1800, markup: 25, hours: 24, wage: 38, burden: 28, overhead: 15, targetMargin: 22, tax: 8 }

test('estimate: the suite sample job, every step by hand', () => {
  const r = estimate(SAMPLE_JOB)
  assert.equal(r.markedMaterials, 2250.0) // 1800 * 1.25
  assert.equal(r.burdenedLabour, 1167.36) // 24 * 38 * 1.28
  assert.equal(r.costBase, 3929.96) // (2250 + 1167.36) * 1.15
  assert.equal(r.netQuote, 5038.41) // 3929.96 / 0.78
  assert.equal(r.tax, 403.07) // 5038.41 * 0.08
  assert.equal(r.grossQuote, 5441.48)
  assert.equal(r.profit, 1108.45) // 5038.41 - 3929.96
  assert.ok(Math.abs(r.marginPct - 0.22) < 1e-4, `margin ${r.marginPct}`) // 22.00% once each step rounds to the cent
})

test('estimate: a margin is a share of the quote, not a markup on cost', () => {
  // adding 22% to the cost base quotes 4794.55 and keeps 18.03%, which is the mistake the page warns about
  const r = estimate(SAMPLE_JOB)
  const markupQuote = round2(r.costBase * 1.22)
  assert.equal(markupQuote, 4794.55)
  assert.equal(round2(((markupQuote - r.costBase) / markupQuote) * 100), 18.03)
  assert.ok(markupQuote < r.netQuote)
})

test('estimate: no tax means the client total is the net quote', () => {
  const r = estimate({ ...SAMPLE_JOB, tax: 0 })
  assert.equal(r.tax, 0)
  assert.equal(r.grossQuote, r.netQuote)
})

test('estimate: 100% target margin has no finite quote and must not divide by zero', () => {
  const r = estimate({ ...SAMPLE_JOB, targetMargin: 100 })
  assert.ok(Number.isFinite(r.netQuote), `netQuote ${r.netQuote}`)
  assert.equal(r.netQuote, round2(r.costBase / 0.05))
})

test('estimate: empty and zero inputs stay finite', () => {
  const r = estimate({})
  assert.deepEqual(
    [r.markedMaterials, r.burdenedLabour, r.costBase, r.netQuote, r.tax, r.grossQuote, r.profit],
    [0, 0, 0, 0, 0, 0, 0],
  )
  assert.equal(r.marginPct, 0)
  assert.equal(estimate({ materials: '', hours: 'abc', wage: null }).netQuote, 0)
})

// 02_Debt_Inventory + 03_Snowball_Schedule, the suite's sample household
const SAMPLE_DEBTS = [
  { balance: 1200, apr: 21.9, minimum: 45 },
  { balance: 1850, apr: 6, minimum: 85 },
  { balance: 3600, apr: 19.9, minimum: 110 },
  { balance: 5400, apr: 17.9, minimum: 145 },
  { balance: 11200, apr: 6.9, minimum: 290 },
  { balance: 8500, apr: 10.5, minimum: 225 },
]

test('snowball: the suite sample household, payoff month and interest by hand', () => {
  const r = snowball({ debts: SAMPLE_DEBTS, extra: 350 })
  assert.equal(r.total, 31750)
  assert.equal(r.minimums, 900)
  assert.equal(r.budget, 1250)
  assert.equal(r.aprPct.toFixed(2), '11.72') // 3722.10 / 31750
  assert.equal(r.months, 30)
  assert.equal(r.interest, 4921.86)
  assert.equal(r.minMonths, 44)
  assert.equal(r.minInterest, 7370.28)
  assert.equal(r.saved, 2448.42)
  assert.equal(r.impossible, false)
})

test('snowball: month one and two, worked by hand', () => {
  const r = snowball({ debts: SAMPLE_DEBTS, extra: 350 })
  const [m1, m2] = r.schedule
  assert.deepEqual(m1, { month: 1, begin: 31750, interest: 310.18, payment: 1250, end: 30810.18 }) // ROUND(31750 * 0.11723... / 12, 2)
  assert.equal(m2.begin, 30810.18)
  assert.equal(m2.interest, 300.99) // ROUND(30810.18 * 0.11723... / 12, 2)
  assert.equal(m2.end, 29861.17)
})

test('snowball: a payment below the monthly interest never pays the debt off', () => {
  const r = snowball({ debts: [{ balance: 1000, apr: 24, minimum: 5 }], extra: 0 })
  assert.equal(r.impossible, true)
  assert.equal(r.months, 0)
  assert.equal(r.saved, 0)
})

test('snowball: one big payment clears the balance in one month', () => {
  const r = snowball({ debts: [{ balance: 100, apr: 12, minimum: 10 }], extra: 500 })
  assert.equal(r.months, 1)
  assert.equal(r.interest, 1) // ROUND(100 * 0.12 / 12, 2)
  assert.equal(r.schedule[0].end, 0)
})

test('snowball: empty debts and paid-off rows are ignored', () => {
  const r = snowball({ debts: [] })
  assert.equal(r.total, 0)
  assert.equal(r.months, 0)
  assert.equal(r.aprPct, 0)
  const same = snowball({ debts: [...SAMPLE_DEBTS, { balance: 0, apr: 30, minimum: 99 }], extra: 350 })
  assert.equal(same.total, 31750)
  assert.equal(same.minimums, 900)
})

// 02_Budget_Master + 01_Dashboard, the suite's sample wedding
const SAMPLE_CATEGORIES = { venue: 7100, catering: 11300, photography: 4500, attire: 3650, florals: 2200, music: 1950, stationery: 950 }
const sampleWedding = (over = {}) =>
  wedding({ categories: Object.values(SAMPLE_CATEGORIES), contingency: 10, target: 34500, guests: 80, ...over })

test('wedding: the suite sample wedding, total, reserve and cost per guest', () => {
  const r = sampleWedding()
  assert.equal(r.subtotal, 31650)
  assert.equal(r.contingency, 3165) // ROUND(31650 * 10%, 2)
  assert.equal(r.total, 34815)
  assert.equal(r.remaining, -315)
  assert.equal(r.over, 315)
  assert.equal(r.perGuest, 435.19) // ROUND(34815 / 80, 2)
})

test('wedding: a target above the total reports money left, not a negative', () => {
  const r = sampleWedding({ target: 40000 })
  assert.equal(r.remaining, 5185)
  assert.equal(r.over, -5185)
})

test('wedding: no guests means no cost per guest, never a division by zero', () => {
  assert.equal(sampleWedding({ guests: 0 }).perGuest, null)
  assert.equal(sampleWedding({ guests: '' }).perGuest, null)
})

test('wedding: zero contingency and empty categories stay finite', () => {
  const r = sampleWedding({ contingency: 0 })
  assert.equal(r.contingency, 0)
  assert.equal(r.total, 31650)
  const empty = wedding({ categories: [], contingency: 10, target: 0, guests: 0 })
  assert.deepEqual([empty.subtotal, empty.contingency, empty.total, empty.remaining], [0, 0, 0, 0])
})
