// Generated from products/douyin-video-downloader-ops-pack/sheets-addon/Evaluator.gs
/**
 * Douyin Clip Export Readiness — Core Deterministic Evaluator
 * Mirrors douyin-video-downloader-ops-pack_workflow_v2.json (v2.0).
 * Offline, bring-your-own-data: no external network calls, no downloader, no scraper.
 */

var ALLOWED_EXPORT_FORMATS = { mp4: true, mov: true };
var READY_EXPORT_STATUSES = { ready: true, completed: true };
var MAX_CLIP_DURATION_SEC = 3600;

/**
 * Evaluates a single clip record against the V2 Authorized Clip Export Checklist rules.
 *
 * @param {Object} row Object with clip_id, owner_permission, format, duration_sec, export_status.
 * @return {Object} Evaluation result with clip_id, checklist_status, export_eligible, reason, format, duration_sec.
 */
function evaluateClipRow(row) {
  var clipId = String((row && row.clip_id) !== undefined && row.clip_id !== null ? row.clip_id : '').trim();
  var perm = String((row && row.owner_permission) !== undefined && row.owner_permission !== null ? row.owner_permission : '').trim().toLowerCase();
  var fmt = String((row && row.format) !== undefined && row.format !== null ? row.format : '').trim().toLowerCase();
  var rawDur = row && row.duration_sec !== '' && row.duration_sec !== null && row.duration_sec !== undefined ? Number(row.duration_sec) : NaN;
  var expStatus = String((row && row.export_status) !== undefined && row.export_status !== null ? row.export_status : '').trim().toLowerCase();

  if (!clipId) {
    throw new Error('Require clip_id');
  }

  if (perm !== 'authorized') {
    return {
      clip_id: clipId,
      checklist_status: 'excluded_unverified_rights',
      export_eligible: false,
      reason: 'unknown_usage_rights',
      format: fmt || null,
      duration_sec: isFinite(rawDur) ? rawDur : null
    };
  }

  if (!ALLOWED_EXPORT_FORMATS[fmt]) {
    return {
      clip_id: clipId,
      checklist_status: 'format_issue',
      export_eligible: false,
      reason: 'unsupported_format',
      format: fmt || null,
      duration_sec: isFinite(rawDur) ? rawDur : null
    };
  }

  if (!isFinite(rawDur) || rawDur <= 0 || rawDur > MAX_CLIP_DURATION_SEC) {
    return {
      clip_id: clipId,
      checklist_status: 'format_issue',
      export_eligible: false,
      reason: 'invalid_duration',
      format: fmt,
      duration_sec: isFinite(rawDur) ? rawDur : null
    };
  }

  if (!READY_EXPORT_STATUSES[expStatus]) {
    return {
      clip_id: clipId,
      checklist_status: 'export_blocked',
      export_eligible: false,
      reason: 'export_status_' + (expStatus || 'missing'),
      format: fmt,
      duration_sec: rawDur
    };
  }

  return {
    clip_id: clipId,
    checklist_status: 'export_ready',
    export_eligible: true,
    reason: 'authorized_and_valid',
    format: fmt,
    duration_sec: rawDur
  };
}

/**
 * Evaluates a list of clip objects and returns results plus aggregate status counts.
 *
 * @param {Array<Object>} rows
 * @return {Object} { results, counts }
 */
function evaluateClipBatch(rows) {
  var results = [];
  var counts = {
    total: 0,
    export_ready: 0,
    format_issue: 0,
    export_blocked: 0,
    excluded_unverified_rights: 0
  };

  for (var i = 0; i < rows.length; i++) {
    var item = evaluateClipRow(rows[i]);
    results.push(item);
    counts.total += 1;
    if (counts[item.checklist_status] !== undefined) {
      counts[item.checklist_status] += 1;
    }
  }

  return { results: results, counts: counts };
}

/**
 * Returns the checklist_status for one Douyin clip row.
 *
 * @param {string} clipId Clip identifier (required).
 * @param {string} ownerPermission Permission state ("authorized" required).
 * @param {string} format Container format ("mp4" or "mov").
 * @param {number} durationSec Clip duration in seconds (1..3600).
 * @param {string} exportStatus Export queue state ("ready" or "completed").
 * @return {string} export_ready | format_issue | export_blocked | excluded_unverified_rights
 * @customfunction
 */
function DOUYIN_EXPORT_STATUS(clipId, ownerPermission, format, durationSec, exportStatus) {
  return evaluateClipRow({
    clip_id: clipId,
    owner_permission: ownerPermission,
    format: format,
    duration_sec: durationSec,
    export_status: exportStatus
  }).checklist_status;
}

/**
 * Returns TRUE when a clip passes rights, format, duration, and export status checks.
 *
 * @param {string} clipId Clip identifier (required).
 * @param {string} ownerPermission Permission state ("authorized" required).
 * @param {string} format Container format ("mp4" or "mov").
 * @param {number} durationSec Clip duration in seconds (1..3600).
 * @param {string} exportStatus Export queue state ("ready" or "completed").
 * @return {boolean} TRUE if export_eligible, else FALSE.
 * @customfunction
 */
function DOUYIN_EXPORT_ELIGIBLE(clipId, ownerPermission, format, durationSec, exportStatus) {
  return evaluateClipRow({
    clip_id: clipId,
    owner_permission: ownerPermission,
    format: format,
    duration_sec: durationSec,
    export_status: exportStatus
  }).export_eligible;
}

/**
 * Returns the deterministic reason code for one Douyin clip row.
 *
 * @param {string} clipId Clip identifier (required).
 * @param {string} ownerPermission Permission state ("authorized" required).
 * @param {string} format Container format ("mp4" or "mov").
 * @param {number} durationSec Clip duration in seconds (1..3600).
 * @param {string} exportStatus Export queue state ("ready" or "completed").
 * @return {string} Reason code (e.g. authorized_and_valid, unsupported_format, unknown_usage_rights).
 * @customfunction
 */
function DOUYIN_EXPORT_REASON(clipId, ownerPermission, format, durationSec, exportStatus) {
  return evaluateClipRow({
    clip_id: clipId,
    owner_permission: ownerPermission,
    format: format,
    duration_sec: durationSec,
    export_status: exportStatus
  }).reason;
}

/**
 * Audits a 5-column range [clip_id, owner_permission, format, duration_sec, export_status]
 * and spills 3 columns: [checklist_status, export_eligible, reason].
 *
 * @param {Array<Array>} inputRange 5-column range of clip records (without header row).
 * @return {Array<Array>} 3-column matrix of audit outcomes.
 * @customfunction
 */
function DOUYIN_AUDIT_RANGE(inputRange) {
  if (!Array.isArray(inputRange) || inputRange.length === 0) {
    return [['checklist_status', 'export_eligible', 'reason']];
  }
  var matrix = [];
  for (var i = 0; i < inputRange.length; i++) {
    var r = inputRange[i];
    if (!r || String(r[0] || '').trim() === '') {
      matrix.push(['', '', '']);
      continue;
    }
    var res = evaluateClipRow({
      clip_id: r[0],
      owner_permission: r[1],
      format: r[2],
      duration_sec: r[3],
      export_status: r[4]
    });
    matrix.push([res.checklist_status, res.export_eligible, res.reason]);
  }
  return matrix;
}

if (typeof module !== 'undefined' && module.exports) {
  module.exports = {
    ALLOWED_EXPORT_FORMATS: ALLOWED_EXPORT_FORMATS,
    READY_EXPORT_STATUSES: READY_EXPORT_STATUSES,
    MAX_CLIP_DURATION_SEC: MAX_CLIP_DURATION_SEC,
    evaluateClipRow: evaluateClipRow,
    evaluateClipBatch: evaluateClipBatch,
    DOUYIN_EXPORT_STATUS: DOUYIN_EXPORT_STATUS,
    DOUYIN_EXPORT_ELIGIBLE: DOUYIN_EXPORT_ELIGIBLE,
    DOUYIN_EXPORT_REASON: DOUYIN_EXPORT_REASON,
    DOUYIN_AUDIT_RANGE: DOUYIN_AUDIT_RANGE
  };
}
