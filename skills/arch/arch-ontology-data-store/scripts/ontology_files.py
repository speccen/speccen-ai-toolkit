#!/usr/bin/env python3
"""Write the agent-facing files of the system ontology from a data store's schema.json.

    python ontology_files.py <ontology-root>     regenerate every data store's markdown, ossie.json and the index

Layout (under <repo>/.speccen/architecture/ontology/):

    index.md                                    entry point: every layer and data store, how to read them
    data-stores/<database_snake_case>/
        summary.md                              counts, every table, every foreign key — or, for a large
                                                multi-schema store, one row per schema and the
                                                foreign keys across schemas
        summary-<schema>.md                     (split stores only) one schema's tables and foreign keys
        schema.json                             the full structure (format speccen.ontology.data-store/1)
        view.html                               browsable diagram for people (render_view.py)
        ossie.json                              the structure as an Apache Ossie semantic model (ossie_export.py)
        tables/<schema>.<table>.md              one page per table or view, for selective loading

Every file is derived from schema.json, deterministic and without timestamps, so an unchanged
database gives unchanged files and a diff shows exactly what changed. Standard library only.
"""

import json
import pathlib
import re
import sys

FORMAT = "speccen.ontology.data-store/1"


# ---------------------------------------------------------------------------------------- helpers

def snake(name):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()
    return s or "database"


def page_name(schema, name):
    """File name of a table page; characters outside [A-Za-z0-9_.-] become '_'."""
    return re.sub(r"[^A-Za-z0-9_.-]", "_", f"{schema}.{name}") + ".md"


def plural(n, word):
    return f"{n} {word}{'' if n == 1 else 's'}"


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def yaml_str(text):
    return json.dumps(str(text), ensure_ascii=False)  # a JSON string is a valid YAML scalar


def front(**fields):
    lines = ["---"]
    for k, v in fields.items():
        if v is None:
            continue
        lines.append(f"{k}: {v if isinstance(v, (int, float)) else yaml_str(v)}")
    return lines + ["---", ""]


def objects(doc):
    return [("table", t) for t in doc["tables"]] + [("view", v) for v in doc["views"]]


def incoming_index(doc):
    inc = {}
    for t in doc["tables"]:
        for f in t.get("foreign_keys", []):
            r = f["references"]
            inc.setdefault((r["schema"], r["table"]), []).append((t, f))
    return inc


# ---------------------------------------------------------------------------------------- summary

# A data store with more than one schema gets one summary per schema once its single summary
# would pass this size (about 4k tokens): an agent then loads only the schemas its work touches.
SPLIT_BYTES = 16_000


def summary_name(schema):
    return re.sub(r"[^A-Za-z0-9_.-]", "_", f"summary-{schema}") + ".md"


def qn(schema, name):
    return f"{schema}.{name}"


def _counts_table(c):
    return [
        "| Schemas | Tables | Views | Columns | Primary keys | Foreign keys | Unique | Checks | Indexes |",
        "|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
        f"| {c['schemas']} | {c['tables']} | {c['views']} | {c['columns']} | {c['primary_keys']} "
        f"| {c['foreign_keys']} | {c['unique_constraints']} | {c['check_constraints']} | {c['indexes']} |",
        "",
    ]


def _tables_section(tables, prefix):
    if not tables:
        return []
    lines = ["## Tables", "", "| Table | Columns | Primary key | References | Rows (est.) |", "|---|---:|---|---|---:|"]
    for t in tables:
        pk = ", ".join(t["primary_key"]["columns"]) if "primary_key" in t else "—"
        refs = sorted({qn(f["references"]["schema"], f["references"]["table"]) for f in t.get("foreign_keys", [])})
        est = t.get("row_estimate")
        lines.append(f"| [`{cell(qn(t['schema'], t['name']))}`]({prefix}{page_name(t['schema'], t['name'])}) "
                     f"| {len(t['columns'])} | {cell(pk)} | {cell(', '.join(refs)) or '—'} | {'—' if est is None else est} |")
    return lines + [""]


def _views_section(views, prefix):
    if not views:
        return []
    lines = ["## Views", "", "| View | Columns |", "|---|---:|"]
    for v in views:
        lines.append(f"| [`{cell(qn(v['schema'], v['name']))}`]({prefix}{page_name(v['schema'], v['name'])}) | {len(v['columns'])} |")
    return lines + [""]


def _fk_section(pairs, title="Foreign keys"):
    if not pairs:
        return []
    lines = [f"## {title}", "", "| From | Columns | To | Columns | On delete | On update |", "|---|---|---|---|---|---|"]
    for t, f in pairs:
        r = f["references"]
        lines.append(f"| `{cell(qn(t['schema'], t['name']))}` | {cell(', '.join(f['columns']))} "
                     f"| `{cell(qn(r['schema'], r['table']))}` | {cell(', '.join(r['columns']))} "
                     f"| {f['on_delete']} | {f['on_update']} |")
    return lines + [""]


def _fk_pairs(tables):
    return [(t, f) for t in tables for f in t.get("foreign_keys", [])]


def _store_front(doc, store_id, **extra):
    c = doc["counts"]
    return front(id=store_id, kind="data-store", type="Summary", database=doc["database"],
                 engine=doc["engine"], engine_version=doc["engine_version"], format=FORMAT, **extra,
                 description=f"Catalog facts of the {doc['database']} database: {plural(c['tables'], 'table')}, "
                             f"{plural(c['views'], 'view')}, {plural(c['foreign_keys'], 'foreign key')}")


def _store_intro(doc, per_table):
    return [
        f"# Data store: {doc['database']}",
        "",
        "[Ontology index](../../index.md)",
        "",
        f"Engine: {doc['engine_version']}. Source: the database catalog only (no table data). "
        "Row counts are engine estimates. Declared facts only: no inferred meaning or relationships.",
        "",
        f"- Per table: [`tables/`](tables/) — one page each, {per_table}",
        "- Full structure: [`schema.json`](schema.json)",
        "- Browsable diagram: [`view.html`](view.html)",
        *(["- Apache Ossie semantic model: [`ossie.json`](ossie.json)"] if objects(doc) else []),
        "",
    ]


def _notes(doc):
    return ["## Notes", ""] + [f"- {n}" for n in doc["notes"]] + [""] if doc["notes"] else []


def build_summary(doc, store_id):
    """The single summary: every table, view and foreign key."""
    lines = _store_front(doc, store_id) + _store_intro(doc, "linked below")
    lines += _counts_table(doc["counts"]) + _notes(doc)
    lines += _tables_section(doc["tables"], "tables/") + _views_section(doc["views"], "tables/")
    lines += _fk_section(_fk_pairs(doc["tables"]))
    return "\n".join(lines).rstrip("\n") + "\n"


def schemas_of(doc):
    return sorted({o["schema"] for _, o in objects(doc)})


def build_overview(doc, store_id):
    """The split summary: counts, one row per schema, and the foreign keys that cross schemas."""
    lines = _store_front(doc, store_id, split="by-schema")
    lines += _store_intro(doc, "linked from each schema's summary")
    lines += ["This data store is summarised per schema: open only the schemas the work touches.", ""]
    lines += _counts_table(doc["counts"]) + _notes(doc)
    lines += ["## Schemas", "", "| Schema | Tables | Views | Foreign keys | To other schemas | Summary |",
              "|---|---:|---:|---:|---:|---|"]
    for s in schemas_of(doc):
        tables = [t for t in doc["tables"] if t["schema"] == s]
        pairs = _fk_pairs(tables)
        cross = sum(1 for _, f in pairs if f["references"]["schema"] != s)
        lines.append(f"| `{cell(s)}` | {len(tables)} | {sum(1 for v in doc['views'] if v['schema'] == s)} "
                     f"| {len(pairs)} | {cross} | [{summary_name(s)}]({summary_name(s)}) |")
    lines.append("")
    links = {}
    for t, f in _fk_pairs(doc["tables"]):
        to = f["references"]["schema"]
        if to != t["schema"]:
            links[(t["schema"], to)] = links.get((t["schema"], to), 0) + 1
    if links:
        lines += ["## Links between schemas", "",
                  "Foreign keys from one schema to another; each is listed in both schemas' summaries.", "",
                  "| From schema | To schema | Foreign keys |", "|---|---|---:|"]
        lines += [f"| `{cell(a)}` | `{cell(b)}` | {n} |" for (a, b), n in sorted(links.items())] + [""]
    return "\n".join(lines).rstrip("\n") + "\n"


def build_schema_summary(doc, store_id, schema):
    tables = [t for t in doc["tables"] if t["schema"] == schema]
    views = [v for v in doc["views"] if v["schema"] == schema]
    pairs = _fk_pairs(tables)
    incoming = [(t, f) for t, f in _fk_pairs(doc["tables"])
                if f["references"]["schema"] == schema and t["schema"] != schema]
    lines = front(id=f"{store_id}/schema/{schema}", kind="data-store-schema", type="Summary",
                  database=doc["database"], schema=schema,
                  description=f"Schema {schema} of the {doc['database']} database: {plural(len(tables), 'table')}, "
                              f"{plural(len(views), 'view')}, {plural(len(pairs), 'foreign key')}")
    lines += [f"# {doc['database']} · schema {schema}", "",
              "[Data store](summary.md) · [Ontology index](../../index.md)", "",
              f"{plural(len(tables), 'table')} · {plural(len(views), 'view')} · {plural(len(pairs), 'foreign key')} "
              f"from this schema · {len(incoming)} into it from other schemas. Row counts are engine estimates.", ""]
    lines += _tables_section(tables, "tables/") + _views_section(views, "tables/")
    lines += _fk_section(pairs)
    lines += _fk_section(incoming, "Foreign keys into this schema")
    return "\n".join(lines).rstrip("\n") + "\n"


def store_files(doc, store_id):
    """Every markdown file of one data store: {path relative to its folder: text}."""
    single = build_summary(doc, store_id)
    split = len(schemas_of(doc)) > 1 and len(single.encode("utf-8")) > SPLIT_BYTES
    out = {}
    if split:
        out["summary.md"] = build_overview(doc, store_id)
        for s in schemas_of(doc):
            out[summary_name(s)] = build_schema_summary(doc, store_id, s)
    else:
        out["summary.md"] = single
    for name, text in table_pages(doc, store_id, split).items():
        out["tables/" + name] = text
    return out


def remove_stale(folder, keep):
    """Delete summaries and table pages this run did not produce (a dropped table or schema, an unsplit store)."""
    folder = pathlib.Path(folder)
    keep = {str(k) for k in keep}
    for old in list(folder.glob("summary-*.md")) + list((folder / "tables").glob("*.md")):
        if old.relative_to(folder).as_posix() not in keep:
            old.unlink()


# ---------------------------------------------------------------------------------------- tables

def build_table_page(doc, store_id, kind, t, incoming, known, split=False):
    qname = f"{t['schema']}.{t['name']}"
    link = lambda s, n: (f"[`{cell(s + '.' + n)}`]({page_name(s, n)})" if (s, n) in known else f"`{cell(s + '.' + n)}`")
    lines = front(id=f"{store_id}/{qname}", kind=kind, type="Table" if kind == "table" else "View",
                  database=doc["database"], schema=t["schema"], name=t["name"],
                  row_estimate=t.get("row_estimate"),
                  description=t.get("description") or f"{kind.capitalize()} {qname}: {len(t['columns'])} columns")
    flags = [f for f in ("partitioned", "materialized", "foreign") if t.get(f)]
    nav = f"[Schema {t['schema']}](../{summary_name(t['schema'])}) · " if split else ""
    lines += [f"# {qname}", "", f"{nav}[Data store](../summary.md) · [Ontology index](../../../index.md)", ""]
    meta = [kind + (f" ({', '.join(flags)})" if flags else ""), f"{len(t['columns'])} columns"]
    if kind == "table":
        meta.append("rows (estimate): " + ("—" if t.get("row_estimate") is None else str(t["row_estimate"])))
    lines += [" · ".join(meta), ""]
    if t.get("description"):
        lines += [t["description"], ""]

    pk = set(t.get("primary_key", {}).get("columns", []))
    fkcols = {c for f in t.get("foreign_keys", []) for c in f["columns"]}
    lines += ["## Columns", "", "| # | Column | Type | Null | Key | Default / expression | Description |",
              "|---:|---|---|---|---|---|---|"]
    for c in t["columns"]:
        key = "/".join(k for k, on in (("PK", c["name"] in pk), ("FK", c["name"] in fkcols)) if on)
        extra = []
        if "identity" in c:
            i = c["identity"]
            extra.append(f"identity {i['generated'].lower()}" if "generated" in i else f"identity({i['seed']},{i['increment']})")
        if "default" in c:
            extra.append(f"default `{cell(c['default'])}`")
        if "computed" in c:
            extra.append(f"= `{cell(c['computed']['expression'])}`" + (" (stored)" if c["computed"]["stored"] else ""))
        lines.append(f"| {c['position']} | `{cell(c['name'])}` | `{cell(c['type'])}` | {'yes' if c['nullable'] else 'no'} "
                     f"| {key} | {'; '.join(extra)} | {cell(c.get('description', ''))} |")
    lines.append("")

    if "primary_key" in t:
        lines += ["## Primary key", "", f"`{cell(', '.join(t['primary_key']['columns']))}` — {t['primary_key']['name']}", ""]
    if t.get("unique_constraints"):
        lines += ["## Unique constraints", ""] + [f"- `{cell(', '.join(u['columns']))}` — {u['name']}"
                                                  for u in t["unique_constraints"]] + [""]
    if t.get("foreign_keys"):
        lines += ["## References", ""]
        for f in t["foreign_keys"]:
            r = f["references"]
            lines.append(f"- `{cell(', '.join(f['columns']))}` → {link(r['schema'], r['table'])} "
                         f"`({cell(', '.join(r['columns']))})` — {f['name']}; on delete {f['on_delete']}, "
                         f"on update {f['on_update']}" + ("" if f.get("enforced", True) else "; not enforced"))
        lines.append("")
    if incoming:
        lines += ["## Referenced by", ""]
        for src, f in sorted(incoming, key=lambda x: (x[0]["schema"], x[0]["name"], x[1]["name"])):
            lines.append(f"- {link(src['schema'], src['name'])} `({cell(', '.join(f['columns']))})` — {f['name']}; "
                         f"on delete {f['on_delete']}")
        lines.append("")
    if t.get("indexes"):
        lines += ["## Indexes", ""]
        for i in t["indexes"]:
            cols = ", ".join(c + (" DESC" if c in i.get("descending", []) else "") for c in i["columns"])
            parts = [i["name"], "unique" if i["unique"] else None, i["method"],
                     f"include {', '.join(i['include'])}" if i.get("include") else None,
                     f"where `{cell(i['filter'])}`" if i.get("filter") else None]
            lines.append(f"- `{cell(cols)}` — " + ", ".join(p for p in parts if p))
        lines.append("")
    if t.get("check_constraints"):
        lines += ["## Check constraints", ""] + [
            f"- `{cell(c['expression'])}` — {c['name']}" + ("" if c.get("enforced", True) else "; not enforced")
            for c in t["check_constraints"]] + [""]
    return "\n".join(lines).rstrip("\n") + "\n"


def table_pages(doc, store_id, split=False):
    inc = incoming_index(doc)
    known = {(o["schema"], o["name"]) for _, o in objects(doc)}
    return {page_name(o["schema"], o["name"]): build_table_page(doc, store_id, kind, o, inc.get((o["schema"], o["name"]), []), known, split)
            for kind, o in objects(doc)}


# ---------------------------------------------------------------------------------------- index

INDEX_INTRO = """\
The system ontology: declared facts about this system, written for agents and people. Each layer
is plain files derived from a source of truth; nothing here is inferred.

## How to use it

- **Start here**, then open only what the task needs: a data store's `summary.md` lists every
  table and foreign key — or, when its frontmatter says `split: "by-schema"`, lists the schemas
  and the links between them, with each schema's tables and foreign keys in
  `summary-<schema>.md`; `tables/<schema>.<table>.md` holds one table's columns, keys and
  relations (both directions). Load table pages, not `schema.json`, unless you need everything.
- **For scripts**, read `schema.json` (format `speccen.ontology.data-store/1`).
- **For semantic-layer tools**, read `ossie.json`: the same structure as an Apache Ossie
  0.3.0.dev0 semantic model, derived from `schema.json` (datasets, fields, keys, relationships).
- **For people**, open `view.html`: a browsable diagram in one file.
- **Facts, not meaning.** A column named like another table's key is not a relationship unless a
  foreign key says so. Row counts are engine estimates. Regenerate with
  `/speccen:arch-ontology-data-store`; never edit these files by hand.
"""


def build_index(ontology_root):
    root = pathlib.Path(ontology_root)
    stores = []
    for schema_path in sorted((root / "data-stores").glob("*/schema.json")):
        try:
            doc = json.loads(schema_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if doc.get("format") != FORMAT:
            continue
        stores.append((schema_path.parent.name, doc))
    lines = front(type="Index", kind="ontology",
                  description="Entry point of the system ontology: its layers and what each holds")
    lines += ["# System ontology", "", INDEX_INTRO, "## Data stores", ""]
    if not stores:
        lines += ["None yet.", ""]
    else:
        lines += ["| Data store | Engine | Schemas | Tables | Views | Foreign keys | Files |", "|---|---|---:|---:|---:|---:|---|"]
        for folder, doc in stores:
            c = doc.get("counts", {})
            lines.append(f"| [`{cell(doc['database'])}`](data-stores/{folder}/summary.md) | {cell(doc.get('engine_version', doc.get('engine', '')))} "
                         f"| {c.get('schemas', 0)} | {c.get('tables', 0)} | {c.get('views', 0)} | {c.get('foreign_keys', 0)} "
                         f"| [summary](data-stores/{folder}/summary.md) · [tables](data-stores/{folder}/tables/) · "
                         f"[schema.json](data-stores/{folder}/schema.json) · [view](data-stores/{folder}/view.html)"
                         + (f" · [ossie.json](data-stores/{folder}/ossie.json)" if doc.get("tables") or doc.get("views") else "") + " |")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


# ---------------------------------------------------------------------------------------- CLI

def _ossie_export():
    """ossie_export.py, loaded by path from this folder (python -I drops the script dir from sys.path)."""
    import importlib.util
    path = pathlib.Path(__file__).resolve().parent / "ossie_export.py"
    spec = importlib.util.spec_from_file_location("ossie_export", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def regenerate(ontology_root):
    """Rewrite every data store's markdown and ossie.json from its schema.json, and the index."""
    root = pathlib.Path(ontology_root)
    for schema_path in sorted((root / "data-stores").glob("*/schema.json")):
        doc = json.loads(schema_path.read_text(encoding="utf-8"))
        folder = schema_path.parent
        store_id = f"data-stores/{folder.name}"
        files = store_files(doc, store_id)
        (folder / "tables").mkdir(exist_ok=True)
        remove_stale(folder, files)
        for rel, text in files.items():
            (folder / rel).write_text(text, encoding="utf-8")
        _ossie_export().write_ossie(folder)
    (root / "index.md").write_text(build_index(root), encoding="utf-8")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    regenerate(argv[0])
    print(f"regenerated {pathlib.Path(argv[0]) / 'index.md'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
