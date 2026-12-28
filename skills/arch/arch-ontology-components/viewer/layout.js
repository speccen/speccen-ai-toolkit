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
  /* The nodes, edges and methods one method's chain reaches. */
  function marks(data, op) {
    const chain = Model.chainOf(data, op);
    const t = chain && Model.trace(data, op);
    if (!t) return { nodes: [], edges: [], methods: [] };
    return { nodes: [...t.nodes].sort(), edges: [...t.edges].sort(), methods: [op, ...chain.reaches] };
  }
  /* The components that call component `name`: node ids and the edge keys from them to it. */
  function consumers(data, name) {
    const from = [...new Set(data.calls.filter((c) => c.to_component === name && c.from_component !== name).map((c) => c.from_component))].sort();
    return { nodes: from.map((f) => "c:" + f), edges: from.map((f) => "c:" + f + ">c:" + name) };
  }
  /* The steps of one method's chain that are in hidden groups: their number, and the names of these groups. A step is a
     method, a table or an API that the chain reaches. */
  function hiddenSteps(data, op, hidden) {
    const chain = Model.chainOf(data, op);
    if (!chain) return { count: 0, groups: [] };
    const steps = [...chain.reaches.map((m) => Model.groupOf(data, "c:" + m.split(".")[0])), ...chain.tables.map(() => "tables"), ...chain.apis.map(() => "apis")];
    const out = steps.filter((g) => hidden.includes(g));
    return { count: out.length, groups: legend(data).filter((e) => out.includes(e.group)).map((e) => e.label) };
  }
  /* The sidebar list: per role, the components that match q, each with its contract methods. Without a search, the hidden
     roles are left out; a search finds their components too. */
  function contractList(data, q, hidden) {
    q = (q || "").toLowerCase();
    const hit = (s) => !!q && String(s).toLowerCase().includes(q);
    const out = [];
    for (const role of data.roles) {
      const off = (hidden || []).includes("role:" + role);
      if (off && !q) continue;
      const comps = [];
      for (const c of data.components) {
        if (c.role !== role) continue;
        const methods = (c.contract || []).map((e) => ({ name: e.name, key: c.name + "." + e.name, text: e.signature ? e.signature.text : "", hit: hit(e.name) }));
        if (!q || hit(c.name) || methods.some((x) => x.hit)) comps.push({ name: c.name, inferred: (c.contract || []).some((e) => e.provenance === "inferred"), methods });
      }
      if (comps.length) out.push({ role, hidden: off, components: comps });
    }
    return out;
  }
  /* The sidebar list as escaped HTML. */
  function paneHtml(data, q, hidden) {
    const esc = Core.esc;
    return contractList(data, q, hidden).map((s) => `<h3>${esc(s.role)}${s.hidden ? " (hidden)" : ""}</h3>` + s.components.map((c) =>
      `<details class="comp" open><summary><a href="#c=${esc(c.name)}" data-c="${esc(c.name)}">${esc(c.name)}</a> <span class="sub">${c.methods.length}</span></summary>`
      + (c.methods.length
        ? c.methods.map((m) => `<a class="meth${m.hit ? " hit" : ""}" href="#o=${esc(m.key)}" data-op="${esc(m.key)}" title="${esc(m.text || m.key)}">${esc(m.name)}</a>`).join("")
        : `<p class="none">no contract methods</p>`)
      + `</details>`).join("")).join("");
  }
  const DATA_FILL = "#4472C4", HEX = /^#[0-9A-Fa-f]{6}$/;
  /* Black or white, whichever has the higher contrast with fill (WCAG relative luminance); null for no colour. */
  function ink(fill) {
    if (typeof fill !== "string" || !HEX.test(fill)) return null;
    const lin = (i) => { const c = parseInt(fill.slice(i, i + 2), 16) / 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    const l = 0.2126 * lin(1) + 0.7152 * lin(3) + 0.0722 * lin(5);
    return (l + 0.05) / 0.05 >= 1.05 / (l + 0.05) ? "#000000" : "#FFFFFF";
  }
  /* Fill, text colour and shape of a node: tables are boxes in DATA_FILL; a component takes its role's style. */
  function look(node, data) {
    if (node.kind === "table") return { fill: DATA_FILL, ink: ink(DATA_FILL), shape: "box" };
    const style = node.kind === "component" && node.ref && ((data && data.role_styles) || {})[node.ref.role];
    const fill = style && ink(style.fill) ? style.fill : null;
    return { fill, ink: fill && ink(fill), shape: "box" };
  }
  /* The legend: every role in taxonomy order, then the tables and the APIs, each with its group and the number of its boxes.
     A role without a style has no fill. */
  function legend(data) {
    const styles = (data && data.role_styles) || {};
    const out = data.roles.map((r) => ({ group: "role:" + r, label: r, fill: styles[r] && ink(styles[r].fill) ? styles[r].fill : null, shape: "box",
      count: data.components.filter((c) => c.role === r).length }));
    const tables = new Set(data.data_links.map((d) => d.schema + "." + d.table)).size, apis = new Set(data.api_links.map((a) => a.api)).size;
    out.push({ group: "tables", label: "Tables", fill: DATA_FILL, shape: "box", count: tables });
    if (apis) out.push({ group: "apis", label: "External APIs", fill: null, shape: "box", count: apis });
    return out;
  }
  return { W, H, ROW, MAX, LEVELS, DATA_FILL, sizes, cut, place, marks, ink, look, legend, hiddenSteps, consumers, contractList, paneHtml };
})();
