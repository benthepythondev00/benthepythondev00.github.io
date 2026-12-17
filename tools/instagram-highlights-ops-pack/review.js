'use strict';

function shiftDate(iso, days) {
  const d = new Date(iso + 'T00:00:00Z');
  if (!Number.isFinite(+d) || d.toISOString().slice(0, 10) !== iso) return '';
  d.setUTCDate(d.getUTCDate() + days);
  return d.toISOString().slice(0, 10);
}

const issues = {
  broken: 'Replace the broken link and test it from a phone.',
  expired: 'Remove the expired offer or replace it with current terms.',
  outdated: 'Update the details and check every frame again.',
  unchecked: 'Open each frame and verify the details and links.',
  clear: 'No issue found'
};

function review(rows, today, interval) {
  if (!Number.isInteger(interval) || interval < 1 || interval > 365) throw Error('Invalid review interval');
  return rows.map(({name, date, issue, owner, invalidDate}, index) => {
    const title = name.trim() || 'Untitled ' + (index + 1);
    const due = shiftDate(date, interval);
    let status, action, rank;
    if (!name.trim() || invalidDate || (date && (!due || date > today || date < '1900-01-01'))) {
      status = 'Incomplete';
      action = !name.trim() ? 'Enter a name.' : 'Enter a valid past date or today.';
      rank = 0;
    } else if (['broken', 'expired', 'outdated'].includes(issue)) {
      status = 'Fix now';
      action = issues[issue];
      rank = 1;
    } else if (issue === 'unchecked' || !date || due <= today) {
      status = 'Review';
      action = issues.unchecked;
      rank = 2;
    } else {
      status = 'Keep';
      action = 'Check again on ' + due + '.';
      rank = 3;
    }
    return {index, title, status, action, rank, owner:owner.trim(), date};
  }).sort((a,b) => a.rank - b.rank || a.date.localeCompare(b.date) || a.index - b.index);
}

function handoff(plan, today, interval) {
  return ['Instagram Highlights audit, ' + today + ' (every ' + interval + ' days)',
    ...plan.map(r => [r.status, r.title, r.owner, r.action].filter(Boolean).join(' | '))].join('\n');
}

if (typeof module !== 'undefined') module.exports = {review, shiftDate, handoff};
