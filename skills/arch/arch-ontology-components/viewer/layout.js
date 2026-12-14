"use strict";
/* layout.js: box content and sizes per detail level, positions, cut text and trace marks — no DOM. */
const Layout = (() => {
  const W = 210, H = 46, ROW = 18, MAX = 460, PADX = 12, CH = 7, GAPX = 120, GAPY = 14, TOP = 50, LEFT = 30;
  const LEVELS = ["names", "contract", "signatures"];
  /* The text cut to fit a box of px pixels, ending in "…" when cut. */
  function cut(text, px) {
    const n = Math.max(2, Math.floor((px - 2 * PADX) / CH));
    return text.length > n ? text.slice(0, n - 1) + "…" : text;
  }
  function rowsOf(node, level) {
    if (node.kind !== "component" || level === "names") return [];
    return ((node.ref && node.ref.contract) || []).map((e) => ({
      full: level === "signatures" ? e.signature.text : e.name, method: node.ref.name + "." + e.name }));
  }
  /* Per node id: width, height and the method rows the box shows at this level. */
  function sizes(graph, level) {
    const out = {};
    for (const col of graph.cols) for (const n of col.nodes) {
      const rows = rowsOf(n, level);
      const longest = Math.max(0, ...rows.map((r) => r.full.length));
      const w = level === "signatures" && rows.length ? Math.min(MAX, Math.max(W, longest * CH + 2 * PADX)) : W;
      out[n.id] = { w, h: H + rows.length * ROW, rows: rows.map((r) => ({ text: cut(r.full, w), full: r.full, method: r.method })) };
    }
    return out;
  }
  /* Columns left to right; each column as wide as its widest box; boxes stacked by their heights. */
  function place(graph, boxes) {
    const pos = {};
    let x = LEFT, height = 0;
    const cols = [];
    for (const col of graph.cols) {
      let y = TOP, width = W;
      for (const n of col.nodes) {
        const b = boxes[n.id] || { w: W, h: H };
        pos[n.id] = { x, y };
        y += b.h + GAPY;
        width = Math.max(width, b.w);
      }
      cols.push({ title: col.title, count: col.nodes.length, x, w: width });
      height = Math.max(height, y);
      x += width + GAPX;
    }
    return { pos, cols, bounds: { x: 0, y: 0, w: Math.max(W, x - GAPX + LEFT), h: height + 20 } };
  }
  /* The nodes, edges and methods one operation's chain reaches. */
  function marks(data, op) {
    const chain = data.chains[op];
    const t = chain && Model.trace(data, op);
    if (!t) return { nodes: [], edges: [], methods: [] };
    return { nodes: [...t.nodes].sort(), edges: [...t.edges].sort(), methods: [op, ...chain.reaches] };
  }
  const DATA_FILL = "#4472C4";
  function ink(fill) { return null; }
  function look(node, data) { return { fill: null, ink: null, shape: "box" }; }
  function legend(data) { return []; }
  function cylinder(w, h) { return ""; }
  return { W, H, ROW, MAX, LEVELS, DATA_FILL, sizes, cut, place, marks, ink, look, legend, cylinder };
})();
