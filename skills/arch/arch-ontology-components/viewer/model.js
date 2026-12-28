"use strict";
/* model.js: components.json → columns of nodes and aggregated edges, the schemas of the tables, and the groups that a person shows or hides:
   "role:<name>" for each role, "tables" and "apis". */
const Model = (() => {
  const prov = (p) => (p === "certified" ? 3 : p === "declared" ? 2 : 1);
  function build(data) {
    const cols = [];
    for (const role of data.roles) {
      const comps = data.components.filter((c) => c.role === role);
      if (comps.length) cols.push({ group: "role:" + role, title: role, nodes: comps.map((c) => ({ id: "c:" + c.name, kind: "component", label: c.name,
        sub: c.operations.length ? c.operations.length + " operations" : "", ref: c, unclassified: role === "unclassified" })) });
    }
    const tables = [...new Set(data.data_links.map((d) => d.schema ? d.schema + "." + d.table : d.table))].sort();
    const schemaOf = new Map(data.data_links.map((d) => [d.schema ? d.schema + "." + d.table : d.table, d.schema || ""]));
    if (tables.length) cols.push({ group: "tables", title: "Tables", nodes: tables.map((t) => ({ id: "t:" + t, kind: "table", label: t, schema: schemaOf.get(t),
      sub: data.data_links.filter((d) => (d.schema ? d.schema + "." + d.table : d.table) === t).map((d) => d.match).filter(Boolean)[0] || "" })) });
    const apis = [...new Set(data.api_links.map((a) => a.api))].sort();
    if (apis.length) cols.push({ group: "apis", title: "External APIs", nodes: apis.map((a) => ({ id: "a:" + a, kind: "api", label: a,
      sub: (data.api_links.find((x) => x.api === a) || {}).host || "" })) });
    const edges = new Map();
    const add = (from, to, p, bad, item) => {
      const k = from + ">" + to;
      const e = edges.get(k) || { from, to, prov: p, bad: false, items: [] };
      if (prov(p) < prov(e.prov)) e.prov = p;
      e.bad = e.bad || bad;
      e.items.push(item);
      edges.set(k, e);
    };
    for (const c of data.calls) add("c:" + c.from_component, "c:" + c.to_component, c.provenance, c.allowed === false, c);
    for (const d of data.data_links) add("c:" + d.component, "t:" + (d.schema ? d.schema + "." + d.table : d.table), d.provenance, false, d);
    for (const a of data.api_links) add("c:" + a.component, "a:" + a.api, a.provenance, false, a);
    return { cols, edges: [...edges.values()] };
  }
  /* The graph without the hidden groups: their columns, and the edges from and to their boxes. */
  function shown(graph, hidden) {
    const cols = graph.cols.filter((c) => !hidden.includes(c.group));
    const ids = new Set(cols.flatMap((c) => c.nodes.map((n) => n.id)));
    return { cols, edges: graph.edges.filter((e) => ids.has(e.from) && ids.has(e.to)) };
  }
  /* The graph with one node per schema in front of its tables. `state` has the schemas that a person opened (`open`) and the
     tables that the selection concerns (`focus`). A schema is open (all its tables), focused (only those tables) or closed.
     The edges to the tables that are not shown are one edge per component to the schema; `stand` has the schema node that
     stands for each of these tables. */
  function grouped(graph, state) {
    const stand = {}, names = {};
    const cols = graph.cols.map((col) => {
      if (col.group !== "tables") return col;
      const schemas = new Map();
      for (const n of col.nodes) schemas.set(n.schema, [...(schemas.get(n.schema) || []), n]);
      const nodes = [...schemas].map(([schema, tables]) => {
        const id = "s:" + schema, label = schema || "(no schema)", total = tables.length;
        const open = state.open.includes(schema), focus = tables.filter((t) => state.focus.includes(t.id)), show = open ? tables : focus;
        for (const t of tables) if (!show.includes(t)) stand[t.id] = id;
        names[id] = label;
        return [{ id, kind: "schema", schema, label, total, state: open ? "open" : focus.length ? "focused" : "closed",
          sub: (open || !focus.length ? "" : focus.length + " of ") + total + (total === 1 ? " table" : " tables") }, ...show.map((t) => ({ ...t, inside: id }))];
      }).sort((a, b) => (a[0].label < b[0].label ? -1 : 1));
      return { ...col, count: col.nodes.length, nodes: nodes.flat() };
    });
    const edges = [], joined = new Map();
    for (const e of graph.edges) {
      const to = stand[e.to], k = e.from + ">" + to, all = joined.get(k);
      if (!to) edges.push(e);
      else if (!all) { joined.set(k, { ...e, to, label: names[to], items: [...e.items], tables: [e.to] }); edges.push(joined.get(k)); }
      else {
        if (prov(e.prov) < prov(all.prov)) all.prov = e.prov;
        all.bad = all.bad || e.bad;
        all.items.push(...e.items);
        all.tables.push(e.to);
      }
    }
    return { cols, edges, stand };
  }
  /* The schemas of the tables in a graph, in order. */
  const tablesOf = (graph) => (graph.cols.find((c) => c.group === "tables") || { nodes: [] }).nodes;
  const schemas = (graph) => [...new Set(tablesOf(graph).map((t) => t.schema))].sort();
  /* The state after a press on a schema: a closed one opens, an open or a focused one closes. */
  function press(graph, state, schema) {
    const mine = tablesOf(graph).filter((t) => t.schema === schema).map((t) => t.id);
    if (!state.open.includes(schema) && !state.focus.some((t) => mine.includes(t))) return openSchema(state, schema);
    return { open: state.open.filter((s) => s !== schema), focus: state.focus.filter((t) => !mine.includes(t)) };
  }
  const openSchema = (state, schema) => ({ open: state.open.includes(schema) ? state.open : [...state.open, schema], focus: state.focus });
  /* The tables that a selection concerns, as node ids: those of a component, of the chain of a method (`op`), of a model, or
     the table itself. */
  function concerns(data, x) {
    const id = (d) => "t:" + (d.schema ? d.schema + "." + d.table : d.table);
    if (x.op) { const t = trace(data, x.op); return t ? [...t.nodes].filter((n) => n.startsWith("t:")) : []; }
    if (x.model) {
      const names = [x.model, ...data.model_links.filter((l) => l.model === x.model).map((l) => l.entity)];
      const linked = new Set(data.data_links.map(id));
      return [...new Set(data.models.filter((m) => names.includes(m.name) && m.entity && m.table).map(id))].filter((t) => linked.has(t));
    }
    if (!x.sel) return [];
    if (x.sel.startsWith("t:")) return [x.sel];
    return [...new Set(data.data_links.filter((d) => "c:" + d.component === x.sel).map(id))];
  }
  /* The group of a node id; null for a component that is not in the data. */
  function groupOf(data, id) {
    if (id.startsWith("t:") || id.startsWith("s:")) return "tables";
    if (id.startsWith("a:")) return "apis";
    const c = data.components.find((x) => "c:" + x.name === id);
    return c ? "role:" + c.role : null;
  }
  /* The groups that are hidden when the page opens: the last choice of the person, else those of the taxonomy. A file
     without `hidden_roles` shows every role. */
  function firstHidden(data, kept) {
    const all = [...data.roles.map((r) => "role:" + r), "tables", "apis"];
    const first = Array.isArray(kept) ? kept : (data.hidden_roles || []).map((r) => "role:" + r);
    return all.filter((g) => first.includes(g));
  }
  /* The schemas that are open when the page opens: those that the person opened before and that still exist. */
  const firstOpen = (graph, kept) => schemas(graph).filter((s) => Array.isArray(kept) && kept.includes(s));
  /* The node ids and edge keys of one method's chain. */
  function trace(data, op) {
    const chain = chainOf(data, op);
    if (!chain) return null;
    const methods = new Set([op, ...chain.reaches]);
    const nodes = new Set([...methods].map((m) => "c:" + m.split(".")[0]));
    const edges = new Set();
    for (const c of data.calls) if (methods.has(c.from) && methods.has(c.to)) edges.add("c:" + c.from_component + ">c:" + c.to_component);
    for (const d of data.data_links) for (const m of d.methods) if (methods.has(d.component + "." + m)) {
      const t = "t:" + (d.schema ? d.schema + "." + d.table : d.table); nodes.add(t); edges.add("c:" + d.component + ">" + t); }
    for (const a of data.api_links) for (const m of a.methods) if (methods.has(a.component + "." + m)) {
      nodes.add("a:" + a.api); edges.add("c:" + a.component + ">a:" + a.api); }
    return { nodes, edges };
  }
  /* The chain of one method: method_chains when the file has it, else chains (operations only); null when none. */
  function chainOf(data, key) {
    const all = data.method_chains || data.chains || {};
    return Object.prototype.hasOwnProperty.call(all, key) ? all[key] : null;
  }
  return { build, shown, grouped, schemas, press, openSchema, concerns, groupOf, firstHidden, firstOpen, trace, chainOf };
})();
