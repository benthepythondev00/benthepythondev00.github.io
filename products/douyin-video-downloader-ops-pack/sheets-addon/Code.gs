/**
 * Douyin Clip Export Readiness — Google Sheets Editor Add-on
 * Minimal scopes: spreadsheets.currentonly + script.container.ui
 * Granular OAuth Consent compatible via ScriptApp.getAuthorizationInfo.
 */

var SAMPLE_CLIP_ROWS = [
  ['CLIP-01', 'authorized', 'mp4', 45, 'ready'],
  ['CLIP-02', 'authorized', 'flv', 30, 'ready'],
  ['CLIP-03', 'unknown', 'mp4', 20, 'ready']
];

var REQUIRED_HEADERS = [
  'clip_id',
  'owner_permission',
  'format',
  'duration_sec',
  'export_status'
];

var OUTPUT_HEADERS = [
  'checklist_status',
  'export_eligible',
  'reason'
];

function onInstall(e) {
  onOpen(e);
}

function onOpen(e) {
  var ui = SpreadsheetApp.getUi();
  ui.createAddonMenu()
    .addItem('Open Export Audit Sidebar', 'showAuditSidebar')
    .addSeparator()
    .addItem('Run Export Audit on Active Sheet', 'auditActiveSheet')
    .addItem('Insert 3-Row Sample Inventory', 'insertSampleRows')
    .addItem('Insert ROI Time-Savings Sheet', 'insertRoiCalculator')
    .addToUi();
}

/**
 * Checks Granular OAuth Consent status before accessing spreadsheet cells.
 * Returns { authorized: boolean, authUrl: string|null }.
 */
function checkSheetsAuthorization() {
  if (typeof ScriptApp === 'undefined' || !ScriptApp.getAuthorizationInfo) {
    return { authorized: true, authUrl: null };
  }
  var authInfo = ScriptApp.getAuthorizationInfo(ScriptApp.AuthMode.FULL);
  var status = authInfo.getAuthorizationStatus();
  if (status === ScriptApp.AuthorizationStatus.REQUIRED) {
    return {
      authorized: false,
      authUrl: authInfo.getAuthorizationUrl()
    };
  }
  return { authorized: true, authUrl: null };
}

function showAuditSidebar() {
  var html = HtmlService.createHtmlOutputFromFile('Sidebar')
    .setTitle('Douyin Clip Export Audit');
  SpreadsheetApp.getUi().showSidebar(html);
}

function normalizeHeaderName(value) {
  return String(value || '').trim().toLowerCase().replace(/[\s\-]+/g, '_');
}

/**
 * Audits all non-empty data rows in the active sheet and writes
 * checklist_status, export_eligible, and reason to columns F:H (or appends them).
 */
function auditActiveSheet() {
  var auth = checkSheetsAuthorization();
  if (!auth.authorized) {
    return {
      ok: false,
      error: 'Spreadsheet access permission is required. Re-authorize the add-on to run the audit.',
      authUrl: auth.authUrl
    };
  }

  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getActiveSheet();
  var values = sheet.getDataRange().getValues();

  if (!values || values.length < 2) {
    return {
      ok: false,
      error: 'Add a header row and at least one clip row, or click "Insert 3-Row Sample Inventory" first.'
    };
  }

  var headers = values[0].map(normalizeHeaderName);
  var colIdx = {};
  for (var c = 0; c < headers.length; c++) {
    colIdx[headers[c]] = c;
  }

  var missing = [];
  for (var r = 0; r < REQUIRED_HEADERS.length; r++) {
    if (colIdx[REQUIRED_HEADERS[r]] === undefined) {
      missing.push(REQUIRED_HEADERS[r]);
    }
  }
  if (missing.length > 0) {
    return {
      ok: false,
      error: 'Missing required column(s): ' + missing.join(', ')
    };
  }

  var outStartCol = colIdx['checklist_status'] !== undefined
    ? colIdx['checklist_status'] + 1
    : headers.length + 1;

  sheet.getRange(1, outStartCol, 1, OUTPUT_HEADERS.length).setValues([OUTPUT_HEADERS]);

  var rowsToEvaluate = [];
  var rowNumbers = [];
  for (var i = 1; i < values.length; i++) {
    var clipIdVal = String(values[i][colIdx['clip_id']] || '').trim();
    if (!clipIdVal) continue;
    rowsToEvaluate.push({
      clip_id: clipIdVal,
      owner_permission: values[i][colIdx['owner_permission']],
      format: values[i][colIdx['format']],
      duration_sec: values[i][colIdx['duration_sec']],
      export_status: values[i][colIdx['export_status']]
    });
    rowNumbers.push(i + 1);
  }

  var batch = evaluateClipBatch(rowsToEvaluate);
  var outValues = [];
  for (var j = 0; j < batch.results.length; j++) {
    var item = batch.results[j];
    outValues.push([item.checklist_status, item.export_eligible, item.reason]);
  }

  if (outValues.length > 0) {
    sheet.getRange(2, outStartCol, outValues.length, OUTPUT_HEADERS.length).setValues(outValues);
  }

  return {
    ok: true,
    sheetName: sheet.getName(),
    counts: batch.counts,
    preview: batch.results.slice(0, 5)
  };
}

/**
 * Inserts the 3 canonical synthetic test clips into a dedicated tab or the active sheet.
 */
function insertSampleRows() {
  var auth = checkSheetsAuthorization();
  if (!auth.authorized) {
    return { ok: false, error: 'Spreadsheet access permission is required.', authUrl: auth.authUrl };
  }

  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getActiveSheet();
  var payload = [REQUIRED_HEADERS].concat(SAMPLE_CLIP_ROWS);
  sheet.clearContents();
  sheet.getRange(1, 1, payload.length, REQUIRED_HEADERS.length).setValues(payload);

  return {
    ok: true,
    insertedRows: SAMPLE_CLIP_ROWS.length,
    sheetName: sheet.getName()
  };
}

/**
 * Creates or refreshes an editable ROI calculator sheet matching douyin-video-downloader-ops-pack_calculator.csv.
 */
function insertRoiCalculator() {
  var auth = checkSheetsAuthorization();
  if (!auth.authorized) {
    return { ok: false, error: 'Spreadsheet access permission is required.', authUrl: auth.authUrl };
  }

  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sheet = ss.getSheetByName('Douyin ROI Calculator') || ss.insertSheet('Douyin ROI Calculator');
  var rows = [
    ['section', 'parameter', 'default_value', 'formula_or_notes'],
    ['Inputs', 'monthly_records', 400, 'Expected records processed per month'],
    ['Inputs', 'hourly_analyst_rate_usd', 65, 'Blended ops team hourly cost'],
    ['Inputs', 'minutes_saved_per_record', 0, 'Enter measured minutes saved per observation'],
    ['Inputs', 'monthly_cost_usd', 0, 'Include subscriptions and review time'],
    ['Model', 'hours_saved_per_month', '=C2*C4/60', 'Records times minutes divided by 60'],
    ['Summary', 'net_monthly_savings_usd', '=C6*C3-C5', 'Labor savings less ongoing cost']
  ];
  sheet.clearContents();
  sheet.getRange(1, 1, rows.length, 4).setValues(rows);

  return {
    ok: true,
    sheetName: sheet.getName()
  };
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    SAMPLE_CLIP_ROWS: SAMPLE_CLIP_ROWS,
    REQUIRED_HEADERS: REQUIRED_HEADERS,
    OUTPUT_HEADERS: OUTPUT_HEADERS,
    onInstall: onInstall,
    onOpen: onOpen,
    checkSheetsAuthorization: checkSheetsAuthorization,
    normalizeHeaderName: normalizeHeaderName,
    auditActiveSheet: auditActiveSheet,
    insertSampleRows: insertSampleRows,
    insertRoiCalculator: insertRoiCalculator
  };
}
