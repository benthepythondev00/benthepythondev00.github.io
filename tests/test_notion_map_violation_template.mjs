import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const rule = require('../notion-templates/competitor-price-stock-map-violation-ops-pack/rule.js')
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..')
const CSV = fs.readFileSync(path.join(ROOT, 'notion-templates/competitor-price-stock-map-violation-ops-pack/rival-price-watch-sample.csv'), 'utf8')

test('classifies the built-in fixture rows exactly like the delivered workflow', () => {
  assert.deepEqual(rule.classify({ map_floor_usd: 89, rival_price_usd: 79.5, rival_in_stock: true, currency: 'USD' }), {
    ok: true, gap: -9.5, signal: 'map_violation', currency: 'USD', inStock: true, note: 'In stock and below the MAP floor.'
  })
  const stockout = rule.classify({ map_floor_usd: 68, rival_price_usd: 68, rival_in_stock: 'false', currency: 'usd' })
  assert.equal(stockout.gap, 0)
  assert.equal(stockout.signal, 'rival_out_of_stock_opportunity')
  assert.equal(stockout.currency, 'USD')
  const compliant = rule.classify({ map_floor_usd: 52, rival_price_usd: 54, rival_in_stock: 'true', currency: 'EUR' })
  assert.equal(compliant.gap, 2)
  assert.equal(compliant.signal, 'compliant_in_stock')
})

test('rounds the gap to 2 decimals before classifying and handles boundaries', () => {
  assert.equal(rule.classify({ map_floor_usd: 50, rival_price_usd: 50, rival_in_stock: true, currency: 'USD' }).signal, 'compliant_in_stock')
  const sub = rule.classify({ map_floor_usd: 50, rival_price_usd: 49.999, rival_in_stock: true, currency: 'GBP' })
  assert.equal(sub.gap, 0)
  assert.equal(sub.signal, 'compliant_in_stock')
  const neg = rule.classify({ map_floor_usd: 50, rival_price_usd: 42.5, rival_in_stock: false, currency: 'EUR' })
  assert.equal(neg.gap, -7.5)
  assert.equal(neg.signal, 'rival_out_of_stock_opportunity')
})

test('rejects invalid inputs with the delivered workflow error text', () => {
  for (const bad of [
    { map_floor_usd: 0, rival_price_usd: 10, rival_in_stock: true, currency: 'USD' },
    { map_floor_usd: 10, rival_price_usd: -1, rival_in_stock: true, currency: 'USD' },
    { map_floor_usd: 10, rival_price_usd: 9, rival_in_stock: true, currency: '' },
    { map_floor_usd: 'abc', rival_price_usd: 9, rival_in_stock: true, currency: 'USD' },
  ]) {
    const out = rule.classify(bad)
    assert.equal(out.ok, false)
    assert.equal(out.error, 'Require sku, competitor, currency, positive map_floor_usd, and positive rival_price_usd')
  }
})

test('parses the 24-row sample CSV and matches the stored Signal column', () => {
  const parsed = rule.parseCsv(CSV)
  assert.equal(parsed.error, null)
  assert.equal(parsed.rows.length, 24)
  const counts = { map_violation: 0, rival_out_of_stock_opportunity: 0, compliant_in_stock: 0 }
  const lines = CSV.trim().split('\n').slice(1)
  for (let i = 0; i < parsed.rows.length; i++) {
    const cells = lines[i].split(',')
    assert.equal(parsed.rows[i].sku, cells[0])
    assert.equal(parsed.rows[i].signal, cells[7], parsed.rows[i].sku)
    assert.equal(Number(parsed.rows[i].map_gap_usd), Number(cells[6]), parsed.rows[i].sku)
    counts[cells[7]] += 1
  }
  assert.deepEqual(counts, { map_violation: 12, rival_out_of_stock_opportunity: 6, compliant_in_stock: 6 })
})

test('parseCsv reports a missing required column', () => {
  const out = rule.parseCsv('sku,competitor\nA,B')
  assert.equal(out.rows.length, 0)
  assert.match(out.error, /Missing column: map_floor_usd/)
})
