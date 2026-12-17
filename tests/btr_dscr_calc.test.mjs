import test from 'node:test'
import assert from 'node:assert/strict'
import { annualDebtService, dscrImpact, netEffective } from '../btr-tracker/dscr-calc.mjs'

test('annualDebtService computes interest-only and 30-year amortizing debt service accurately', () => {
  // $30,000,000 at 6.5% IO = $1,950,000/yr
  assert.equal(Math.round(annualDebtService(30_000_000, 6.5, 0)), 1_950_000)
  // $30,000,000 at 6.5% over 30 years: monthly payment ~$189,620.41 -> annual ~$2,275,445
  const ads30 = annualDebtService(30_000_000, 6.5, 30)
  assert.ok(Math.abs(ads30 - 2_275_445) < 5, `expected ~2,275,445, got ${ads30}`)
})

test('dscrImpact models 8 weeks free lease-up drag and covenant breach accurately', () => {
  // 150 homes @ $2,400/mo asking, 93% occ, 38% opex ratio, $36M loan @ 6.75% 30-yr amort
  // Stabilized GPR = 150 * 2400 * 12 = $4,320,000
  // Stabilized EGI = 4,320,000 * 0.93 = $4,017,600
  // Fixed OpEx = 4,017,600 * 0.38 = $1,526,688 -> Stabilized NOI = $2,490,912
  // 8 weeks free over 12 months = 8/52 = 15.3846% concession loss on occupied GPR = $618,092.31
  // Year-1 NOI = $2,490,912 - $618,092.31 = $1,872,819.69
  // ADS ($36M @ 6.75%, 30yr) = ~$2,801,945 -> Stabilized DSCR ~0.89x, Year-1 DSCR ~0.67x (breach)
  const r = dscrImpact({
    asking: 2400,
    leaseMonths: 12,
    units: 150,
    kind: 'weeks',
    amount: 8,
    waivedFees: 0,
    occupancyPct: 93,
    opexRatioPct: 38,
    loanAmount: 36_000_000,
    interestRatePct: 6.75,
    amortYears: 30,
  })
  assert.equal(r.ok, true)
  assert.equal(Math.round(r.net), 2031)
  assert.equal(Math.round(r.stabilizedNoi), 2_490_912)
  assert.equal(Math.round(r.year1Noi), 1_872_820)
  assert.equal(r.covenantTone, 'breach')
  assert.ok(r.year1Dscr < r.stabilizedDscr)
  assert.ok(r.dscrDelta < -0.2)
})

test('dscrImpact flags watch band and above-target DSCR properly', () => {
  // Lower leverage $22M loan @ 6.0% IO ($1,320,000 ADS) with 0 concession -> Stabilized NOI ~$2,490,912 -> DSCR ~1.89x (ok)
  const okRes = dscrImpact({
    asking: 2400,
    leaseMonths: 12,
    units: 150,
    kind: 'none',
    amount: 0,
    occupancyPct: 93,
    opexRatioPct: 38,
    loanAmount: 22_000_000,
    interestRatePct: 6.0,
    amortYears: 0,
  })
  assert.equal(okRes.ok, true)
  assert.equal(okRes.covenantTone, 'ok')
  assert.equal(okRes.year1Dscr, okRes.stabilizedDscr)
  assert.ok(okRes.maxFreeWeeks115 > 10)

  // Validation guard
  const bad = dscrImpact({
    asking: 2400,
    leaseMonths: 12,
    units: 150,
    kind: 'weeks',
    amount: 6,
    occupancyPct: 30,
    opexRatioPct: 38,
    loanAmount: 25_000_000,
    interestRatePct: 6.5,
    amortYears: 30,
  })
  assert.equal(bad.ok, false)
  assert.equal(bad.field, 'occupancy')
})

test('re-exported netEffective matches /rent-drops/calc.mjs', () => {
  const r = netEffective({ asking: 2600, leaseMonths: 12, kind: 'months', amount: 1, waivedFees: 0 })
  assert.equal(r.ok, true)
  assert.equal(Math.round(r.net), 2383)
})
