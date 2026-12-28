"use strict";
/* draw.js: columns of content-sized boxes, a cylinder for each schema, and curved edges in one SVG; knows geometry, not interaction. */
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
  /* The shape of a schema: the body of a cylinder and its lid. */
  function cylinder(g, w, h) {
    const r = Layout.LID, x = w / 2;
    el("path", { d: `M0,${r} V${h - r} A${x},${r} 0 0 0 ${w},${h - r} V${r}`, class: "cyl" }, g);
    el("ellipse", { cx: x, cy: r, rx: x, ry: r, class: "cyl" }, g);
  }
  /* Call `act` on a click, Enter or Space. */
  function button(g, act) {
    g.addEventListener("click", (ev) => { ev.stopPropagation(); if (ev.detail < 2) act(); });  // a double click is one press
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); ev.stopPropagation(); act(); } });
  }
  function render(svg, graph, sizes, placed, onNode, data, onAll) {
    svg.textContent = "";
    const root = el("g", { id: "root" }, svg);
    for (const c of placed.cols) el("text", { x: c.x + c.w / 2, y: 32, class: "colhead" }, root, c.title + " (" + c.count + ")");
    const edgeEls = new Map();
    for (const e of graph.edges) {
      const a = placed.pos[e.from], b = placed.pos[e.to];
      if (!a || !b) continue;
      const p = el("path", { d: path(a, sizes[e.from].w, b, sizes[e.to].w), class: "edge " + e.prov + (e.bad ? " bad" : "") }, root);
      el("title", {}, p, Layout.edgeTitle(e));
      edgeEls.set(e.from + ">" + e.to, p);
    }
    const nodeEls = new Map(), rowEls = new Map();
    for (const col of graph.cols) for (const n of col.nodes) {
      const p = placed.pos[n.id], b = sizes[n.id];
      const look = Layout.look(n, data);
      const schema = n.kind === "schema", down = schema ? Layout.LID + 5 : 0, name = schema ? Layout.ARROWS[n.state] + " " + n.label : n.label;
      const styled = look.fill && n.kind === "component";
      const g = el("g", { class: "node " + n.kind + (n.unclassified ? " unclassified" : "") + (styled ? " styled" : ""), transform: `translate(${p.x},${p.y})`, tabindex: "0", role: "button",
        ...(schema ? { "aria-expanded": String(n.state !== "closed"), "aria-label": "schema " + n.label + ", " + n.sub } : {}) }, root);
      if (look.fill) { g.style.setProperty("--role-fill", look.fill); g.style.setProperty("--role-ink", look.ink); }
      if (look.shape === "cylinder") cylinder(g, b.w, b.h); else el("rect", { width: b.w, height: b.h }, g);
      el("text", { x: 10, y: 19 + down, class: "name" }, g, Layout.cut(name, b.w));
      el("text", { x: 10, y: 35 + down, class: "sub" }, g, n.sub);
      b.rows.forEach((r, i) => {
        const t = el("text", { x: 14, y: Layout.H + i * Layout.ROW + 8, class: "row" }, g, r.text);
        el("title", {}, t, r.full);
        if (!rowEls.has(r.method)) rowEls.set(r.method, []);
        rowEls.get(r.method).push(t);
      });
      el("text", { x: b.w / 2, y: b.h / 2 + 6 + down / 2, class: "biglabel", "text-anchor": "middle" }, g, Layout.cut(name, b.w));
      el("title", {}, g, schema ? n.label + ": " + n.total + (n.total === 1 ? " table" : " tables") + " that this codebase uses, not all tables of the database" : n.label);
      button(g, () => onNode(n.id));
      if (n.state === "focused") {  // next to the cylinder and not in it: a button has no button inside
        const all = el("g", { class: "all", "data-schema": n.id, transform: `translate(${p.x},${p.y})`, tabindex: "0", role: "button", "aria-label": `show all ${n.total} tables of ${n.label}` }, root);
        el("text", { x: b.w - 10, y: 35 + down, "text-anchor": "end" }, all, "show all");
        button(all, () => onAll(n.id));
      }
      nodeEls.set(n.id, g);
    }
    return { root, nodeEls, edgeEls, rowEls };
  }
  return { render };
})();
