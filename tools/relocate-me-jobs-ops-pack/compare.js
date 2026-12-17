// Each series follows the pack's n8n workflow: compare consecutive observations
// for one ID and currency. Reject ambiguous timestamps before sorting.
function readTable(text) {
  text = text.replace(/^\uFEFF/, '').replace(/\r\n?/g, '\n');
  if (text.length > 2000000) throw Error('Use a CSV or TSV under 2 million characters.');
  const sep = text.split('\n', 1)[0].includes('\t') ? '\t' : ',';
  const rows = [];
  let row = [], field = '', quoted = false, closed = false;
  for (let i = 0; i <= text.length; i++) {
    const ch = text[i] ?? '\n';
    if (quoted) {
      if (ch !== '"') field += ch;
      else if (text[i+1] === '"') { field += '"'; i++; }
      else { quoted = false; closed = true; }
    } else if (ch === sep || ch === '\n') {
      row.push(field.trim());
      field = '';
      closed = false;
      if (ch === '\n') {
        if (row.length > 1 || row[0]) rows.push(row);
        row = [];
      }
    } else if (ch === '"' && !closed && !field) quoted = true;
    else if (closed || ch === '"') throw Error('Check the quotes around field ' + (row.length+1) + ' in record ' + (rows.length+1) + '.');
    else field += ch;
  }
  if (quoted) throw Error('Close the last quoted field.');
  return rows;
}

function compare(text) {
  const [head, ...rows] = readTable(text);
  const fields = ['id','entity_name','metric_value','currency','captured_at'];
  if (!head || fields.some(k => !head.includes(k)) || new Set(head).size !== head.length)
    throw Error('Include each required header once. Use the sample for the column names.');
  if (!rows.length) throw Error('Add observations below the header.');
  const series = new Map();
  let duplicates = 0, singletons = 0;
  rows.forEach((row, i) => {
    function fail(message) { throw Error('Record ' + (i+2) + ' — ' + message); }
    if (row.length !== head.length) fail('match the header column count.');
    const [id, name, amount, unit, date] = fields.map(k => row[head.indexOf(k)]);
    if (!id || !name) fail('fill in id and entity_name.');
    if (!/^[A-Z]{3}$/.test(unit)) fail('use a three-letter currency such as EUR.');
    if (!/^\d{1,12}(?:\.\d{1,2})?$/.test(amount) || Number(amount) <= 0)
      fail('enter a positive amount with up to two decimals, without commas or currency symbols.');
    const instant = Date.parse(date);
    if (!/^\d{4}-\d\d-\d\dT(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d{1,3})?(?:Z|[+-]\d\d:\d\d)$/.test(date) ||
        !Number.isFinite(instant) || new Date(date.slice(0,10)).toISOString().slice(0,10) !== date.slice(0,10))
      fail('use a real ISO timestamp with offset, e.g. 2026-12-01T09:00:00Z.');
    const key = JSON.stringify([id,unit]);
    if (!series.has(key)) series.set(key, new Map());
    const points = series.get(key);
    const value = Math.round(Number(amount)*100);
    if (points.has(instant)) {
      if (points.get(instant).value !== value) fail('resolve two amounts for the same ID, currency and time.');
      duplicates++;
    } else points.set(instant, {id,name,unit,date,instant,value});
  });
  const changes = [];
  for (const points of series.values()) {
    const list = [...points.values()].sort((a,b) => a.instant-b.instant);
    if (list.length === 1) singletons++;
    for (let i=1; i<list.length; i++) {
      const before = list[i-1], after = list[i];
      changes.push({before,after,percent:100*(after.value-before.value)/before.value});
    }
  }
  changes.sort((a,b) => Math.abs(b.percent)-Math.abs(a.percent));
  return {changes,duplicates,singletons};
}

function reviewText(changes) {
  // Neutralize formula prefixes and embedded delimiters before spreadsheet paste.
  function safe(cell) {
    const s = String(cell).replace(/[\x00-\x1f]/g,' ').trim();
    return /^[=+@\-"＝＋－＠]/.test(s) ? "'" + s : s;
  }
  const lines = changes.map(({before,after,percent}) =>
    [safe(after.id),safe(after.name),after.unit,before.date,after.date,before.value/100,
     after.value/100,percent.toFixed(2)].join('\t'));
  return ['id\tentity_name\tcurrency\tprevious_at\tcaptured_at\tprevious\tmetric_value\tchange_percent', ...lines].join('\n');
}
if (typeof module !== 'undefined') module.exports = {compare, reviewText};
