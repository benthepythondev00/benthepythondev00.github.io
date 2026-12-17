// BTR Lease-Up Concession & DSCR Impact Calculator for /btr-tracker/.
// Reuses netEffective(), round(), usd(), and WEEKS_PER_MONTH from ../rent-drops/calc.mjs.
import { WEEKS_PER_MONTH, netEffective, round, usd } from '../rent-drops/calc.mjs'

export { WEEKS_PER_MONTH, netEffective, round, usd }

const num = (v) => {
  if (v === '' || v === null || v === undefined) return 0
  const n = typeof v === 'number' ? v : Number(String(v).replace(/[$,%\s]/g, ''))
  return Number.isFinite(n) ? n : NaN
}

/**
 * Standard annual debt service for a fixed-rate loan.
 * When amortYears === 0, computes interest-only (IO) annual debt service.
 */
export function annualDebtService(loanAmount, interestRatePct, amortYears) {
  if (!(loanAmount > 0)) return 0
  const rAnnual = interestRatePct / 100
  if (amortYears === 0) return loanAmount * rAnnual
  const n = amortYears * 12
  if (rAnnual === 0) return (loanAmount / n) * 12
  const r = rAnnual / 12
  const monthly = (loanAmount * (r * (1 + r) ** n)) / ((1 + r) ** n - 1)
  return monthly * 12
}

/**
 * Model Year-1 BTR lease-up concession burn-off and Debt Service Coverage Ratio (DSCR) impact.
 * @param {{
 *   asking: number|string,
 *   leaseMonths: number|string,
 *   units: number|string,
 *   kind: 'weeks'|'months'|'dollars'|'none',
 *   amount: number|string,
 *   waivedFees?: number|string,
 *   occupancyPct: number|string,
 *   opexRatioPct: number|string,
 *   loanAmount: number|string,
 *   interestRatePct: number|string,
 *   amortYears: number|string,
 * }} input
 */
export function dscrImpact(input) {
  const base = netEffective({
    asking: input.asking,
    leaseMonths: input.leaseMonths ?? 12,
    kind: input.kind ?? 'weeks',
    amount: input.amount ?? 0,
    waivedFees: input.waivedFees ?? 0,
    units: input.units ?? 150,
  })
  if (!base.ok) return base

  const occ = num(input.occupancyPct)
  const opex = num(input.opexRatioPct)
  const loan = num(input.loanAmount)
  const rate = num(input.interestRatePct)
  const amort = num(input.amortYears)

  if (!(occ >= 50 && occ <= 100)) {
    return { ok: false, field: 'occupancy', error: 'Occupancy must be between 50% and 100%.' }
  }
  if (!(opex >= 15 && opex <= 75)) {
    return { ok: false, field: 'opex', error: 'Operating expense ratio must be between 15% and 75%.' }
  }
  if (!(loan >= 100000 && loan <= 500000000)) {
    return { ok: false, field: 'loan', error: 'Loan amount must be between $100,000 and $500,000,000.' }
  }
  if (!(rate >= 0 && rate <= 20)) {
    return { ok: false, field: 'rate', error: 'Interest rate must be between 0% and 20%.' }
  }
  if (!(amort === 0 || (amort >= 5 && amort <= 40)) || !Number.isInteger(amort)) {
    return { ok: false, field: 'amort', error: 'Amortization must be 0 (interest-only) or a whole number from 5 to 40 years.' }
  }

  const occFactor = occ / 100
  const opexFactor = opex / 100

  // Stabilized (zero-concession) EGI & NOI
  const stabilizedEgi = base.gprAnnual * occFactor
  const fixedOpex = stabilizedEgi * opexFactor
  const stabilizedNoi = stabilizedEgi - fixedOpex

  // Year-1 lease-up EGI reflects concession burn across occupied homes; fixed operating expenses stay sticky
  const concessionLossOccupied = base.gprConcessionLoss * occFactor
  const year1Egi = Math.max(0, stabilizedEgi - concessionLossOccupied)
  const year1Noi = year1Egi - fixedOpex

  const ads = annualDebtService(loan, rate, amort)
  const stabilizedDscr = ads > 0 ? stabilizedNoi / ads : 0
  const year1Dscr = ads > 0 ? year1Noi / ads : 0
  const dscrDelta = year1Dscr - stabilizedDscr

  // Maximum weeks free before Year-1 DSCR breaches a 1.15x minimum debt covenant
  const targetNoi = ads * 1.15
  const headroom = stabilizedNoi - targetNoi
  let maxFreeWeeks115 = 0
  if (headroom > 0 && stabilizedEgi > 0) {
    const maxDiscountFrac = headroom / stabilizedEgi
    maxFreeWeeks115 = Math.min(base.lease * WEEKS_PER_MONTH, maxDiscountFrac * base.lease * WEEKS_PER_MONTH)
  }

  let covenantStatus = 'Above 1.25x target'
  let covenantTone = 'ok'
  if (year1Dscr < 1.15) {
    covenantStatus = 'Covenant breach (<1.15x)'
    covenantTone = 'breach'
  } else if (year1Dscr < 1.25) {
    covenantStatus = 'Watch band (1.15x–1.24x)'
    covenantTone = 'watch'
  }

  return {
    ...base,
    occupancyPct: occ,
    opexRatioPct: opex,
    loanAmount: loan,
    interestRatePct: rate,
    amortYears: amort,
    stabilizedEgi: round(stabilizedEgi, 2),
    year1Egi: round(year1Egi, 2),
    concessionLossOccupied: round(concessionLossOccupied, 2),
    stabilizedNoi: round(stabilizedNoi, 2),
    year1Noi: round(year1Noi, 2),
    annualDebtService: round(ads, 2),
    stabilizedDscr: round(stabilizedDscr, 2),
    year1Dscr: round(year1Dscr, 2),
    dscrDelta: round(dscrDelta, 2),
    covenantStatus,
    covenantTone,
    maxFreeWeeks115: round(Math.max(0, maxFreeWeeks115), 1),
  }
}

// Browser wiring for BTR DSCR calculator forms (<form data-btr-dscr>) and sortable tables
if (typeof document !== 'undefined') {
  const wireDscr = (form) => {
    const out = (k) => form.querySelector(`[data-out="${k}"]`)
    const err = form.querySelector('[data-error]')
    const unit = form.querySelector('[data-unit]')
    const amountField = form.querySelector('[name="amount"]')
    const render = () => {
      const fd = new FormData(form)
      const kind = String(fd.get('kind') || 'weeks')
      if (unit) {
        unit.textContent = { weeks: 'weeks free', months: 'months free', dollars: 'dollars off', none: '' }[kind] || ''
      }
      if (amountField) amountField.disabled = kind === 'none'

      const r = dscrImpact({
        asking: fd.get('asking'),
        leaseMonths: fd.get('lease'),
        units: fd.get('units'),
        kind,
        amount: fd.get('amount'),
        waivedFees: fd.get('fees') || 0,
        occupancyPct: fd.get('occupancy'),
        opexRatioPct: fd.get('opex'),
        loanAmount: fd.get('loan'),
        interestRatePct: fd.get('rate'),
        amortYears: fd.get('amort'),
      })

      form.querySelectorAll('[aria-invalid]').forEach((el) => el.removeAttribute('aria-invalid'))
      if (!r.ok) {
        if (err) {
          err.textContent = r.error
          err.hidden = false
        }
        const bad = form.querySelector(`[name="${r.field}"]`)
        if (bad) bad.setAttribute('aria-invalid', 'true')
        form.dataset.state = 'error'
        return
      }
      if (err) err.hidden = true
      form.dataset.state = 'ok'

      const setOut = (k, v) => {
        const el = out(k)
        if (el) el.textContent = v
      }
      setOut('dscr-y1', `${r.year1Dscr.toFixed(2)}x`)
      setOut('dscr-stab', `${r.stabilizedDscr.toFixed(2)}x`)
      setOut('dscr-delta', `${r.dscrDelta >= 0 ? '+' : ''}${r.dscrDelta.toFixed(2)}x`)
      setOut('covenant', r.covenantStatus)
      setOut('net', `${usd(r.net)} / mo`)
      setOut('discount', `${usd(r.monthlyDiscount)} / mo (${r.discountPct.toFixed(1)}%)`)
      setOut('noi-y1', `${usd(r.year1Noi)} / yr`)
      setOut('noi-stab', `${usd(r.stabilizedNoi)} / yr`)
      setOut('noi-drag', `${usd(r.concessionLossOccupied)} / yr`)
      setOut('ads', `${usd(r.annualDebtService)} / yr`)
      setOut('max-weeks', `${r.maxFreeWeeks115.toFixed(1)} weeks free`)
      setOut('renewal', `+${r.renewalJumpPct.toFixed(1)}% (${usd(r.asking)} / mo)`)

      const badge = out('covenant')
      if (badge) badge.dataset.tone = r.covenantTone

      const bar = form.querySelector('[data-dscr-bar]')
      if (bar) {
        const fill = Math.max(0, Math.min(1, r.year1Dscr / 1.8))
        bar.style.setProperty('--dscr-fill', String(fill))
        bar.dataset.tone = r.covenantTone
      }
    }

    form.addEventListener('input', render)
    form.addEventListener('change', render)
    form.addEventListener('submit', (e) => {
      e.preventDefault()
      render()
    })
    form.querySelectorAll('[data-preset]').forEach((btn) =>
      btn.addEventListener('click', () => {
        const p = JSON.parse(btn.dataset.preset)
        for (const [k, v] of Object.entries(p)) {
          const f = form.elements.namedItem(k)
          if (f) f.value = String(v)
        }
        render()
      }),
    )
    render()
  }

  document.querySelectorAll('form[data-btr-dscr]').forEach(wireDscr)
}
