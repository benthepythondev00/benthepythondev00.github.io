import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {cents, histories, shortlist} from '../products/expired-domains-ops-pack/checker/prices.js';

const path = new URL('../products/expired-domains-ops-pack/',import.meta.url);
const header = 'id,entity_name,metric_value,currency,captured_at\r\n';
const line = (n, date, unit='USD', name='"test, ""sample"""') =>
  ['A',name,n,unit,date].join(',')+'\r\n';
const one = '2026-01-01T00:00:00Z', two = '2026-01-02T00:00:00Z';
test('uses last two prices across the pack and retains unmatched IDs', () => {
  const csv = readFileSync(new URL('expired-domains-ops-pack_sample_400.csv',path),'utf8');
  const rows = shortlist(histories(csv),'USD',1500,10000);
  assert.equal(rows.length,134);
  assert.equal(rows.filter(r=>r.reason==='Review').length,13);
  assert.equal(rows.filter(r=>r.reason==='Over budget').length,120);
  assert.equal(rows.at(-1).reason,'One price');
  assert.equal((rows[0].drop*100).toFixed(2),'25.45');
});
test('handles quoted fields, offsets, deduplication, separate currencies and exact thresholds', () => {
  const groups = histories('\ufeff'+header+line('0.29',two)+line('0.29','2026-01-01T19:00:00-05:00')+
    line('0.30',one)+line('2',two,'EUR'));
  assert.equal(groups[0].name,'test, "sample"');
  assert.equal(shortlist(groups,'USD',333,29)[0].reason,'Review');
  assert.equal(shortlist(groups,'USD',334,29)[0].reason,'Small drop');
  assert.equal(shortlist(groups,'USD',0,28)[0].reason,'Over budget');
  assert.equal(shortlist(groups,'EUR',0,999)[0].reason,'One price');
  assert.equal(shortlist(histories(header+line('10',one)+line('9',two)),'USD',1000,900)[0].reason,'Review');
});
test('rejects invalid snapshots, malformed fields and conflicts', () => {
  for (const n of ['0','-1','1e2','1.009','NaN','', '999999999999999999']) assert.equal(cents(n),null);
  for (const csv of [header,'id\n1',header+line(3,one)+line(4,one),header+line(3,one)+line(4,two,'USD','other'),
    header+line(1,'2026-02-29T01:00:00Z'),header+line(1,'2026-02-20T01:00:00'),header+line(1,one,'US'),
    header+'1,"abc',header+'1,name,2,USD']) assert.throws(()=>histories(csv));
});
