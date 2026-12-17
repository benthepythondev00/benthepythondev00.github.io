// One series per stable ID and currency. Prices are integer cents throughout.
function csvRows(source) {
  const text = source.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n') + '\n';
  const rows = [];
  let row = [], cell = '', quoted = false, closed = false;
  for (let i = 0; i < text.length; i++) {
    const c = text[i];
    if (quoted) {
      if (c !== '"') cell += c;
      else if (text[i+1] === '"') { cell += '"'; i++; }
      else { quoted = false; closed = true; }
    } else if (c === ',' || c === '\n') {
      row.push(cell.trim());
      cell = '';
      closed = false;
      if (c === '\n') {
        if (row.length > 1 || row[0]) rows.push(row);
        row = [];
      }
    } else if (c === '"' && !cell && !closed) quoted = true;
    else if (closed || c === '"') throw Error('Check the quotes in record ' + (rows.length + 1) + '.');
    else cell += c;
  }
  if (quoted) throw Error('Close the last quoted CSV field.');
  return rows;
}

function cents(value) {
  if (!/^\d+(?:\.\d{1,2})?$/.test(value)) return null;
  const [whole, fraction=''] = value.split('.');
  const n = Number(whole + fraction.padEnd(2, '0'));
  return Number.isSafeInteger(n) && n > 0 ? n : null;
}

function timeOf(value) {
  const match = /^(\d{4}-\d\d-\d\d)T(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?(?:Z|[+-](?:0\d|1[0-4]):[0-5]\d)$/.exec(value);
  if (!match) return NaN;
  const date = new Date(match[1]);
  if (!Number.isFinite(date.valueOf()) || !date.toISOString().startsWith(match[1])) return NaN;
  return Date.parse(value);
}

function histories(text) {
  const [columns, ...rows] = csvRows(text);
  const fields = ['id','entity_name','metric_value','currency','captured_at'];
  if (!columns || columns.length !== fields.length || !fields.every(f => columns.includes(f)))
    throw Error('Use the five headers shown below, separated by commas.');
  if (!rows.length) throw Error('Add observations under the header.');
  const indices = fields.map(f => columns.indexOf(f));
  const groups = new Map();
  for (const [i,row] of rows.entries()) {
    const fail = msg => { throw Error('Record ' + (i + 2) + ': ' + msg); };
    if (row.length !== fields.length) fail('expected five fields. Quote names containing commas.');
    const [id,name,value,unit,stamp] = indices.map(j => row[j]);
    if (!id || !name) fail('enter an ID and a name.');
    const price = cents(value), at = timeOf(stamp);
    if (!price) fail('enter a positive price with up to two decimals, without currency symbols.');
    if (!/^[A-Z]{3}$/.test(unit)) fail('use a three-letter currency such as USD.');
    if (!Number.isFinite(at)) fail('use a valid timestamp such as 2026-12-01T10:00:00Z.');
    const key = unit + id;
    if (!groups.has(key)) groups.set(key, {id,name,unit,points:new Map()});
    const group = groups.get(key);
    if (group.name !== name) fail('one ID has different names. Give each domain a stable ID.');
    if (group.points.has(at) && group.points.get(at) !== price)
      fail('conflicting prices at the same time. Check the source.');
    group.points.set(at, price);
  }
  return Array.from(groups.values(), ({points,...group}) => {
    const sorted = [...points].sort((a,b) => a[0]-b[0]);
    const [at,price] = sorted.at(-1), previous = sorted.at(-2)?.[1];
    return {...group,at,price,previous,drop:previous ? (previous-price)/previous : null};
  });
}

function shortlist(groups, unit, threshold, max) {
  return groups.filter(g => g.unit === unit).map(g => {
    const {previous,price} = g;
    let reason = 'Review';
    if (!previous) reason = 'One price';
    else if (price > previous) reason = 'Price rose';
    else if (price === previous) reason = 'No change';
    else if (price > max) reason = 'Over budget';
    else if (BigInt(previous-price)*10000n < BigInt(threshold)*BigInt(previous)) reason = 'Small drop';
    return {...g,reason};
  }).sort((a,b) => Number(b.reason === 'Review')-Number(a.reason === 'Review')
    || (b.drop ?? -Infinity)-(a.drop ?? -Infinity) || a.name.localeCompare(b.name));
}
if (typeof module !== 'undefined') module.exports = {cents,histories,shortlist};
