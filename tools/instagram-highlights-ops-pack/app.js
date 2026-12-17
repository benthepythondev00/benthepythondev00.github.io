const el = id => document.getElementById(id);
const local = new Date();
const today = new Date(+local - local.getTimezoneOffset()*60000).toISOString().slice(0,10);
const fields = ['name','date','issue','owner'];
const sample = () => [
  {name:'Bookings', date:shiftDate(today,-3), issue:'broken', owner:'Maya'},
  {name:'Offers', date:shiftDate(today,-9), issue:'expired', owner:'Leo'},
  {name:'Studio', date:shiftDate(today,-35), issue:'clear', owner:'Maya'},
  {name:'FAQs', date:shiftDate(today,-6), issue:'clear', owner:'Leo'}
];
const blank = () => ({name:'', date:'', issue:'unchecked', owner:''});
let rows = sample(), active = 0, example = true, backup, plan;
el('date').max = today;
el('jump').onclick = () => {
  el('heading').focus();
  el('heading').scrollIntoView({block:'start'});
};

// Gumroad pages are opaque frames. Keep the tool functional without storage,
// clipboard permissions or third party scripts.
const campaign = new URLSearchParams();
const source = new URLSearchParams(location.search);
const keys = ['gclid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
const storageKey = 'highlights-attribution-v1';
let saved;
try { saved = JSON.parse(localStorage.getItem(storageKey)); } catch {}
if (!keys.some(k => source.get(k)) && saved?.expires > Date.now()) {
  for (const k of keys) if (saved.fields?.[k]) campaign.set(k,saved.fields[k]);
} else {
  for (const k of keys) if (source.get(k)) campaign.set(k,source.get(k).slice(0,256));
  if (campaign.size) {
    try { localStorage.setItem(storageKey,JSON.stringify({fields:Object.fromEntries(campaign), expires:Date.now()+2592000000})); } catch {}
  }
}
for (const [k,v] of Object.entries({utm_source:'highlights_audit',utm_medium:'referral',utm_campaign:'instagram_highlights_ops_pack'})) {
  if (!campaign.has(k)) campaign.set(k,v);
}
window.dataLayer = window.dataLayer || [];
function track(event) {
  window.dataLayer.push({event, tool:'tool-instagram-highlights-ops-pack', ...Object.fromEntries(campaign)});
}
let used = false;
function firstUse() {
  if (!used) { track('highlights_first_use'); used = true; }
}
for (const a of document.querySelectorAll('[data-offer]')) {
  const url = new URL(a.href);
  for (const [k,v] of campaign) url.searchParams.set(k,v);
  a.href = url.href;
  a.addEventListener('click', () => track('highlights_offer_click'));
}

function element(tag, text, cls) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
function select(index, focus) {
  active = index;
  for (const k of fields) el(k).value = rows[index][k];
  draw();
  if (focus) {
    const field = el(rows[index].invalidDate ? 'date' : 'name');
    field.focus();
    if (field.type === 'text') field.select();
  }
}
function draw() {
  el('reset').textContent = example ? 'Start blank' : 'Load sample';
  el('hint').textContent = example ? 'Sample profile. Select a cover to edit it.' : 'Select a cover to edit it. Changes appear in the list.';
  el('covers').replaceChildren(...rows.map((r,i) => {
    const label = r.name.trim() || 'Untitled ' + (i+1);
    const button = element('button','');
    button.setAttribute('aria-pressed',String(active === i));
    button.setAttribute('aria-label','Edit ' + label);
    button.title = label;
    const disc = element('span',Array.from(label)[0].toUpperCase(),'disc');
    disc.setAttribute('aria-hidden','true');
    button.append(disc,element('span',label,'caption'));
    button.onclick = () => select(i,true);
    return button;
  }));
  plan = review(rows,today,Number(el('days').value));
  const incomplete = plan.some(r => !r.rank);
  const fixes = plan.filter(r => r.rank === 1).length;
  const checks = plan.filter(r => r.rank === 2).length;
  el('count').textContent = incomplete ? 'Complete the missing details before copying.' :
    fixes + ' to fix, ' + checks + ' to review, ' + (rows.length-fixes-checks) + ' to keep';
  el('list').replaceChildren(...plan.map(r => {
    const li = element('li','');
    const btn = element('button','','row');
    const label = element('span', r.title,'rowName');
    if (r.owner) label.append(element('small',' / ' + r.owner));
    btn.append(element('strong',r.status,'status s'+r.rank),label,element('span',r.action,'action'));
    btn.onclick = () => select(r.index,true);
    li.append(btn);
    return li;
  }));
  el('copy').disabled = !!incomplete;
  el('feedback').textContent = '';
  el('result').hidden = true;
  el('remove').disabled = rows.length === 1;
  el('undo').hidden = !backup;
}
for (const k of fields) {
  el(k).oninput = () => {
    firstUse();
    rows[active][k] = el(k).value;
    if (k === 'date') rows[active].invalidDate = el(k).validity.badInput;
    backup = null;
    el('notice').textContent = '';
    draw();
  };
}
el('days').onchange = () => { firstUse(); draw(); };
function remember(message) {
  backup = {rows:rows.slice(), active, example};
  el('notice').textContent = message;
}
el('reset').onclick = () => {
  remember(example ? 'Cleared the list.' : 'Loaded the sample.');
  rows = example ? [blank()] : sample();
  example = !example;
  select(0,true);
};
el('undo').onclick = () => {
  ({rows,active,example} = backup);
  backup = null;
  el('notice').textContent = '';
  select(active,true);
};
el('add').onclick = () => {
  const missing = plan.find(r => !r.rank);
  if (missing) { select(missing.index,true); return; }
  backup = null;
  el('notice').textContent = '';
  rows.push(blank());
  select(rows.length-1,true);
};
el('remove').onclick = () => {
  remember('Removed ' + (rows[active].name.trim() || 'untitled Highlight') + '.');
  rows.splice(active,1);
  select(Math.min(active,rows.length-1),true);
};
el('copy').onclick = async () => {
  firstUse();
  const text = handoff(plan,today,Number(el('days').value));
  try {
    await navigator.clipboard.writeText(text);
    el('feedback').textContent = 'Review list copied.';
    track('highlights_copy');
  } catch {
    el('result').value = text;
    el('result').hidden = false;
    el('result').focus();
    el('result').select();
    el('feedback').textContent = 'Select Copy in your browser to copy the highlighted text.';
  }
};
select(0,false);
