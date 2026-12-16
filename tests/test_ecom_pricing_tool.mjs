import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const engine = require('../tools/ecom-catalog-pricing-pack/audit.js')

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..')
const PREVIEW_CSV = fs.readFileSync(path.join(ROOT, 'data', 'ecom-catalog-pricing-pack', 'preview.csv'), 'utf8')

test('parses all 24 canonical preview rows with exact arithmetic parity', () => {
  const parsed = engine.parseCatalogCsv(PREVIEW_CSV, 30)
  assert.equal(parsed.error, null)
  assert.equal(parsed.rows.length, 24)

  const lines = PREVIEW_CSV.trim().split('\n').slice(1)
  for (let i = 0; i < lines.length; i++) {
    const rawCells = engine.parseDelimitedText(lines[i])[0]
    const row = parsed.rows[i]
    assert.equal(row.sku, rawCells[0])
    assert.equal(row.product_name, rawCells[1])
    assert.equal(row.gross_margin_usd.toFixed(2), rawCells[8], row.sku)
    assert.equal(row.margin_pct.toFixed(1), rawCells[9], row.sku)
    assert.equal(row.price_gap_usd.toFixed(2), rawCells[10], row.sku)
    assert.equal(row.gap_pct.toFixed(1), rawCells[11], row.sku)
    assert.equal(row.below_map, rawCells[13], row.sku)
  }

  const summary = engine.summarizeCatalog(parsed.rows, 30)
  assert.equal(summary.totalSkus, 24)
  assert.equal(summary.belowMapCount, 6)
  assert.equal(summary.marginSqueezeCount, 1)
  assert.equal(summary.stockWatchCount, 10)
})

test('snapBelowMapToFloor eliminates all MAP breaches and calculates exact unit lift', () => {
  const { rows } = engine.parseCatalogCsv(PREVIEW_CSV, 30)
  const snapped = engine.snapBelowMapToFloor(rows, 30)
  const summary = engine.summarizeCatalog(snapped, 30)

  assert.equal(summary.belowMapCount, 0)
  assert.equal(summary.changedCount, 6)
  // Row 1 BE-1001: 15.99 -> 16.43 (+0.44), EL-1002: +0.31, BB-1003: +0.34, BE-1008: +0.28, SO-1012: +0.47, EL-1016: +0.21 => +2.05
  assert.equal(summary.simUnitLiftUsd, 2.05)

  const reset = engine.resetSimulatedPrices(snapped, 30)
  const resetSummary = engine.summarizeCatalog(reset, 30)
  assert.equal(resetSummary.belowMapCount, 6)
  assert.equal(resetSummary.changedCount, 0)
  assert.equal(resetSummary.simUnitLiftUsd, 0)
})

test('liftMarginToFloor raises low-margin SKUs to target gross margin', () => {
  const { rows } = engine.parseCatalogCsv(PREVIEW_CSV, 30)
  const lifted = engine.liftMarginToFloor(rows, 30)
  const summary = engine.summarizeCatalog(lifted, 30)
  assert.equal(summary.marginSqueezeCount, 0)
  const clipSet = lifted.find((r) => r.sku === 'OF-1013')
  // cost 3.51 / (1 - 0.30) = 5.0142... -> ceil to cent = 5.02 -> 30.1% margin
  assert.equal(clipSet.our_price_usd, 5.02)
  assert.ok(clipSet.margin_pct >= 30.0)
})

test('handles tab-separated paste, flexible headers, and empty/invalid inputs cleanly', () => {
  const tsv = 'variant_sku\ttitle\tprice\tcost\trival_price\tmap\nT-1\t"Desk Tray, Ash"\t$19.00\t$10.00\t$20.00\t$21.00'
  const parsed = engine.parseCatalogCsv(tsv, 30)
  assert.equal(parsed.error, null)
  assert.equal(parsed.rows.length, 1)
  assert.equal(parsed.rows[0].sku, 'T-1')
  assert.equal(parsed.rows[0].below_map, 'yes')
  assert.equal(parsed.rows[0].gap_pct, -5.0)

  const bad = engine.parseCatalogCsv('sku,name\nA-1,Only Name', 30)
  assert.ok(bad.error)
  assert.equal(bad.rows.length, 0)
})

test('exports valid 16-column CSV and Markdown brief and computes ROI payback', () => {
  const { rows } = engine.parseCatalogCsv(PREVIEW_CSV, 30)
  const csvOut = engine.toCsv(rows)
  const header = csvOut.trim().split('\n')[0].split(',')
  assert.deepEqual(header, engine.CANONICAL_COLUMNS)
  assert.equal(csvOut.trim().split('\n').length, 25)

  const md = engine.toMarkdownBrief(rows)
  assert.ok(md.includes('# SKU Pricing, Margin & MAP Audit Brief'))
  assert.ok(md.includes('BE-1001'))
  assert.ok(md.includes('OF-1013'))

  const roi = engine.computeRoi({ skusPerMonth: 350, minsPerCheck: 2.5, hourlyRate: 45, packPrice: 59, saasMonthly: 99 })
  assert.equal(roi.hoursPerMonth, 14.6)
  assert.equal(roi.monthlyLaborValue, 657.0)
  assert.equal(roi.paybackDays, 3)
  assert.equal(roi.firstYearVsSaas, 1129)
})
