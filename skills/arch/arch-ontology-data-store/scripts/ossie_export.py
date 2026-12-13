#!/usr/bin/env python3
"""Write a data store's schema.json as an Apache Ossie semantic model (ossie.json).

    python ossie_export.py <data-store-folder>   reads <folder>/schema.json, writes <folder>/ossie.json

The model is a projection of schema.json, like the markdown pages and view.html: one dataset per
table and view, one field per column, the declared primary and unique keys, and one relationship
per declared foreign key. Declared facts only: no metrics, no inferred relationships. Physical
facts Ossie's core has no place for (checks, indexes, foreign-key actions, row estimates) stay in
schema.json. Deterministic and without timestamps. Standard library only.
"""

import json
import pathlib
import re
import sys

OSSIE_VERSION = "0.3.0.dev0"
OSSIE_FILE = "ossie.json"

SQLSERVER_TYPES = {
    **dict.fromkeys(("tinyint", "smallint", "int", "bigint"), "Integer"),
    **dict.fromkeys(("decimal", "numeric", "money", "smallmoney"), "Decimal"),
    **dict.fromkeys(("float", "real"), "Float"),
    "bit": "Boolean",
    **dict.fromkeys(("char", "varchar", "nchar", "nvarchar", "text", "ntext", "sysname"), "String"),
    "date": "Date",
    "time": "Time",
    **dict.fromkeys(("datetime", "datetime2", "smalldatetime"), "DateTime"),
    "datetimeoffset": "DateTimeTz",
}
OPAQUE_SQLSERVER = {"timestamp", "rowversion", "uniqueidentifier", "binary", "varbinary", "image", "xml",
                    "sql_variant", "hierarchyid", "geometry", "geography", "json", "vector"}

POSTGRESQL_TYPES = {
    **dict.fromkeys(("smallint", "integer", "bigint", "int2", "int4", "int8"), "Integer"),
    **dict.fromkeys(("numeric", "decimal", "money"), "Decimal"),
    **dict.fromkeys(("real", "double precision", "float4", "float8"), "Float"),
    **dict.fromkeys(("boolean", "bool"), "Boolean"),
    **dict.fromkeys(("character varying", "varchar", "character", "char", "bpchar", "text", "\"char\"", "name"), "String"),
    "date": "Date",
    **dict.fromkeys(("time", "time without time zone"), "Time"),
    **dict.fromkeys(("timestamp", "timestamp without time zone"), "DateTime"),
    **dict.fromkeys(("timestamp with time zone", "timestamptz"), "DateTimeTz"),
}
OPAQUE_POSTGRESQL = {"uuid", "json", "jsonb", "bytea", "xml", "interval", "inet", "cidr", "macaddr", "macaddr8",
                     "bit", "bit varying", "time with time zone", "timetz", "tsvector", "tsquery", "oid", "pg_lsn",
                     "point", "line", "lseg", "box", "path", "polygon", "circle",
                     "int4range", "int8range", "numrange", "tsrange", "tstzrange", "daterange",
                     "int4multirange", "int8multirange", "nummultirange", "tsmultirange", "tstzmultirange",
                     "datemultirange"}

TYPES = {"sqlserver": (SQLSERVER_TYPES, OPAQUE_SQLSERVER), "postgresql": (POSTGRESQL_TYPES, OPAQUE_POSTGRESQL)}


def datatype(engine, type_text):
    """The Ossie DataType of an engine-native type, or None for a user-defined type."""
    text = " ".join(type_text.strip().lower().split())
    if text.endswith("[]"):
        return "Opaque"
    base = " ".join(re.sub(r"\([^)]*\)", " ", text).split())
    mapped, opaque = TYPES[engine]
    if base in mapped:
        return mapped[base]
    if base in opaque:
        return "Opaque"
    return None


def _regular(name):
    return re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) is not None


def _quote(name, force=False):
    return name if _regular(name) and not force else '"' + name.replace('"', '""') + '"'


def _unique(names):
    """The names in order, each made unique case-insensitively with _2, _3, …"""
    taken, out = set(), []
    for name in names:
        candidate, n = name, 1
        while candidate.lower() in taken:
            n += 1
            candidate = f"{name}_{n}"
        taken.add(candidate.lower())
        out.append(candidate)
    return out


def _column_names(o):
    return [c["name"] for c in sorted(o["columns"], key=lambda c: c["position"])]


def _keys(t):
    """The primary key and the unique keys a table declares, as column lists."""
    pk = list(t["primary_key"]["columns"]) if "primary_key" in t else None
    cols = set(_column_names(t))
    candidates = [u["columns"] for u in t.get("unique_constraints", [])]
    candidates += [i["columns"] for i in t.get("indexes", [])
                   if i.get("unique") and not i.get("filter") and all(c in cols for c in i["columns"])]
    seen = {frozenset(pk)} if pk else set()
    uniques = []
    for key in candidates:
        if frozenset(key) not in seen:
            seen.add(frozenset(key))
            uniques.append(list(key))
    return pk, uniques


def build(doc):
    """The Ossie semantic model of a schema.json document, or None when it has no table and no view."""
    engine = doc["engine"]
    objs = sorted([("table", t) for t in doc.get("tables", [])] + [("view", v) for v in doc.get("views", [])],
                  key=lambda ko: (ko[1]["schema"], ko[1]["name"]))
    if not objs:
        return None
    names = _unique([f"{o['schema']}_{o['name']}" for _, o in objs])
    dataset_of, fields_of, datasets = {}, {}, []
    for (kind, o), name in zip(objs, names):
        columns = _column_names(o)
        field_names = _unique(columns)
        folded = [c.lower() for c in columns]
        by_column = {c["name"]: c for c in o["columns"]}
        fields = []
        for column, field_name in zip(columns, field_names):
            f = {"name": field_name, "expression": {"sql": _quote(column, force=folded.count(column.lower()) > 1)}}
            dt = datatype(engine, by_column[column]["type"])
            if dt:
                f["datatype"] = dt
            if by_column[column].get("description"):
                f["description"] = by_column[column]["description"]
            fields.append(f)
        dataset_of[(o["schema"], o["name"])] = name
        fields_of[(o["schema"], o["name"])] = dict(zip(columns, field_names))
        ds = {"name": name, "source": ".".join(_quote(p) for p in (doc["database"], o["schema"], o["name"]))}
        if kind == "table":
            pk, uniques = _keys(o)
            if pk:
                ds["primary_key"] = [fields_of[(o["schema"], o["name"])][c] for c in pk]
            if uniques:
                ds["unique_keys"] = [[fields_of[(o["schema"], o["name"])][c] for c in key] for key in uniques]
        if o.get("description"):
            ds["description"] = o["description"]
        ds["fields"] = fields
        datasets.append(ds)

    rel_specs, skipped = [], 0
    for kind, t in objs:
        if kind != "table":
            continue
        key = (t["schema"], t["name"])
        pk, uniques = _keys(t)
        declared = [set(k) for k in ([pk] if pk else []) + uniques]
        for fk in sorted(t.get("foreign_keys", []), key=lambda f: f["name"]):
            ref = (fk["references"]["schema"], fk["references"]["table"])
            if ref not in dataset_of:
                skipped += 1
                continue
            rel_specs.append((f"{dataset_of[key]}_{fk['name']}", key, ref, fk, set(fk["columns"]) in declared))
    relationships = []
    for rel_name, (_, key, ref, fk, one) in zip(_unique([s[0] for s in rel_specs]), rel_specs):
        relationships.append({
            "name": rel_name,
            "from": dataset_of[key],
            "to": dataset_of[ref],
            "from_columns": [fields_of[key][c] for c in fk["columns"]],
            "to_columns": [fields_of[ref].get(c, c) for c in fk["references"]["columns"]],
            "cardinality": "OneToOne" if one else "ManyToOne",
        })

    description = (f"Catalog facts of the {doc['database']} database ({doc.get('engine_version', engine)}), "
                   "derived from schema.json: declared keys and foreign keys only, no metrics.")
    if skipped:
        description += (f" {skipped} foreign key{'' if skipped == 1 else 's'} to tables not in this document "
                        f"{'is' if skipped == 1 else 'are'} not included.")
    model = {"version": OSSIE_VERSION, "name": _snake(doc["database"]), "description": description, "datasets": datasets}
    if relationships:
        model["relationships"] = relationships
    return model


def _snake(name):
    s = re.sub(r"([a-z0-9])([A-Z])", r"\1_\2", name)
    s = re.sub(r"[^A-Za-z0-9]+", "_", s).strip("_").lower()
    return s or "database"


def render(doc):
    """The text of ossie.json, or None when the document has no table and no view."""
    model = build(doc)
    return None if model is None else json.dumps(model, indent=2, ensure_ascii=False) + "\n"


def write_ossie(folder):
    """Write <folder>/ossie.json from <folder>/schema.json; remove a stale one when there is nothing to export."""
    folder = pathlib.Path(folder)
    doc = json.loads((folder / "schema.json").read_text(encoding="utf-8"))
    path = folder / OSSIE_FILE
    text = render(doc)
    if text is None:
        path.unlink(missing_ok=True)
        return None
    path.write_text(text, encoding="utf-8")
    return path


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    path = write_ossie(argv[0])
    print(f"wrote {path}" if path else "no table or view: no ossie.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
