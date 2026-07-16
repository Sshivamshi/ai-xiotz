"""Legacy standalone Entity Lens prototype.

Prefer the unified FastAPI app (Entity Lens is a nav page there):
    uvicorn backend.app:app --host 127.0.0.1 --port 8000

Legacy run:
    uvicorn entity_viewer:app --app-dir src --host 127.0.0.1 --port 8001
"""

import importlib
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse


SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

_summarizer = importlib.import_module("03_xIoTz_AI_Summarizer")

app = FastAPI(title="xIoTz Entity Lens", version="0.1.0")


@app.get("/api/health")
def health():
    return {"status": "ok"}


@app.get("/api/entities")
def entities(refresh: bool = Query(False)):
    service = _summarizer.get_entity_resolution_service()
    return service.build_catalog(force=refresh)


@app.get("/api/entities/{entity_id}")
def entity_detail(entity_id: str):
    service = _summarizer.get_entity_resolution_service()
    service.build_catalog()
    try:
        return service.summarize_entity(entity_id)
    except KeyError as error:
        raise HTTPException(status_code=404, detail="Entity not found. Refresh the entity map and try again.") from error


@app.get("/", response_class=HTMLResponse)
def index():
    return HTMLResponse("""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>xIoTz Entity Lens</title>
  <style>
    :root { --ink:#e9eef8; --muted:#97a5bf; --page:#08111f; --panel:#0e1a2d; --panel2:#101f36; --line:#263b5c; --blue:#4e9cff; --cyan:#50dfcf; --amber:#f8bf5d; --danger:#ff7890; }
    * { box-sizing:border-box; }
    body { margin:0; min-height:100vh; background:radial-gradient(circle at 80% -10%,#173b6c 0,transparent 32rem),var(--page); color:var(--ink); font-family:Inter,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif; }
    header { max-width:1480px; margin:0 auto; padding:32px 28px 22px; display:flex; align-items:flex-end; justify-content:space-between; gap:24px; }
    h1 { margin:0; font-size:clamp(1.9rem,4vw,3rem); letter-spacing:-.05em; } h1 span { color:var(--cyan); }
    .eyebrow { color:var(--cyan); font-size:.72rem; font-weight:800; text-transform:uppercase; letter-spacing:.16em; margin:0 0 8px; }
    .lede { color:var(--muted); max-width:760px; line-height:1.55; margin:10px 0 0; }
    main { max-width:1480px; padding:0 28px 48px; margin:auto; display:grid; grid-template-columns:minmax(280px,360px) minmax(0,1fr); gap:22px; }
    .panel { background:linear-gradient(155deg,rgba(17,34,59,.98),rgba(10,22,41,.98)); border:1px solid var(--line); border-radius:18px; box-shadow:0 22px 70px rgba(0,0,0,.2); }
    aside { padding:20px; height:fit-content; position:sticky; top:18px; }
    .controls { display:grid; gap:12px; } button,input { border-radius:10px; font:inherit; }
    button { border:0; color:#071220; background:var(--cyan); padding:11px 14px; font-weight:800; cursor:pointer; } button:hover { filter:brightness(1.08); } button:disabled { opacity:.55; cursor:wait; }
    input { width:100%; color:var(--ink); background:#081525; border:1px solid var(--line); padding:11px 12px; outline:none; } input:focus { border-color:var(--blue); box-shadow:0 0 0 3px rgba(78,156,255,.16); }
    .status { min-height:2.8em; color:var(--muted); line-height:1.45; font-size:.9rem; } .status.error { color:var(--danger); }
    .entity-list { display:grid; gap:7px; max-height:65vh; overflow:auto; padding-right:3px; }
    .entity-button { display:block; width:100%; text-align:left; color:var(--ink); background:#0a1728; border:1px solid transparent; padding:11px; } .entity-button:hover,.entity-button.selected { background:#122845; border-color:var(--blue); }
    .entity-button strong { display:block; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; } .entity-button small { color:var(--muted); display:block; margin-top:4px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; }
    .kind,.tag { display:inline-flex; align-items:center; width:fit-content; border:1px solid var(--line); border-radius:999px; padding:3px 8px; font-size:.72rem; color:#bbcdf0; background:#0a182b; } .kind { margin-top:7px; color:var(--cyan); }
    #detail { min-height:550px; padding:26px; } .empty { color:var(--muted); min-height:480px; display:grid; place-items:center; text-align:center; padding:2rem; }
    .entity-header { display:flex; justify-content:space-between; align-items:flex-start; gap:20px; border-bottom:1px solid var(--line); padding-bottom:18px; }
    h2 { margin:0; letter-spacing:-.03em; font-size:1.65rem; } h3 { margin:26px 0 12px; font-size:1.05rem; color:#dbe9ff; } h4 { margin:0; font-size:.98rem; }
    .meta { color:var(--muted); margin:7px 0 0; font-size:.9rem; } .tag-wrap { display:flex; flex-wrap:wrap; gap:7px; margin-top:11px; }
    .notice { margin:18px 0; padding:12px 14px; border-left:3px solid var(--amber); background:rgba(248,191,93,.1); color:#f6d9a4; border-radius:0 9px 9px 0; font-size:.9rem; }
    .source-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:10px; } .source-card { background:#09172a; border:1px solid #203759; border-radius:11px; padding:12px; }
    .section { margin-top:30px; } .section-title { color:var(--cyan); font-size:.78rem; letter-spacing:.12em; text-transform:uppercase; margin:0 0 5px; }
    .table-card { overflow:hidden; border:1px solid #263d60; border-radius:12px; background:#091729; margin:13px 0; } .table-top { padding:13px 14px; display:flex; align-items:flex-start; justify-content:space-between; gap:12px; background:#10223a; } .table-count { white-space:nowrap; color:var(--cyan); font-size:.82rem; }
    .table-scroll { overflow:auto; } table { border-collapse:collapse; width:100%; min-width:600px; font-size:.86rem; } th,td { border-top:1px solid #203653; text-align:left; padding:10px 12px; vertical-align:top; } th { background:#0d1d32; color:#a9c5f1; font-size:.74rem; text-transform:uppercase; letter-spacing:.06em; } td:last-child,th:last-child { text-align:right; font-variant-numeric:tabular-nums; }
    .warning-list { color:#ffbdc7; padding-left:20px; } .review { color:#f6d9a4; }
    @media (max-width:900px) { header { display:block; } main { grid-template-columns:1fr; padding:0 14px 36px; } header { padding:25px 14px 18px; } aside { position:static; } #detail { padding:18px; } .entity-header { display:block; } }
  </style>
</head>
<body>
  <header>
    <div><p class="eyebrow">xIoTz • cross-category investigation</p><h1>Entity <span>Lens</span></h1><p class="lede">Start from a system, device, or identity—not a product category. The view resolves safe aliases, preserves user-to-device evidence, and puts each related category summary in one place.</p></div>
  </header>
  <main>
    <aside class="panel">
      <div class="controls"><button id="load" type="button">Load live entity map</button><input id="search" aria-label="Search entities" placeholder="Search hostname, user, or alias" disabled></div>
      <p id="status" class="status">Load the live map to inspect entity profiles.</p>
      <div id="entity-list" class="entity-list" aria-live="polite"></div>
    </aside>
    <section id="detail" class="panel"><div class="empty">The entity catalogue is built from the configured security queries.<br><br>Select a profile to see every matching category summary.</div></section>
  </main>
  <script>
    const loadButton=document.getElementById('load'), searchInput=document.getElementById('search'), status=document.getElementById('status'), entityList=document.getElementById('entity-list'), detail=document.getElementById('detail');
    let entities=[], selectedId=null;
    const escapeHtml=value=>String(value??'').replace(/[&<>'"]/g,char=>({'&':'&amp;','<':'&lt;','>':'&gt;',"'":'&#39;','"':'&quot;'}[char]));
    const entitySearchText=entity=>[entity.label,...Object.values(entity.aliases).flat(),...entity.sources].join(' ').toLowerCase();
    function renderEntityList(){ const term=searchInput.value.trim().toLowerCase(); const visible=entities.filter(entity=>!term||entitySearchText(entity).includes(term)); entityList.innerHTML=visible.map(entity=>`<button class="entity-button ${entity.id===selectedId?'selected':''}" data-id="${entity.id}"><strong>${escapeHtml(entity.label)}</strong><small>${escapeHtml(entity.sources.join(' • '))}</small><span class="kind">${escapeHtml(entity.type)}${entity.related_count?` • ${entity.related_count} linked`:''}</span></button>`).join('')||'<p class="status">No matching entities.</p>'; entityList.querySelectorAll('[data-id]').forEach(button=>button.addEventListener('click',()=>loadDetail(button.dataset.id))); }
    async function loadEntities(refresh=true){ loadButton.disabled=true; status.className='status'; status.textContent='Resolving aliases and gathering distinct entities from the live data…'; try { const response=await fetch(`/api/entities?refresh=${refresh}`); if(!response.ok) throw new Error('Unable to build the entity map.'); const data=await response.json(); entities=data.entities; searchInput.disabled=false; status.textContent=`${data.entity_count} profiles resolved. Events use the existing one-day window; inventory is shown as a current snapshot.`; if(data.warnings?.length) status.textContent+=` ${data.warnings.length} source warning(s) were retained.`; renderEntityList(); } catch(error) { status.className='status error'; status.textContent=error.message; } finally { loadButton.disabled=false; } }
    function renderTags(values){ return values?.length?`<div class="tag-wrap">${values.map(value=>`<span class="tag">${escapeHtml(value)}</span>`).join('')}</div>`:''; }
    function renderTable(table){ const columns=table.table.columns; const header=columns.map(column=>`<th>${escapeHtml(column)}</th>`).join(''); const rows=table.table.rows.map(row=>`<tr>${columns.map(column=>`<td>${escapeHtml(row[column])}</td>`).join('')}</tr>`).join('')||`<tr><td colspan="${columns.length}">No rows available.</td></tr>`; const note=table.sample_limited?` • grouped from first ${table.returned_hits.toLocaleString()} returned records`:''; return `<article class="table-card"><div class="table-top"><div><h4>${escapeHtml(table.title)}</h4><p class="meta">Aggregated with the existing summary-table field order${note}.</p></div><div class="table-count">${table.total_hits.toLocaleString()} event${table.total_hits===1?'':'s'}</div></div><div class="table-scroll"><table><thead><tr>${header}</tr></thead><tbody>${rows}</tbody></table></div></article>`; }
    function renderDetail(data){ const entity=data.entity; const aliases=Object.entries(entity.aliases).map(([role,values])=>`<div class="source-card"><strong>${escapeHtml(role.replaceAll('_',' '))}</strong>${renderTags(values)}</div>`).join(''); const related=entity.related?.length?`<h3>Directly related identities and devices</h3><div class="source-grid">${entity.related.map(item=>`<div class="source-card"><strong>${escapeHtml(item.label)}</strong><p class="meta">${escapeHtml(item.reason)}</p></div>`).join('')}</div>`:''; const review=entity.review_matches?.length?`<div class="notice review">Review-only fuzzy candidates: ${entity.review_matches.map(item=>`${escapeHtml(item.label)} (${item.score})`).join(', ')}. They are not merged automatically.</div>`:''; const sections=data.sections.map(section=>`<section class="section"><p class="section-title">${escapeHtml(section.category)}</p><h3>${escapeHtml(section.subcategory)}</h3>${section.tables.map(renderTable).join('')}</section>`).join('')||'<div class="notice">No configured category summaries matched this entity in the active windows.</div>'; const warnings=data.warnings?.length?`<h3>Query warnings</h3><ul class="warning-list">${data.warnings.map(warning=>`<li>${escapeHtml(warning)}</li>`).join('')}</ul>`:''; detail.innerHTML=`<div class="entity-header"><div><p class="eyebrow">${escapeHtml(entity.type)} profile</p><h2>${escapeHtml(entity.label)}</h2><p class="meta">${escapeHtml(data.scope_note)}</p></div><div>${renderTags(entity.sources)}</div></div><h3>Resolved aliases</h3><div class="source-grid">${aliases}</div>${related}${review}${sections}${warnings}`; }
    async function loadDetail(entityId){ selectedId=entityId; renderEntityList(); detail.innerHTML='<div class="empty">Loading category summaries for this entity…</div>'; try { const response=await fetch(`/api/entities/${encodeURIComponent(entityId)}`); if(!response.ok) throw new Error('Unable to load this entity summary.'); renderDetail(await response.json()); } catch(error) { detail.innerHTML=`<div class="empty">${escapeHtml(error.message)}</div>`; } }
    loadButton.addEventListener('click',()=>loadEntities(true)); searchInput.addEventListener('input',renderEntityList);
  </script>
</body>
</html>""")
