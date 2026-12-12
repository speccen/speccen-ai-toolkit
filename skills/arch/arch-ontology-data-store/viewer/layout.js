// layout.js — automatic placement, deterministic for the same input.
// Per schema: tables are layered by foreign-key depth (a referenced table sits left of the tables
// that reference it), each layer is ordered to reduce crossings (barycenter sweeps), and tall
// layers are split into sub-columns so the block's shape follows the window's. Tables without any
// relation go into trailing columns. Schema blocks are then packed into rows.
ERD.layout = (() => {
  const GX = 96;     // horizontal gap between columns
  const GY = 26;     // vertical gap between tables
  const PAD = 40;    // padding inside a schema frame
  const LABEL = 30;  // room for the schema label
  const GAP = 80;    // gap between schema frames

  function block(ids, edges, size, aspect) {
    const parents = new Map(ids.map(n => [n, new Set()]));
    const children = new Map(ids.map(n => [n, new Set()]));
    for (const e of edges) { parents.get(e.from).add(e.to); children.get(e.to).add(e.from); }

    // Layer = longest path to a table without parents; cycles are cut where they are met.
    const layer = new Map();
    const onPath = new Set();
    const visit = n => {
      if (layer.has(n)) return layer.get(n);
      if (onPath.has(n)) return -1;
      onPath.add(n);
      let l = 0;
      for (const p of [...parents.get(n)].sort()) l = Math.max(l, visit(p) + 1);
      onPath.delete(n);
      layer.set(n, l);
      return l;
    };
    ids.forEach(visit);

    const lonely = ids.filter(n => !parents.get(n).size && !children.get(n).size);
    const lonelySet = new Set(lonely);
    const layers = [];
    for (const n of ids) if (!lonelySet.has(n)) (layers[layer.get(n)] = layers[layer.get(n)] || []).push(n);
    for (let i = 0; i < layers.length; i++) layers[i] = layers[i] || [];

    // Barycenter ordering, alternating sweeps.
    const rank = new Map();
    const setRanks = col => col.forEach((n, i) => rank.set(n, col.length > 1 ? i / (col.length - 1) : 0.5));
    layers.forEach(setRanks);
    const bary = (n, nbrs) => {
      const v = [...nbrs].filter(m => rank.has(m)).map(m => rank.get(m));
      return v.length ? v.reduce((a, b) => a + b, 0) / v.length : rank.get(n);
    };
    for (let s = 0; s < 8; s++) {
      const down = s % 2 === 0;
      const order = down ? layers.slice(1) : layers.slice(0, -1).reverse();
      for (const col of order) {
        const b = new Map(col.map(n => [n, bary(n, down ? parents.get(n) : children.get(n))]));
        col.sort((a, c) => (b.get(a) - b.get(c)) || (a < c ? -1 : a > c ? 1 : 0));
        setRanks(col);
      }
    }
    if (lonely.length) layers.push(lonely.slice().sort());

    // Split tall layers so the block's aspect ratio approaches the window's.
    const hOf = n => size.get(n).h;
    const W = Math.max(...ids.map(n => size.get(n).w));
    const maxH = Math.max(...ids.map(hOf));
    const total = ids.reduce((a, n) => a + hOf(n) + GY, 0);
    const split = limit => {
      const out = [];
      for (const col of layers) {
        let cur = [], h = 0;
        for (const n of col) {
          if (cur.length && h + hOf(n) > limit) { out.push(cur); cur = []; h = 0; }
          cur.push(n); h += hOf(n) + GY;
        }
        if (cur.length) out.push(cur);
      }
      return out;
    };
    const colH = col => col.reduce((a, n) => a + hOf(n) + GY, -GY);
    let best = null;
    for (let i = 0; i <= 48; i++) {
      const limit = maxH + (total - maxH) * i / 48;
      const cols = split(limit);
      const w = cols.length * (W + GX) - GX;
      const h = Math.max(...cols.map(colH));
      const score = Math.abs(Math.log((w / h) / aspect));
      if (!best || score < best.score - 1e-9) best = { score, cols, w, h };
    }

    const pos = new Map();
    best.cols.forEach((col, ci) => {
      let y = (best.h - colH(col)) / 2;
      for (const n of col) { pos.set(n, { x: ci * (W + GX), y }); y += hOf(n) + GY; }
    });
    return { pos, w: best.w, h: best.h };
  }

  /**
   * @param model    the built model
   * @param visible  the tables to place
   * @param size     Map id -> {w, h}
   * @param aspect   the window's width / height
   * @returns        Map id -> {x, y}
   */
  function compute(model, visible, size, aspect) {
    const bySchema = new Map();
    for (const t of visible) (bySchema.get(t.schema) || bySchema.set(t.schema, []).get(t.schema)).push(t.id);
    const visibleIds = new Set(visible.map(t => t.id));
    const framed = bySchema.size > 1;

    const blocks = [...bySchema.keys()].sort().map(schema => {
      const ids = bySchema.get(schema).slice().sort();
      const inBlock = new Set(ids);
      const edges = model.edges.filter(e => e.from !== e.to && inBlock.has(e.from) && inBlock.has(e.to));
      const b = block(ids, edges, size, aspect);
      const pad = framed ? PAD : 0;
      return { schema, ...b, fw: b.w + 2 * pad, fh: b.h + 2 * pad + (framed ? LABEL : 0), pad };
    });

    // Shelf-pack the schema blocks into rows.
    const area = blocks.reduce((a, b) => a + (b.fw + GAP) * (b.fh + GAP), 0);
    const rowW = Math.max(Math.max(...blocks.map(b => b.fw)), Math.sqrt(area * aspect));
    const out = new Map();
    let x = 0, y = 0, rowH = 0;
    for (const b of blocks) {
      if (x > 0 && x + b.fw > rowW) { x = 0; y += rowH + GAP; rowH = 0; }
      const ox = x + b.pad, oy = y + b.pad + (framed ? LABEL : 0);
      for (const [id, p] of b.pos) if (visibleIds.has(id)) out.set(id, { x: p.x + ox, y: p.y + oy });
      x += b.fw + GAP;
      rowH = Math.max(rowH, b.fh);
    }
    return out;
  }

  return { compute, PAD, LABEL };
})();
