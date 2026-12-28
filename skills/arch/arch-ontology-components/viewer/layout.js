"use strict";
/* layout.js: box content and sizes per detail level, positions, cut text and trace marks — no DOM. */
const Layout = (() => {
  const W = 210, H = 46, ROW = 18, MAX = 460, PADX = 12, CH = 7, GAPX = 120, GAPY = 14, TOP = 50, LEFT = 30, LID = 7, INDENT = 16;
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
      if (n.kind === "schema") { out[n.id] = { w: W, h: H + 2 * LID, rows: [] }; continue; }
      if (n.inside) { out[n.id] = { w: W - INDENT, h: H, rows: [] }; continue; }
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
        pos[n.id] = { x: n.inside ? x + INDENT : x, y };
        y += b.h + GAPY;
        width = Math.max(width, b.w);
      }
      cols.push({ title: col.title, count: col.count === undefined ? col.nodes.length : col.count, x, w: width });
      height = Math.max(height, y);
      x += width + GAPX;
    }
    return { pos, cols, bounds: { x: 0, y: 0, w: Math.max(W, x - GAPX + LEFT), h: height + 20 } };
  }
  /* The arrow of a schema: closed, open, or focused on some of its tables. */
  const ARROWS = { closed: "▶", focused: "▽", open: "▼" };
  /* The tooltip of an edge; for an edge to a schema, also the number of tables and the first ten names. */
  function edgeTitle(e) {
    const name = e.from.slice(2) + " → " + (e.tables ? e.label : e.to.slice(2)) + " (" + e.prov + (e.bad ? ", not allowed" : "") + ")";
    if (!e.tables) return name;
    const n = e.tables.length, first = e.items.map((d) => d.table).filter((t, i, all) => all.indexOf(t) === i).slice(0, 10);
    return name + ", " + n + (n === 1 ? " table: " : " tables: ") + first.join(", ") + (n > 10 ? " and " + (n - 10) + " more" : "");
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
  /* The nodes and edges to mark for a selection in a grouped graph: the chain of a method; the consumers of a component and its
     tables; the components that use a table; the components that exchange a model, and its table. The schema of a marked table
     is marked too, and it stands for a table that is not shown. */
  function marked(data, graph, x) {
    const tables = Model.concerns(data, x);
    let nodes = [...tables], edges = [];
    if (x.op) ({ nodes, edges } = marks(data, x.op));
    else if (x.model) nodes.push(...((data.models.find((m) => m.name === x.model) || {}).exchanged || []).map((e) => "c:" + e.method.split(".")[0]));
    else if (x.sel && x.sel.startsWith("t:")) {
      const users = data.data_links.filter((d) => "t:" + (d.schema ? d.schema + "." + d.table : d.table) === x.sel).map((d) => "c:" + d.component);
      nodes = users;
      edges = users.map((u) => u + ">" + x.sel);
    } else if (x.sel && x.sel.startsWith("c:")) {
      const users = consumers(data, x.sel.slice(2));
      nodes.push(...users.nodes);
      edges = [...users.edges, ...tables.map((t) => x.sel + ">" + t)];
    }
    const at = (id) => graph.stand[id] || id;
    const inside = new Map(graph.cols.flatMap((c) => c.nodes.filter((n) => n.inside).map((n) => [n.id, n.inside])));
    nodes = [...nodes.map(at), ...tables.map((t) => inside.get(t) || at(t))];
    edges = edges.map((k) => { const i = k.indexOf(">"); return k.slice(0, i) + ">" + at(k.slice(i + 1)); });
    return { nodes: [...new Set(nodes)].sort(), edges: [...new Set(edges)].sort() };
  }
  /* The view after a box moved from `before` to `after` in the diagram: the box keeps its place on the screen, and is then moved
     only as far as necessary to be in sight. The zoom does not change. `before` is null for a box that was not shown. */
  function keep(view, stage, before, after, box) {
    const EDGE = 20, k = view.k;
    let x = view.x + (before ? (before.x - after.x) * k : 0), y = view.y + (before ? (before.y - after.y) * k : 0);
    const into = (v, at, size, room) => {  // a box that is larger than the stage has to fill it
      const a = EDGE - at * k, b = room - EDGE - (at + size) * k;
      return Core.clamp(v, Math.min(a, b), Math.max(a, b));
    };
    return { x: into(x, after.x, box.w, stage.w), y: into(y, after.y, box.h, stage.h), k };
  }
  /* The box to bring in sight for a selection: `box` together with the `others`, on each axis where they fit in the stage. */
  function around(box, others, stage, k) {
    const all = [box, ...others], room = { w: stage.w - 40, h: stage.h - 40 };
    const x = Math.min(...all.map((b) => b.x)), y = Math.min(...all.map((b) => b.y));
    const w = Math.max(...all.map((b) => b.x + b.w)) - x, h = Math.max(...all.map((b) => b.y + b.h)) - y;
    const wide = w * k <= room.w, high = h * k <= room.h;
    return { x: wide ? x : box.x, y: high ? y : box.y, w: wide ? w : box.w, h: high ? h : box.h };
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
  /* The tables of the sidebar per schema, in order; `q` filters on the full name. Hidden tables are listed only for a search. */
  function tableGroups(data, q, hidden) {
    const off = hidden.includes("tables"), find = (q || "").toLowerCase(), groups = new Map();
    if (off && !find) return [];
    for (const d of data.data_links) {
      const schema = d.schema || "", key = d.schema ? d.schema + "." + d.table : d.table;
      if (!key.toLowerCase().includes(find)) continue;
      if (!groups.has(schema)) groups.set(schema, new Map());
      groups.get(schema).set(key, d.table);
    }
    return [...groups].map(([schema, tables]) => ({ schema, label: schema || "(no schema)", hidden: off, tables: [...tables].map(([key, name]) => ({ key, name })).sort((a, b) => (a.key < b.key ? -1 : 1)) }))
      .sort((a, b) => (a.label < b.label ? -1 : 1));
  }
  /* The same as HTML; the groups are open for a search only. */
  function tablesHtml(data, q, hidden) {
    const esc = Core.esc, groups = tableGroups(data, q, hidden);
    if (!groups.length) return "";
    return `<h3>Tables${groups[0].hidden ? " (hidden)" : ""}</h3>` + groups.map((g) =>
      `<details class="comp"${q ? " open" : ""}><summary><span class="schema">${esc(g.label)}</span> <span class="sub">${g.tables.length}</span></summary>`
      + g.tables.map((t) => `<a class="meth" href="#" data-t="${esc(t.key)}" title="${esc(t.key)}">${esc(t.name)}</a>`).join("") + `</details>`).join("");
  }
  const DATA_FILL = "#4472C4", HEX = /^#[0-9A-Fa-f]{6}$/;
  /* Black or white, whichever has the higher contrast with fill (WCAG relative luminance); null for no colour. */
  function ink(fill) {
    if (typeof fill !== "string" || !HEX.test(fill)) return null;
    const lin = (i) => { const c = parseInt(fill.slice(i, i + 2), 16) / 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    const l = 0.2126 * lin(1) + 0.7152 * lin(3) + 0.0722 * lin(5);
    return (l + 0.05) / 0.05 >= 1.05 / (l + 0.05) ? "#000000" : "#FFFFFF";
  }
  /* Fill, text colour and shape of a node: tables are boxes in DATA_FILL, and a schema is a cylinder in the same colour; a component takes its role's style. */
  function look(node, data) {
    if (node.kind === "table") return { fill: DATA_FILL, ink: ink(DATA_FILL), shape: "box" };
    if (node.kind === "schema") return { fill: DATA_FILL, ink: ink(DATA_FILL), shape: "cylinder" };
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
  return { W, H, ROW, MAX, LID, LEVELS, ARROWS, edgeTitle, DATA_FILL, sizes, cut, place, marks, ink, look, legend, marked, keep, around, hiddenSteps, consumers, contractList, paneHtml, tableGroups, tablesHtml };
})();
