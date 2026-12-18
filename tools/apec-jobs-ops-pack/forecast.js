// Inputs are whole postings and whole minutes. Unused minutes expire each week.
function forecast({ waiting, incoming, minutes, budget }) {
  for (const [value, min, max] of [
    [waiting, 0, 99999], [incoming, 0, 99999], [minutes, 1, 1440], [budget, 0, 999999999]
  ]) {
    if (!Number.isInteger(value) || value < min || value > max) {
      throw new RangeError('Check the posting counts and review times.')
    }
  }
  const capacity = Math.floor(budget / minutes)
  const spare = capacity - incoming
  const clear = spare < 0 || (waiting && !spare) ? null : waiting ? Math.ceil(waiting / spare) : 0
  const target = (incoming + Math.ceil(waiting / 4)) * minutes
  let queue = waiting
  const weeks = Array.from({ length: 6 }, (_, index) => {
    const start = queue
    const reviewed = Math.min(capacity, start + incoming)
    queue = start + incoming - reviewed
    return { week: index + 1, start, incoming, reviewed, remaining: queue }
  })
  return { capacity, spare, clear, target, weeks }
}

function scheduleCSV(weeks) {
  return ['Week,Opening queue,New changes,Reviewed,Closing queue',
    ...weeks.map(w => [w.week, w.start, w.incoming, w.reviewed, w.remaining].join(','))
  ].join('\r\n')
}

if (typeof module !== 'undefined') module.exports = { forecast, scheduleCSV }
