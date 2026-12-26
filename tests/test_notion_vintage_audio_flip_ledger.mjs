import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import vm from 'node:vm'
import { fileURLToPath } from 'node:url'

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const PUBLIC = path.join(ROOT, 'notion-templates', 'vintage-audio-flip-ledger')

function loadRule() {
  const code = fs.readFileSync(path.join(PUBLIC, 'rule.js'), 'utf8')
  const context = { window: {}, Math, Number, isFinite, String }
  vm.runInNewContext(code, context, { filename: 'rule.js' })
  return context.window.FlipRule
}

function parseCsv(text) {
  const rows = []
  let row = []
  let field = ''
  let quoted = false
  for (let i = 0; i < text.length; i += 1) {
    const ch = text[i]
    if (quoted) {
      if (ch === '"' && text[i + 1] === '"') { field += '"'; i += 1 }
      else if (ch === '"') quoted = false
      else field += ch
    } else if (ch === '"') quoted = true
    else if (ch === ',') { row.push(field); field = '' }
    else if (ch === '\n') { row.push(field); rows.push(row); row = []; field = '' }
    else if (ch !== '\r') field += ch
  }
  if (field.length || row.length) { row.push(field); rows.push(row) }
  const headers = rows.shift()
  return rows.filter((r) => r.length === headers.length).map((r) => Object.fromEntries(headers.map((h, idx) => [h, r[idx]])))
}

const R = loadRule()
const sample = parseCsv(fs.readFileSync(path.join(PUBLIC, 'flip-ledger-sample.csv'), 'utf8'))

test('browser rule matches the 25-row sample CSV and its formulas', () => {
  assert.equal(sample.length, 25)
  for (const row of sample) {
    const out = R.evaluate({
      resale: row['Resale target'],
      shipping: row['Shipping collected'],
      fees: row['Marketplace fees'],
      shipping_packing: row['Shipping + packing'],
      parts: row['Parts cost'],
      hours: row['Bench hours'],
      rate: row['Bench rate'],
      reserve: row['Hidden-fault reserve'],
      target: row['Target profit'],
      asking: row['Asking price'],
      paid: row['Actual paid'],
      sale: row['Actual sale price'],
      channel: row['Channel'],
      breaker: row['Deal-breaker?'] === 'true'
    })
    assert.equal(out.ok, true, row['Unit / model'])
    assert.equal(out.fees.toFixed(2), Number(row['Marketplace fees']).toFixed(2), row['Unit / model'])
    assert.equal(out.expected_max_buy.toFixed(2), Number(row['Expected max buy']).toFixed(2), row['Unit / model'])
    assert.equal(out.worst_case_max_buy.toFixed(2), Number(row['Worst-case max buy']).toFixed(2), row['Unit / model'])
    assert.equal(out.net_profit.toFixed(2), Number(row['Net profit']).toFixed(2), row['Unit / model'])
    assert.equal(out.effective_hourly.toFixed(2), Number(row['Effective $/hr']).toFixed(2), row['Unit / model'])
    assert.equal(out.verdict, row['Verdict'], row['Unit / model'])
  }
})

test('worked example arithmetic matches the page and spreadsheet', () => {
  const out = R.evaluate({
    resale: 550, shipping: 95, fees: 53.32, shipping_packing: 148.30, parts: 162.95,
    hours: 7, rate: 75, reserve: 640, target: 150, asking: 250, paid: '', sale: '',
    channel: 'Reverb', breaker: false
  })
  assert.equal(out.ok, true)
  assert.equal(out.expected_max_buy, -394.57)
  assert.equal(out.worst_case_max_buy, -1034.57)
  assert.equal(out.verdict, 'WALK AWAY')
  assert.equal(out.net_profit, 0)
  assert.equal(out.effective_hourly, 0)
})

test('channel fees and boundaries match the Notion rule', () => {
  assert.equal(R.channelFee('Reverb', 550, 95), 53.32)
  assert.equal(R.channelFee('Local cash', 550, 95), 0)
  assert.equal(R.channelFee('eBay', 100, 0), 14)
  assert.equal(R.channelFee('eBay Guitars & Basses', 100, 0), 7.1)
  const base = {
    resale: 300, shipping: 60, fees: 0, shipping_packing: 90, parts: 20, hours: 2, rate: 50,
    reserve: 50, target: 80, paid: 10, channel: 'Local cash', breaker: false
  }
  assert.equal(R.evaluate({ ...base, asking: 20 }).verdict, 'BUY')
  assert.equal(R.evaluate({ ...base, asking: 70 }).verdict, 'NEGOTIATE')
  assert.equal(R.evaluate({ ...base, asking: 70.01 }).verdict, 'WALK AWAY')
  assert.equal(R.evaluate({ ...base, asking: 5, breaker: true }).verdict, 'DEAL-BREAKER')
  const zeroReserve = R.evaluate({ ...base, asking: 70, reserve: 0 })
  assert.equal(zeroReserve.verdict, 'BUY')
  assert.equal(zeroReserve.worst_case_max_buy, zeroReserve.expected_max_buy)
  const sold = R.evaluate({ ...base, asking: 20, sale: 250 })
  assert.equal(sold.net_profit, 190)
  assert.equal(sold.effective_hourly, 95)
  assert.equal(R.evaluate({ ...base, asking: 20, sale: 250, hours: 0 }).effective_hourly, 0)
  assert.equal(R.round2(-1.005), -1.01)
})

test('invalid inputs return the exact validation message', () => {
  const message = 'Enter non-negative numbers for all cost fields and a resale target above 0.'
  const bad = R.evaluate({
    resale: 0, shipping: 0, fees: 0, shipping_packing: 0, parts: 0, hours: 0, rate: 0,
    reserve: 0, target: 0, asking: 0, paid: '', sale: '', channel: 'Local cash', breaker: false
  })
  assert.equal(bad.ok, false)
  assert.equal(bad.error, message)
  const negative = R.evaluate({
    resale: 100, shipping: 0, fees: 0, shipping_packing: -5, parts: 0, hours: 1, rate: 10,
    reserve: 0, target: 0, asking: 0, paid: '', sale: '', channel: 'Local cash', breaker: false
  })
  assert.equal(negative.ok, false)
  assert.equal(negative.error, message)
})

test('page and attrib script expose the exact checkout and attribution keys', () => {
  const page = fs.readFileSync(path.join(PUBLIC, 'index.html'), 'utf8')
  const attrib = fs.readFileSync(path.join(PUBLIC, 'attrib.js'), 'utf8')
  assert.match(page, /https:\/\/benthepythondev\.gumroad\.com\/l\/hhxapg/)
  assert.match(page, /GTM-PQG7BMFT/)
  assert.match(attrib, /ie_attr_vintage_audio_notion/)
  assert.match(attrib, /gclid/)
  assert.match(attrib, /utm_content/)
  assert.match(attrib, /price: 9/)
})
