import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const PUBLIC = path.join(ROOT, 'notion-templates', 'saas-onboarding-billing-ops-pack');
const Rule = require(path.join(PUBLIC, 'rule.js'));

test('change-review rule matches self-serve-signups-1 fixture', () => {
  const r0 = Rule.evaluateChange({ previous_value: '', metric_value: 100, threshold_percent: 10 });
  assert.equal(r0.review_status, 'baseline');
  assert.equal(r0.direction, 'baseline');

  const r1 = Rule.evaluateChange({ previous_value: 100, metric_value: 120, threshold_percent: 10 });
  assert.equal(r1.change_percent, 20);
  assert.equal(r1.change_display, '+20.00%');
  assert.equal(r1.review_status, 'material_change');
  assert.equal(r1.direction, 'increase');

  const r2 = Rule.evaluateChange({ previous_value: 120, metric_value: 120, threshold_percent: 10 });
  assert.equal(r2.change_percent, 0);
  assert.equal(r2.change_display, '0.00%');
  assert.equal(r2.review_status, 'within_threshold');
  assert.equal(r2.direction, 'flat');

  const r3 = Rule.evaluateChange({ previous_value: 120, metric_value: 90, threshold_percent: 10 });
  assert.equal(r3.change_percent, -25);
  assert.equal(r3.change_display, '-25.00%');
  assert.equal(r3.review_status, 'material_change');
  assert.equal(r3.direction, 'decrease');
});

test('inclusive 10% threshold and half-up rounding parity', () => {
  const boundary = Rule.evaluateChange({ previous_value: 50, metric_value: 55, threshold_percent: 10 });
  assert.equal(boundary.change_percent, 10);
  assert.equal(boundary.review_status, 'material_change');

  const under = Rule.evaluateChange({ previous_value: 100, metric_value: 109.99, threshold_percent: 10 });
  assert.equal(under.review_status, 'within_threshold');

  const rounded = Rule.evaluateChange({ previous_value: 42, metric_value: 48, threshold_percent: 10 });
  assert.equal(rounded.change_percent, 14.29);
  assert.equal(rounded.review_status, 'material_change');
});

test('invalid change-review inputs return exact validation error', () => {
  assert.equal(
    Rule.evaluateChange({ previous_value: 0, metric_value: 100, threshold_percent: 10 }).error,
    Rule.REVIEW_ERROR
  );
  assert.equal(
    Rule.evaluateChange({ previous_value: 100, metric_value: -5, threshold_percent: 10 }).error,
    Rule.REVIEW_ERROR
  );
  assert.equal(
    Rule.evaluateChange({ previous_value: 100, metric_value: 120, threshold_percent: 0 }).error,
    Rule.REVIEW_ERROR
  );
});

test('invoice reconciliation rule separates stages and rejects invalid inputs', () => {
  const openEur = Rule.evaluateInvoice({ amount: 1180, currency: 'EUR', stage: 'Invoice Check' });
  assert.equal(openEur.review_amount, 1180);
  assert.equal(openEur.queue_flag, 'invoice_check');
  assert.equal(openEur.review_display, 'EUR 1,180');

  const prov = Rule.evaluateInvoice({ amount: 2850, currency: 'USD', stage: 'Provisioning' });
  assert.equal(prov.review_amount, 0);
  assert.equal(prov.queue_flag, 'provisioning_open');

  const rec = Rule.evaluateInvoice({ amount: 940, currency: 'GBP', stage: 'Reconciled' });
  assert.equal(rec.review_amount, 0);
  assert.equal(rec.queue_flag, 'reconciled');

  assert.equal(
    Rule.evaluateInvoice({ amount: 0, currency: 'USD', stage: 'Invoice Check' }).error,
    Rule.QUEUE_ERROR
  );
});

test('public sample CSVs parse with exact counts and formula parity', () => {
  const reviewRows = Rule.parseCsv(
    fs.readFileSync(path.join(PUBLIC, 'first-invoices-change-review-sample.csv'), 'utf8')
  );
  assert.equal(reviewRows.length, 18);
  let material = 0;
  for (const row of reviewRows) {
    const res = Rule.evaluateChange({
      previous_value: row['Previous Value'],
      metric_value: row['Metric Value'],
      threshold_percent: row['Threshold (%)'],
    });
    assert.equal(res.review_status, row['Review Status'], row['Observation Key']);
    assert.equal(res.direction, row['Direction'], row['Observation Key']);
    if (res.review_status === 'material_change') material++;
  }
  assert.equal(material, 8);

  const queueRows = Rule.parseCsv(
    fs.readFileSync(path.join(PUBLIC, 'onboarding-invoice-queue-sample.csv'), 'utf8')
  );
  assert.equal(queueRows.length, 5);
  for (const row of queueRows) {
    const res = Rule.evaluateInvoice({
      amount: row['Amount'],
      currency: row['Currency'],
      stage: row['Stage'],
    });
    assert.equal(String(res.review_amount), row['Review Amount'], row['Invoice ID']);
    assert.equal(res.queue_flag, row['Queue Flag'], row['Invoice ID']);
  }
});
