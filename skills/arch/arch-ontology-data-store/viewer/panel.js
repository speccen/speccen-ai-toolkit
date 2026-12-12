// panel.js — the detail drawer for one table or view: columns, keys, relations, indexes, checks.
ERD.panel = (() => {
  const h = ERD.h;

  function create(host, model, { onGo, onClose }) {
    const link = id => (model.byId.has(id)
      ? h('a', { href: '#', onclick: ev => { ev.preventDefault(); onGo(id); } }, h('code', { text: id }))
      : h('code', { text: id, title: 'Not in this data store\'s visible objects' }));

    const section = (title, items, render) => [
      h('h3', { text: `${title} (${items.length})` }),
      items.length ? render(items) : h('p', { class: 'none', text: 'None.' }),
    ];

    function columnNotes(c) {
      const out = [];
      if (c.pk) out.push(h('span', { class: 'tag pk', text: 'PK' }));
      if (c.fk) out.push(h('span', { class: 'tag fk', text: 'FK' }));
      if (c.unique) out.push(h('span', { class: 'tag', text: 'unique' }));
      if (c.identity) out.push(h('span', { class: 'tag', text: c.identity.generated ? 'identity ' + c.identity.generated.toLowerCase() : `identity(${c.identity.seed},${c.identity.increment})` }));
      if (c.computed) out.push(h('span', { class: 'tag', text: c.computed.stored ? 'computed, stored' : 'computed' }));
      if (c.common) out.push(h('span', { class: 'tag', text: 'common', title: 'Shared by most tables' }));
      const lines = [];
      if (c.default != null) lines.push(h('div', {}, 'default ', h('code', { text: c.default })));
      if (c.computed) lines.push(h('div', {}, '= ', h('code', { text: c.computed.expression })));
      if (c.description) lines.push(h('div', { text: c.description }));
      return [h('div', {}, ...out.flatMap((t, i) => (i ? [' ', t] : [t]))), ...lines];
    }

    function show(id) {
      const t = model.byId.get(id);
      host.textContent = '';
      if (!t) { host.hidden = true; return; }
      host.hidden = false;
      const kind = t.kind === 'view' ? (t.flags.includes('materialized') ? 'materialized view' : 'view') : 'table';
      const flags = t.flags.filter(f => f !== 'materialized');
      host.append(...[
        h('div', { class: 'dhead' },
          h('h2', { text: t.schema + '.' + t.name }),
          h('button', { type: 'button', 'aria-label': 'Close the details', title: 'Close (Esc)', onclick: onClose }, '×')),
        h('p', { class: 'sub' },
          kind + (flags.length ? ' · ' + flags.join(', ') : '') + ' · ' + t.columns.length + ' columns' +
          (t.kind === 'table' ? ' · ' + ERD.fmt(t.rows) + ' rows (estimate)' : '')),
        t.description ? h('p', { class: 'desc', text: t.description }) : null,
        h('h3', { text: `Columns (${t.columns.length})` }),
        h('table', {},
          h('thead', {}, h('tr', {}, h('th', { text: 'Name' }), h('th', { text: 'Type' }), h('th', { text: 'Null' }))),
          h('tbody', {}, t.columns.map(c => h('tr', {},
            h('td', {}, h('div', { class: 'mono', text: c.name }), columnNotes(c)),
            h('td', { class: 'mono type', text: c.type }),
            h('td', { text: c.nullable ? 'yes' : 'no' }))))),
        h('h3', { text: 'Primary key' }),
        t.pk ? h('p', { class: 'none' }, h('code', { text: t.pk.columns.join(', ') }), ' · ', t.pk.name) : h('p', { class: 'none', text: 'None.' }),
        ...section('Unique constraints', t.uniques, list => h('ul', {}, list.map(u =>
          h('li', {}, h('code', { text: u.columns.join(', ') }), ' · ' + u.name)))),
        ...section('References', t.outgoing, list => h('ul', {}, list.map(e =>
          h('li', {}, h('code', { text: e.fromCols.join(', ') }), ' → ', link(e.to), ' ', h('code', { text: '(' + e.toCols.join(', ') + ')' }),
            h('div', { class: 'sub', text: `${e.name} · on delete ${e.onDelete} · on update ${e.onUpdate}` + (e.enforced ? '' : ' · not enforced') }))))),
        ...section('Referenced by', t.incoming, list => h('ul', {}, list.map(e =>
          h('li', {}, link(e.from), ' ', h('code', { text: '(' + e.fromCols.join(', ') + ')' }),
            h('div', { class: 'sub', text: `${e.name} · on delete ${e.onDelete}` }))))),
        ...section('Indexes', t.indexes, list => h('ul', {}, list.map(i =>
          h('li', {}, h('code', { text: i.columns.map(c => (i.descending || []).includes(c) ? c + ' DESC' : c).join(', ') }),
            h('div', { class: 'sub', text: [i.name, i.unique ? 'unique' : null, i.method, i.include ? 'include ' + i.include.join(', ') : null, i.filter ? 'where ' + i.filter : null].filter(Boolean).join(' · ') }))))),
        ...section('Check constraints', t.checks, list => h('ul', {}, list.map(c =>
          h('li', {}, h('code', { text: c.expression }), h('div', { class: 'sub', text: c.name + (c.enforced ? '' : ' · not enforced') }))))),
      ].filter(Boolean));
      host.scrollTop = 0;
    }

    function hide() { host.hidden = true; host.textContent = ''; }
    return { show, hide };
  }

  return { create };
})();
