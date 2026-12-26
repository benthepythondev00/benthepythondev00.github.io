import { test } from 'node:test'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import compareLibrary from '../tools/relocate-me-jobs-ops-pack/compare.js'

const { compare, reviewText } = compareLibrary
const product = 'products/relocate-me-jobs-ops-pack/'
const header = 'id,entity_name,metric_value,currency,captured_at\n'
const first = 'r,"Analyst, senior",10.10,EUR,2026-03-01T10:00:00Z\n'
const second = 'r,"Analyst, senior",11.11,EUR,2026-03-02T10:00:00Z\n'

test('five sample jobs, including exact threshold', () => {
  const result = compare(readFileSync('tools/relocate-me-jobs-ops-pack/sample.csv','utf8'))
  assert.deepEqual(result.changes.map(c => c.percent.toFixed(2)), ['-18.18','15.00','10.00','6.15','-2.00'])
})

test('matches workflow sample and reads all 500 observations', () => {
  const sample = compare(readFileSync(product + 'n8n/sample/sample_metric_snapshots.csv','utf8'))
  assert.deepEqual(sample.changes.map(c => c.percent.toFixed(2)), ['-25.45','10.00','2.50'])
  const full = compare(readFileSync(product + 'relocate-me-jobs-ops-pack_sample_500.csv','utf8'))
  assert.equal(full.changes.length,333)
  assert.equal(full.changes.filter(c => Math.abs(c.percent)>=10).length,333)
})

test('orders instants, handles quoted commas, deduplicates offsets and separates units', () => {
  const result = compare('\ufeff' + header + second + first + first.replace('10:00:00Z','11:00:00+01:00') + second.replace('EUR','USD'))
  assert.equal(result.duplicates,1)
  assert.equal(result.singletons,1)
  assert.equal(result.changes.length,1)
  assert.equal(result.changes[0].percent,10)
  assert.equal(result.changes[0].after.name,'Analyst, senior')
})

test('fails closed on conflicting observations, invalid amounts, dates and quoting', () => {
  assert.throws(() => compare(header + first + first.replace('10.10','13')), /resolve/)
  for (const bad of ['0','-1','1e3','1.055','NaN']) {
    assert.throws(() => compare(header + first.replace('10.10',bad)), /positive/)
  }
  for (const bad of ['2026-02-29','2026-13-01','2026-02-30']) {
    assert.throws(() => compare(header + first.replace('2026-03-01',bad)), /ISO/)
  }
  assert.throws(() => compare(header + first.replace('senior"','senior')), /quoted/)
  assert.throws(() => compare(header + first.replace('Z','')), /ISO/)
  assert.throws(() => compare(header + 'r,a,3,USD'), /column count/)
  assert.throws(() => compare(header), /observations/)
})

test('handles spreadsheet paste and neutralizes user-supplied formulas', () => {
  const tsv = (header + first + second).replaceAll('"Analyst, senior"','=2+2').replaceAll(',','\t')
  const result = compare(tsv.replaceAll('\n','\r\n'))
  assert.match(reviewText(result.changes), /\t'=2\+2\tEUR/)
  const quoted = compare(header + first + second.replace('Analyst, senior','@foo\n""bar""'))
  assert.equal(reviewText(quoted.changes).split('\n').length,2)
})
