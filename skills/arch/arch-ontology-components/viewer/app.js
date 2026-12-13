"use strict";
/* app.js: the page — sidebar, trace, details, deep link #c=<component> or #o=<Component.Operation>. */
(() => {
  const data = JSON.parse(document.getElementById("components-data").textContent);
  const $ = (id) => document.getElementById(id);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const tag = (p, extra) => `<span class="tag ${esc(p)}${extra ? " " + extra : ""}">${esc(p)}</span>`;
  const svg = $("map");
  const graph = Model.build(data);
  let current = null;

  $("title").textContent = data.codebase;
  const c = data.counts;
  const models = data.models || [];
  $("meta").textContent = `taxonomy ${data.taxonomy} · ${c.components} components · ${c.operations} operations · ${models.length} models · ${c.data_links} data links · ${c.api_links} API links`
    + (data.data_store ? ` · data store ${data.data_store}` : "");

  const drawn = Draw.render(svg, graph, (id) => select(id));
  const pz = Draw.panZoom(svg, drawn.root, drawn.L);
  $("zin").onclick = pz.zin; $("zout").onclick = pz.zout; $("zfit").onclick = pz.fit;

  const known = new Set(data.data_links.filter((d) => d.match === "exact" || d.match === "case-only").map((d) => d.schema + "." + d.table));
  const tableHref = (t) => data.data_store && known.has(t) ? `../../data-stores/${encodeURIComponent(data.data_store)}/view.html#t=${encodeURIComponent(t)}` : null;

  function clear() {
    svg.classList.remove("tracing");
    for (const n of drawn.nodeEls.values()) n.classList.remove("hi", "sel");
    for (const e of drawn.edgeEls.values()) e.classList.remove("hi");
    for (const a of document.querySelectorAll(".list a.on")) a.classList.remove("on");
    current = null;
  }
  function trace(op) {
    clear();
    const t = Model.trace(data, op);
    if (!t) return;
    current = op;
    svg.classList.add("tracing");
    for (const id of t.nodes) { const n = drawn.nodeEls.get(id); if (n) n.classList.add("hi"); }
    for (const k of t.edges) { const e = drawn.edgeEls.get(k); if (e) e.classList.add("hi"); }
    const a = document.querySelector(`.list a[data-op="${CSS.escape(op)}"]`); if (a) a.classList.add("on");
    history.replaceState(null, "", "#o=" + encodeURIComponent(op));
    showOperation(op);
  }
  const modelLink = (n) => `<a href="#m=${esc(n)}" data-m="${esc(n)}">${esc(n)}</a>`;
  const modelList = (names) => (names && names.length ? names.map(modelLink).join(", ") : "none");
  function showOperation(op) {
    const ch = data.chains[op];
    const [comp, opName] = op.split(".");
    const o = (data.components.find((x) => x.name === comp) || { operations: [] }).operations.find((x) => x.name === opName) || {};
    const calls = data.calls.filter((k) => k.from === op || ch.reaches.includes(k.from));
    detail(`<h2>${esc(op)}</h2><p>Operation of <a href="#c=${esc(comp)}" data-c="${esc(comp)}">${esc(comp)}</a>${ch.cycle ? " · the chain has a cycle" : ""}</p>
      <p>Takes ${modelList(o.takes)} · returns ${modelList(o.returns)}</p>
      <h3>Calls in the chain</h3><ul>${calls.map((k) => `<li><code>${esc(k.from)}</code> → <code>${esc(k.to)}</code> ${tag(k.provenance)}${k.allowed === false ? " " + tag("not allowed", "bad") : ""}</li>`).join("") || "<li>none</li>"}</ul>
      <h3>Tables</h3><ul>${ch.tables.map((t) => `<li>${tableHref(t) ? `<a href="${esc(tableHref(t))}">${esc(t)}</a>` : `<code>${esc(t)}</code>`}</li>`).join("") || "<li>none</li>"}</ul>
      <h3>External APIs</h3><ul>${ch.apis.map((a) => `<li><code>${esc(a)}</code></li>`).join("") || "<li>none</li>"}</ul>`);
  }
  function select(id) {
    if (id.startsWith("c:")) return showComponent(id.slice(2));
    clear();
    const n = drawn.nodeEls.get(id); if (n) n.classList.add("sel");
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
  function showComponent(name) {
    clear();
    const comp = data.components.find((x) => x.name === name);
    if (!comp) return;
    const n = drawn.nodeEls.get("c:" + name); if (n) n.classList.add("sel");
    history.replaceState(null, "", "#c=" + encodeURIComponent(name));
    const out = data.calls.filter((k) => k.from_component === name), inc = data.calls.filter((k) => k.to_component === name);
    const carried = (k) => (k.takes && k.takes.length) || (k.returns && k.returns.length)
      ? `<br><small>takes ${modelList(k.takes)} · returns ${modelList(k.returns)}</small>` : "";
    const callLi = (k) => `<li><code>${esc(k.from)}</code> → <code>${esc(k.to)}</code> ${tag(k.provenance)}${k.allowed === false ? " " + tag("not allowed", "bad") : ""}<br><small>${esc(k.reason)} · ${esc(k.file)}:${k.line}</small>${carried(k)}</li>`;
    detail(`<h2>${esc(name)}</h2><p>${esc(comp.role)} ${tag(comp.role_provenance || "unclassified")} — ${esc(comp.role_reason)}<br><small><code>${esc(comp.full_name)}</code> · ${esc(comp.file)}:${comp.line}</small></p>
      ${comp.operations.length ? `<h3>Operations</h3><ul>${comp.operations.map((o) => `<li><a href="#o=${esc(name + "." + o.name)}" data-op="${esc(name + "." + o.name)}">${esc(o.name)}</a> <small>line ${o.line} · takes ${modelList(o.takes)} · returns ${modelList(o.returns)}</small></li>`).join("")}</ul>` : ""}
      <h3>Models exchanged</h3><ul>${models.filter((m) => m.exchanged.some((e) => e.method.split(".")[0] === name)).map((m) => `<li>${modelLink(m.name)} <small>${esc(m.exchanged.filter((e) => e.method.split(".")[0] === name).map((e) => e.method.split(".")[1] + " " + e.direction).join(", "))}</small></li>`).join("") || "<li>none</li>"}</ul>
      <h3>Calls out</h3><ul>${out.map(callLi).join("") || "<li>none</li>"}</ul>
      <h3>Calls in</h3><ul>${inc.map(callLi).join("") || "<li>none</li>"}</ul>
      <h3>Data</h3><ul>${data.data_links.filter((d) => d.component === name).map((d) => { const t = d.schema ? d.schema + "." + d.table : d.table;
        return `<li><code>${esc(d.entity)}</code> → ${tableHref(t) ? `<a href="${esc(tableHref(t))}">${esc(t)}</a>` : esc(t)} ${tag(d.provenance)}<br><small>${esc(d.mapping_reason)}; match ${esc(d.match || "n/a")}</small></li>`; }).join("") || "<li>none</li>"}</ul>
      <h3>External APIs</h3><ul>${data.api_links.filter((a) => a.component === name).map((a) => `<li><code>${esc(a.api)}</code> ${esc(a.host || "")} ${tag(a.provenance)}</li>`).join("") || "<li>none</li>"}</ul>`);
  }
  const attr = (a) => "[" + a.name + (a.arguments == null ? "" : "(" + a.arguments + ")") + "]";
  function showModel(name) {
    clear();
    const m = models.find((x) => x.name === name);
    if (!m) return;
    history.replaceState(null, "", "#m=" + encodeURIComponent(name));
    const users = new Set(m.exchanged.map((e) => "c:" + e.method.split(".")[0]));
    const tableOf = (x) => (x && x.entity && x.table ? "t:" + (x.schema ? x.schema + "." + x.table : x.table) : null);
    for (const x of [m, ...data.model_links.filter((l) => l.model === name).map((l) => models.find((e) => e.name === l.entity))]) {
      const t = tableOf(x); if (t) users.add(t);
    }
    if (users.size) svg.classList.add("tracing");
    for (const id of users) { const n = drawn.nodeEls.get(id); if (n) n.classList.add("hi"); }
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
    d.querySelector(".close").onclick = () => { d.hidden = true; clear(); history.replaceState(null, "", "#"); };
    for (const a of d.querySelectorAll("a[data-c]")) a.onclick = (ev) => { ev.preventDefault(); showComponent(a.dataset.c); };
    for (const a of d.querySelectorAll("a[data-op]")) a.onclick = (ev) => { ev.preventDefault(); trace(a.dataset.op); };
    for (const a of d.querySelectorAll("a[data-m]")) a.onclick = (ev) => { ev.preventDefault(); showModel(a.dataset.m); };
  }
  function list(q) {
    q = (q || "").toLowerCase();
    const hit = (s) => !q || s.toLowerCase().includes(q);
    let html = "";
    const ops = data.components.flatMap((x) => x.operations.map((o) => x.name + "." + o.name)).filter(hit);
    if (ops.length) html += `<h3>Operations</h3>` + ops.map((o) => `<a href="#o=${esc(o)}" data-op="${esc(o)}">${esc(o)}</a>`).join("");
    for (const role of data.roles) {
      const comps = data.components.filter((x) => x.role === role && hit(x.name));
      if (comps.length) html += `<h3>${esc(role)}</h3>` + comps.map((x) => `<a href="#c=${esc(x.name)}" data-c="${esc(x.name)}">${esc(x.name)}</a>`).join("");
    }
    for (const role of data.model_roles || []) {
      const ms = models.filter((m) => m.role === role && (hit(m.name) || m.properties.some((p) => hit(p.name))));
      if (ms.length) html += `<h3>Models · ${esc(role)}</h3>` + ms.map((m) => `<a href="#m=${esc(m.name)}" data-m="${esc(m.name)}">${esc(m.name)} <span class="sub">${m.kind === "enum" ? m.members.length + " members" : m.properties.length + " properties"}</span></a>`).join("");
    }
    const tables = [...new Set(data.data_links.map((d) => d.schema ? d.schema + "." + d.table : d.table))].filter(hit).sort();
    if (tables.length) html += `<h3>Tables</h3>` + tables.map((t) => `<a href="#" data-t="${esc(t)}">${esc(t)}</a>`).join("");
    $("list").innerHTML = html || `<p class="hint" style="position:static;padding:8px 12px">No match.</p>`;
    for (const a of $("list").querySelectorAll("a[data-op]")) a.onclick = (ev) => { ev.preventDefault(); trace(a.dataset.op); };
    for (const a of $("list").querySelectorAll("a[data-c]")) a.onclick = (ev) => { ev.preventDefault(); showComponent(a.dataset.c); };
    for (const a of $("list").querySelectorAll("a[data-m]")) a.onclick = (ev) => { ev.preventDefault(); showModel(a.dataset.m); };
    for (const a of $("list").querySelectorAll("a[data-t]")) a.onclick = (ev) => { ev.preventDefault(); select("t:" + a.dataset.t); };
  }
  $("search").addEventListener("input", (ev) => list(ev.target.value));
  $("clear").onclick = () => { clear(); $("detail").hidden = true; history.replaceState(null, "", "#"); };
  $("only-bad").onchange = (ev) => svg.classList.toggle("onlybad", ev.target.checked);
  const themes = ["system", "light", "dark"];
  $("theme").onclick = () => { const cur = document.documentElement.dataset.theme || "system";
    const next = themes[(themes.indexOf(cur) + 1) % 3];
    if (next === "system") delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = next;
    $("theme").textContent = "Theme: " + next; };
  document.addEventListener("keydown", (ev) => {
    if (ev.target.tagName === "INPUT") { if (ev.key === "Escape") ev.target.blur(); return; }
    if (ev.key === "/") { ev.preventDefault(); $("search").focus(); }
    else if (ev.key === "Escape") $("clear").click();
    else if (ev.key === "0") pz.fit();
  });
  svg.addEventListener("click", () => { if (current) return; });
  list("");
  pz.fit();
  window.addEventListener("resize", pz.fit);
  const h = decodeURIComponent(location.hash.slice(1));
  if (h.startsWith("c=")) showComponent(h.slice(2));
  else if (h.startsWith("o=")) trace(h.slice(2));
  else if (h.startsWith("m=")) showModel(h.slice(2));
})();
