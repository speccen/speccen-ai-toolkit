"use strict";
/* app.js: state, wiring and interaction — levels, hidden roles, open and focused schemas, zoom and pan, minimap, sidebar, trace, details,
   consumer highlight, deep link #c=<component>, #o=<Component.Method> or #m=<model>. */
(() => {
  const data = JSON.parse(document.getElementById("components-data").textContent);
  const $ = (id) => document.getElementById(id);
  const esc = Core.esc;
  const tag = (p, extra) => `<span class="tag ${esc(p)}${extra ? " " + extra : ""}">${esc(p)}</span>`;
  const svg = $("map"), stage = $("stage");
  const whole = Model.build(data);
  const store = Core.store(data.codebase);
  const models = data.models || [];
  const st = { level: Layout.LEVELS.includes(store.get("level")) ? store.get("level") : "contract",
               hidden: Model.firstHidden(data, store.get("hidden")), view: { x: 0, y: 0, k: 1 }, placed: null, sizes: {}, sel: null, op: null, model: null,
               open: Model.firstOpen(whole, store.get("open")), focus: [] };
  const current = () => Model.grouped(Model.shown(whole, st.hidden), st);
  let drawn = null, graph = current();

  $("title").textContent = data.codebase;
  document.title = data.codebase + " — components";
  const c = data.counts;
  $("meta").textContent = `taxonomy ${data.taxonomy} · ${c.components} components · ${c.contract_methods || 0} contract methods · ${c.operations} operations · ${models.length} models · ${c.data_links} data links · ${c.api_links} API links`
    + (data.data_store ? ` · data store ${data.data_store}` : "");

  const known = new Set(data.data_links.filter((d) => d.match === "exact" || d.match === "case-only").map((d) => d.schema + "." + d.table));
  const tableHref = (t) => data.data_store && known.has(t) ? `../../data-stores/${encodeURIComponent(data.data_store)}/view.html#t=${encodeURIComponent(t)}` : null;

  // ---------- view: zoom and pan ----------
  const stageSize = () => ({ w: stage.clientWidth, h: stage.clientHeight });
  const mini = Minimap.create($("minimap"), (x, y) => centerOn(x, y, st.view.k));
  function applyView() {
    const v = st.view;
    if (drawn) drawn.root.setAttribute("transform", `translate(${v.x},${v.y}) scale(${v.k})`);
    svg.classList.toggle("lod-low", v.k < 0.45);
    $("pct").textContent = Math.round(v.k * 100) + "%";
    const s = stageSize();
    mini.view(v, s.w, s.h);
  }
  function zoomAt(px, py, factor) {
    const v = st.view, k = Core.clamp(v.k * factor, 0.08, 4);
    v.x = px - (px - v.x) * (k / v.k); v.y = py - (py - v.y) * (k / v.k); v.k = k;
    applyView();
  }
  function fit() {
    const b = st.placed.bounds, s = stageSize();
    const k = Core.clamp(Math.min(s.w / b.w, s.h / b.h), 0.08, 1.2);
    st.view = { k, x: (s.w - b.w * k) / 2 - b.x * k, y: Math.max(10, (s.h - b.h * k) / 2) - b.y * k };
    applyView();
  }
  function centerOn(x, y, k) {
    const s = stageSize();
    st.view = { k, x: s.w / 2 - x * k, y: s.h / 2 - y * k };
    applyView();
  }
  function focusNode(id) {
    const p = st.placed.pos[id], b = st.sizes[id];
    if (!p) return;
    const s = stageSize();
    const k = Core.clamp(Math.min(s.w / (b.w + 240), s.h / (b.h + 160)), Math.max(st.view.k, 0.75), 1.6);
    centerOn(p.x + b.w / 2, p.y + b.h / 2, k);
  }
  stage.addEventListener("wheel", (ev) => {
    ev.preventDefault();
    const r = stage.getBoundingClientRect();
    zoomAt(ev.clientX - r.left, ev.clientY - r.top, ev.deltaY < 0 ? 1.12 : 1 / 1.12);
  }, { passive: false });
  let drag = null;
  svg.addEventListener("pointerdown", (ev) => {
    if (ev.button !== 0 || ev.target.closest(".node, .all")) return;
    drag = { sx: ev.clientX, sy: ev.clientY, vx: st.view.x, vy: st.view.y };
    svg.setPointerCapture(ev.pointerId); svg.classList.add("drag");
  });
  svg.addEventListener("pointermove", (ev) => {
    if (!drag) return;
    st.view.x = drag.vx + ev.clientX - drag.sx; st.view.y = drag.vy + ev.clientY - drag.sy;
    applyView();
  });
  const endDrag = () => { drag = null; svg.classList.remove("drag"); };
  svg.addEventListener("pointerup", endDrag);
  svg.addEventListener("pointercancel", endDrag);
  svg.addEventListener("dblclick", (ev) => {
    const at = document.elementFromPoint(ev.clientX, ev.clientY), g = at && at.closest(".node, .all");  // the first click may have drawn the boxes again
    if (g && (!g.dataset.id || g.dataset.id.startsWith("s:"))) return;
    if (g) focusNode(g.dataset.id);
    else { const r = stage.getBoundingClientRect(); zoomAt(ev.clientX - r.left, ev.clientY - r.top, 1.6); }
  });

  // ---------- drawing and marks ----------
  function rebuild(refit) {
    const on = svg.contains(document.activeElement) ? document.activeElement.dataset : {}, held = on.id || on.schema;
    st.sizes = Layout.sizes(graph, st.level);
    st.placed = Layout.place(graph, st.sizes);
    drawn = Draw.render(svg, graph, st.sizes, st.placed, (id) => select(id), data, (id) => schemasTo(Model.openSchema(st, id.slice(2)), id));
    st.looks = {};
    for (const col of graph.cols) for (const n of col.nodes) st.looks[n.id] = Layout.look(n, data);
    for (const [id, g] of drawn.nodeEls) g.dataset.id = id;
    for (const b of document.querySelectorAll("[data-level]")) b.setAttribute("aria-pressed", String(b.dataset.level === st.level));
    if (refit) fit(); else applyView();
    remark();
    const again = held && (drawn.nodeEls.get(held) || drawn.nodeEls.get(graph.stand[held]));
    if (again) again.focus({ preventScroll: true });
  }
  /* Draw the schemas again after a change of `open` or `focus`. The box `id` keeps its place on the screen; without one the view
     stays, unless no box is left in sight. */
  function redraw(state, id) {
    const before = st.placed.pos[id] || null;
    st.open = state.open; st.focus = state.focus;
    graph = current();
    rebuild(false);
    if (id) return sight(id, before);
    const v = st.view, s = stageSize(), first = graph.cols.flatMap((c) => c.nodes).find((n) => n.kind === "schema");
    const seen = Object.entries(st.placed.pos).some(([n, p]) => p.x * v.k + v.x < s.w && p.y * v.k + v.y < s.h
      && (p.x + st.sizes[n].w) * v.k + v.x > 0 && (p.y + st.sizes[n].h) * v.k + v.y > 0);
    if (!seen && first) sight(first.id);
  }
  function sight(id, before) {
    const p = st.placed.pos[id];
    if (!p) return;
    st.view = Layout.keep(st.view, stageSize(), before || null, p, st.sizes[id]);
    applyView();
  }
  /* The box of the selection in sight, with the tables that have the focus and their schemas. */
  function sightAll() {
    const boxOf = (id) => st.placed.pos[id] && { ...st.placed.pos[id], w: st.sizes[id].w, h: st.sizes[id].h };
    const box = boxOf(st.op ? "c:" + st.op.split(".")[0] : st.sel);
    if (!box) return;
    const shown = graph.cols.flatMap((c) => c.nodes).filter((n) => n.inside && st.focus.includes(n.id));
    const all = Layout.around(box, shown.flatMap((n) => [boxOf(n.id), boxOf(n.inside)]), stageSize(), st.view.k);
    st.view = Layout.keep(st.view, stageSize(), null, all, all);
    applyView();
  }
  /* The choice of the person for the schemas; the page keeps it. */
  function schemasTo(state, id) {
    store.set("open", state.open);
    redraw(state, id);
    syncSchemas();
  }
  function syncSchemas() {
    const all = Model.schemas(whole), off = st.hidden.includes("tables");
    $("schemas-open").disabled = off || all.every((s) => st.open.includes(s));
    $("schemas-close").disabled = off || !(st.open.length || st.focus.length);
  }
  /* Make `x` the selection: { sel } a node, { op } a method or { model }; its tables get the focus. */
  function pick(x) {
    reset();
    Object.assign(st, x);
    redraw({ open: st.open, focus: Model.concerns(data, x) }, st.op ? "c:" + st.op.split(".")[0] : st.sel);
    syncSchemas();
  }
  function clearMarks() {
    svg.classList.remove("tracing");
    for (const n of drawn.nodeEls.values()) n.classList.remove("hi", "sel");
    for (const e of drawn.edgeEls.values()) e.classList.remove("hi");
    for (const rows of drawn.rowEls.values()) for (const r of rows) r.classList.remove("hi");
    for (const a of document.querySelectorAll(".list a.on")) a.classList.remove("on");
  }
  function remark() {
    clearMarks();
    const m = Layout.marked(data, graph, st);
    if (st.op || m.nodes.length) {
      svg.classList.add("tracing");
      for (const id of m.nodes) { const n = drawn.nodeEls.get(id); if (n) n.classList.add("hi"); }
      for (const k of m.edges) { const e = drawn.edgeEls.get(k); if (e) e.classList.add("hi"); }
    }
    if (st.op) {
      for (const meth of Layout.marks(data, st.op).methods) for (const r of drawn.rowEls.get(meth) || []) r.classList.add("hi");
      for (const a of document.querySelectorAll(`.list a[data-op="${CSS.escape(st.op)}"]`)) a.classList.add("on");
    }
    if (st.sel) { const n = drawn.nodeEls.get(st.sel); if (n) n.classList.add("sel"); }
    mini.draw(st.placed.pos, st.sizes, st.placed.bounds, st.sel, st.looks);
  }
  function reset() { st.op = null; st.sel = null; st.model = null; }

  // ---------- roles, tables and APIs that a person shows or hides ----------
  function setHidden(groups) {
    st.hidden = groups;
    graph = current();
    list($("search").value);
    syncLegend();
    syncSchemas();
    rebuild(true);
  }
  /* The choice of the person; the page keeps it. A detail of something that is now hidden closes. */
  function choose(groups) {
    store.set("hidden", groups);
    const about = st.op ? "c:" + st.op.split(".")[0] : st.sel;
    if (about && groups.includes(Model.groupOf(data, about))) clearAll();
    setHidden(groups);
    if (st.op) trace(st.op);
  }
  /* Show the group of a node that a person opens; whether it was hidden. */
  function reveal(id) {
    const group = Model.groupOf(data, id);
    if (!st.hidden.includes(group)) return false;
    setHidden(st.hidden.filter((g) => g !== group));
    return true;
  }
  function syncLegend() {
    for (const box of $("role-legend").querySelectorAll("input")) {
      box.checked = !st.hidden.includes(box.value);
      box.parentElement.classList.toggle("off", !box.checked);
    }
    $("show-all").disabled = !st.hidden.length;
  }

  // ---------- details ----------
  const modelLink = (n) => `<a href="#m=${esc(n)}" data-m="${esc(n)}">${esc(n)}</a>`;
  const modelList = (names) => (names && names.length ? names.map(modelLink).join(", ") : "none");
  const sigLine = (sg) => {
    if (!sg) return "";
    const used = [...new Set([...sg.parameters.flatMap((p) => p.models), ...sg.returns.models])].sort();
    return `<code>${esc(sg.text)}</code>${used.length ? `<br><small>models ${modelList(used)}</small>` : ""}`;
  };
  function trace(op) {
    const ch = Model.chainOf(data, op);
    if (!ch) return;
    const shown = reveal("c:" + op.split(".")[0]);
    pick({ op });
    if (shown) focusNode("c:" + op.split(".")[0]);
    const away = Layout.hiddenSteps(data, op, st.hidden);
    history.replaceState(null, "", "#o=" + encodeURIComponent(op));
    const dot = op.indexOf("."), comp = op.slice(0, dot), opName = op.slice(dot + 1);
    const owner = data.components.find((x) => x.name === comp) || { operations: [], contract: [] };
    const o = owner.operations.find((x) => x.name === opName);
    const sigs = o ? [] : (owner.contract || []).filter((e) => e.name === opName && e.signature).map((e) => e.signature);
    const calls = data.calls.filter((k) => k.from === op || ch.reaches.includes(k.from));
    detail(`<h2>${esc(op)}</h2><p>${o ? "Operation" : "Method"} of <a href="#c=${esc(comp)}" data-c="${esc(comp)}">${esc(comp)}</a>${ch.cycle ? " · the chain has a cycle" : ""}</p>
      ${away.count ? `<p class="away">${away.count} ${away.count === 1 ? "step" : "steps"} of this chain ${away.count === 1 ? "is" : "are"} hidden in the diagram: ${esc(away.groups.join(", "))}.</p>` : ""}
      ${o && o.signature ? `<p>${sigLine(o.signature)}${o.contract ? `<br><small>contract <code>${esc(o.contract)}</code></small>` : ""}</p>` : ""}
      ${o ? `<p>Takes ${modelList(o.takes)} · returns ${modelList(o.returns)}</p>` : sigs.map((sg) => `<p>${sigLine(sg)}</p>`).join("")}
      <h3>Calls in the chain</h3><ul>${calls.map((k) => `<li><code>${esc(k.from)}</code> → <code>${esc(k.to)}</code> ${tag(k.provenance)}${k.allowed === false ? " " + tag("not allowed", "bad") : ""}${k.signature ? `<br><small><code>${esc(k.signature.text)}</code></small>` : ""}</li>`).join("") || "<li>none</li>"}</ul>
      <h3>Tables</h3><ul>${ch.tables.map((t) => `<li>${tableHref(t) ? `<a href="${esc(tableHref(t))}">${esc(t)}</a>` : `<code>${esc(t)}</code>`}</li>`).join("") || "<li>none</li>"}</ul>
      <h3>External APIs</h3><ul>${ch.apis.map((a) => `<li><code>${esc(a)}</code></li>`).join("") || "<li>none</li>"}</ul>`);
  }
  function select(id) {
    if (id.startsWith("c:")) return showComponent(id.slice(2));
    if (id.startsWith("s:")) return schemasTo(Model.press(whole, st, id.slice(2)), id);
    pick({ sel: id });
    if (id.startsWith("t:")) {
      const t = id.slice(2), links = data.data_links.filter((d) => (d.schema ? d.schema + "." + d.table : d.table) === t);
      detail(`<h2>${esc(t)}</h2><p>Table${tableHref(t) ? ` · <a href="${esc(tableHref(t))}">open in the data-store view</a>` : ""}</p>
        <h3>Used by</h3><ul>${links.map((d) => `<li><a href="#c=${esc(d.component)}" data-c="${esc(d.component)}">${esc(d.component)}</a> via <code>${esc(d.entity)}</code> (${esc(d.methods.join(", "))}) ${tag(d.provenance)}<br><small>${esc(d.mapping_reason)}; match ${esc(d.match || "n/a")}</small></li>`).join("")}</ul>`);
    } else {
      const a = id.slice(2), links = data.api_links.filter((x) => x.api === a);
      detail(`<h2>${esc(a)}</h2><p>External API${links[0] && links[0].host ? " · " + esc(links[0].host) : ""}</p>
        <h3>Used by</h3><ul>${links.map((x) => `<li><a href="#c=${esc(x.component)}" data-c="${esc(x.component)}">${esc(x.component)}</a> (${esc(x.methods.join(", "))}) ${tag(x.provenance)}<br><small>${esc(x.reason)}</small></li>`).join("")}</ul>`);
    }
  }
  function contractSection(comp) {
    const entries = comp.contract || [];
    if (!entries.length) return `<h3>Service contract</h3><ul><li>none</li></ul>`;
    const inferred = entries.every((e) => e.provenance === "inferred");
    return `<h3>Service contract</h3>${inferred ? `<p><small>${tag("inferred")} ${esc(entries[0].reason)}</small></p>` : ""}<ul>${entries.map((e) =>
      `<li>${sigLine(e.signature)}<br><small>${e.interface ? `<code>${esc(e.interface)}</code> · ` : ""}${esc(e.file)}:${e.line} ${tag(e.provenance)}</small></li>`).join("")}</ul>`;
  }
  function showComponent(name) {
    const comp = data.components.find((x) => x.name === name);
    if (!comp) return;
    const shown = reveal("c:" + name);
    pick({ sel: "c:" + name });
    if (shown) focusNode("c:" + name);
    history.replaceState(null, "", "#c=" + encodeURIComponent(name));
    const out = data.calls.filter((k) => k.from_component === name), inc = data.calls.filter((k) => k.to_component === name);
    const carried = (k) => (k.takes && k.takes.length) || (k.returns && k.returns.length)
      ? `<br><small>takes ${modelList(k.takes)} · returns ${modelList(k.returns)}</small>` : "";
    const callLi = (k) => `<li><code>${esc(k.from)}</code> → <code>${esc(k.to)}</code> ${tag(k.provenance)}${k.allowed === false ? " " + tag("not allowed", "bad") : ""}<br><small>${esc(k.reason)} · ${esc(k.file)}:${k.line}</small>${carried(k)}</li>`;
    detail(`<h2>${esc(name)}</h2><p>${esc(comp.role)} ${tag(comp.role_provenance || "unclassified")} — ${esc(comp.role_reason)}<br><small><code>${esc(comp.full_name)}</code> · ${esc(comp.file)}:${comp.line}</small></p>
      ${contractSection(comp)}
      ${comp.operations.length ? `<h3>Operations</h3><ul>${comp.operations.map((o) => `<li><a href="#o=${esc(name + "." + o.name)}" data-op="${esc(name + "." + o.name)}">${esc(o.name)}</a> <small>line ${o.line}</small>${o.signature ? `<br><small><code>${esc(o.signature.text)}</code></small>` : ""}</li>`).join("")}</ul>` : ""}
      <h3>Models exchanged</h3><ul>${models.filter((m) => m.exchanged.some((e) => e.method.split(".")[0] === name)).map((m) => `<li>${modelLink(m.name)} <small>${esc(m.exchanged.filter((e) => e.method.split(".")[0] === name).map((e) => e.method.split(".")[1] + " " + e.direction).join(", "))}</small></li>`).join("") || "<li>none</li>"}</ul>
      <h3>Calls out</h3><ul>${out.map(callLi).join("") || "<li>none</li>"}</ul>
      <h3>Calls in</h3><ul>${inc.map(callLi).join("") || "<li>none</li>"}</ul>
      <h3>Data</h3><ul>${data.data_links.filter((d) => d.component === name).map((d) => { const t = d.schema ? d.schema + "." + d.table : d.table;
        return `<li><code>${esc(d.entity)}</code> → ${tableHref(t) ? `<a href="${esc(tableHref(t))}">${esc(t)}</a>` : esc(t)} ${tag(d.provenance)}<br><small>${esc(d.mapping_reason)}; match ${esc(d.match || "n/a")}</small></li>`; }).join("") || "<li>none</li>"}</ul>
      <h3>External APIs</h3><ul>${data.api_links.filter((a) => a.component === name).map((a) => `<li><code>${esc(a.api)}</code> ${esc(a.host || "")} ${tag(a.provenance)}</li>`).join("") || "<li>none</li>"}</ul>`);
  }
  const attr = (a) => "[" + a.name + (a.arguments == null ? "" : "(" + a.arguments + ")") + "]";
  function showModel(name) {
    const m = models.find((x) => x.name === name);
    if (!m) return;
    pick({ model: name });
    history.replaceState(null, "", "#m=" + encodeURIComponent(name));
    const links = data.model_links.filter((l) => l.model === name || l.entity === name);
    const t = m.entity && m.table ? (m.schema ? m.schema + "." + m.table : m.table) : null;
    const rows = m.kind === "enum"
      ? `<h3>Members</h3><ul>${m.members.map((x) => `<li><code>${esc(x.name)}</code>${x.value != null ? " = " + esc(x.value) : ""}</li>`).join("") || "<li>none</li>"}</ul>`
      : `<h3>Properties</h3><ul>${m.properties.map((p) => `<li><code>${esc(p.name)}</code>: <code>${esc(p.type)}${p.nullable ? "?" : ""}</code>`
          + `${p.required ? " " + tag("required") : ""}${p.computed ? " " + tag("computed") : ""}`
          + `${p.attributes.length ? "<br><small><code>" + esc(p.attributes.map(attr).join(" ")) + "</code></small>" : ""}`
          + `${p.default ? "<br><small>default <code>" + esc(p.default) + "</code></small>" : ""}`
          + `${p.column ? "<br><small>column <code>" + esc(p.column) + "</code> " + tag(p.column_provenance) + "</small>" : ""}`
          + `${p.summary ? "<br><small>" + esc(p.summary) + "</small>" : ""}</li>`).join("") || "<li>none</li>"}</ul>`;
    detail(`<h2>${esc(name)}</h2><p>${esc(m.role)} ${tag(m.role_provenance || "unclassified")} — ${esc(m.role_reason)}<br><small><code>${esc(m.full_name)}</code> (${esc(m.kind)}) · ${esc(m.file)}:${m.line}</small></p>
      ${m.summary ? `<p>${esc(m.summary)}</p>` : ""}
      ${t ? `<p>Stored in ${tableHref(t) ? `<a href="${esc(tableHref(t))}">${esc(t)}</a>` : `<code>${esc(t)}</code>`} ${tag(m.mapping_provenance)} <small>match ${esc(m.match || "n/a")}</small></p>` : ""}
      ${links.length ? `<h3>Mapping</h3><ul>${links.map((l) => `<li>${modelLink(l.model)} → ${modelLink(l.entity)} ${tag(l.provenance)}<br><small>${esc(l.reason)}</small></li>`).join("")}</ul>` : ""}
      ${m.contains.length ? `<h3>Contains</h3><p>${modelList(m.contains)}</p>` : ""}
      ${rows}
      <h3>Exchanged</h3><ul>${m.exchanged.map((e) => `<li><code>${esc(e.method)}</code> ${esc(e.direction)}</li>`).join("") || "<li>only inside other models, or an entity</li>"}</ul>`);
  }
  function detail(html) {
    const d = $("detail");
    d.hidden = false;
    d.innerHTML = `<button class="close" type="button" aria-label="Close">×</button>` + html;
    d.querySelector(".close").onclick = () => clearAll();
    for (const a of d.querySelectorAll("a[data-c]")) a.onclick = (ev) => { ev.preventDefault(); showComponent(a.dataset.c); };
    for (const a of d.querySelectorAll("a[data-op]")) a.onclick = (ev) => { ev.preventDefault(); trace(a.dataset.op); };
    for (const a of d.querySelectorAll("a[data-m]")) a.onclick = (ev) => { ev.preventDefault(); showModel(a.dataset.m); };
    sightAll();
  }
  function clearAll() { pick({}); $("detail").hidden = true; history.replaceState(null, "", "#"); }

  // ---------- sidebar ----------
  function list(q) {
    q = (q || "").toLowerCase();
    const hit = (s) => !q || s.toLowerCase().includes(q);
    let html = Layout.paneHtml(data, q, st.hidden);
    for (const role of data.model_roles || []) {
      const ms = models.filter((m) => m.role === role && (hit(m.name) || m.properties.some((p) => hit(p.name))));
      if (ms.length) html += `<h3>Models · ${esc(role)}</h3>` + ms.map((m) => `<a href="#m=${esc(m.name)}" data-m="${esc(m.name)}">${esc(m.name)} <span class="sub">${m.kind === "enum" ? m.members.length + " members" : m.properties.length + " properties"}</span></a>`).join("");
    }
    html += Layout.tablesHtml(data, q, st.hidden);
    $("list").innerHTML = html || `<p class="hint" style="position:static;padding:8px 12px">No match.</p>`;
    for (const a of $("list").querySelectorAll("a[data-op]")) a.onclick = (ev) => { ev.preventDefault(); trace(a.dataset.op); };
    for (const a of $("list").querySelectorAll("a[data-c]")) a.onclick = (ev) => { ev.preventDefault(); showComponent(a.dataset.c); focusNode("c:" + a.dataset.c); };
    for (const a of $("list").querySelectorAll("a[data-m]")) a.onclick = (ev) => { ev.preventDefault(); showModel(a.dataset.m); };
    for (const a of $("list").querySelectorAll("a[data-t]")) a.onclick = (ev) => { ev.preventDefault(); const shown = reveal("t:" + a.dataset.t); select("t:" + a.dataset.t); if (shown) focusNode("t:" + a.dataset.t); };
  }

  // ---------- header controls ----------
  $("search").addEventListener("input", (ev) => list(ev.target.value));
  $("clear").onclick = () => clearAll();
  $("only-bad").onchange = (ev) => svg.classList.toggle("onlybad", ev.target.checked);
  for (const b of document.querySelectorAll("[data-level]")) b.addEventListener("click", () => {
    st.level = b.dataset.level; store.set("level", st.level); rebuild(true);
  });
  $("side-toggle").addEventListener("click", () => {
    const collapsed = $("main").classList.toggle("side-collapsed");
    $("side-toggle").setAttribute("aria-expanded", String(!collapsed));
  });
  const themes = ["system", "light", "dark"];
  let theme = store.get("theme", "system");
  const applyTheme = () => {
    if (theme === "system") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = theme;
    $("theme").textContent = "Theme: " + theme;
  };
  $("theme").onclick = () => { theme = themes[(themes.indexOf(theme) + 1) % 3]; store.set("theme", theme); applyTheme(); };
  applyTheme();
  $("zin").onclick = () => { const s = stageSize(); zoomAt(s.w / 2, s.h / 2, 1.25); };
  $("zout").onclick = () => { const s = stageSize(); zoomAt(s.w / 2, s.h / 2, 0.8); };
  $("zfit").onclick = () => fit();
  document.addEventListener("keydown", (ev) => {
    if (ev.target.tagName === "INPUT") { if (ev.key === "Escape") ev.target.blur(); return; }
    if (ev.metaKey || ev.ctrlKey || ev.altKey) return;
    const s = stageSize();
    if (ev.key === "/") { ev.preventDefault(); $("search").focus(); }
    else if (ev.key === "Escape") clearAll();
    else if (ev.key === "+" || ev.key === "=") zoomAt(s.w / 2, s.h / 2, 1.25);
    else if (ev.key === "-") zoomAt(s.w / 2, s.h / 2, 0.8);
    else if (ev.key === "0") fit();
  });
  let resizeTimer = 0;
  new ResizeObserver(() => { clearTimeout(resizeTimer); resizeTimer = setTimeout(applyView, 60); }).observe(stage);

  for (const e of Layout.legend(data)) {
    const row = document.createElement("label"), box = document.createElement("input"), sw = document.createElement("i"), n = document.createElement("span");
    box.type = "checkbox";
    box.value = e.group;
    box.onchange = () => choose(box.checked ? st.hidden.filter((g) => g !== e.group) : [...st.hidden, e.group]);
    sw.className = "swatch";
    if (e.fill) sw.style.background = e.fill;
    n.className = "sub";
    n.textContent = e.count;
    row.append(box, sw, document.createTextNode(e.label), n);
    $("role-legend").append(row);
  }
  $("show-all").onclick = () => choose([]);
  $("schemas-open").onclick = () => schemasTo({ open: Model.schemas(whole), focus: st.focus });
  $("schemas-close").onclick = () => schemasTo({ open: [], focus: [] });
  syncLegend();
  syncSchemas();
  list("");
  rebuild(true);
  const h = decodeURIComponent(location.hash.slice(1));
  if (h.startsWith("c=")) showComponent(h.slice(2));
  else if (h.startsWith("o=")) trace(h.slice(2));
  else if (h.startsWith("m=")) showModel(h.slice(2));
})();
