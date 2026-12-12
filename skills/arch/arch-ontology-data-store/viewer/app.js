// app.js — state, wiring and interaction: zoom and pan, drag, select, search, filters, deep links.
(() => {
  const $ = id => document.getElementById(id);
  const h = ERD.h;
  const doc = JSON.parse($('schema-data').textContent);
  const model = ERD.model.build(doc);
  const store = ERD.store(model.database);

  const svg = $('erd'), stage = $('stage');
  const st = {
    mode: store.get('mode', 'all'), fold: store.get('fold', true),
    hidden: new Set(store.get('hiddenSchemas', []).filter(s => model.schemas.includes(s))),
    sel: null, query: '', matches: new Set(),
    view: { x: 0, y: 0, k: 1 }, pos: new Map(), sizes: new Map(),
  };
  const R = ERD.render.create(svg, model);
  const panel = ERD.panel.create($('detail'), model, { onGo: id => select(id, true), onClose: () => select(null) });
  const mini = ERD.minimap.create($('minimap'), (x, y) => centerOn(x, y, st.view.k, false));

  // ---------- header ----------
  $('title').textContent = model.database;
  const c = model.counts;
  $('meta').textContent = [model.version, `${c.tables ?? 0} tables`, `${c.views ?? 0} views`,
    `${c.foreign_keys ?? 0} foreign keys`, 'catalog facts only · row counts are estimates'].filter(Boolean).join(' · ');
  document.title = model.database + ' — data store';
  if (!model.commonNames.length) $('fold-wrap').hidden = true;
  else {
    $('fold-label').textContent = `Fold ${model.commonNames.length} common column${model.commonNames.length === 1 ? '' : 's'}`;
    $('fold-wrap').title = 'Shared by most tables: ' + model.commonNames.join(', ');
  }

  // ---------- view: zoom and pan ----------
  const stageSize = () => ({ w: stage.clientWidth, h: stage.clientHeight });
  let minK = 0.05;
  function applyView() {
    R.setView(st.view);
    $('pct').textContent = Math.round(st.view.k * 100) + '%';
    const s = stageSize();
    mini.view(st.view, s.w, s.h);
  }
  function zoomAt(px, py, factor) {
    const v = st.view;
    const k = ERD.clamp(v.k * factor, minK, 3);
    v.x = px - (px - v.x) * (k / v.k);
    v.y = py - (py - v.y) * (k / v.k);
    v.k = k;
    applyView();
  }
  let anim = 0;
  function animateTo(target) {
    cancelAnimationFrame(anim);
    if (ERD.reducedMotion()) { st.view = target; applyView(); return; }
    const from = { ...st.view }, t0 = performance.now(), dur = 280;
    const step = now => {
      const p = Math.min(1, (now - t0) / dur), e = 1 - Math.pow(1 - p, 3);
      st.view = { x: from.x + (target.x - from.x) * e, y: from.y + (target.y - from.y) * e, k: from.k + (target.k - from.k) * e };
      applyView();
      if (p < 1) anim = requestAnimationFrame(step);
    };
    anim = requestAnimationFrame(step);
  }
  function fitView() {
    const b = R.bounds(), s = stageSize();
    const k = ERD.clamp(Math.min(s.w / b.w, s.h / b.h), 0.02, 1.2);
    minK = Math.min(0.2, k * 0.6);
    return { k, x: (s.w - b.w * k) / 2 - b.x * k, y: (s.h - b.h * k) / 2 - b.y * k };
  }
  const fit = (animate = true) => (animate ? animateTo(fitView()) : (st.view = fitView(), applyView()));
  function centerOn(x, y, k, animate = true) {
    const s = stageSize();
    const target = { k, x: s.w / 2 - x * k, y: s.h / 2 - y * k };
    if (animate) animateTo(target); else { st.view = target; applyView(); }
  }
  function focusTable(id) {
    const p = st.pos.get(id), sz = st.sizes.get(id);
    if (!p) return;
    const s = stageSize();
    const k = ERD.clamp(Math.min(s.w / (sz.w + 260), s.h / (sz.h + 160)), Math.max(st.view.k, 0.75), 1.4);
    centerOn(p.x + sz.w / 2, p.y + sz.h / 2, k);
  }

  stage.addEventListener('wheel', ev => {
    ev.preventDefault();
    const r = stage.getBoundingClientRect();
    const unit = ev.deltaMode === 1 ? 33 : ev.deltaMode === 2 ? 400 : 1;
    zoomAt(ev.clientX - r.left, ev.clientY - r.top, Math.exp(-ev.deltaY * unit * (ev.ctrlKey ? 0.01 : 0.0018)));
  }, { passive: false });

  // ---------- pointer: pan the background, drag or click a table ----------
  const toDiagram = ev => {
    const r = stage.getBoundingClientRect();
    return { x: (ev.clientX - r.left - st.view.x) / st.view.k, y: (ev.clientY - r.top - st.view.y) / st.view.k };
  };
  let drag = null;
  svg.addEventListener('pointerdown', ev => {
    if (ev.button !== 0) return;
    const g = ev.target.closest('.tbl');
    svg.setPointerCapture(ev.pointerId);
    if (g) {
      const id = g.getAttribute('data-id'), p = toDiagram(ev), at = st.pos.get(id);
      drag = { kind: 'table', id, g, dx: p.x - at.x, dy: p.y - at.y, sx: ev.clientX, sy: ev.clientY, moved: false };
    } else {
      drag = { kind: 'pan', sx: ev.clientX, sy: ev.clientY, vx: st.view.x, vy: st.view.y, moved: false };
      svg.classList.add('panning');
    }
  });
  svg.addEventListener('pointermove', ev => {
    if (!drag) return;
    if (!drag.moved && Math.hypot(ev.clientX - drag.sx, ev.clientY - drag.sy) < 4) return;
    drag.moved = true;
    if (drag.kind === 'pan') {
      st.view.x = drag.vx + ev.clientX - drag.sx;
      st.view.y = drag.vy + ev.clientY - drag.sy;
      applyView();
    } else {
      drag.g.classList.add('dragging');
      const p = toDiagram(ev);
      st.pos.set(drag.id, { x: Math.round(p.x - drag.dx), y: Math.round(p.y - drag.dy) });
      R.place();
    }
  });
  const endDrag = () => {
    if (!drag) return;
    svg.classList.remove('panning');
    if (drag.kind === 'table') {
      drag.g.classList.remove('dragging');
      if (drag.moved) { saveMoved(drag.id); refreshMinimap(); }
      else select(st.sel === drag.id ? null : drag.id);
    } else if (!drag.moved) {
      select(null);
    }
    drag = null;
  };
  svg.addEventListener('pointerup', endDrag);
  svg.addEventListener('pointercancel', endDrag);
  svg.addEventListener('dblclick', ev => {
    const g = ev.target.closest('.tbl');
    if (g) { select(g.getAttribute('data-id')); focusTable(g.getAttribute('data-id')); }
    else { const r = stage.getBoundingClientRect(); zoomAt(ev.clientX - r.left, ev.clientY - r.top, 1.6); }
  });
  svg.addEventListener('keydown', ev => {
    const g = ev.target.closest && ev.target.closest('.tbl');
    if (g && (ev.key === 'Enter' || ev.key === ' ')) {
      ev.preventDefault();
      const id = g.getAttribute('data-id');
      select(st.sel === id ? null : id);
    }
  });

  // ---------- moved tables are remembered per display mode ----------
  function saveMoved(id) {
    const saved = store.get('pos:' + st.mode, {});
    const p = st.pos.get(id);
    saved[id] = [p.x, p.y];
    store.set('pos:' + st.mode, saved);
  }

  // ---------- selection and deep links ----------
  function select(id, focus = false) {
    st.sel = id && model.byId.has(id) && st.sizes.has(id) ? id : null;
    R.mark();
    if (st.sel) panel.show(st.sel); else panel.hide();
    for (const b of $('list').querySelectorAll('button[data-id]')) b.setAttribute('aria-current', String(b.dataset.id === st.sel));
    const hash = st.sel ? '#t=' + encodeURIComponent(st.sel) : '';
    if (location.hash !== hash) history.replaceState(null, '', hash || location.pathname + location.search);
    refreshMinimap();
    if (st.sel && focus) requestAnimationFrame(() => focusTable(st.sel));
  }

  // ---------- search ----------
  function runSearch() {
    const q = st.query.trim().toLowerCase();
    st.matches = new Set();
    if (q) for (const t of model.tables) {
      if (st.hidden.has(t.schema)) continue;
      if (t.name.toLowerCase().includes(q) || t.id.toLowerCase().includes(q) ||
          t.columns.some(col => col.name.toLowerCase().includes(q))) st.matches.add(t.id);
    }
    R.mark();
    renderList();
  }
  $('search').addEventListener('input', ev => { st.query = ev.target.value; runSearch(); });
  $('search').addEventListener('keydown', ev => {
    if (ev.key === 'Enter') {
      const first = [...st.matches].sort((a, b) => rankMatch(a) - rankMatch(b) || (a < b ? -1 : 1))[0];
      if (first) select(first, true);
    }
    if (ev.key === 'Escape') { ev.target.value = ''; st.query = ''; runSearch(); ev.target.blur(); }
  });
  const rankMatch = id => (model.byId.get(id).name.toLowerCase().includes(st.query.trim().toLowerCase()) ? 0 : 1);

  // ---------- sidebar ----------
  function renderSchemas() {
    const host = $('schemas');
    host.textContent = '';
    if (model.schemas.length < 2) { $('schemas-block').hidden = true; return; }
    for (const s of model.schemas) {
      const n = model.tables.filter(t => t.schema === s).length;
      host.append(h('label', {},
        h('input', { type: 'checkbox', checked: !st.hidden.has(s), onchange: ev => {
          if (ev.target.checked) st.hidden.delete(s); else st.hidden.add(s);
          store.set('hiddenSchemas', [...st.hidden].sort());
          rebuild();
        } }),
        h('i', { class: 'sw', style: 'background:' + model.schemaColor.get(s) }),
        h('span', { class: 'mono', text: s }),
        h('span', { class: 'count', text: String(n) })));
    }
  }
  function renderList() {
    const host = $('list');
    host.textContent = '';
    const q = st.query.trim();
    const shown = model.tables.filter(t => !st.hidden.has(t.schema) && (!q || st.matches.has(t.id)));
    if (!shown.length) { host.append(h('div', { class: 'empty', text: q ? 'No table or column matches.' : 'No schema selected.' })); return; }
    const multi = model.schemas.length > 1;
    let last = null;
    for (const t of shown.slice().sort((a, b) => (a.schema + '\u0000' + a.name).localeCompare(b.schema + '\u0000' + b.name))) {
      if (multi && t.schema !== last) { host.append(h('div', { class: 'grp', text: t.schema })); last = t.schema; }
      host.append(h('button', {
        type: 'button', 'data-id': t.id, 'aria-current': String(t.id === st.sel), title: t.id,
        onclick: () => select(t.id, true),
      }, h('i', { class: 'sw', style: 'background:' + model.schemaColor.get(t.schema) + (t.kind === 'view' ? ';opacity:.5' : '') }),
      h('span', { class: 'nm', text: t.name }),
      h('span', { class: 'rows', text: t.kind === 'view' ? 'view' : ERD.fmt(t.rows) })));
    }
  }

  // ---------- header controls ----------
  function syncControls() {
    for (const b of document.querySelectorAll('[data-mode]')) b.setAttribute('aria-pressed', String(b.dataset.mode === st.mode));
    $('fold').checked = st.fold;
    $('fold').disabled = st.mode !== 'all';
  }
  for (const b of document.querySelectorAll('[data-mode]')) b.addEventListener('click', () => {
    st.mode = b.dataset.mode; store.set('mode', st.mode); syncControls(); rebuild();
  });
  $('fold').addEventListener('change', ev => { st.fold = ev.target.checked; store.set('fold', st.fold); rebuild(); });

  const themes = ['system', 'light', 'dark'];
  let theme = store.get('theme', 'system');
  const applyTheme = () => {
    if (theme === 'system') document.documentElement.removeAttribute('data-theme');
    else document.documentElement.setAttribute('data-theme', theme);
    $('theme').textContent = 'Theme: ' + theme;
  };
  $('theme').addEventListener('click', () => { theme = themes[(themes.indexOf(theme) + 1) % 3]; store.set('theme', theme); applyTheme(); });
  applyTheme();

  $('side-toggle').addEventListener('click', () => {
    const collapsed = $('main').classList.toggle('side-collapsed');
    $('side-toggle').setAttribute('aria-expanded', String(!collapsed));
  });
  $('zin').addEventListener('click', () => { const s = stageSize(); zoomAt(s.w / 2, s.h / 2, 1.25); });
  $('zout').addEventListener('click', () => { const s = stageSize(); zoomAt(s.w / 2, s.h / 2, 0.8); });
  $('zfit').addEventListener('click', () => fit());
  $('reset').addEventListener('click', () => { store.del('pos:' + st.mode); rebuild(); });

  document.addEventListener('keydown', ev => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement && document.activeElement.tagName);
    if (typing || ev.metaKey || ev.ctrlKey || ev.altKey) return;
    const s = stageSize();
    if (ev.key === '/') { ev.preventDefault(); $('search').focus(); }
    else if (ev.key === 'Escape') { if (st.sel) select(null); else if (st.query) { $('search').value = ''; st.query = ''; runSearch(); } }
    else if (ev.key === '+' || ev.key === '=') zoomAt(s.w / 2, s.h / 2, 1.25);
    else if (ev.key === '-') zoomAt(s.w / 2, s.h / 2, 0.8);
    else if (ev.key === '0') fit();
  });

  // ---------- build ----------
  function refreshMinimap() { mini.draw(st, R.bounds()); applyView(); }
  function rebuild(refit = true) {
    const visible = model.tables.filter(t => !st.hidden.has(t.schema));
    st.sizes = ERD.render.sizes(visible, st);
    const s = stageSize();
    st.pos = ERD.layout.compute(model, visible, st.sizes, ERD.clamp(s.w / Math.max(1, s.h), 0.6, 3));
    const saved = store.get('pos:' + st.mode, {});
    for (const id in saved) if (st.pos.has(id)) st.pos.set(id, { x: saved[id][0], y: saved[id][1] });
    if (st.sel && !st.sizes.has(st.sel)) { st.sel = null; panel.hide(); }
    R.draw(visible, st);
    runSearch();
    if (st.sel) panel.show(st.sel);
    if (refit) fit(false);
    refreshMinimap();
  }

  let resizeTimer = 0;
  new ResizeObserver(() => { clearTimeout(resizeTimer); resizeTimer = setTimeout(applyView, 60); }).observe(stage);

  syncControls();
  renderSchemas();
  rebuild();
  const fromHash = decodeURIComponent((location.hash.match(/^#t=(.+)$/) || [])[1] || '');
  if (fromHash) select(fromHash, true);
})();
