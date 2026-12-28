"use strict";
/* model.js: components.json → columns of nodes and aggregated edges, and the groups that a person shows or hides:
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
    if (tables.length) cols.push({ group: "tables", title: "Tables", nodes: tables.map((t) => ({ id: "t:" + t, kind: "table", label: t,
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
  /* The group of a node id; null for a component that is not in the data. */
  function groupOf(data, id) {
    if (id.startsWith("t:")) return "tables";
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
  return { build, shown, groupOf, firstHidden, trace, chainOf };
})();
