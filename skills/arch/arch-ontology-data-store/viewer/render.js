// render.js — draws tables, relations and labels into the SVG; knows geometry, not interaction.
ERD.render = (() => {
  const W = 264, HEAD = 30, ROW = 18, TAIL = 4;
  const LOD_LOW = 0.45;          // below this zoom, boxes become shapes with readable labels

  /** Which rows each table shows, and its size, for the current display options. */
  function sizes(tables, opts) {
    const out = new Map();
    for (const t of tables) {
      let rows = [], more = 0, moreText = '';
      if (opts.mode === 'all') {
        rows = t.columns.filter(c => !(opts.fold && c.common));
        more = t.columns.length - rows.length;
        moreText = '+ ' + more + ' common column' + (more === 1 ? '' : 's');
      } else if (opts.mode === 'keys') {
        rows = t.columns.filter(c => c.pk || c.fk || c.unique);
        more = t.columns.length - rows.length;
        moreText = '+ ' + more + ' other column' + (more === 1 ? '' : 's');
      }
      const body = rows.length * ROW + (more ? ROW : 0);
      out.set(t.id, {
        w: W, h: HEAD + body + (body ? TAIL : 0), rows: rows.map(c => c.name),
        rowIndex: new Map(rows.map((c, i) => [c.name, i])), cols: rows, more, moreText,
      });
    }
    return out;
  }

  function create(svg, model) {
    const S = ERD.svg;
    svg.textContent = '';
    const defs = S('defs', {}, svg);
    const grid = S('pattern', { id: 'erd-dots', width: 22, height: 22, patternUnits: 'userSpaceOnUse' }, defs);
    S('circle', { cx: 1, cy: 1, r: 1, class: 'bgrid' }, grid);
    for (const v of ['', '-hl']) {
      const cls = 'mk' + (v ? ' hl' : '');
      const many = S('marker', { id: 'm-many' + v, viewBox: '-12 -7 14 14', refX: 0, refY: 0, markerWidth: 14, markerHeight: 14, markerUnits: 'userSpaceOnUse', orient: 'auto-start-reverse' }, defs);
      S('path', { d: 'M-11,0 L0,-5 M-11,0 L0,0 M-11,0 L0,5', class: cls }, many);
      const oneS = S('marker', { id: 'm-one-s' + v, viewBox: '-12 -7 14 14', refX: 0, refY: 0, markerWidth: 14, markerHeight: 14, markerUnits: 'userSpaceOnUse', orient: 'auto-start-reverse' }, defs);
      S('path', { d: 'M-5,-5 L-5,5', class: cls }, oneS);
      const one = S('marker', { id: 'm-one' + v, viewBox: '-12 -7 14 14', refX: 0, refY: 0, markerWidth: 14, markerHeight: 14, markerUnits: 'userSpaceOnUse', orient: 'auto' }, defs);
      S('path', { d: 'M-4,-5 L-4,5 M-8,-5 L-8,5', class: cls }, one);
    }
    const gridRect = S('rect', { x: 0, y: 0, width: '100%', height: '100%', fill: 'url(#erd-dots)' }, svg);
    const root = S('g', { class: 'root' }, svg);
    const L = {
      frames: S('g', {}, root), edges: S('g', {}, root), nodes: S('g', {}, root),
      over: S('g', { 'pointer-events': 'none' }, root), labels: S('g', {}, root),
    };
    const nodes = new Map();
    let st = null;   // the app state, set by draw()

    function badgeOf(c) {
      if (c.pk && c.fk) return ['PF', 'pk'];
      if (c.pk) return ['PK', 'pk'];
      if (c.fk) return ['FK', ''];
      if (c.unique) return ['U', ''];
      return null;
    }

    function tableNode(t, sz) {
      const color = model.schemaColor.get(t.schema);
      const g = S('g', {
        class: 'tbl' + (t.kind === 'view' ? ' view' : ''), 'data-id': t.id, tabindex: 0, role: 'button',
        'aria-label': t.schema + '.' + t.name + (t.kind === 'view' ? ' (view)' : ''), style: '--sc:' + color,
      }, L.nodes);
      S('title', {}, g, t.schema + '.' + t.name + (t.description ? '\n' + t.description : ''));
      S('rect', { class: 'box', x: 0, y: 0, width: sz.w, height: sz.h, rx: 6 }, g);
      const headH = Math.min(HEAD, sz.h);
      if (sz.h > HEAD) S('path', { class: 'head', d: `M0,6 a6,6 0 0 1 6,-6 h${sz.w - 12} a6,6 0 0 1 6,6 v${HEAD - 6} h${-sz.w} z` }, g);
      else S('rect', { class: 'head', x: 0, y: 0, width: sz.w, height: sz.h, rx: 6 }, g);
      S('rect', { class: 'stripe', x: 0, y: 6, width: 4, height: headH - 12 }, g);
      const count = t.kind === 'view' ? (t.flags.includes('materialized') ? 'mat. view' : 'view') : ERD.fmt(t.rows);
      S('text', { class: t.kind === 'view' ? 'tkind' : 'tcount', x: sz.w - 10, y: HEAD / 2 + 4, 'text-anchor': 'end' }, g, count);
      S('text', { class: 'tname', x: 14, y: HEAD / 2 + 4.5 }, g, ERD.trunc(t.name, Math.floor((sz.w - 28 - count.length * 6.5) / 7.2)));
      sz.cols.forEach((c, i) => {
        const y = HEAD + i * ROW;
        S('line', { class: 'sep', x1: 8, x2: sz.w - 8, y1: y, y2: y }, g);
        const b = badgeOf(c);
        if (b) S('text', { class: 'badge ' + b[1], x: 9, y: y + 12.5 }, g, b[0]);
        const type = c.type + (c.nullable ? '?' : '');
        const budget = 34;
        const tlen = Math.min(type.length, 17);
        S('text', { class: 'cname', x: 28, y: y + 12.5 }, g, ERD.trunc(c.name, budget - tlen - 1));
        S('text', { class: 'ctype', x: sz.w - 10, y: y + 12.5, 'text-anchor': 'end' }, g, ERD.trunc(type, 17));
      });
      if (sz.more) {
        const y = HEAD + sz.cols.length * ROW;
        S('line', { class: 'sep', x1: 8, x2: sz.w - 8, y1: y, y2: y }, g);
        S('text', { class: 'more', x: 28, y: y + 12.5 }, g, sz.moreText);
      }
      const label = S('text', { class: 'biglabel' }, L.labels, t.name);
      // Largest font that keeps the label within its box plus most of the gap beside it.
      const fit = (sz.w + 70) / (Math.max(4, t.name.length) * 0.6);
      return { g, label, fit };
    }

    /** Build every node for the visible tables. */
    function draw(visible, state) {
      st = state;
      for (const k of Object.keys(L)) L[k].textContent = '';
      nodes.clear();
      for (const t of visible) nodes.set(t.id, tableNode(t, state.sizes.get(t.id)));
      place();
    }

    function rowY(id, col, p) {
      const sz = st.sizes.get(id);
      const i = sz.rowIndex.get(col);
      return p.y + (i == null ? Math.min(HEAD, sz.h) / 2 : HEAD + i * ROW + ROW / 2);
    }

    function edgePath(e) {
      const s = st.pos.get(e.from), t = st.pos.get(e.to);
      const sw = st.sizes.get(e.from).w, tw = st.sizes.get(e.to).w;
      const sy = rowY(e.from, e.fromCols[0], s), ty = rowY(e.to, e.toCols[0], t);
      if (e.from === e.to) {
        const k = 46 + Math.min(Math.abs(sy - ty), 300) * 0.1;
        return `M${s.x + sw},${sy} C${s.x + sw + k},${sy} ${s.x + sw + k},${ty} ${s.x + sw},${ty}`;
      }
      if (t.x >= s.x + sw + 10) {
        const k = Math.max(40, (t.x - s.x - sw) / 2);
        return `M${s.x + sw},${sy} C${s.x + sw + k},${sy} ${t.x - k},${ty} ${t.x},${ty}`;
      }
      if (t.x + tw <= s.x - 10) {
        const k = Math.max(40, (s.x - t.x - tw) / 2);
        return `M${s.x},${sy} C${s.x - k},${sy} ${t.x + tw + k},${ty} ${t.x + tw},${ty}`;
      }
      const right = Math.max(s.x + sw, t.x + tw);
      const k = 34 + Math.min(Math.abs(sy - ty), 800) * 0.08;
      return `M${s.x + sw},${sy} C${right + k},${sy} ${right + k},${ty} ${t.x + tw},${ty}`;
    }

    function drawEdges() {
      L.edges.textContent = '';
      L.over.textContent = '';
      for (const e of model.edges) {
        if (!nodes.has(e.from) || !nodes.has(e.to)) continue;
        const hl = !!st.sel && (e.from === st.sel || e.to === st.sel);
        const v = hl ? '-hl' : '';
        const p = S('path', {
          d: edgePath(e), class: 'edge' + (e.onDelete === 'CASCADE' ? '' : ' noaction') + (hl ? ' hl' : ''),
          'marker-start': `url(#${e.one ? 'm-one-s' : 'm-many'}${v})`, 'marker-end': `url(#m-one${v})`,
        }, hl ? L.over : L.edges);
        S('title', {}, p, `${e.name}\n${e.from} (${e.fromCols.join(', ')}) → ${e.to} (${e.toCols.join(', ')})\n` +
          `on delete ${e.onDelete} · on update ${e.onUpdate}`);
      }
    }

    function drawFrames() {
      L.frames.textContent = '';
      const visibleSchemas = new Set([...nodes.keys()].map(id => model.byId.get(id).schema));
      if (visibleSchemas.size < 2) return;
      for (const schema of [...visibleSchemas].sort()) {
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const id of nodes.keys()) {
          if (model.byId.get(id).schema !== schema) continue;
          const p = st.pos.get(id), sz = st.sizes.get(id);
          x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x + sz.w); y1 = Math.max(y1, p.y + sz.h);
        }
        const pad = ERD.layout.PAD, lab = ERD.layout.LABEL;
        const style = '--sc:' + model.schemaColor.get(schema);
        S('rect', { class: 'frame', x: x0 - pad, y: y0 - pad - lab, width: x1 - x0 + 2 * pad, height: y1 - y0 + 2 * pad + lab, rx: 14, style }, L.frames);
        S('text', { class: 'frame-label', x: x0 - pad + 16, y: y0 - pad - lab + 10, 'dominant-baseline': 'hanging', style }, L.frames, schema);
      }
    }

    /** Move nodes to st.pos and redraw what depends on positions. */
    function place() {
      for (const [id, n] of nodes) {
        const p = st.pos.get(id), sz = st.sizes.get(id);
        n.g.setAttribute('transform', `translate(${p.x},${p.y})`);
        n.label.setAttribute('x', p.x + sz.w / 2);
        n.label.setAttribute('y', p.y + sz.h / 2);
      }
      drawFrames();
      drawEdges();
    }

    /** Selection, relation and search classes. */
    function mark() {
      const rel = new Set();
      if (st.sel) for (const e of model.edges) {
        if (e.from === st.sel) rel.add(e.to);
        if (e.to === st.sel) rel.add(e.from);
      }
      for (const [id, n] of nodes) {
        n.g.classList.toggle('sel', id === st.sel);
        n.g.classList.toggle('rel', rel.has(id));
        n.g.classList.toggle('match', st.matches.has(id));
        n.label.classList.toggle('faded', (!!st.sel || st.matches.size > 0) && id !== st.sel && !rel.has(id) && !st.matches.has(id));
      }
      svg.classList.toggle('dim', !!st.sel || st.matches.size > 0);
      drawEdges();
    }

    function setView(v) {
      root.setAttribute('transform', `translate(${v.x},${v.y}) scale(${v.k})`);
      grid.setAttribute('patternTransform', `translate(${v.x},${v.y}) scale(${v.k})`);
      gridRect.style.display = v.k < 0.35 ? 'none' : '';
      svg.classList.toggle('lod-low', v.k < LOD_LOW);
      const want = ERD.clamp(13 / v.k, 13, 400);
      for (const n of nodes.values()) {
        const fs = Math.min(want, n.fit);
        n.label.style.fontSize = fs + 'px';
        n.label.style.strokeWidth = (fs * 0.3) + 'px';
      }
      const ff = ERD.clamp(15 / v.k, 15, 120);
      for (const f of L.frames.querySelectorAll('.frame-label')) f.style.fontSize = ff + 'px';
    }

    /** Bounding box of the visible tables, frames included. */
    function bounds() {
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
      for (const id of nodes.keys()) {
        const p = st.pos.get(id), sz = st.sizes.get(id);
        x0 = Math.min(x0, p.x); y0 = Math.min(y0, p.y); x1 = Math.max(x1, p.x + sz.w); y1 = Math.max(y1, p.y + sz.h);
      }
      if (x0 === Infinity) return { x: 0, y: 0, w: 1, h: 1 };
      const m = 70 + ERD.layout.LABEL;
      return { x: x0 - m, y: y0 - m, w: x1 - x0 + 2 * m, h: y1 - y0 + 2 * m };
    }

    return { draw, place, mark, setView, bounds, nodes, root };
  }

  return { create, sizes, W, HEAD, ROW };
})();
