import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const ROOT = path.resolve(process.cwd());
const ADDON_DIR = path.join(ROOT, 'products', 'douyin-video-downloader-ops-pack', 'sheets-addon');
const V2_DIR = path.join(ROOT, 'products', 'douyin-video-downloader-ops-pack', 'v2');

function loadAppsScriptSandbox({ authorized = true } = {}) {
  const sheets = new Map();
  let activeSheetName = 'Sheet1';
  const menuItems = [];
  let sidebarHtml = null;

  function makeSheet(name, initialValues = []) {
    let grid = initialValues.map((r) => [...r]);
    return {
      getName: () => name,
      clearContents: () => {
        grid = [];
      },
      getDataRange: () => ({
        getValues: () => grid.map((r) => [...r]),
      }),
      getRange: (row, col, numRows, numCols) => ({
        setValues: (vals) => {
          for (let r = 0; r < numRows; r++) {
            const targetRow = row - 1 + r;
            while (grid.length <= targetRow) grid.push([]);
            for (let c = 0; c < numCols; c++) {
              const targetCol = col - 1 + c;
              while (grid[targetRow].length <= targetCol) grid[targetRow].push('');
              grid[targetRow][targetCol] = vals[r][c];
            }
          }
        },
      }),
      _dump: () => grid,
    };
  }

  sheets.set('Sheet1', makeSheet('Sheet1', []));

  const sandbox = {
    console,
    SpreadsheetApp: {
      getUi: () => ({
        createAddonMenu: () => {
          const api = {
            addItem: (label, fn) => {
              menuItems.push({ label, fn });
              return api;
            },
            addSeparator: () => api,
            addToUi: () => {},
          };
          return api;
        },
        showSidebar: (html) => {
          sidebarHtml = html;
        },
      }),
      getActiveSpreadsheet: () => ({
        getActiveSheet: () => sheets.get(activeSheetName),
        getSheetByName: (name) => sheets.get(name) || null,
        insertSheet: (name) => {
          const s = makeSheet(name, []);
          sheets.set(name, s);
          return s;
        },
      }),
    },
    HtmlService: {
      createHtmlOutputFromFile: (file) => ({
        _file: file,
        setTitle(title) {
          this._title = title;
          return this;
        },
      }),
    },
    ScriptApp: {
      AuthMode: { FULL: 'FULL' },
      AuthorizationStatus: { REQUIRED: 'REQUIRED', NOT_REQUIRED: 'NOT_REQUIRED' },
      getAuthorizationInfo: () => ({
        getAuthorizationStatus: () => (authorized ? 'NOT_REQUIRED' : 'REQUIRED'),
        getAuthorizationUrl: () => 'https://accounts.google.com/o/oauth2/auth',
      }),
    },
  };

  vm.createContext(sandbox);
  vm.runInContext(fs.readFileSync(path.join(ADDON_DIR, 'Evaluator.gs'), 'utf8'), sandbox, { filename: 'Evaluator.gs' });
  vm.runInContext(fs.readFileSync(path.join(ADDON_DIR, 'Code.gs'), 'utf8'), sandbox, { filename: 'Code.gs' });
  return { sandbox, sheets, menuItems, getSidebar: () => sidebarHtml };
}

// 1. Canonical 3 rows match douyin-video-downloader-ops-pack_expected_output.json
{
  const { sandbox } = loadAppsScriptSandbox();
  const expected = JSON.parse(
    fs.readFileSync(path.join(V2_DIR, 'douyin-video-downloader-ops-pack_expected_output.json'), 'utf8')
  );
  const csvLines = fs
    .readFileSync(path.join(V2_DIR, 'douyin-video-downloader-ops-pack_sample_400.csv'), 'utf8')
    .trim()
    .split(/\r?\n/);
  const headers = csvLines[0].split(',');
  const rows = csvLines.slice(1).map((line) => {
    const parts = line.split(',');
    const obj = {};
    headers.forEach((h, i) => {
      obj[h] = parts[i];
    });
    return obj;
  });

  assert.equal(rows.length, 400, 'sample CSV must have 400 rows');
  const batch = sandbox.evaluateClipBatch(rows);
  assert.equal(batch.counts.total, 400);
  assert.deepEqual(JSON.parse(JSON.stringify(batch.results.slice(0, 3))), expected);
  assert.equal(
    batch.counts.export_ready +
      batch.counts.format_issue +
      batch.counts.export_blocked +
      batch.counts.excluded_unverified_rights,
    400
  );

  // Custom functions
  assert.equal(sandbox.DOUYIN_EXPORT_STATUS('CLIP-01', 'authorized', 'mp4', 45, 'ready'), 'export_ready');
  assert.equal(sandbox.DOUYIN_EXPORT_ELIGIBLE('CLIP-01', 'authorized', 'mp4', 45, 'ready'), true);
  assert.equal(sandbox.DOUYIN_EXPORT_REASON('CLIP-02', 'authorized', 'flv', 30, 'ready'), 'unsupported_format');
  assert.equal(sandbox.DOUYIN_EXPORT_STATUS('CLIP-03', 'unknown', 'mp4', 20, 'ready'), 'excluded_unverified_rights');
  assert.equal(sandbox.DOUYIN_EXPORT_STATUS('CLIP-04', 'authorized', 'mov', 0, 'ready'), 'format_issue');
  assert.equal(sandbox.DOUYIN_EXPORT_REASON('CLIP-05', 'authorized', 'mp4', 100, 'pending'), 'export_status_pending');

  const matrix = sandbox.DOUYIN_AUDIT_RANGE([
    ['CLIP-01', 'authorized', 'mp4', 45, 'ready'],
    ['CLIP-02', 'authorized', 'flv', 30, 'ready'],
    ['CLIP-03', 'unknown', 'mp4', 20, 'ready'],
  ]);
  assert.deepEqual(JSON.parse(JSON.stringify(matrix)), [
    ['export_ready', true, 'authorized_and_valid'],
    ['format_issue', false, 'unsupported_format'],
    ['excluded_unverified_rights', false, 'unknown_usage_rights'],
  ]);
}

// 2. Menu, sample insert, active sheet audit, ROI calculator
{
  const { sandbox, sheets, menuItems } = loadAppsScriptSandbox();
  sandbox.onInstall({});
  assert.ok(menuItems.length >= 4, 'onInstall/onOpen must register add-on menu items');

  const ins = sandbox.insertSampleRows();
  assert.equal(ins.ok, true);
  assert.equal(ins.insertedRows, 3);

  const audit = sandbox.auditActiveSheet();
  assert.equal(audit.ok, true);
  assert.equal(audit.counts.export_ready, 1);
  assert.equal(audit.counts.format_issue, 1);
  assert.equal(audit.counts.excluded_unverified_rights, 1);

  const dumped = sheets.get('Sheet1')._dump();
  assert.deepEqual(dumped[0].slice(5, 8), ['checklist_status', 'export_eligible', 'reason']);
  assert.deepEqual(dumped[1].slice(5, 8), ['export_ready', true, 'authorized_and_valid']);

  const roi = sandbox.insertRoiCalculator();
  assert.equal(roi.ok, true);
  assert.equal(roi.sheetName, 'Douyin ROI Calculator');
  assert.equal(sheets.get('Douyin ROI Calculator')._dump().length, 7);
}

// 3. Granular OAuth Consent guard when spreadsheet scope is unchecked
{
  const { sandbox } = loadAppsScriptSandbox({ authorized: false });
  const res = sandbox.auditActiveSheet();
  assert.equal(res.ok, false);
  assert.ok(res.authUrl && res.authUrl.startsWith('https://'), 'must return authUrl when authorization is required');
}

console.log('ALL_DOUYIN_SHEETS_ADDON_JS_TESTS_PASSED');
