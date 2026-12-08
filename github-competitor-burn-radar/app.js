(function () {
  'use strict';

  const ATTR_KEYS = ['gclid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];
  const SESSION_KEY = 'X-IE-Session';
  const ATTR_STORAGE_KEY = 'ie_attribution_v1';

  window.dataLayer = window.dataLayer || [];
  window.__ieEvents = window.__ieEvents || [];

  function readCookie(name) {
    try {
      const m = document.cookie.match(new RegExp('(?:^|; )' + name.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + '=([^;]*)'));
      return m ? decodeURIComponent(m[1]) : null;
    } catch (_) {
      return null;
    }
  }

  function writeCookie(name, value) {
    try {
      document.cookie = name + '=' + encodeURIComponent(value) + '; path=/; max-age=2592000; SameSite=Lax';
    } catch (_) {
      // Cookies may be blocked; URL-query + sessionStorage fallback handles persistence.
    }
  }

  function getOrCreateSessionId() {
    const params = new URLSearchParams(window.location.search);
    const fromQuery = params.get('ie_session');
    let sid = fromQuery || readCookie(SESSION_KEY);
    try {
      if (!sid) sid = window.sessionStorage.getItem(SESSION_KEY);
    } catch (_) {}
    if (!sid) {
      sid = 'ies_' + Math.random().toString(36).slice(2, 10) + Date.now().toString(36);
    }
    writeCookie(SESSION_KEY, sid);
    try {
      window.sessionStorage.setItem(SESSION_KEY, sid);
    } catch (_) {}
    return sid;
  }

  function captureAttribution() {
    const params = new URLSearchParams(window.location.search);
    let saved = {};
    try {
      const raw = window.sessionStorage.getItem(ATTR_STORAGE_KEY) || readCookie(ATTR_STORAGE_KEY);
      if (raw) saved = JSON.parse(raw);
    } catch (_) {}

    const merged = Object.assign({}, saved);
    ATTR_KEYS.forEach(function (k) {
      const v = params.get(k);
      if (v) merged[k] = v;
    });

    const serialized = JSON.stringify(merged);
    writeCookie(ATTR_STORAGE_KEY, serialized);
    try {
      window.sessionStorage.setItem(ATTR_STORAGE_KEY, serialized);
    } catch (_) {}
    return merged;
  }

  const sessionId = getOrCreateSessionId();
  const attribution = captureAttribution();
  window.__ieSessionId = sessionId;
  window.__ieAttribution = attribution;

  function emitEvent(eventName, extra) {
    const payload = Object.assign(
      {
        event: eventName,
        'X-IE-Session': sessionId,
        ie_session: sessionId,
        timestamp: new Date().toISOString(),
      },
      attribution,
      extra || {}
    );
    window.dataLayer.push(payload);
    window.__ieEvents.push(payload);
  }

  function decorateOutboundLinks() {
    const links = document.querySelectorAll('a.outbound-cta');
    links.forEach(function (a) {
      try {
        const u = new URL(a.href);
        ATTR_KEYS.forEach(function (k) {
          if (attribution[k]) u.searchParams.set(k, attribution[k]);
        });
        u.searchParams.set('ie_session', sessionId);
        a.href = u.toString();
      } catch (_) {}

      a.addEventListener('click', function () {
        emitEvent('checkout_start', {
          cta: a.getAttribute('data-cta') || 'outbound',
          destination: a.href,
        });
      });
    });
  }

  // Theme toggle
  function initThemeToggle() {
    const btn = document.getElementById('theme-toggle');
    if (!btn) return;
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    let current = document.documentElement.getAttribute('data-theme') || (prefersDark ? 'dark' : 'light');

    function syncLabel() {
      btn.textContent = current === 'dark' ? 'Light' : 'Dark';
      btn.setAttribute('aria-pressed', current === 'dark' ? 'true' : 'false');
    }

    syncLabel();
    btn.addEventListener('click', function () {
      current = current === 'dark' ? 'light' : 'dark';
      document.documentElement.setAttribute('data-theme', current);
      syncLabel();
    });
  }

  // Interactive Live Sample Inspector
  let sampleData = null;
  let activeFilter = 'all';
  let activeView = 'cards';
  let interactionSeq = 0;

  function signalLabel(type) {
    const map = {
      support_escalation: 'Support escalation',
      broken_integration: 'Broken integration',
      pricing_complaint: 'Pricing complaint',
      competitor_burn: 'Competitor burn',
      migration_request: 'Migration request',
    };
    return map[type] || type;
  }

  function tagClass(score) {
    if (score >= 8) return 'tag tag-high';
    if (score >= 7) return 'tag tag-mid';
    return 'tag tag-warn';
  }

  function renderSample() {
    const listEl = document.getElementById('lead-list');
    const jsonView = document.getElementById('json-view');
    const jsonCode = document.getElementById('json-code');
    const statusEl = document.getElementById('inspector-status');
    if (!sampleData || !listEl || !jsonView || !jsonCode || !statusEl) return;

    const allLeads = sampleData.items.filter(function (row) {
      return row.rowType === 'lead';
    });
    const filtered = activeFilter === 'all'
      ? allLeads
      : allLeads.filter(function (row) { return row.signalType === activeFilter; });

    interactionSeq += 1;
    statusEl.setAttribute('data-seq', String(interactionSeq));
    statusEl.textContent =
      'Showing ' + filtered.length + ' of ' + allLeads.length +
      ' qualified leads from run ' + sampleData.runId +
      ' (' + sampleData.metrics.filteredNoise + ' noise items dropped at $0).';

    if (activeView === 'json') {
      listEl.hidden = true;
      jsonView.hidden = false;
      jsonCode.textContent = JSON.stringify(filtered, null, 2);
      return;
    }

    jsonView.hidden = true;
    listEl.hidden = false;
    listEl.innerHTML = '';

    filtered.forEach(function (lead) {
      const card = document.createElement('article');
      card.className = 'lead-item';

      const top = document.createElement('div');
      top.className = 'lead-top';
      const meta = document.createElement('span');
      meta.textContent = lead.repository + ' #' + lead.number + ' (' + lead.source + ')';
      const badge = document.createElement('span');
      badge.className = tagClass(lead.urgencyScore);
      badge.textContent = signalLabel(lead.signalType) + ' ' + lead.urgencyScore + '/10';
      top.appendChild(meta);
      top.appendChild(badge);

      const h3 = document.createElement('h3');
      h3.className = 'lead-title';
      const link = document.createElement('a');
      link.href = lead.url;
      link.target = '_blank';
      link.rel = 'noopener noreferrer';
      link.textContent = lead.title;
      h3.appendChild(link);

      const quote = document.createElement('blockquote');
      quote.className = 'lead-quote';
      quote.textContent = lead.evidenceQuote;

      const ul = document.createElement('ul');
      ul.className = 'lead-pains';
      (lead.painPoints || []).slice(0, 3).forEach(function (p) {
        const li = document.createElement('li');
        li.textContent = p;
        ul.appendChild(li);
      });

      const foot = document.createElement('div');
      foot.className = 'lead-footer';
      if (lead.authorCompany || lead.publicBusinessDomain) {
        const org = document.createElement('span');
        org.className = 'lead-org';
        const parts = [];
        if (lead.authorCompany) parts.push(lead.authorCompany);
        if (lead.publicBusinessDomain) parts.push(lead.publicBusinessDomain);
        org.textContent = 'Public org: ' + parts.join(' / ');
        foot.appendChild(org);
      } else {
        const orgNone = document.createElement('span');
        orgNone.textContent = 'Public org: not disclosed';
        foot.appendChild(orgNone);
      }
      if (lead.mentionedCompetitors && lead.mentionedCompetitors.length > 0) {
        const comp = document.createElement('span');
        comp.textContent = 'Mentioned: ' + lead.mentionedCompetitors.join(', ');
        foot.appendChild(comp);
      }

      card.appendChild(top);
      card.appendChild(h3);
      card.appendChild(quote);
      card.appendChild(ul);
      card.appendChild(foot);
      listEl.appendChild(card);
    });
  }

  function initInspector() {
    document.querySelectorAll('.filter-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeFilter = btn.getAttribute('data-filter') || 'all';
        document.querySelectorAll('.filter-btn').forEach(function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        renderSample();
      });
    });

    document.querySelectorAll('.view-btn').forEach(function (btn) {
      btn.addEventListener('click', function () {
        activeView = btn.getAttribute('data-view') || 'cards';
        document.querySelectorAll('.view-btn').forEach(function (b) {
          b.classList.toggle('is-active', b === btn);
        });
        renderSample();
      });
    });

    const copyBtn = document.getElementById('copy-json-btn');
    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        if (!sampleData) return;
        const payload = JSON.stringify(sampleData.items, null, 2);
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(payload).catch(function () {});
        }
        copyBtn.textContent = 'Copied JSON';
        setTimeout(function () {
          copyBtn.textContent = 'Copy JSON';
        }, 1600);
      });
    }

    fetch('./sample-output.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        sampleData = data;
        renderSample();
      })
      .catch(function () {
        const statusEl = document.getElementById('inspector-status');
        if (statusEl) statusEl.textContent = 'Could not load sample-output.json.';
      });
  }

  // Monthly PPE Cost Calculator
  function initCalculator() {
    const runsInput = document.getElementById('runs-input');
    const leadsInput = document.getElementById('leads-input');
    const runsOut = document.getElementById('runs-output');
    const leadsOut = document.getElementById('leads-output');
    const totalOut = document.getElementById('ppe-total');
    const breakdownOut = document.getElementById('ppe-breakdown');
    const syftenOut = document.getElementById('save-syften');
    const octolensOut = document.getElementById('save-octolens');
    if (!runsInput || !leadsInput || !totalOut) return;

    function update() {
      const runs = Number(runsInput.value) || 20;
      const leads = Number(leadsInput.value) || 100;
      const startCost = runs * 0.01;
      const leadCost = leads * 0.008;
      const total = startCost + leadCost;

      runsOut.textContent = runs + ' runs';
      leadsOut.textContent = leads + ' leads';
      totalOut.textContent = '$' + total.toFixed(2);
      breakdownOut.textContent =
        runs + ' runs x $0.01 ($' + startCost.toFixed(2) + ') + ' +
        leads + ' leads x $0.008 ($' + leadCost.toFixed(2) + '). Filtered noise: $0.00.';

      const saveSyften = 29.95 - total;
      const pctSyften = (saveSyften / 29.95) * 100;
      syftenOut.textContent = saveSyften >= 0
        ? 'save $' + saveSyften.toFixed(2) + '/mo (' + pctSyften.toFixed(1) + '%)'
        : '+$' + Math.abs(saveSyften).toFixed(2) + '/mo';

      const saveOctolens = 159.0 - total;
      const pctOctolens = (saveOctolens / 159.0) * 100;
      octolensOut.textContent = saveOctolens >= 0
        ? 'save $' + saveOctolens.toFixed(2) + '/mo (' + pctOctolens.toFixed(1) + '%)'
        : '+$' + Math.abs(saveOctolens).toFixed(2) + '/mo';
    }

    runsInput.addEventListener('input', update);
    leadsInput.addEventListener('input', update);
    runsInput.addEventListener('click', update);
    leadsInput.addEventListener('click', update);
    update();
  }

  function initPricingTelemetry() {
    const costSection = document.getElementById('cost-model');
    if (!costSection) return;
    let fired = false;
    function markViewed() {
      if (fired) return;
      fired = true;
      emitEvent('pricing_view', { section: 'cost-model' });
    }
    if ('IntersectionObserver' in window) {
      const obs = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (entry.isIntersecting) {
            markViewed();
            obs.disconnect();
          }
        });
      }, { threshold: 0.15 });
      obs.observe(costSection);
    } else {
      markViewed();
    }
  }

  document.addEventListener('DOMContentLoaded', function () {
    emitEvent('page_view', { page: 'github-competitor-burn-radar' });
    decorateOutboundLinks();
    initThemeToggle();
    initInspector();
    initCalculator();
    initPricingTelemetry();
  });
})();
