const $ = id => document.getElementById(id);
const sample = `id,entity_name,metric_value,currency,captured_at
1,birch.example,100,USD,2026-12-01T10:00:00Z
1,birch.example,110,USD,2026-12-02T10:00:00Z
1,birch.example,82,USD,2026-12-03T10:00:00Z
2,loop.example,80,USD,2026-12-02T10:00:00Z
2,loop.example,64,USD,2026-12-03T10:00:00Z
3,north.example,160,USD,2026-12-02T10:00:00Z
3,north.example,120,USD,2026-12-03T10:00:00Z
4,trail.example,72,USD,2026-12-02T10:00:00Z
4,trail.example,69,USD,2026-12-03T10:00:00Z
5,pond.example,48,USD,2026-12-02T10:00:00Z
5,pond.example,54,USD,2026-12-03T10:00:00Z`;
const budgets = new Map();
let groups, source;

function node(tag, name, text='') {
  const element = document.createElement(tag);
  element.className = name;
  element.textContent = text;
  return element;
}

function render() {
  const unit = $('unit').value, max = cents($('max').value), pct = $('drop').value;
  $('results').replaceChildren();
  $('notes').value = '';
  $('copy').hidden = true;
  if (!max || !$('drop').validity.valid || !/^\d+(?:\.\d{1,2})?$/.test(pct)) {
    $('count').textContent = 'Enter a drop of 0 to 100% and a positive limit. Use up to two decimals.';
    return;
  }
  budgets.set(unit, $('max').value);
  const rows = shortlist(groups, unit, cents(pct) || 0, max);
  const matched = rows.filter(r => r.reason === 'Review');
  $('count').textContent = matched.length + ' of ' + rows.length + ' to review in ' + unit;
  const scale = rows.reduce((n,r) => Math.max(n,r.price,r.previous || 0), max);
  const position = n => (n / scale * 100) + '%';
  const money = n => (n / 100).toFixed(2);
  const change = r => r.previous ? (r.drop > 0 ? '−' : r.drop < 0 ? '+' : '') +
    Math.abs(r.drop*100).toFixed(2) + '%' : 'No prior price';
  const fragment = document.createDocumentFragment();
  for (const r of $('only').checked ? matched : rows) {
    const row = node('div', r.reason === 'Review' ? 'row match' : 'row');
    const identity = node('div','identity');
    identity.append(node('strong','',r.name),node('small','',r.id + ' · ' + new Date(r.at).toISOString().slice(0,10) + ' UTC'));
    const track = node('div','track');
    track.setAttribute('aria-hidden','true');
    track.style.setProperty('--limit',position(max));
    track.style.setProperty('--now',position(r.price));
    if (r.previous) {
      track.style.setProperty('--was',position(r.previous));
      track.append(node('i','span'),node('i','was'));
    }
    track.append(node('i','now'));
    const price = node('div','price');
    if (r.previous) price.append(node('span','',money(r.previous) + ' → '));
    price.append(node('strong','',money(r.price)));
    row.append(identity,track,price,node('span','change',change(r)),node('span','reason',r.reason));
    fragment.append(row);
  }
  if (!matched.length) fragment.prepend(node('p','empty','No matches. Check for two prices per ID, lower the minimum drop or raise the limit.'));
  $('results').append(fragment);
  $('copy').hidden = !matched.length;
  $('notes').value = matched.map(r => 'Review ' + r.name.replace(/[\r\n\t]/g,' ') + ' (' + r.id.replace(/[\r\n\t]/g,' ') + ') · ' +
    new Date(r.at).toISOString() + ' · ' + unit + ' ' + money(r.previous) + ' → ' + money(r.price) + ' (' + change(r) + ')').join('\n');
}

function closeEditor() {
  $('error').textContent = '';
  $('editor').hidden = true;
  $('edit').hidden = false;
  $('edit').focus();
}

function load(text) {
  const data = histories(text);
  groups = data;
  source = text;
  const units = [...new Set(groups.map(g => g.unit))].sort();
  $('unit').replaceChildren(...units.map(u => new Option(u,u)));
  $('unit').value = units.includes('USD') ? 'USD' : units[0];
  $('max').value = budgets.get($('unit').value) || '100';
  $('dataset').textContent = text === sample ? 'Sample watchlist' : 'Your watchlist';
  $('only').checked = false;
  $('copy').open = false;
  render();
}
$('edit').onclick = () => {
  $('csv').value = source;
  $('editor').hidden = false;
  $('edit').hidden = true;
  $('csv').focus();
  $('csv').select();
};
$('apply').onclick = () => {
  try { load($('csv').value); closeEditor(); }
  catch (e) { $('error').textContent = e.message + ' The watchlist below is unchanged.'; }
};
$('cancel').onclick = closeEditor;
$('reset').onclick = () => {
  budgets.clear();
  $('drop').value = '15';
  load(sample);
  closeEditor();
};
$('select').onclick = () => { $('notes').focus(); $('notes').select(); };
$('unit').onchange = () => {
  $('max').value = budgets.get($('unit').value) || '100';
  render();
};
for (const id of ['drop','max','only']) $(id).oninput = render;
load(sample);

// Gumroad handles subscription in its capture listener. Never submit the
// email as a query parameter if the page is opened outside the storefront.
document.querySelector('[data-gumroad-follow]').addEventListener('submit', event => {
  if (event.defaultPrevented) return;
  event.preventDefault();
  document.querySelector('[data-gumroad-follow-message]').textContent =
    'Email updates are available on the Gumroad store.';
});

// Gumroad embeds this page on an opaque origin. Only use same-store campaign
// parameters when exposed. Never forward arbitrary query strings or user input.
const store = 'https://benthepythondev.gumroad.com';
const campaign = new URLSearchParams('utm_source=expired_domain_checker&utm_medium=referral&utm_campaign=expired_domains_ops_pack');
for (const raw of [document.referrer, location.href]) {
  if (!raw) continue;
  const url = new URL(raw);
  if (url.origin !== store) continue;
  for (const key of ['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content']) {
    const value = url.searchParams.get(key);
    if (value) campaign.set(key,value);
  }
}
for (const link of document.querySelectorAll('a.offer')) link.search = campaign.toString();
