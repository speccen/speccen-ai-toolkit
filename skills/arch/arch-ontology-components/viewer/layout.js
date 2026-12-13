"use strict";
/* layout.js: box content and sizes per detail level, positions, cut text and trace marks — no DOM. */
const Layout = (() => {
  const W = 210, H = 46, ROW = 18, MAX = 460;
  const sizes = (graph, level) => ({});
  const cut = (text, px) => text;
  const place = (graph, boxes) => ({ pos: {}, bounds: { x: 0, y: 0, w: 0, h: 0 } });
  const marks = (data, op) => ({ nodes: [], edges: [], methods: [] });
  return { W, H, ROW, MAX, sizes, cut, place, marks };
})();
