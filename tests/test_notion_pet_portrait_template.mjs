import assert from 'node:assert/strict'
import fs from 'node:fs'
import path from 'node:path'
import test from 'node:test'
import { createRequire } from 'node:module'

const require = createRequire(import.meta.url)
const rule = require('../notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/rule.js')
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..')
const CSV = fs.readFileSync(
  path.join(ROOT, 'notion-templates/instant-preview-ai-pet-portrait-studio-ops-pack/print-order-triage-sample.csv'),
  'utf8'
)

test('classifies the built-in fixture rows exactly like the delivered workflow', () => {
  const ready = rule.classify({
    order_id: 'ORD-1001', image_present: true, image_width_px: 2400, image_height_px: 3000,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(ready.ok, true)
  assert.equal(ready.print_status, 'print_ready')
  assert.equal(ready.reason, 'meets_dimension_threshold')
  assert.equal(ready.effective_ppi, 300)
  const low = rule.classify({
    order_id: 'ORD-1002', image_present: true, image_width_px: 800, image_height_px: 1000,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(low.print_status, 'insufficient_resolution')
  assert.equal(low.reason, 'below_minimum_ppi')
  assert.equal(low.effective_ppi, 100)
  const absent = rule.classify({
    order_id: 'ORD-1003', image_present: false, image_width_px: '', image_height_px: '',
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(absent.print_status, 'manual_review')
  assert.equal(absent.reason, 'absent_image')
  assert.equal(absent.effective_ppi, null)
  assert.equal(absent.note, 'Pixel dimensions only; no visual or print quality inferred.')
})

test('handles orientation rotation, rounding, absent dimensions and boundaries', () => {
  const rotated = rule.classify({
    order_id: 'T-ROT', image_present: true, image_width_px: 3000, image_height_px: 2400,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(rotated.effective_ppi, 300)
  assert.equal(rotated.print_status, 'print_ready')
  const rounded = rule.classify({
    order_id: 'T-ROUND', image_present: true, image_width_px: 2401, image_height_px: 3001,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(rounded.effective_ppi, 300.1)
  assert.equal(rounded.print_status, 'print_ready')
  const exact = rule.classify({
    order_id: 'T-EXACT', image_present: 'true', image_width_px: 2400, image_height_px: 3000,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(exact.print_status, 'print_ready')
  const missing = rule.classify({
    order_id: 'T-MISS', image_present: true, image_width_px: '', image_height_px: 3000,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(missing.print_status, 'manual_review')
  assert.equal(missing.reason, 'absent_image')
  const zero = rule.classify({
    order_id: 'T-ZERO', image_present: true, image_width_px: 0, image_height_px: 3000,
    print_width_in: 8, print_height_in: 10, min_ppi: 300
  })
  assert.equal(zero.print_status, 'manual_review')
})

test('rejects invalid inputs with the delivered workflow error text', () => {
  for (const bad of [
    { order_id: '', image_present: true, image_width_px: 2400, image_height_px: 3000, print_width_in: 8, print_height_in: 10, min_ppi: 300 },
    { order_id: 'X', image_present: true, image_width_px: 2400, image_height_px: 3000, print_width_in: 0, print_height_in: 10, min_ppi: 300 },
    { order_id: 'X', image_present: true, image_width_px: 2400, image_height_px: 3000, print_width_in: 8, print_height_in: 10, min_ppi: -1 },
    { order_id: 'X', image_present: true, image_width_px: 2400, image_height_px: 3000, print_width_in: 'abc', print_height_in: 10, min_ppi: 300 }
  ]) {
    const out = rule.classify(bad)
    assert.equal(out.ok, false)
    assert.equal(out.error, 'Require order_id and positive print_width_in, print_height_in, min_ppi')
  }
})

test('parses raw CSV rows and reports a missing required column', () => {
  const raw = [
    'order_id,image_present,image_width_px,image_height_px,print_width_in,print_height_in,min_ppi',
    'ORD-1001,True,2400,3000,8,10,300',
    'ORD-1002,True,800,1000,8,10,300',
    'ORD-1003,False,,,8,10,300'
  ].join('\n')
  const parsed = rule.parseCsv(raw)
  assert.equal(parsed.error, null)
  assert.equal(parsed.rows.length, 3)
  assert.deepEqual(parsed.rows.map((r) => r.print_status), ['print_ready', 'insufficient_resolution', 'manual_review'])
  const missing = rule.parseCsv('order_id,image_present\nA,True')
  assert.equal(missing.rows.length, 0)
  assert.match(missing.error, /Missing column: image_width_px/)
})

test('public sample CSV has 24 rows, exact columns and expected counts', () => {
  const lines = CSV.trim().split('\n')
  assert.equal(lines.length, 25)
  assert.equal(
    lines[0],
    'Order ID,Image Present,Image Width (px),Image Height (px),Print Width (in),Print Height (in),Min PPI,Effective PPI,Print Status,Reason,Quality Note,Review Status,Owner,Notes'
  )
  const counts = { print_ready: 0, insufficient_resolution: 0, manual_review: 0 }
  for (const line of lines.slice(1)) {
    const cells = line.split(',')
    assert.equal(cells[12], '')
    assert.equal(cells[13], '')
    counts[cells[8]] += 1
  }
  assert.deepEqual(counts, { print_ready: 13, insufficient_resolution: 8, manual_review: 3 })
  assert.equal(lines[1].split(',')[0], 'ORD-1001')
  assert.equal(lines[1].split(',')[8], 'print_ready')
  assert.equal(lines[2].split(',')[8], 'insufficient_resolution')
  assert.equal(lines[3].split(',')[8], 'manual_review')
})
