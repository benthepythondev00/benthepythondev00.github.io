// Cellwork free calculators. The formulas are copied from the suites' own spreadsheet tabs so the
// free page and the paid workbook cannot disagree:
//   trade-profit     <- trade-bookkeeping-suite 03_Estimate_Calc
//   debt-snowball    <- debt-snowball-suite 03_Snowball_Schedule + 02_Debt_Inventory
//   wedding-budget   <- wedding-suite 02_Budget_Master + 01_Dashboard
// Every function is pure; the DOM wiring sits at the bottom behind guards.

/** Excel ROUND(x, 2): half away from zero, without float dust. */
export const round2 = (x) => Math.round((Number(x) + Number.EPSILON) * 100) / 100

const num = (v, fallback = 0) => {
  const n = typeof v === 'number' ? v : parseFloat(String(v ?? '').replace(/[^0-9.eE+-]/g, ''))
  return Number.isFinite(n) ? n : fallback
}
const pct = (v) => Math.min(1, Math.max(0, num(v) / 100))

/** 03_Estimate_Calc: materials markup, labour burden, overhead, target margin, VAT. */
export function estimate(input) {
  const materials = Math.max(0, num(input.materials))
  const hours = Math.max(0, num(input.hours))
  const wage = Math.max(0, num(input.wage))
  const margin = pct(input.targetMargin)
  const markedMaterials = round2(materials * (1 + pct(input.markup)))
  const burdenedLabour = round2(hours * wage * (1 + pct(input.burden)))
  const costBase = round2((markedMaterials + burdenedLabour) * (1 + pct(input.overhead)))
  // A 100% target margin has no finite quote; the workbook's formula would divide by zero, so it caps.
  const netQuote = round2(costBase / (1 - Math.min(margin, 0.95)))
  const tax = round2(netQuote * pct(input.tax))
  const grossQuote = round2(netQuote + tax)
  const profit = round2(netQuote - costBase)
  return {
    markedMaterials, burdenedLabour, costBase, netQuote, tax, grossQuote, profit,
    marginPct: netQuote > 0 ? profit / netQuote : 0,
  }
}

/**
 * 02_Debt_Inventory + 03_Snowball_Schedule, as the workbook runs them: one weighted average APR on
 * the whole balance, the monthly budget is every minimum plus the extra, and interest is charged
 * before the payment. Minimums-only is the same run without the extra.
 */
export function snowball(input) {
  const debts = (input.debts || [])
    .map((d) => ({ balance: Math.max(0, num(d.balance)), apr: Math.max(0, num(d.apr)) / 100, minimum: Math.max(0, num(d.minimum)) }))
    .filter((d) => d.balance > 0)
  const total = round2(debts.reduce((s, d) => s + d.balance, 0))
  const minimums = round2(debts.reduce((s, d) => s + d.minimum, 0))
  const extra = Math.max(0, num(input.extra))
  const apr = total > 0 ? debts.reduce((s, d) => s + d.balance * d.apr, 0) / total : 0
  const run = (payment) => {
    let balance = total, interest = 0, months = 0, first = [], guard = 0
    while (balance > 0.005 && guard < 1200) {
      guard += 1
      const monthInterest = round2((balance * apr) / 12)
      const paid = round2(Math.min(balance + monthInterest, payment))
      if (paid <= monthInterest) return { months: 0, interest: 0, impossible: true, first }
      balance = Math.max(0, round2(balance + monthInterest - paid))
      interest = round2(interest + monthInterest)
      months += 1
      if (first.length < 36) first.push({ month: months, begin: round2(balance + paid - monthInterest), interest: monthInterest, payment: paid, end: balance })
    }
    return { months, interest, impossible: false, first }
  }
  const withExtra = run(minimums + extra)
  const minOnly = run(minimums)
  return {
    total, minimums, extra, aprPct: apr * 100, budget: round2(minimums + extra),
    months: withExtra.months, interest: withExtra.interest, schedule: withExtra.first,
    minMonths: minOnly.months, minInterest: minOnly.interest,
    saved: minOnly.impossible || withExtra.impossible ? 0 : round2(minOnly.interest - withExtra.interest),
    impossible: withExtra.impossible,
  }
}

/** 02_Budget_Master line items plus the contingency reserve, against the target on 01_Dashboard. */
export function wedding(input) {
  const categories = (input.categories || []).map((c) => Math.max(0, num(c)))
  const subtotal = round2(categories.reduce((s, c) => s + c, 0))
  const contingency = round2(subtotal * pct(input.contingency))
  const total = round2(subtotal + contingency)
  const target = Math.max(0, num(input.target))
  const guests = Math.max(0, Math.floor(num(input.guests)))
  return {
    subtotal, contingency, total, target,
    remaining: round2(target - total),
    over: round2(total - target),
    perGuest: guests > 0 ? round2(total / guests) : null,
  }
}

// ---- DOM wiring (skipped when imported by the tests) ----
const usd = (n) => (n === null || n === undefined || !Number.isFinite(n) ? '—' : new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' }).format(n))
const pctText = (n, digits = 1) => (!Number.isFinite(n) ? '—' : `${n.toFixed(digits)}%`)

const renderers = {
  'trade-profit': (form, out) => {
    const read = Object.fromEntries(new FormData(form).entries())
    const r = estimate(read)
    out.markedMaterials = usd(r.markedMaterials)
    out.burdenedLabour = usd(r.burdenedLabour)
    out.costBase = usd(r.costBase)
    out.netQuote = usd(r.netQuote)
    out.tax = usd(r.tax)
    out.grossQuote = usd(r.grossQuote)
    out.profit = usd(r.profit)
    out.marginPct = pctText(r.marginPct * 100)
  },
  'debt-snowball': (form, out) => {
    const f = new FormData(form)
    const debts = [1, 2, 3, 4, 5, 6].map((i) => ({ balance: f.get(`balance${i}`), apr: f.get(`apr${i}`), minimum: f.get(`minimum${i}`) }))
    const r = snowball({ debts, extra: f.get('extra') })
    out.total = usd(r.total)
    out.minimums = usd(r.minimums)
    out.budget = usd(r.budget)
    out.aprPct = pctText(r.aprPct, 2)
    out.months = r.impossible ? 'never at this payment' : String(r.months)
    out.interest = usd(r.interest)
    out.minMonths = r.minMonths ? String(r.minMonths) : 'never'
    out.saved = usd(r.saved)
  },
  'wedding-budget': (form, out) => {
    const f = new FormData(form)
    const cats = ['venue', 'catering', 'photography', 'attire', 'florals', 'music', 'stationery'].map((k) => f.get(k))
    const r = wedding({ categories: cats, contingency: f.get('contingency'), target: f.get('target'), guests: f.get('guests') })
    out.subtotal = usd(r.subtotal)
    out.contingencyAmount = usd(r.contingency)
    out.total = usd(r.total)
    out.remaining = r.remaining < 0 ? `${usd(Math.abs(r.remaining))} over` : `${usd(r.remaining)} left`
    out.perGuest = usd(r.perGuest)
  },
}

/**
 * Keep the last values in this browser, refresh the numbers on every keystroke, and put the sample
 * back on request. A page without its form (or without script) still shows the sample numbers.
 */
export function mount(root = document) {
  for (const form of root.querySelectorAll('form[data-calc]')) {
    const kind = form.getAttribute('data-calc')
    const render = renderers[kind]
    if (!render) continue
    const page = form.closest('[data-page]')?.getAttribute('data-page') || kind
    const key = `cellwork:${page}`
    // The results table is a sibling of the form, so the outputs are read from the page, not the form.
    const out = {}
    for (const el of root.querySelectorAll('[data-out]')) out[el.getAttribute('data-out')] = el
    const draw = () => {
      const values = {}
      render(form, values)
      for (const [name, el] of Object.entries(out)) {
        const next = values[name] ?? '—'
        if (el.textContent !== next) el.textContent = next
      }
    }
    try {
      const saved = JSON.parse(localStorage.getItem(key) || '{}')
      for (const el of form.elements) if (el.name && saved[el.name] !== undefined) el.value = saved[el.name]
    } catch {}
    const save = () => {
      try {
        const values = {}
        for (const el of form.elements) if (el.name) values[el.name] = el.value
        localStorage.setItem(key, JSON.stringify(values))
      } catch {}
    }
    form.addEventListener('input', () => { draw(); save() })
    form.addEventListener('submit', (e) => e.preventDefault())
    const reset = document.querySelector('[data-reset]')
    if (reset) {
      reset.addEventListener('click', () => {
        try { localStorage.removeItem(key) } catch {}
        for (const el of form.elements) if (el.name && el.defaultValue !== undefined) el.value = el.defaultValue
        draw()
      })
    }
    draw()
  }
}

if (typeof document !== 'undefined') {
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', () => mount())
  else mount()
}
