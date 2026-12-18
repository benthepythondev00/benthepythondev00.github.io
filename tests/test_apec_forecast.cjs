const test = require('node:test')
const assert = require('node:assert/strict')
const { forecast, scheduleCSV } = require('../tools/apec-jobs-ops-pack/forecast.js')
const sample = { waiting: 72, incoming: 18, minutes: 6, budget: 180 }
const run = changes => forecast({ ...sample, ...changes })

test('worked example and weekly carry', () => {
  const plan = run()
  assert.deepEqual(plan.weeks.map(w => w.remaining), [60, 48, 36, 24, 12, 0])
  assert.equal(plan.clear, 6)
  assert.equal(plan.capacity, 30)
  assert.equal(plan.target, 216)
  assert.equal(run({budget: plan.target}).clear, 4)
})
test('round to whole postings and avoid phantom reviews after clearing', () => {
  const p = run({ waiting: 13, budget: 185 })
  assert.equal(p.clear, 2)
  assert.equal(p.target, 132)
  assert.equal(p.weeks[1].reviewed, 19)
  assert.equal(p.weeks[2].reviewed, 18)
  assert.match(scheduleCSV(p.weeks), /\r\n2,1,18,19,0\r\n/)
})
test('balanced, overloaded, idle, and zero budget', () => {
  assert.equal(run({incoming: 30}).clear, null)
  assert.equal(run({waiting: 0, incoming: 30}).clear, 0)
  assert.equal(run({waiting: 0, incoming: 31}).clear, null)
  assert.equal(run({budget: 0}).weeks[5].remaining, 180)
  assert.equal(run({waiting: 0, budget: 0, incoming: 0}).clear, 0)
})
test('target is the minimum weekly budget for a sustained four week clearance', () => {
  for (const waiting of [0,1,2,3,4,5,71,99999]) for (const incoming of [0,3,99999]) {
    const data = { waiting, incoming, minutes: 1440 }
    const {target} = run(data)
    assert.equal(run({...data,budget:target}).weeks[3].remaining,0)
    if (target) assert.ok(run({...data,budget:target-1}).weeks[3].remaining>0)
  }
})
test('reject invalid, fractional, and excessive values', () => {
  for (const key of Object.keys(sample)) for (const value of [-1,0.5,NaN,Infinity,'10',1e12]) {
    assert.throws(() => run({[key]:value}),RangeError)
  }
  assert.throws(() => run({minutes:0}),RangeError)
})
