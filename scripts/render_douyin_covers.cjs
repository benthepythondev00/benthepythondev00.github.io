// Render both seller images from the same three records as the downloadable example.
// Run after npm ci with node scripts/render_douyin_covers.cjs.
const { chromium } = require('playwright');
const { readFileSync } = require('node:fs');
const { resolve } = require('node:path');
const slug = 'douyin-video-downloader-ops-pack';
const pack = require('../config/' + slug + '.json');
const font = name => readFileSync(resolve(__dirname, '../packs', slug, name + '.woff2')).toString('base64');
const labels = {
  export_ready: 'Export ready',
  format_issue: 'Format issue',
  excluded_unverified_rights: 'Excluded',
};
const reasons = {
  authorized_and_valid: 'All checks passed',
  unsupported_format: 'FLV is unsupported',
  unknown_usage_rights: 'Permission unknown',
};
const css = `
@font-face { font-family: Bricolage; src: url(data:font/woff2;base64,${font('bricolage-grotesque')}) }
@font-face { font-family: Jakarta; src: url(data:font/woff2;base64,${font('plus-jakarta-sans')}) }
* { box-sizing: border-box }
body { margin: 0; padding: 66px 80px; background: #10141c; color: #f7f8fa; font: 600 32px Jakarta; font-variant-numeric: tabular-nums }
header, footer, .scale { display:flex; justify-content:space-between; align-items:center }
header { font-weight:700 }
header span { color:#ff8095 }
h1 { margin:50px 0 42px; font:800 108px/1 Bricolage; letter-spacing:-4px }
.scale, .row { display:grid; grid-template-columns: 220px 1fr 360px; align-items:center; gap: 24px }
.scale { font-size:26px; color:#c2cbd9; margin-bottom:12px }
.ruler { display:flex; justify-content:space-between }
.row { height:106px; font-size:36px }
.row strong { font:700 43px Bricolage; text-align:right }
.track { background:#252e3d; position:relative }
.track b { display:block; padding:15px 20px; color:#10141c; background:#aae5ce; white-space:nowrap; font-size:30px }
.format_issue b { background:#ff8095 }
.excluded_unverified_rights b { background:#c2cbd9 }
footer { margin-top:60px; font-size:30px; border-top:3px solid #424b5b; padding-top:32px }
.preview { background:#f7f8fa; color:#10141c }
.preview header span { color:#b01f3a }
.preview h1 { font-size:96px }
table { width:100%; border-collapse:collapse; text-align:left }
td,th { padding:25px 20px; border-bottom:2px solid #c2cbd9 }
th { background:#10141c; color:white; font-size:28px }
td:last-child { font-weight:800 }
.preview footer { margin-top:44px; border:0; padding:0 }
`;
function panel(preview) {
  const title = preview ? 'Three sample decisions' : 'Douyin clip export checks';
  const rows = pack.sampleRows.map((row, i) => {
    const output = pack.sampleExpectedOutput[i];
    const label = labels[output.checklist_status];
    if (output.clip_id !== row.clip_id || !label || !reasons[output.reason]) throw Error('Unexpected sample');
    const info = row.format.toUpperCase() + ' / ' + row.duration_sec + 's';
    return preview
      ? `<tr><td>${row.clip_id}</td><td>${info}</td><td>${reasons[output.reason]}</td><td>${label}</td></tr>`
      : `<div class="row ${output.checklist_status}"><span>${row.clip_id}</span>
          <div class="track"><b style="width:${100 * row.duration_sec / 60}%">${info}</b></div>
          <strong>${label}</strong></div>`;
  }).join('');
  const proof = preview
    ? `<table><thead><tr><th>Clip</th><th>File</th><th>Reason</th><th>Decision</th></tr></thead><tbody>${rows}</tbody></table>`
    : `<div class="scale"><span>Sample clip</span><div class="ruler"><span>0s</span><span>15s</span><span>30s</span><span>45s</span><span>60s</span></div></div>${rows}`;
  return `<!doctype html><meta charset="utf-8"><style>${css}</style><body class="${preview ? 'preview' : 'cover'}">
    <header>${pack.name.replace('&', '&amp;')}<span>V2 for n8n</span></header>
    <h1>${title}</h1>${proof}
    <footer><span>${preview ? 'Manual run with synthetic records' : pack.datasetRows + ' synthetic CSV rows'}</span>
    <span>Offline checklist only. No video downloads.</span></footer></body>`;
}
(async () => {
  const browser = await chromium.launch({executablePath: process.env.PW_CHROME});
  try {
    const page = await browser.newPage({viewport: {width:1600, height:900}});
    for (const preview of [false, true]) {
      await page.setContent(panel(preview));
      await page.evaluate(() => document.fonts.ready);
      if (await page.evaluate(() => document.body.scrollHeight > 900 || document.body.scrollWidth > 1600))
        throw Error('Cover content does not fit');
      await page.screenshot({path: resolve(__dirname, '../covers', slug + (preview ? '-preview' : '') + '.png')});
    }
  } finally { await browser.close(); }
})();
