"use strict";
/* draw.js: columns of content-sized boxes and curved edges in one SVG; knows geometry, not interaction. */
const Draw = (() => {
  const el = Core.svg;
  function path(a, wa, b, wb) {
    const H = Layout.H;
    const forward = b.x > a.x;
    const x1 = forward ? a.x + wa : a.x, y1 = a.y + H / 2, x2 = forward ? b.x : b.x + wb, y2 = b.y + H / 2;
    if (a.x === b.x) { const xo = a.x + wa, dx = 60; return `M${xo},${y1} C${xo + dx},${y1} ${xo + dx},${y2} ${xo},${y2}`; }
    const dx = Math.max(40, Math.abs(x2 - x1) / 2) * (forward ? 1 : -1);
    return `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}`;
  }
  function render(svg, graph, sizes, placed, onNode, data) {
    svg.textContent = "";
    const root = el("g", { id: "root" }, svg);
    for (const c of placed.cols) el("text", { x: c.x + c.w / 2, y: 32, class: "colhead" }, root, c.title + " (" + c.count + ")");
    const edgeEls = new Map();
    for (const e of graph.edges) {
      const a = placed.pos[e.from], b = placed.pos[e.to];
      if (!a || !b) continue;
      const p = el("path", { d: path(a, sizes[e.from].w, b, sizes[e.to].w), class: "edge " + e.prov + (e.bad ? " bad" : "") }, root);
      el("title", {}, p, e.from.slice(2) + " → " + e.to.slice(2) + " (" + e.prov + (e.bad ? ", not allowed" : "") + ")");
      edgeEls.set(e.from + ">" + e.to, p);
    }
    const nodeEls = new Map(), rowEls = new Map();
    for (const col of graph.cols) for (const n of col.nodes) {
      const p = placed.pos[n.id], b = sizes[n.id];
      const look = Layout.look(n, data);
      const styled = look.fill && n.kind === "component";
      const g = el("g", { class: "node " + n.kind + (n.unclassified ? " unclassified" : "") + (styled ? " styled" : ""), transform: `translate(${p.x},${p.y})`, tabindex: "0" }, root);
      if (look.fill) { g.style.setProperty("--role-fill", look.fill); g.style.setProperty("--role-ink", look.ink); }
      const dy = look.shape === "cylinder" ? 4 : 0;
      if (look.shape === "cylinder") el("path", { d: Layout.cylinder(b.w, b.h), class: "shape" }, g);
      else el("rect", { width: b.w, height: b.h }, g);
      el("text", { x: 10, y: 19 + dy, class: "name" }, g, Layout.cut(n.label, b.w));
      el("text", { x: 10, y: 35 + dy, class: "sub" }, g, n.sub);
      b.rows.forEach((r, i) => {
        const t = el("text", { x: 14, y: Layout.H + i * Layout.ROW + 8, class: "row" }, g, r.text);
        el("title", {}, t, r.full);
        if (!rowEls.has(r.method)) rowEls.set(r.method, []);
        rowEls.get(r.method).push(t);
      });
      el("text", { x: b.w / 2, y: b.h / 2 + 6, class: "biglabel", "text-anchor": "middle" }, g, Layout.cut(n.label, b.w));
      el("title", {}, g, n.label);
      g.addEventListener("click", (ev) => { ev.stopPropagation(); onNode(n.id); });
      g.addEventListener("keydown", (ev) => { if (ev.key === "Enter") onNode(n.id); });
      nodeEls.set(n.id, g);
    }
    return { root, nodeEls, edgeEls, rowEls };
  }
  return { render };
})();
