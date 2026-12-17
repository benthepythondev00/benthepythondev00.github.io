(() => {
  const $ = id => document.getElementById(id);
  const sample = salarySample;
  const format = new Intl.NumberFormat('en-US', {maximumFractionDigits:2});
  let state, flagged, only = false, limit = 30, sourceText = sample;
  function element(tag, value) {
    const node = document.createElement(tag);
    if (value !== undefined) node.textContent = value;
    return node;
  }
  function changeRow({before,after,percent}, max, threshold) {
    const row = element('div');
    row.className = 'line';
    const name = element('strong', after.name);
    name.append(element('small', after.id));
    const salary = element('div', after.unit + ' ' + format.format(before.value/100) + ' → ' + format.format(after.value/100));
    const dates = element('small', before.date.slice(0,10) + ' to ' + after.date.slice(0,10));
    dates.title = before.date + ' to ' + after.date;
    salary.append(dates);
    const track = element('div'), bar = element('i');
    const direction = percent < 0 ? 'fall' : 'rise';
    track.className = 'track ' + direction;
    track.setAttribute('aria-hidden','true');
    bar.style.width = (50 * Math.abs(percent)/max) + '%';
    bar.style[percent < 0 ? 'right' : 'left'] = '50%';
    track.append(bar);
    const delta = element('strong', (percent > 0 ? '+' : '') + percent.toFixed(2) + '%');
    delta.className = direction;
    delta.append(element('small', Math.abs(percent) >= threshold ? 'Flagged' : 'Below limit'));
    row.append(name,salary,track,delta);
    return row;
  }

  function render() {
    const threshold = Number($('limit').value);
    $('pct').textContent = threshold + '%';
    const {changes,duplicates,singletons} = state;
    flagged = changes.filter(c => Math.abs(c.percent) >= threshold);
    $('count').textContent = flagged.length + ' of ' + changes.length + ' flagged';
    const notes = [sourceText === sample ? 'Fictional annual salaries' : 'Your observations'];
    if (duplicates) notes.push('Repeated observations skipped: ' + duplicates);
    if (singletons) notes.push('IDs without a second value in the same currency: ' + singletons);
    $('source').textContent = notes.join('. ') + '.';
    $('all').setAttribute('aria-pressed',String(!only));
    $('flags').setAttribute('aria-pressed',String(only));
    const shown = only ? flagged : changes;
    const max = Math.max(1,Math.abs(changes[0]?.percent || 0));
    $('rows').replaceChildren(...shown.slice(0,limit).map(c => changeRow(c,max,threshold)));
    if (!shown.length) $('rows').append(element('p',changes.length ?
      'No changes meet this threshold. Lower it or view all changes.' :
      'Add another observation with the same ID and currency at a different time.'));
    $('more').hidden = limit >= shown.length;
    $('copy').hidden = !flagged.length;
    $('export').hidden = true;
    $('tsv').value = '';
    $('notice').textContent = '';
  }
  function setData(text) {
    state = compare(text);
    sourceText = text;
    only = false;
    limit = 30;
    render();
  }
  function editing(active) {
    $('editor').hidden = !active;
    $('results').hidden = active;
    $('error').textContent = '';
    $('file').value = '';
    $('run').disabled = false;
    $('input').readOnly = false;
    $('input').value = active ? sourceText : '';
    if (active) { $('input').focus(); $('input').select(); }
    else $('edit').focus();
  }
  $('edit').onclick = () => { if ($('editor').hidden) editing(true); else $('input').focus(); };
  $('cancel').onclick = () => editing(false);
  $('file').onchange = async () => {
    const file = $('file').files[0];
    if (!file) return;
    $('error').textContent = '';
    $('input').value = '';
    $('input').readOnly = false;
    $('run').disabled = false;
    if (file.size > 2000000) { $('error').textContent = 'Choose a file up to 2 MB.'; return; }
    try {
      $('run').disabled = true;
      $('input').readOnly = true;
      const text = await file.text();
      if ($('file').files[0] === file) $('input').value = text;
    } catch {
      if ($('file').files[0] === file) $('error').textContent = 'Cannot open this file. Paste its text instead.';
    } finally {
      if ($('file').files[0] === file) {
        $('run').disabled = false;
        $('input').readOnly = false;
      }
    }
  };
  $('run').onclick = () => {
    try { setData($('input').value); editing(false); }
    catch (error) { $('error').textContent = error.message; }
  };
  $('reset').onclick = () => { $('limit').value = 10; setData(sample); };
  $('limit').oninput = () => { limit = 30; render(); };
  $('all').onclick = () => { only = false; limit = 30; render(); };
  $('flags').onclick = () => { only = true; limit = 30; render(); };
  $('more').onclick = () => { limit += 30; render(); };
  $('copy').onclick = () => {
    $('export').hidden = false;
    $('tsv').value = reviewText(flagged);
    $('tsv').focus();
    $('tsv').select();
    try {
      if (document.execCommand('copy')) $('notice').textContent = 'Copied ' + flagged.length + ' flagged rows.';
    } catch { /* The selected text remains available in restricted frames. */ }
  };
  setData(sample);
})();
