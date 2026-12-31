// The page of the frontend layer: the picture from page to backend, and the search for a unit with its neighbours.
// Ids in the picture: p = page, h = central service, c = API call, k = controller. A line of the data is [page or -1, central service or -1, call].

/** What is visible when `id` is chosen, and the lines between it: [from, to, true when it only "can start"]. Without a choice the lines go from the page
    to the controller, and no API call is visible. */
function near(data, id) {
  const shown = new Set(id ? [id] : []), lines = new Map();
  const line = (from, to, soft) => { shown.add(from).add(to); lines.set(from + to, [from, to, soft]); };
  const toController = (from, call, soft) => { for (const k of data.calls[call].to) if (!id || id[0] !== 'k' || id === 'k' + k) line(from, 'k' + k, soft); };
  const wanted = (page, hub, call) => !id || id === 'p' + page || id === 'h' + hub || id === 'c' + call || (id[0] === 'k' && data.calls[call].to.includes(Number(id.slice(1))));
  for (const [page, hub, call] of data.lines) {
    if (!wanted(page, hub, call)) continue;
    if (hub < 0 && !id) toController('p' + page, call, false);
    else if (hub < 0) {
      line('p' + page, 'c' + call, false);
      toController('c' + call, call, false);
    } else {
      line('p' + page, 'h' + hub, true);
      toController('h' + hub, call, true);
      if (id && id[0] !== 'p') shown.add('c' + call), toController('c' + call, call, false); // a page does not say which of these calls it starts
    }
  }
  data.calls.forEach((one, call) => { // also the calls that no unit starts
    if (!id) one.to.forEach(k => shown.add('k' + k));
    else if (id === 'c' + call || (id[0] === 'k' && wanted(-1, -1, call))) shown.add('c' + call), toController('c' + call, call, false);
  });
  return { shown, lines: [...lines.values()] };
}

if (typeof module !== 'undefined') module.exports = { near };

if (typeof document !== 'undefined') (() => {
  const data = JSON.parse(document.getElementById('data').textContent), $ = id => document.getElementById(id);
  const make = (tag, text, cls) => { const e = document.createElement(tag); if (text) e.textContent = text; if (cls) e.className = cls; return e; };
  const linkTo = (text, href) => { const a = make(href ? 'a' : 'span', text); if (href) a.href = href; return a; };

  // --- the picture ---
  const flow = document.querySelector('.flow'), svg = flow.querySelector('svg'), nodes = new Map([...flow.querySelectorAll('[data-id]')].map(e => [e.dataset.id, e]));
  let chosen = null;
  function draw() {
    const { shown, lines } = near(data, chosen), box = flow.getBoundingClientRect();
    for (const [id, e] of nodes) { e.parentElement.hidden = !shown.has(id); e.setAttribute('aria-pressed', id === chosen); }
    svg.replaceChildren(...(getComputedStyle(svg).display === 'none' ? [] : lines).map(([from, to, soft]) => {
      const a = nodes.get(from).getBoundingClientRect(), b = nodes.get(to).getBoundingClientRect(), path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
      const x1 = a.right - box.left, y1 = a.top + a.height / 2 - box.top, x2 = b.left - box.left, y2 = b.top + b.height / 2 - box.top, bend = (x2 - x1) / 2;
      path.setAttribute('d', `M${x1} ${y1}C${x1 + bend} ${y1} ${x2 - bend} ${y2} ${x2} ${y2}`);
      path.setAttribute('class', (soft ? 'soft' : '') + (chosen ? ' hot' : ''));
      return path;
    }));
  }
  function choose(id) {
    chosen = id === chosen ? null : id;
    const say = $('chosen');
    if (!chosen) say.textContent = say.dataset.start;
    else {
      const { title, links } = data.nodes[chosen], clear = make('button', 'Show all');
      clear.type = 'button';
      clear.onclick = () => choose(null);
      say.replaceChildren(make('b', title), ...links.flatMap(([text, href]) => [' · ', linkTo(text, href)]), ' ', clear);
    }
    draw();
    if (flow.getBoundingClientRect().top < 0) $('flow').scrollIntoView();
  }
  flow.addEventListener('click', event => { const node = event.target.closest('[data-id]'); if (node) choose(node.dataset.id); });
  document.addEventListener('keydown', event => { if (event.key === 'Escape' && chosen) choose(null); });
  let width = 0;
  new ResizeObserver(() => { if (flow.clientWidth !== width) { width = flow.clientWidth; draw(); } }).observe(flow);

  // --- who uses what ---
  const units = data.units, byName = new Map(units.map((u, i) => [u.name, i])), usedBy = units.map(() => new Map());
  const uses = u => [['shows', u.shows], ['uses in its code', u.opens], ['injects', u.injects]];
  units.forEach((u, i) => { for (const [how, ids] of uses(u)) for (const x of ids) usedBy[x].set(i, [...(usedBy[x].get(i) ?? []), how]); });
  const address = name => '#u=' + encodeURIComponent(name);
  const chip = (i, how) => { const a = linkTo('', address(units[i].name)); a.className = 'unit ' + units[i].kind; a.append(make('b', units[i].name), make('small', how)); return a; };
  const column = (title, chips) => { const e = make('div', '', 'near'), list = make('div'); list.append(...(chips.length ? chips : [make('p', 'Nothing found in the source.')])); e.append(make('h3', `${title} (${chips.length})`), list); return e; };
  const sorted = map => [...map].sort(([a], [b]) => units[a].kind.localeCompare(units[b].kind) || units[a].name.localeCompare(units[b].name));
  function show(i) {
    const u = units[i], own = new Map(), middle = make('div', '', 'near me');
    for (const [how, ids] of uses(u)) for (const x of ids) own.set(x, [...(own.get(x) ?? []), how]);
    middle.append(make('h3', u.name), make('p', `${u.kind} in ${u.feature}`));
    const fact = (title, items) => { if (items.length) { const p = make('p'); p.append(make('b', title + ' '), ...items.flatMap((x, n) => n ? [', ', x] : [x])); middle.append(p); } };
    fact('Code:', [linkTo(u.at, u.href)]);
    fact('On the pages:', u.pages.map(p => linkTo(data.pages[p], data.nodes['p' + p].links[0]?.[1])));
    fact('Starts:', u.starts.map(c => linkTo(data.nodes['c' + c].title, data.nodes['c' + c].links[0]?.[1])));
    fact('Can start:', Object.entries(u.through).map(([hub, n]) => `${n} API calls through ${data.hubs[hub]}`));
    fact('From a library:', u.other);
    $('near').replaceChildren(column('Used by', sorted(usedBy[i]).map(([x, how]) => chip(x, how.join(', ')))), middle, column('Uses', sorted(own).map(([x, how]) => chip(x, how.join(', ')))));
  }
  const find = $('find'), hits = $('hits');
  find.oninput = () => {
    const words = find.value.toLowerCase().split(/\s+/).filter(Boolean), found = !words.length ? [] : units.map((u, i) => i).filter(i => words.every(w => units[i].name.toLowerCase().includes(w)));
    hits.replaceChildren(...found.slice(0, 24).map(i => chip(i, units[i].kind)), ...(words.length && !found.length ? [make('p', 'No unit has this name.')] : found.length > 24 ? [make('p', `and ${found.length - 24} more`)] : []));
  };
  function open() {
    let name = '';
    try { name = decodeURIComponent(location.hash.slice(1)); } catch { /* not a link of this page */ }
    if (!name.startsWith('u=') || !byName.has(name.slice(2))) return false;
    show(byName.get(name.slice(2)));
    find.value = '';
    hits.replaceChildren();
    $('units').scrollIntoView();
    return true;
  }
  addEventListener('hashchange', open);
  if (!open() && units.length) show(units.reduce((best, _, i) => usedBy[i].size > usedBy[best].size ? i : best, 0));
})();
