const test = require('node:test');
const assert = require('node:assert/strict');
const {review,shiftDate,handoff} = require('./review.js');
const today = '2026-07-01';
const row = (date,issue='clear',name='Hours') => ({name, date, issue, owner:'Kim'});
const audit = (...data) => review(data,today,30);

test('fixes first, then oldest due checks and then keep', () => {
  const plan = audit(row('2026-06-02'),row('2026-06-01'),row(today,'expired'),row('2026-04-04'));
  assert.deepEqual(plan.map(r=>r.index),[2,3,1,0]);
  assert.deepEqual(plan.map(r=>r.status),['Fix now','Review','Review','Keep']);
  assert.match(handoff(plan,today,30),/Keep \| Hours \| Kim \| Check again on 2026-07-02/);
});
test('date arithmetic handles leap days and DST', () => {
  assert.equal(shiftDate('2024-02-28',2),'2024-03-01');
  assert.equal(shiftDate('2026-03-08',1),'2026-03-09');
  assert.equal(shiftDate('2026-01-01',-1),'2025-12-31');
});
test('missing dates and unchecked items require review', () => {
  assert.deepEqual(audit(row(''),row(today,'unchecked')).map(r=>r.rank),[2,2]);
});
test('future dates, impossible dates and blank titles block handoff', () => {
  for(const item of [row('2026-07-02'),row('2025-02-29'),row(today,'clear','   ')])
    assert.equal(audit(item)[0].rank,0);
  assert.throws(()=>review([],today,-1));
});
test('specific findings override the date rule', () => {
  for (const issue of ['broken','expired','outdated'])
    assert.equal(audit(row(today,issue))[0].status,'Fix now');
});
