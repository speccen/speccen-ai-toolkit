// model.js — turns schema.json into tables, edges and derived display facts.
// Derived facts are read from declared constraints only (a key is unique when a primary key,
// unique constraint or unfiltered unique index covers exactly its columns). Nothing is inferred
// from names.
ERD.model = (() => {
  const idOf = (schema, name) => schema + '.' + name;
  const keyOf = cols => [...cols].sort().join('\u0000');

  function build(doc) {
    const tables = [];
    const byId = new Map();

    const add = (o, kind) => {
      const t = {
        id: idOf(o.schema, o.name), schema: o.schema, name: o.name, kind,
        rows: o.row_estimate ?? null, description: o.description || '',
        flags: ['partitioned', 'materialized', 'foreign'].filter(f => o[f]),
        pk: o.primary_key || null, uniques: o.unique_constraints || [], fks: o.foreign_keys || [],
        checks: o.check_constraints || [], indexes: o.indexes || [],
        incoming: [], outgoing: [],
      };
      const pk = new Set(t.pk ? t.pk.columns : []);
      const fk = new Set(t.fks.flatMap(f => f.columns));
      const uq = new Set(t.uniques.flatMap(u => u.columns));
      t.columns = (o.columns || []).map(c => ({ ...c, pk: pk.has(c.name), fk: fk.has(c.name), unique: uq.has(c.name) }));
      t.colIndex = new Map(t.columns.map((c, i) => [c.name, i]));
      tables.push(t);
      byId.set(t.id, t);
    };
    (doc.tables || []).forEach(o => add(o, 'table'));
    (doc.views || []).forEach(o => add(o, 'view'));

    const uniqueKeys = t => new Set([
      ...(t.pk ? [keyOf(t.pk.columns)] : []),
      ...t.uniques.map(u => keyOf(u.columns)),
      ...t.indexes.filter(i => i.unique && !i.filter).map(i => keyOf(i.columns)),
    ]);

    const edges = [];
    for (const t of tables) {
      const uk = uniqueKeys(t);
      for (const f of t.fks) {
        const to = idOf(f.references.schema, f.references.table);
        const e = {
          name: f.name, from: t.id, to, fromCols: f.columns, toCols: f.references.columns,
          onDelete: f.on_delete, onUpdate: f.on_update, enforced: f.enforced !== false,
          one: uk.has(keyOf(f.columns)),
          optional: f.columns.some(c => (t.columns[t.colIndex.get(c)] || {}).nullable),
          external: !byId.has(to),
        };
        edges.push(e);
        t.outgoing.push(e);
        if (!e.external) byId.get(to).incoming.push(e);
      }
    }

    // Columns that nearly every table shares (same name and type), such as audit columns.
    const base = tables.filter(t => t.kind === 'table');
    const counts = new Map();
    for (const t of base) for (const c of t.columns) {
      const k = c.name + '\u0000' + c.type;
      counts.set(k, (counts.get(k) || 0) + 1);
    }
    const min = Math.max(5, Math.ceil(base.length * 0.6));
    const common = new Set([...counts].filter(([, n]) => n >= min).map(([k]) => k));
    for (const t of tables) for (const c of t.columns) {
      c.common = common.has(c.name + '\u0000' + c.type) && !c.pk && !c.fk;
    }
    // Only the shared columns that actually fold somewhere (a key column never folds).
    const commonNames = [...new Set(tables.flatMap(t => t.columns.filter(c => c.common).map(c => c.name)))].sort();

    const schemas = [...new Set(tables.map(t => t.schema))].sort();
    const schemaColor = new Map(schemas.map((s, i) => [s, 'var(--s' + (i % 8) + ')']));

    return {
      database: doc.database, engine: doc.engine, version: doc.engine_version, counts: doc.counts || {},
      notes: doc.notes || [], tables, byId, edges, schemas, schemaColor, commonNames,
    };
  }

  return { build, idOf };
})();
