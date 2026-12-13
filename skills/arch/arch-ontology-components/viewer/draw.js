"use strict";
/* draw.js: columns of boxes and curved edges in one SVG, with pan and zoom. */
const Draw = (() => {
  const NS = "http://www.w3.org/2000/svg";
  const W = 210, H = 46, GAPX = 120, GAPY = 14, TOP = 50, LEFT = 30;
  const el = (name, attrs, parent) => { const n = document.createElementNS(NS, name);
    for (const k in attrs) n.setAttribute(k, attrs[k]); if (parent) parent.appendChild(n); return n; };
  function layout(graph) {
    const pos = new Map();
    graph.cols.forEach((col, i) => col.nodes.forEach((n, j) => pos.set(n.id, { x: LEFT + i * (W + GAPX), y: TOP + j * (H + GAPY), n })));
    const width = LEFT * 2 + graph.cols.length * W + (graph.cols.length - 1) * GAPX;
    const height = TOP + Math.max(1, ...graph.cols.map((c) => c.nodes.length)) * (H + GAPY) + 20;
    return { pos, width, height };
  }
  function path(a, b) {
    const forward = b.x > a.x;
    const x1 = forward ? a.x + W : a.x, y1 = a.y + H / 2, x2 = forward ? b.x : b.x + W, y2 = b.y + H / 2;
    if (a.x === b.x) { const xo = a.x + W, dx = 60; return `M${xo},${y1} C${xo + dx},${y1} ${xo + dx},${y2} ${xo},${y2}`; }
    const dx = Math.max(40, Math.abs(x2 - x1) / 2) * (forward ? 1 : -1);
    return `M${x1},${y1} C${x1 + dx},${y1} ${x2 - dx},${y2} ${x2},${y2}`;
  }
  function render(svg, graph, onNode) {
    svg.textContent = "";
    const L = layout(graph);
    const root = el("g", { id: "root" }, svg);
    graph.cols.forEach((col, i) => { const t = el("text", { x: LEFT + i * (W + GAPX) + W / 2, y: TOP - 18, class: "colhead" }, root);
      t.textContent = col.title + " (" + col.nodes.length + ")"; });
    const edgeEls = new Map();
    for (const e of graph.edges) {
      const a = L.pos.get(e.from), b = L.pos.get(e.to);
      if (!a || !b) continue;
      const p = el("path", { d: path(a, b), class: "edge " + e.prov + (e.bad ? " bad" : "") }, root);
      const tip = el("title", {}, p); tip.textContent = e.from.slice(2) + " → " + e.to.slice(2) + " (" + e.prov + (e.bad ? ", not allowed" : "") + ")";
      edgeEls.set(e.from + ">" + e.to, p);
    }
    const nodeEls = new Map();
    for (const [id, p] of L.pos) {
      const g = el("g", { class: "node " + p.n.kind + (p.n.unclassified ? " unclassified" : ""), transform: `translate(${p.x},${p.y})`, tabindex: "0" }, root);
      el("rect", { width: W, height: H }, g);
      const t = el("text", { x: 10, y: 19 }, g); t.textContent = p.n.label.length > 28 ? p.n.label.slice(0, 27) + "…" : p.n.label;
      const s = el("text", { x: 10, y: 35, class: "sub" }, g); s.textContent = p.n.sub;
      const tip = el("title", {}, g); tip.textContent = p.n.label;
      g.addEventListener("click", (ev) => { ev.stopPropagation(); onNode(id); });
      g.addEventListener("keydown", (ev) => { if (ev.key === "Enter") onNode(id); });
      nodeEls.set(id, g);
    }
    return { L, root, nodeEls, edgeEls };
  }
  function panZoom(svg, root, size) {
    let s = 1, tx = 0, ty = 0, drag = null;
    const apply = () => root.setAttribute("transform", `translate(${tx},${ty}) scale(${s})`);
    const fit = () => { const r = svg.getBoundingClientRect();
      s = Math.min(1.2, Math.max(0.15, Math.min(r.width / size.width, r.height / size.height)));
      tx = (r.width - size.width * s) / 2; ty = 10; apply(); };
    const zoom = (f, cx, cy) => { const ns = Math.min(4, Math.max(0.1, s * f)); tx = cx - (cx - tx) * ns / s; ty = cy - (cy - ty) * ns / s; s = ns; apply(); };
    svg.addEventListener("wheel", (ev) => { ev.preventDefault(); const r = svg.getBoundingClientRect();
      zoom(ev.deltaY < 0 ? 1.12 : 1 / 1.12, ev.clientX - r.left, ev.clientY - r.top); }, { passive: false });
    svg.addEventListener("pointerdown", (ev) => { drag = { x: ev.clientX - tx, y: ev.clientY - ty }; svg.classList.add("drag"); });
    window.addEventListener("pointermove", (ev) => { if (drag) { tx = ev.clientX - drag.x; ty = ev.clientY - drag.y; apply(); } });
    window.addEventListener("pointerup", () => { drag = null; svg.classList.remove("drag"); });
    const center = () => { const r = svg.getBoundingClientRect(); return [r.width / 2, r.height / 2]; };
    return { fit, zin: () => zoom(1.2, ...center()), zout: () => zoom(1 / 1.2, ...center()) };
  }
  return { render, panZoom };
})();
