/* global api, Plotly, marked */

const state = {
  user: null,
  colors: null,
  queryMap: null,
  customers: [],
  filters: {},
  page: 'report',
  pollTimer: null,
  entities: [],
  selectedEntityId: null,
};

const $ = (sel, root = document) => root.querySelector(sel);
const $$ = (sel, root = document) => [...root.querySelectorAll(sel)];

function applyTheme(colors = {}) {
  const root = document.documentElement;
  if (colors.primary) root.style.setProperty('--primary', colors.primary);
  if (colors.secondary) root.style.setProperty('--secondary', colors.secondary);
  if (colors.background) root.style.setProperty('--bg', colors.background);
  if (colors.text) root.style.setProperty('--ink', colors.text);
  if (colors.muted_text) root.style.setProperty('--muted', colors.muted_text);
  if (colors.border) root.style.setProperty('--line', colors.border);
}

function toast(message, ms = 3200) {
  const el = document.createElement('div');
  el.className = 'toast';
  el.textContent = message;
  document.body.appendChild(el);
  setTimeout(() => el.remove(), ms);
}

function show(view) {
  $('#login-view').classList.toggle('hidden', view !== 'login');
  $('#app-view').classList.toggle('hidden', view !== 'app');
}

function md(text) {
  if (!text) return '';
  if (window.marked) return marked.parse(text);
  return `<pre>${escapeHtml(text)}</pre>`;
}

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>'"]/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', "'": '&#39;', '"': '&quot;' }[c]
  ));
}

function renderKpis(target, kpis = {}) {
  target.innerHTML = `
    <div class="kpi"><span>Total Entries</span><strong>${kpis.total_entries ?? 0}</strong></div>
    <div class="kpi"><span>Unique Hosts</span><strong>${kpis.unique_hosts ?? 0}</strong></div>
    <div class="kpi"><span>Avg Level</span><strong>${kpis.avg_level ?? 0}</strong></div>
    <div class="kpi"><span>Max Level</span><strong>${kpis.max_level ?? 0}</strong></div>
    <div class="kpi"><span>Top Alert</span><strong style="font-size:1rem">${escapeHtml(kpis.top_alert || 'N/A')}</strong></div>
  `;
}

function renderTable(table) {
  const cols = table.columns || [];
  const rows = table.rows || [];
  return `<div class="table-card"><table><thead><tr>${cols.map((c) => `<th>${escapeHtml(c)}</th>`).join('')}</tr></thead>
    <tbody>${rows.map((r) => `<tr>${cols.map((c) => `<td>${escapeHtml(r[c])}</td>`).join('')}</tr>`).join('') || `<tr><td colspan="${cols.length}">No rows</td></tr>`}</tbody></table></div>`;
}

/* ---------- Auth / bootstrap ---------- */
async function bootstrap() {
  try {
    const me = await api('/api/auth/me');
    if (me.authenticated) {
      state.user = me.user;
      state.colors = me.colors;
      applyTheme(me.colors);
      show('app');
      await loadCatalog();
      bindSidebar();
      setPage('report');
      return;
    }
  } catch (_) { /* ignore */ }
  show('login');
  showPlatformPicker();
}

function showPlatformPicker() {
  $('#platform-picker').classList.remove('hidden');
  $('#login-form').classList.add('hidden');
}

function showLoginForm(brand) {
  $('#platform-picker').classList.add('hidden');
  $('#login-form').classList.remove('hidden');
  $('#login-form').dataset.brand = brand;
  const logo = $('#login-logo');
  if (brand === 'xiotz') {
    logo.src = '/branding/xIoTz/xIoTz_header_login.svg';
    logo.classList.remove('hidden');
  } else {
    logo.src = '/branding/UniShield/UniShield_Login_Logo.png';
    logo.classList.remove('hidden');
  }
  $('#login-error').textContent = '';
}

async function loadCatalog() {
  const [customers, queries] = await Promise.all([
    api('/api/catalog/customers'),
    api('/api/catalog/queries'),
  ]);
  state.customers = customers.customers;
  state.queryMap = queries.query_map;
  const custSel = $('#customer-select');
  custSel.innerHTML = state.customers.map((c) => `<option value="${c.id}">${escapeHtml(c.name)}</option>`).join('');
  if (state.user?.customer_id) custSel.value = state.user.customer_id;
  onCustomerChange();
  fillMainCategories();
  $('#username-label').textContent = state.user?.username || 'User';
}

function onCustomerChange() {
  const id = $('#customer-select').value;
  const customer = state.customers.find((c) => c.id === id);
  if (!customer) return;
  $('#customer-address').value = customer.address || '';
}

function fillMainCategories() {
  const mains = Object.keys(state.queryMap || {});
  const sel = $('#main-category');
  sel.innerHTML = mains.map((m) => `<option value="${escapeHtml(m)}">${escapeHtml(m)}</option>`).join('');
  fillFeatures();
}

function fillFeatures() {
  const main = $('#main-category').value;
  const features = Object.keys((state.queryMap || {})[main] || {});
  const sel = $('#sub-category');
  sel.innerHTML = features.map((f) => `<option value="${escapeHtml(f)}">${escapeHtml(f)}</option>`).join('');
  fillQueries();
}

function fillQueries() {
  const main = $('#main-category').value;
  const sub = $('#sub-category').value;
  const list = ((state.queryMap || {})[main] || {})[sub] || [];
  const box = $('#query-list');
  box.innerHTML = list.map((q, i) => `
    <label class="chip"><input type="checkbox" data-q="${escapeHtml(q.name)}" ${i < 2 ? 'checked' : ''}> ${escapeHtml(q.name)}</label>
  `).join('') || '<span class="hint">No queries</span>';
  fillFields();
}

function selectedQueries() {
  return $$('#query-list input:checked').map((el) => el.dataset.q);
}

function fillFields() {
  const main = $('#main-category').value;
  const sub = $('#sub-category').value;
  const list = ((state.queryMap || {})[main] || {})[sub] || [];
  const names = new Set(selectedQueries());
  const fields = [];
  list.filter((q) => names.has(q.name)).forEach((q) => {
    (q.fields || []).forEach((f) => { if (!fields.includes(f)) fields.push(f); });
  });
  const box = $('#field-list');
  box.innerHTML = fields.map((f) => `
    <label class="chip"><input type="checkbox" data-f="${escapeHtml(f)}" checked> ${escapeHtml(f)}</label>
  `).join('') || '<span class="hint">Select queries first</span>';
  const viz = $('#viz-list');
  viz.innerHTML = fields.slice(0, 8).map((f, i) => `
    <label class="chip"><input type="checkbox" data-v="${escapeHtml(f)}" ${i < 4 ? 'checked' : ''}> ${escapeHtml(f)}</label>
  `).join('');
}

function selectedFields(attr = 'f') {
  return $$(`#${attr === 'f' ? 'field-list' : 'viz-list'} input:checked`).map((el) => el.dataset[attr]);
}

function timeModePayload() {
  const mode = $('input[name="time-mode"]:checked')?.value || 'quick';
  if (mode === 'custom') {
    const start = $('#custom-start').value;
    const end = $('#custom-end').value;
    return {
      custom_start: start ? new Date(start).toISOString().slice(0, 19) : null,
      custom_end: end ? new Date(end).toISOString().slice(0, 19) : null,
      report_duration_text: 'Custom Range',
      days: 7,
    };
  }
  const days = Number($('#quick-days').value || 7);
  return {
    days,
    report_duration_text: `Last ${days} Day(s)`,
    custom_start: null,
    custom_end: null,
  };
}

function bindSidebar() {
  $('#customer-select').onchange = onCustomerChange;
  $('#main-category').onchange = fillFeatures;
  $('#sub-category').onchange = fillQueries;
  $('#query-list').onchange = fillFields;
  $$('input[name="time-mode"]').forEach((el) => {
    el.onchange = () => {
      const custom = el.value === 'custom';
      $('#quick-wrap').classList.toggle('hidden', custom);
      $('#custom-wrap').classList.toggle('hidden', !custom);
    };
  });
  $('#load-agents-btn').onclick = loadAgents;
  $('#generate-btn').onclick = startGenerate;
  $('#signout-btn').onclick = async () => {
    await api('/api/auth/logout', { method: 'POST', body: {} });
    location.reload();
  };
}

async function loadAgents() {
  const btn = $('#load-agents-btn');
  btn.disabled = true;
  try {
    const time = timeModePayload();
    const data = await api('/api/filters/agents', {
      method: 'POST',
      body: {
        main_category: $('#main-category').value,
        sub_category: $('#sub-category').value,
        selected_query_names: selectedQueries(),
        ...time,
      },
    });
    state.filters = data.filters || {};
    const wrap = $('#agent-filters');
    wrap.innerHTML = Object.entries(state.filters).map(([key, info]) => `
      <div class="field">
        <label>${escapeHtml(key)}</label>
        <select multiple size="5" data-key="${escapeHtml(key)}" data-working="${escapeHtml(info.working_field || key)}">
          ${(info.values || []).map((v) => `<option value="${escapeHtml(v)}">${escapeHtml(v)}</option>`).join('')}
        </select>
      </div>
    `).join('') || '<p class="hint">No agent filters found.</p>';
    toast('Agent filters loaded');
  } catch (err) {
    toast(err.message);
  } finally {
    btn.disabled = false;
  }
}

function collectKeyFilters() {
  const selected_key_values_map = {};
  const key_field_map = {};
  $$('#agent-filters select').forEach((sel) => {
    const key = sel.dataset.key;
    const working = sel.dataset.working;
    const values = [...sel.selectedOptions].map((o) => o.value);
    if (values.length) {
      selected_key_values_map[key] = values;
      key_field_map[key] = working;
    }
  });
  return { selected_key_values_map, key_field_map };
}

async function startGenerate() {
  const queries = selectedQueries();
  const fields = selectedFields('f');
  if (!queries.length || !fields.length) {
    toast('Select at least one query and field');
    return;
  }
  const time = timeModePayload();
  const filters = collectKeyFilters();
  const progress = $('#progress-wrap');
  progress.classList.remove('hidden');
  $('#generate-btn').disabled = true;
  try {
    const { job_id } = await api('/api/jobs/generate', {
      method: 'POST',
      body: {
        customer_id: $('#customer-select').value,
        main_category: $('#main-category').value,
        sub_category: $('#sub-category').value,
        selected_query_names: queries,
        selected_fields: fields,
        fields_to_visualize: selectedFields('v'),
        custom_instructions: $('#custom-instructions').value,
        customer_address: $('#customer-address').value,
        run_ml: true,
        ...time,
        ...filters,
      },
    });
    pollJob(job_id);
  } catch (err) {
    toast(err.message);
    $('#generate-btn').disabled = false;
    progress.classList.add('hidden');
  }
}

function pollJob(jobId) {
  clearInterval(state.pollTimer);
  state.pollTimer = setInterval(async () => {
    try {
      const job = await api(`/api/jobs/${jobId}`);
      $('#progress-bar').style.width = `${job.progress || 0}%`;
      $('#progress-msg').textContent = job.message || job.status;
      if (job.status === 'completed') {
        clearInterval(state.pollTimer);
        $('#generate-btn').disabled = false;
        toast('Analysis complete');
        refreshCurrentPage();
      } else if (job.status === 'failed') {
        clearInterval(state.pollTimer);
        $('#generate-btn').disabled = false;
        const logs = (job.result && job.result.logs) ? `\n${job.result.logs.slice(-3).join('\n')}` : '';
        toast((job.error || 'Generation failed') + logs, 6000);
      }
    } catch (err) {
      clearInterval(state.pollTimer);
      $('#generate-btn').disabled = false;
      toast(err.message);
    }
  }, 1500);
}

/* ---------- Pages ---------- */
function setPage(page) {
  state.page = page;
  $$('.nav-tabs button').forEach((btn) => btn.classList.toggle('active', btn.dataset.page === page));
  $$('.page').forEach((el) => el.classList.toggle('hidden', el.id !== `page-${page}`));
  refreshCurrentPage();
}

function refreshCurrentPage() {
  const map = {
    report: loadReport,
    charts: loadCharts,
    risk: loadRisk,
    forensic: loadForensic,
    entities: loadEntitiesPage,
    ml: loadMl,
  };
  map[state.page]?.();
}

async function loadReport() {
  const root = $('#page-report');
  try {
    const data = await api('/api/report/current');
    root.innerHTML = `<div class="panel"><div class="kpi-grid" id="report-kpis"></div><div id="report-body"></div></div>`;
    if (!data.ready) {
      $('#report-body').innerHTML = `<div class="empty">Generate an AI summary from the sidebar to view the Cyber Intelligence Report.</div>`;
      return;
    }
    renderKpis($('#report-kpis'), data.kpis);
    const report = data.report;
    let html = `<div class="markdown-body">${md(report.executive_summary || '')}</div>`;
    (report.sections || []).forEach((section) => {
      html += `<div class="section-block"><h3>${escapeHtml(section.title)}</h3>`;
      (section.tables || []).forEach((t) => {
        html += `<h4>${escapeHtml(t.title)}</h4>${renderTable(t.table || t)}`;
      });
      html += `<div class="markdown-body">${md(section.analysis || '')}</div></div>`;
    });
    $('#report-body').innerHTML = html;
  } catch (err) {
    root.innerHTML = `<div class="panel empty">${escapeHtml(err.message)}</div>`;
  }
}

async function loadCharts() {
  const root = $('#page-charts');
  try {
    const data = await api('/api/charts/data');
    if (!data.ready) {
      root.innerHTML = `<div class="panel empty">Run a generate job to populate infographics.</div>`;
      return;
    }
    root.innerHTML = `<div class="panel">
      <div class="kpi-grid" id="chart-kpis"></div>
      <div style="display:flex;gap:8px;margin-bottom:12px">
        <button id="pdf-charts-btn" type="button">Generate Charts Summary PDF</button>
      </div>
      <div class="chart-grid" id="chart-grid"></div>
    </div>`;
    renderKpis($('#chart-kpis'), data.kpis);
    $('#pdf-charts-btn').onclick = () => startPdf('charts');
    const grid = $('#chart-grid');
    (data.charts || []).forEach((chart, idx) => {
      const box = document.createElement('div');
      box.className = 'chart-box';
      box.id = `chart-${idx}`;
      grid.appendChild(box);
      if (window.Plotly) {
        Plotly.newPlot(box, [{
          type: idx % 2 ? 'pie' : 'bar',
          x: idx % 2 ? undefined : chart.labels,
          y: idx % 2 ? undefined : chart.values,
          labels: idx % 2 ? chart.labels : undefined,
          values: idx % 2 ? chart.values : undefined,
          hole: idx % 2 ? 0.35 : undefined,
        }], {
          title: chart.title,
          margin: { t: 40, r: 20, b: 60, l: 40 },
          paper_bgcolor: 'transparent',
          plot_bgcolor: 'transparent',
        }, { responsive: true, displayModeBar: false });
      } else {
        box.textContent = `${chart.title}: ${chart.labels.join(', ')}`;
      }
    });
  } catch (err) {
    root.innerHTML = `<div class="panel empty">${escapeHtml(err.message)}</div>`;
  }
}

async function loadRisk() {
  const root = $('#page-risk');
  try {
    const data = await api('/api/risk/current');
    if (!data.ready) {
      root.innerHTML = `<div class="panel empty">Generate a report to view risk predictions.</div>`;
      return;
    }
    const hosts = Object.entries(data.host_synopsis || {});
    root.innerHTML = `<div class="panel">
      <div class="kpi-grid" id="risk-kpis"></div>
      <div class="kpi" style="margin-bottom:16px"><span>Cyber Risk Index</span>
        <strong>${data.risk_index}/100 (${escapeHtml(data.risk_rating)})</strong></div>
      <h3>Host Synopsis</h3>
      <div class="table-card"><table><thead><tr><th>Host</th><th>Risk</th><th>Findings</th><th>Recommendation</th></tr></thead>
      <tbody>${hosts.map(([host, info]) => `<tr>
        <td>${escapeHtml(host)}</td><td>${escapeHtml(info.risk_score)}</td>
        <td>${escapeHtml(info.key_findings)}</td><td>${escapeHtml(info.recommendation)}</td>
      </tr>`).join('') || '<tr><td colspan="4">No synopsis</td></tr>'}</tbody></table></div>
      <h3>Predictive Analysis</h3>
      <div class="markdown-body">${md(data.prediction_summary || '')}</div>
    </div>`;
    renderKpis($('#risk-kpis'), data.kpis);
  } catch (err) {
    root.innerHTML = `<div class="panel empty">${escapeHtml(err.message)}</div>`;
  }
}

async function loadForensic() {
  const root = $('#page-forensic');
  try {
    const data = await api('/api/forensic/status');
    root.innerHTML = `<div class="panel">
      <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:12px">
        <a href="/api/forensic/download/evidence"><button type="button" ${data.ready ? '' : 'disabled'}>Download Evidence JSON</button></a>
        <a href="/api/forensic/download/synopsis"><button type="button" class="ghost" ${data.ready ? '' : 'disabled'}>Download Synopsis JSON</button></a>
        <button type="button" id="pdf-report-btn" ${data.ready ? '' : 'disabled'}>Generate Intelligence PDF</button>
        <button type="button" class="ghost" id="clear-chat-btn">Clear Chat</button>
      </div>
      <h3>Forensic Chat Assistant</h3>
      <div class="suggest" id="suggest-q"></div>
      <div class="chat-box" id="chat-box"></div>
      <form class="chat-form" id="chat-form">
        <input id="chat-input" placeholder="Ask about the evidence…" ${data.ready ? '' : 'disabled'} />
        <button type="submit" ${data.ready ? '' : 'disabled'}>Send</button>
      </form>
      ${data.ready ? '' : '<p class="hint">Generate a report first to activate forensic chat and downloads.</p>'}
    </div>`;
    $('#pdf-report-btn').onclick = () => startPdf('report');
    $('#clear-chat-btn').onclick = async () => {
      await api('/api/forensic/clear', { method: 'POST', body: {} });
      loadForensic();
    };
    renderChat(data.messages || [], data.suggested_questions || []);
    $('#chat-form').onsubmit = async (e) => {
      e.preventDefault();
      const input = $('#chat-input');
      const message = input.value.trim();
      if (!message) return;
      input.value = '';
      try {
        const res = await api('/api/forensic/chat', { method: 'POST', body: { message } });
        renderChat(res.messages || [], res.suggested_questions || []);
      } catch (err) {
        toast(err.message);
      }
    };
  } catch (err) {
    root.innerHTML = `<div class="panel empty">${escapeHtml(err.message)}</div>`;
  }
}

function renderChat(messages, suggestions) {
  const box = $('#chat-box');
  if (!box) return;
  box.innerHTML = messages.map((m) => `<div class="bubble ${m.role}">${escapeHtml(m.content)}</div>`).join('')
    || '<div class="hint">Ask a question about the retrieved evidence.</div>';
  box.scrollTop = box.scrollHeight;
  const sug = $('#suggest-q');
  if (sug) {
    sug.innerHTML = (suggestions || []).map((q) => `<button type="button" data-q="${escapeHtml(q)}">${escapeHtml(q)}</button>`).join('');
    sug.onclick = (e) => {
      const btn = e.target.closest('button[data-q]');
      if (!btn) return;
      $('#chat-input').value = btn.dataset.q;
    };
  }
}

async function startPdf(kind) {
  try {
    toast('Starting PDF…');
    const { job_id } = await api('/api/pdf/generate', { method: 'POST', body: { kind } });
    const timer = setInterval(async () => {
      const job = await api(`/api/jobs/${job_id}`);
      if (job.status === 'completed') {
        clearInterval(timer);
        window.location.href = `/api/pdf/download/${job_id}`;
      } else if (job.status === 'failed') {
        clearInterval(timer);
        toast(job.error || 'PDF failed');
      }
    }, 1500);
  } catch (err) {
    toast(err.message);
  }
}

async function loadEntitiesPage() {
  const root = $('#page-entities');
  root.innerHTML = `<div class="panel entity-layout">
    <aside>
      <button id="load-entities-btn" type="button">Load live entity map</button>
      <input id="entity-search" placeholder="Search hostname, user, or alias" style="margin-top:10px" disabled />
      <p class="hint" id="entity-status">Load the live map to inspect entity profiles.</p>
      <div class="entity-list" id="entity-list"></div>
    </aside>
    <section id="entity-detail"><div class="empty">Select a profile to see matching category summaries.</div></section>
  </div>`;
  $('#load-entities-btn').onclick = () => loadEntities(true);
  $('#entity-search').oninput = renderEntityList;
}

async function loadEntities(refresh = true) {
  const btn = $('#load-entities-btn');
  const status = $('#entity-status');
  btn.disabled = true;
  status.textContent = 'Resolving aliases…';
  try {
    const data = await api(`/api/entities?refresh=${refresh}`);
    state.entities = data.entities || [];
    $('#entity-search').disabled = false;
    status.textContent = `${data.entity_count || state.entities.length} profiles resolved.`;
    renderEntityList();
  } catch (err) {
    status.textContent = err.message;
  } finally {
    btn.disabled = false;
  }
}

function renderEntityList() {
  const term = ($('#entity-search')?.value || '').trim().toLowerCase();
  const list = $('#entity-list');
  if (!list) return;
  const visible = state.entities.filter((e) => {
    if (!term) return true;
    const blob = [e.label, ...(Object.values(e.aliases || {}).flat()), ...(e.sources || [])].join(' ').toLowerCase();
    return blob.includes(term);
  });
  list.innerHTML = visible.map((e) => `
    <button class="entity-btn ${e.id === state.selectedEntityId ? 'selected' : ''}" data-id="${escapeHtml(e.id)}" type="button">
      <strong>${escapeHtml(e.label)}</strong>
      <small>${escapeHtml((e.sources || []).join(' • '))}</small>
    </button>
  `).join('') || '<p class="hint">No matching entities.</p>';
  list.onclick = (ev) => {
    const btn = ev.target.closest('[data-id]');
    if (!btn) return;
    loadEntityDetail(btn.dataset.id);
  };
}

async function loadEntityDetail(entityId) {
  state.selectedEntityId = entityId;
  renderEntityList();
  const detail = $('#entity-detail');
  detail.innerHTML = '<div class="empty">Loading…</div>';
  try {
    const data = await api(`/api/entities/${encodeURIComponent(entityId)}`);
    const entity = data.entity;
    const aliases = Object.entries(entity.aliases || {}).map(([role, values]) => `
      <div class="kpi"><span>${escapeHtml(role.replaceAll('_', ' '))}</span>
      <div>${(values || []).map((v) => `<span class="chip">${escapeHtml(v)}</span>`).join('')}</div></div>
    `).join('');
    const sections = (data.sections || []).map((section) => `
      <div class="section-block">
        <p class="hint">${escapeHtml(section.category)} / ${escapeHtml(section.subcategory)}</p>
        ${(section.tables || []).map((t) => `<h4>${escapeHtml(t.title)}</h4>${renderTable(t.table || t)}`).join('')}
      </div>
    `).join('') || '<div class="hint">No matching category summaries.</div>';
    detail.innerHTML = `<h2>${escapeHtml(entity.label)}</h2>
      <p class="hint">${escapeHtml(data.scope_note || '')}</p>
      <h3>Resolved aliases</h3><div class="kpi-grid">${aliases}</div>${sections}`;
  } catch (err) {
    detail.innerHTML = `<div class="empty">${escapeHtml(err.message)}</div>`;
  }
}

async function loadMl() {
  const root = $('#page-ml');
  try {
    const data = await api('/api/ml/current');
    if (!data.ready) {
      root.innerHTML = `<div class="panel empty">Generate a report (with ML) to view analytics.</div>`;
      return;
    }
    const entitiesHtml = Object.entries(data.top_entities || {}).map(([label, rows]) => `
      <div class="section-block"><h4>${escapeHtml(label)}</h4>
      <div class="table-card"><table><thead><tr><th>Value</th><th>Count</th></tr></thead>
      <tbody>${rows.map((r) => `<tr><td>${escapeHtml(r.value)}</td><td>${r.count}</td></tr>`).join('')}</tbody></table></div></div>
    `).join('');
    const clusters = Object.entries(data.clusters || {}).map(([label, info]) => `
      <div class="kpi"><span>Cluster ${escapeHtml(label)}</span>
        <strong>${info.count ?? (info.length || 0)}</strong>
        <small class="hint">${escapeHtml((data.cluster_keywords || {})[label] || '')}</small>
      </div>
    `).join('');
    root.innerHTML = `<div class="panel">
      <p class="hint">${data.hit_count || 0} events analyzed</p>
      <h3>Top Detected Entities</h3>${entitiesHtml || '<p class="hint">No entities</p>'}
      <h3>Log Clusters (DBSCAN)</h3><div class="kpi-grid">${clusters || '<p class="hint">No clusters</p>'}</div>
      <h3>Anomalies (Isolation Forest)</h3>
      <p class="hint">${(data.anomalies || []).length} anomalies surfaced (showing sample sources in JSON below)</p>
      <pre style="max-height:320px;overflow:auto;background:#0f172a;color:#e2e8f0;padding:12px;border-radius:12px">${escapeHtml(JSON.stringify((data.anomalies || []).slice(0, 5), null, 2))}</pre>
    </div>`;
  } catch (err) {
    root.innerHTML = `<div class="panel empty">${escapeHtml(err.message)}</div>`;
  }
}

/* ---------- Login wiring ---------- */
function wireLogin() {
  $('#btn-xiotz').onclick = async () => {
    await api('/api/auth/brand', { method: 'POST', body: { brand: 'xiotz' } });
    showLoginForm('xiotz');
  };
  $('#btn-unishield').onclick = async () => {
    await api('/api/auth/brand', { method: 'POST', body: { brand: 'unishield' } });
    showLoginForm('unishield');
  };
  $('#change-platform').onclick = () => showPlatformPicker();
  $('#login-form-el').onsubmit = async (e) => {
    e.preventDefault();
    const brand = $('#login-form').dataset.brand || 'xiotz';
    const username = $('#login-username').value.trim();
    const password = $('#login-password').value;
    $('#login-error').textContent = '';
    try {
      const res = await api('/api/auth/login', {
        method: 'POST',
        body: { brand, username, password },
      });
      state.user = res.user;
      state.colors = res.colors;
      applyTheme(res.colors);
      show('app');
      await loadCatalog();
      bindSidebar();
      setPage('report');
    } catch (err) {
      $('#login-error').textContent = err.message;
    }
  };
  $$('.nav-tabs button').forEach((btn) => {
    btn.onclick = () => setPage(btn.dataset.page);
  });
}

document.addEventListener('DOMContentLoaded', () => {
  wireLogin();
  bootstrap();
});
