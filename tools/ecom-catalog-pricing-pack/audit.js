/* E-Commerce Competitor Pricing, Margin & MAP Audit Engine
 * Pure client-side arithmetic matching config/ecom-catalog-pricing-pack.json
 * and scripts/build_ecom_pricing_pack.py. No network calls, no dependencies.
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) {
    module.exports = factory();
  } else {
    root.SkuAuditEngine = factory();
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';

  var CANONICAL_COLUMNS = [
    'sku',
    'product_name',
    'category',
    'brand',
    'competitor',
    'competitor_price_usd',
    'our_price_usd',
    'unit_cost_usd',
    'gross_margin_usd',
    'margin_pct',
    'price_gap_usd',
    'gap_pct',
    'map_price_usd',
    'below_map',
    'stock_status',
    'captured_at'
  ];

  var HEADER_ALIASES = {
    sku: ['sku', 'variant_sku', 'item_sku', 'product_sku', 'id', 'code'],
    product_name: ['product_name', 'product', 'title', 'name', 'item_name', 'item'],
    category: ['category', 'product_type', 'department', 'collection'],
    brand: ['brand', 'vendor', 'manufacturer'],
    competitor: ['competitor', 'rival', 'competitor_name', 'store', 'merchant'],
    competitor_price_usd: [
      'competitor_price_usd',
      'competitor_price',
      'rival_price_usd',
      'rival_price',
      'comp_price',
      'market_price'
    ],
    our_price_usd: [
      'our_price_usd',
      'our_price',
      'price_usd',
      'price',
      'selling_price',
      'variant_price',
      'retail_price'
    ],
    unit_cost_usd: [
      'unit_cost_usd',
      'unit_cost',
      'landed_cost_usd',
      'landed_cost',
      'cost_usd',
      'cost',
      'cogs'
    ],
    map_price_usd: ['map_price_usd', 'map_price', 'map', 'map_floor', 'min_advertised_price'],
    stock_status: ['stock_status', 'stock', 'inventory_status', 'availability'],
    captured_at: ['captured_at', 'timestamp', 'updated_at', 'date']
  };

  function roundTo(val, decimals) {
    if (!Number.isFinite(val)) return NaN;
    var factor = Math.pow(10, decimals);
    return Math.round((val + Number.EPSILON) * factor) / factor;
  }

  function parseNumber(raw) {
    if (typeof raw === 'number') return Number.isFinite(raw) ? raw : NaN;
    if (raw === null || raw === undefined) return NaN;
    var cleaned = String(raw).trim().replace(/[$,%\s]/g, '');
    if (!cleaned) return NaN;
    var num = Number(cleaned);
    return Number.isFinite(num) ? num : NaN;
  }

  function normalizeHeader(h) {
    return String(h || '')
      .replace(/^\uFEFF/, '')
      .trim()
      .toLowerCase()
      .replace(/[^a-z0-9]+/g, '_')
      .replace(/^_+|_+$/g, '');
  }

  function normalizeStock(raw) {
    var val = String(raw || '').trim().toLowerCase().replace(/[\s-]+/g, '_');
    if (val === 'low_stock' || val === 'low' || val === 'limited') return 'low_stock';
    if (val === 'out_of_stock' || val === 'oos' || val === 'out' || val === 'sold_out' || val === '0') {
      return 'out_of_stock';
    }
    return 'in_stock';
  }

  function detectDelimiter(text) {
    var firstLine = String(text || '').split(/\r?\n/).find(function (l) {
      return l.trim().length > 0;
    }) || '';
    var commas = (firstLine.match(/,/g) || []).length;
    var tabs = (firstLine.match(/\t/g) || []).length;
    var semis = (firstLine.match(/;/g) || []).length;
    if (tabs > commas && tabs >= semis) return '\t';
    if (semis > commas && semis > tabs) return ';';
    return ',';
  }

  function parseDelimitedText(text, delimiter) {
    var sep = delimiter || detectDelimiter(text);
    var rows = [];
    var row = [];
    var cell = '';
    var inQuotes = false;
    var src = String(text || '').replace(/^\uFEFF/, '');

    for (var i = 0; i < src.length; i++) {
      var ch = src[i];
      if (inQuotes) {
        if (ch === '"') {
          if (src[i + 1] === '"') {
            cell += '"';
            i++;
          } else {
            inQuotes = false;
          }
        } else {
          cell += ch;
        }
      } else if (ch === '"') {
        inQuotes = true;
      } else if (ch === sep) {
        row.push(cell);
        cell = '';
      } else if (ch === '\r') {
        if (src[i + 1] === '\n') i++;
        row.push(cell);
        if (row.some(function (c) { return c.trim().length > 0; })) rows.push(row);
        row = [];
        cell = '';
      } else if (ch === '\n') {
        row.push(cell);
        if (row.some(function (c) { return c.trim().length > 0; })) rows.push(row);
        row = [];
        cell = '';
      } else {
        cell += ch;
      }
    }
    row.push(cell);
    if (row.some(function (c) { return c.trim().length > 0; })) rows.push(row);
    return rows;
  }

  function mapHeaderIndex(headerRow) {
    var normalized = headerRow.map(normalizeHeader);
    var map = {};
    Object.keys(HEADER_ALIASES).forEach(function (canonical) {
      var aliases = HEADER_ALIASES[canonical];
      for (var i = 0; i < aliases.length; i++) {
        var idx = normalized.indexOf(aliases[i]);
        if (idx !== -1) {
          map[canonical] = idx;
          break;
        }
      }
    });
    return map;
  }

  function evaluateRow(raw, marginFloorPct) {
    var floor = Number.isFinite(marginFloorPct) ? marginFloorPct : 30;
    var our = parseNumber(raw.our_price_usd);
    var rival = parseNumber(raw.competitor_price_usd);
    var cost = parseNumber(raw.unit_cost_usd);
    var map = parseNumber(raw.map_price_usd);

    var hasOur = Number.isFinite(our) && our > 0;
    var hasRival = Number.isFinite(rival) && rival > 0;
    var hasCost = Number.isFinite(cost) && cost >= 0;
    var hasMap = Number.isFinite(map) && map > 0;

    var grossMargin = hasOur && hasCost ? roundTo(our - cost, 2) : NaN;
    var marginPct = hasOur && hasCost ? roundTo((grossMargin / our) * 100, 1) : NaN;
    var priceGap = hasOur && hasRival ? roundTo(our - rival, 2) : NaN;
    var gapPct = hasOur && hasRival ? roundTo((priceGap / rival) * 100, 1) : NaN;
    var belowMap = hasOur && hasMap && our < map - 0.005;
    var marginSqueeze = Number.isFinite(marginPct) && marginPct < floor;
    var aboveRival = Number.isFinite(gapPct) && gapPct >= 5.0;
    var mapDelta = belowMap ? roundTo(map - our, 2) : 0;

    var action = 'Hold';
    if (belowMap) {
      action = 'Raise to MAP';
    } else if (marginSqueeze) {
      action = 'Lift margin';
    } else if (aboveRival) {
      action = 'Review gap';
    }

    var baseOur = parseNumber(raw.base_our_price_usd);
    if (!Number.isFinite(baseOur)) baseOur = hasOur ? roundTo(our, 2) : NaN;

    return {
      sku: String(raw.sku || '').trim() || 'SKU-NEW',
      product_name: String(raw.product_name || '').trim() || 'Untitled SKU',
      category: String(raw.category || '').trim() || 'General',
      brand: String(raw.brand || '').trim() || 'House Brand',
      competitor: String(raw.competitor || '').trim() || 'Market Rival',
      competitor_price_usd: hasRival ? roundTo(rival, 2) : NaN,
      our_price_usd: hasOur ? roundTo(our, 2) : NaN,
      base_our_price_usd: baseOur,
      unit_cost_usd: hasCost ? roundTo(cost, 2) : NaN,
      gross_margin_usd: grossMargin,
      margin_pct: marginPct,
      price_gap_usd: priceGap,
      gap_pct: gapPct,
      map_price_usd: hasMap ? roundTo(map, 2) : NaN,
      below_map: belowMap ? 'yes' : 'no',
      below_map_bool: belowMap,
      map_delta_usd: mapDelta,
      margin_squeeze: marginSqueeze,
      above_rival: aboveRival,
      stock_status: normalizeStock(raw.stock_status),
      captured_at: String(raw.captured_at || '').trim() || '2026-12-01T06:00:00Z',
      action: action
    };
  }

  function parseCatalogCsv(csvText, marginFloorPct) {
    var table = parseDelimitedText(csvText);
    if (table.length < 2) {
      return {
        rows: [],
        error: 'Add a header row and at least one SKU row (CSV or tab-separated from Sheets/Excel).'
      };
    }
    var colMap = mapHeaderIndex(table[0]);
    if (colMap.our_price_usd === undefined) {
      return {
        rows: [],
        error: 'Could not find a selling price column. Include our_price_usd or price in the header row.'
      };
    }
    var rows = [];
    var skipped = 0;
    for (var i = 1; i < table.length; i++) {
      var cells = table[i];
      var rawOur = cells[colMap.our_price_usd];
      if (!Number.isFinite(parseNumber(rawOur))) {
        skipped++;
        continue;
      }
      var rec = {
        sku: colMap.sku !== undefined ? cells[colMap.sku] : 'SKU-' + (1000 + i),
        product_name: colMap.product_name !== undefined ? cells[colMap.product_name] : 'Item ' + i,
        category: colMap.category !== undefined ? cells[colMap.category] : 'Catalog',
        brand: colMap.brand !== undefined ? cells[colMap.brand] : 'Store',
        competitor: colMap.competitor !== undefined ? cells[colMap.competitor] : 'Rival',
        competitor_price_usd: colMap.competitor_price_usd !== undefined ? cells[colMap.competitor_price_usd] : '',
        our_price_usd: rawOur,
        unit_cost_usd: colMap.unit_cost_usd !== undefined ? cells[colMap.unit_cost_usd] : '',
        map_price_usd: colMap.map_price_usd !== undefined ? cells[colMap.map_price_usd] : '',
        stock_status: colMap.stock_status !== undefined ? cells[colMap.stock_status] : 'in_stock',
        captured_at: colMap.captured_at !== undefined ? cells[colMap.captured_at] : '2026-12-01T06:00:00Z'
      };
      rows.push(evaluateRow(rec, marginFloorPct));
    }
    if (!rows.length) {
      return {
        rows: [],
        error: 'No valid numeric prices found under the selling price column.'
      };
    }
    return { rows: rows, skipped: skipped, error: null };
  }

  function summarizeCatalog(rows, marginFloorPct) {
    var floor = Number.isFinite(marginFloorPct) ? marginFloorPct : 30;
    var evaluated = rows.map(function (r) { return evaluateRow(r, floor); });
    var belowMapCount = 0;
    var marginSqueezeCount = 0;
    var aboveRivalCount = 0;
    var stockWatchCount = 0;
    var marginSum = 0;
    var marginN = 0;
    var gapSum = 0;
    var gapN = 0;
    var simLiftSum = 0;
    var changedCount = 0;

    for (var i = 0; i < evaluated.length; i++) {
      var r = evaluated[i];
      if (r.below_map_bool) belowMapCount++;
      if (r.margin_squeeze) marginSqueezeCount++;
      if (r.above_rival) aboveRivalCount++;
      if (r.stock_status === 'low_stock' || r.stock_status === 'out_of_stock') stockWatchCount++;
      if (Number.isFinite(r.margin_pct)) {
        marginSum += r.margin_pct;
        marginN++;
      }
      if (Number.isFinite(r.gap_pct)) {
        gapSum += r.gap_pct;
        gapN++;
      }
      if (Number.isFinite(r.our_price_usd) && Number.isFinite(r.base_our_price_usd)) {
        var delta = roundTo(r.our_price_usd - r.base_our_price_usd, 2);
        if (Math.abs(delta) >= 0.005) {
          changedCount++;
          simLiftSum = roundTo(simLiftSum + delta, 2);
        }
      }
    }

    return {
      totalSkus: evaluated.length,
      belowMapCount: belowMapCount,
      marginSqueezeCount: marginSqueezeCount,
      aboveRivalCount: aboveRivalCount,
      stockWatchCount: stockWatchCount,
      avgMarginPct: marginN ? roundTo(marginSum / marginN, 1) : NaN,
      avgGapPct: gapN ? roundTo(gapSum / gapN, 1) : NaN,
      changedCount: changedCount,
      simUnitLiftUsd: roundTo(simLiftSum, 2),
      marginFloorPct: floor
    };
  }

  function snapBelowMapToFloor(rows, marginFloorPct) {
    return rows.map(function (r) {
      var cur = evaluateRow(r, marginFloorPct);
      if (cur.below_map_bool && Number.isFinite(cur.map_price_usd)) {
        return evaluateRow(
          Object.assign({}, cur, { our_price_usd: cur.map_price_usd }),
          marginFloorPct
        );
      }
      return cur;
    });
  }

  function liftMarginToFloor(rows, marginFloorPct) {
    var floor = Number.isFinite(marginFloorPct) ? marginFloorPct : 30;
    var safeFloor = Math.min(Math.max(floor, 1), 95);
    return rows.map(function (r) {
      var cur = evaluateRow(r, safeFloor);
      if (cur.margin_squeeze && Number.isFinite(cur.unit_cost_usd) && cur.unit_cost_usd > 0) {
        var target = Math.ceil((cur.unit_cost_usd / (1 - safeFloor / 100)) * 100 - 1e-9) / 100;
        if (Number.isFinite(cur.map_price_usd) && target < cur.map_price_usd) {
          target = cur.map_price_usd;
        }
        return evaluateRow(
          Object.assign({}, cur, { our_price_usd: target }),
          safeFloor
        );
      }
      return cur;
    });
  }

  function resetSimulatedPrices(rows, marginFloorPct) {
    return rows.map(function (r) {
      return evaluateRow(
        Object.assign({}, r, { our_price_usd: r.base_our_price_usd }),
        marginFloorPct
      );
    });
  }

  function filterRows(rows, view, query) {
    var q = String(query || '').trim().toLowerCase();
    return rows.filter(function (r) {
      if (view === 'below_map' && !r.below_map_bool) return false;
      if (view === 'margin_squeeze' && !r.margin_squeeze) return false;
      if (view === 'above_rival' && !r.above_rival) return false;
      if (view === 'stock_watch' && r.stock_status === 'in_stock') return false;
      if (q) {
        var haystack = [r.sku, r.product_name, r.category, r.brand, r.competitor]
          .join(' ')
          .toLowerCase();
        if (haystack.indexOf(q) === -1) return false;
      }
      return true;
    });
  }

  function computeRoi(params) {
    var skusPerMonth = Math.max(0, parseNumber(params.skusPerMonth) || 0);
    var minsPerCheck = Math.max(0, parseNumber(params.minsPerCheck) || 0);
    var hourlyRate = Math.max(0, parseNumber(params.hourlyRate) || 0);
    var packPrice = Math.max(1, parseNumber(params.packPrice) || 59);
    var saasMonthly = Math.max(0, parseNumber(params.saasMonthly) || 99);

    var hoursPerMonth = roundTo((skusPerMonth * minsPerCheck) / 60, 1);
    var monthlyLaborValue = roundTo(hoursPerMonth * hourlyRate, 2);
    var paybackMonths = monthlyLaborValue > 0 ? roundTo(packPrice / monthlyLaborValue, 2) : NaN;
    var paybackDays = monthlyLaborValue > 0 ? Math.max(1, Math.round((packPrice / monthlyLaborValue) * 30)) : NaN;
    var firstYearLaborNet = roundTo(monthlyLaborValue * 12 - packPrice, 2);
    var firstYearVsSaas = roundTo(saasMonthly * 12 - packPrice, 2);

    return {
      hoursPerMonth: hoursPerMonth,
      monthlyLaborValue: monthlyLaborValue,
      paybackMonths: paybackMonths,
      paybackDays: paybackDays,
      firstYearLaborNet: firstYearLaborNet,
      firstYearVsSaas: firstYearVsSaas
    };
  }

  function csvEscape(val) {
    if (val === null || val === undefined) return '';
    var s = String(val);
    if (s.indexOf(',') !== -1 || s.indexOf('"') !== -1 || s.indexOf('\n') !== -1) {
      return '"' + s.replace(/"/g, '""') + '"';
    }
    return s;
  }

  function fmtNum(n, decimals) {
    return Number.isFinite(n) ? n.toFixed(decimals) : '';
  }

  function toCsv(rows) {
    var lines = [CANONICAL_COLUMNS.join(',')];
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i];
      var vals = [
        r.sku,
        r.product_name,
        r.category,
        r.brand,
        r.competitor,
        fmtNum(r.competitor_price_usd, 2),
        fmtNum(r.our_price_usd, 2),
        fmtNum(r.unit_cost_usd, 2),
        fmtNum(r.gross_margin_usd, 2),
        fmtNum(r.margin_pct, 1),
        fmtNum(r.price_gap_usd, 2),
        fmtNum(r.gap_pct, 1),
        fmtNum(r.map_price_usd, 2),
        r.below_map,
        r.stock_status,
        r.captured_at
      ];
      lines.push(vals.map(csvEscape).join(','));
    }
    return lines.join('\n') + '\n';
  }

  function toMarkdownBrief(rows, summary) {
    var s = summary || summarizeCatalog(rows, 30);
    var flagged = rows.filter(function (r) {
      return r.below_map_bool || r.margin_squeeze;
    });
    var lines = [
      '# SKU Pricing, Margin & MAP Audit Brief',
      '',
      '- Catalog audited: ' + s.totalSkus + ' SKUs',
      '- Below MAP floor: ' + s.belowMapCount + ' SKUs',
      '- Margin squeeze (<' + s.marginFloorPct + '%): ' + s.marginSqueezeCount + ' SKUs',
      '- Above rival by 5%+: ' + s.aboveRivalCount + ' SKUs',
      '- Low or out of stock: ' + s.stockWatchCount + ' SKUs',
      '- Average gross margin: ' + (Number.isFinite(s.avgMarginPct) ? s.avgMarginPct.toFixed(1) + '%' : 'n/a'),
      '- Average gap vs rival: ' + (Number.isFinite(s.avgGapPct) ? s.avgGapPct.toFixed(1) + '%' : 'n/a'),
      '',
      '## Priority SKU Exceptions',
      '',
      '| SKU | Product | Our $ | Rival $ | Gap % | Margin % | MAP $ | Below MAP | Action |',
      '| --- | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |'
    ];
    if (!flagged.length) {
      lines.push('| None | No MAP or margin-floor exceptions in current catalog | - | - | - | - | - | no | Hold |');
    } else {
      for (var i = 0; i < flagged.length; i++) {
        var r = flagged[i];
        lines.push(
          '| ' + r.sku +
          ' | ' + r.product_name.replace(/\|/g, '/') +
          ' | ' + (Number.isFinite(r.our_price_usd) ? '$' + r.our_price_usd.toFixed(2) : '-') +
          ' | ' + (Number.isFinite(r.competitor_price_usd) ? '$' + r.competitor_price_usd.toFixed(2) : '-') +
          ' | ' + (Number.isFinite(r.gap_pct) ? r.gap_pct.toFixed(1) + '%' : '-') +
          ' | ' + (Number.isFinite(r.margin_pct) ? r.margin_pct.toFixed(1) + '%' : '-') +
          ' | ' + (Number.isFinite(r.map_price_usd) ? '$' + r.map_price_usd.toFixed(2) : '-') +
          ' | ' + r.below_map +
          ' | ' + r.action + ' |'
        );
      }
    }
    lines.push('');
    lines.push('Generated with the free SKU Pricing & MAP Audit Workbench (https://benthepythondev00.github.io/tools/ecom-catalog-pricing-pack/).');
    return lines.join('\n') + '\n';
  }

  return {
    CANONICAL_COLUMNS: CANONICAL_COLUMNS,
    parseDelimitedText: parseDelimitedText,
    parseCatalogCsv: parseCatalogCsv,
    evaluateRow: evaluateRow,
    summarizeCatalog: summarizeCatalog,
    snapBelowMapToFloor: snapBelowMapToFloor,
    liftMarginToFloor: liftMarginToFloor,
    resetSimulatedPrices: resetSimulatedPrices,
    filterRows: filterRows,
    computeRoi: computeRoi,
    toCsv: toCsv,
    toMarkdownBrief: toMarkdownBrief
  };
});
