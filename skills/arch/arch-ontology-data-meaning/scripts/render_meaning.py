#!/usr/bin/env python3
"""The pages of the data meaning layer: catalog.md (areas and tables), ownership.md (source of truth and owner), codelists.md (the
enum of each code list) and versions.md (versions, statuses and dates).

    catalog(model, tables) -> Markdown; `tables` is {name: the table of schema.json}
    ownership(model)       -> Markdown
    codelists(model, tables) -> Markdown
    versions(model)        -> Markdown

Standard library only. The same input gives the same text.
"""

import importlib.util
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
AGAIN = "Check again"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RULES = _load(ARCH / "arch-ontology-rules-reading" / "scripts" / "render_rules.py", "render_rules_for_meaning")
PAGES = _load(ARCH / "arch-ontology-data-store" / "scripts" / "ontology_files.py", "ontology_files_for_meaning")


def _m(text):
    """A text of the agent in Markdown, without a format or a link of its own. Only a pair of backticks keeps its meaning: code."""
    parts = re.split(r"(`[^`]+`)", str(text))
    return "".join(p.replace("|", "\\|") if n % 2 else RULES._m(p) for n, p in enumerate(parts))


def _head(model, title, description, file):
    return ["---", "type: Reference", 'kind: "data-meaning"', f"description: {json.dumps(description, ensure_ascii=False)}", "---", "", f"# {title}", "",
            f"Generated from `{file}`. Do not edit this page: change `{file}`, and build it again with `/speccen:arch-ontology-data-meaning`.", ""]


def _table(model, table, store=None):
    page = urllib.parse.quote(PAGES.page_name(*table.split(".", 1)))
    return f"[`{table}`](../../data-stores/{urllib.parse.quote(store or model['data_store'])}/tables/{page})"


def _source(evidence):
    if evidence is None:
        return "—"
    if evidence["kind"] == "document":
        return f"document: {_m(evidence['title'])}"
    if evidence["gone"]:
        return f"**{AGAIN.lower()}**: `{evidence['proof'].replace('`', chr(39)).replace('|', chr(92) + '|')}`"
    name = pathlib.PurePosixPath(evidence["path"]).name
    return f"[`{name}:{evidence['line']}`]({RULES.source_link(evidence).replace('(', '%28').replace(')', '%29')})"


def _gone(items):
    return [x for x in items if (x["evidence"] or {}).get("gone")]


def _again(model, *files, gone=()):
    marks = [m for m in model["check_again"] if m["file"] in files]
    if not marks and not gone:
        return []
    return [f"## {AGAIN}", "", "The code or the database changed after this was written. A person or an agent looks at each line, and corrects the file.", "",
            *(f"- The proof is gone: {_m(x['text'])} `{x['evidence']['proof'].replace('`', chr(39))}`" for x in gone),
            *(f"- {m['file']}{':' + str(m['line']) if m['line'] else ''}: {_m(m['text']).replace(chr(92) + '`', '`')}" for m in marks), ""]


def _later(model, part):
    names = model["later"][part]
    return ["## Not done yet", "", f"{len(names)} {'table is' if len(names) == 1 else 'tables are'} for another round.", "", ", ".join(_table(model, t) for t in names), ""] if names else []


def catalog(model, tables):
    c, areas = model["counts"], model["areas"]
    area_of = {t["table"]: t["area"] for t in model["tables"]}
    groups = {g["key"]: g for g in model["owner_groups"] or []}
    used_by, uses = {}, {}
    for name, t in tables.items():
        for fk in t.get("foreign_keys", []):
            to = f"{fk['references']['schema']}.{fk['references']['table']}"
            used_by.setdefault(to, set()).add(name)
            a, b = area_of.get(name), area_of.get(to)
            if a and b and a != b:
                uses[a, b] = uses.get((a, b), 0) + 1
    names, lists = {a["key"]: a["name"] for a in areas}, {x["table"] for x in model["code_lists"] or [] if not x["column"]}
    out = _head(model, f"Data catalog of {_m(model['database'])}", f"What each table of {model['database']} is for, by business area", "areas.txt")
    out += [f"**{c['with_area']} of {c['tables']} tables** have an area and a meaning.", "",
            "- **Area and meaning:** an agent wrote them from the names, the foreign keys and the code (`inferred`).",
            "- **Rows:** the estimate of the database that was read. Zero can mean that this copy has no such data.",
            "- **Used by:** the number of tables with a foreign key to this table. A link without a foreign key is not in this number.", ""]
    out += _again(model, "areas.txt")
    out += ["## Areas", "", "| Area | Meaning | Tables | Uses these areas (foreign keys) |", "|---|---|---:|---|"]
    for a in areas:
        links = ", ".join(f"{_m(names[b])} ({n})" for (x, b), n in sorted(uses.items(), key=lambda i: (-i[1], names[i[0][1]])) if x == a["key"])
        out.append(f"| [{_m(a['name'])}](#{a['key']}) | {_m(a['meaning'])} | {sum(x == a['key'] for x in area_of.values())} | {links or '—'} |")
    for a in areas:
        out += ["", f'<a id="{a["key"]}"></a>', f"## {_m(a['name'])}", "", _m(a["meaning"]), "",
                "| Table | Meaning | Rows | Used by |" + (" Owner |" if groups else ""), "|---|---|---:|---:|" + ("---|" if groups else "")]
        for t in (t for t in model["tables"] if t["area"] == a["key"]):
            rows = tables[t["table"]].get("row_estimate")
            g = groups.get(t["owner_group"])
            owner = f" [{_m(g['owner'] or 'Not known')}](ownership.md#{g['key']}) |" if g else " — |"
            out.append(f"| {_table(model, t['table'])} | {_m(t['meaning'])}{' [Code list](codelists.md)' if t['table'] in lists else ''} | {'—' if rows is None else f'{rows:,}'} | {len(used_by.get(t['table'], ()))} |" + (owner if groups else ""))
    return "\n".join(out + [""] + _later(model, "areas")).rstrip("\n") + "\n"


def ownership(model):
    c, groups = model["counts"], model["owner_groups"]
    of = {g["key"]: [t["table"] for t in model["tables"] if t["owner_group"] == g["key"]] for g in groups}
    title = lambda g: _m(g["source"] or "Not known")
    out = _head(model, f"Owner and source of truth of each table of {_m(model['database'])}", f"Where the content of each table of {model['database']} comes from, and who owns it", "owners.txt")
    out += [f"**{c['with_owner_group']} of {c['tables']} tables** are in a group. For {c['owner_not_known']} of them the owner is not known.", "",
            "- **Source of truth:** the place where a person or a program must change the data. A change in another place can be lost.",
            "- **Owner:** who decides about the content. `documented`: a document says it. `inferred`: a conclusion from the code. `not known`: nothing was found, and nobody guessed.",
            "- **Not seen:** triggers, and programs outside this repository.", ""]
    out += _again(model, "owners.txt", gone=_gone(x for g in groups for x in g["proofs"] + g["notes"]))
    out += ["## Overview", "", "| Source of truth | Tables | Owner | Owner known from | How the data arrive |", "|---|---:|---|---|---|"]
    out += [f"| [{title(g)}](#{g['key']}) | {len(of[g['key']])} | {_m(g['owner'] or 'Not known')} | {g['provenance']} | {_m(g['how'] or '—')} |" for g in groups]
    notes = [(g, x) for g in groups for x in g["notes"]]
    if notes:
        out += ["", "## Points to know", "", "| Group | Point | Evidence |", "|---|---|---|"]
        out += [f"| [{g['key']}](#{g['key']}) | {_m(x['text'])} | {_source(x['evidence'])} |" for g, x in notes]
    for g in groups:
        out += ["", f'<a id="{g["key"]}"></a>', f"## {title(g)}: {_m(g['owner'] or 'owner not known')}", ""] + ([_m(g["how"]), ""] if g["how"] else [])
        if g["proofs"]:
            out += ["| What was found | Evidence |", "|---|---|", *(f"| {_m(x['text'])} | {_source(x['evidence'])} |" for x in g["proofs"]), ""]
        out += [f"**Tables ({len(of[g['key']])}):** " + (", ".join(_table(model, t) for t in of[g["key"]]) or "—")]
    return "\n".join(out + [""] + _later(model, "owners")).rstrip("\n") + "\n"


def _place(evidence):
    """The file and line of an enum."""
    return _source({"kind": "code", "gone": None, **evidence}) if evidence["path"] else "in another repository"


def codelists(model, tables):
    lists = model["code_lists"]
    read = [x for x in lists if x["rows"] is not None]
    show = lambda x: _table(model, x["table"]) + (f".`{x['column']}`" if x["column"] else "")
    members = lambda x: ", ".join(_m(n if v is None else f"{n} = {v}") for n, v in x["members"]) or "—"
    rows = lambda x: "—" if x["column"] or tables[x["table"]].get("row_estimate") is None else f"{tables[x['table']]['row_estimate']:,}"
    out = _head(model, f"Code lists of {_m(model['database'])}", f"The small tables of {model['database']} with fixed values, and the enums of the code with the same meaning", "codelists.txt")
    out += ["A code list is a small table with an id and a name. When the code has an enum with the same values, both must change together.", "",
            f"**The rows of {len(read)} of {len(lists)} code lists were read** on {model['rows_read_on']}, with the approval of a person. An update does not read them again. The rows of the other lists were not read."
            if read else "**The rows were not read.** This page shows only the enums of the code, and no difference between a table and its enum.", ""]
    out += _again(model, "codelists.txt", "notes.txt")
    notes = [(x, n) for r in ("watch", "correct", "no effect") for x in lists for n in x["notes"] if n["result"] == r]
    if notes:
        out += ["## Points that were examined", "", "- `watch`: correct today, but a change can break it.", "", "| Code list | Result | Point |", "|---|---|---|", *(f"| {show(x)} | {n['result']} | {_m(n['text'])} |" for x, n in notes), ""]
    compared = [x for x in read if x["enum"]]
    if compared:
        items = lambda x, k: _m("; ".join(x[k])).replace("\\`", "`") or "—"
        out += ["## Table and enum compared", "", "| Code list | Enum | Rows | Only in the table | Only in the enum | Another name | Not compared |", "|---|---|---:|---|---|---|---|"]
        out += [f"| {show(x)} | `{x['enum'].rpartition('.')[2]}` | {len(x['rows'])} | " + " | ".join(items(x, k) for k in ("only_in_table", "only_in_enum", "other_name", "not_compared")) + " |" for x in compared] + [""]
    if read:
        out += ["## Values in the table", "", "| Code list | Values |", "|---|---|", *(f"| {show(x)} | {_m(', '.join(f'{a} = {b}' for a, b in x['rows'])) or 'empty table'} |" for x in read), ""]
    with_, without = [x for x in lists if x["enum"]], [x for x in lists if not x["enum"]]
    if with_:
        out += ["## With an enum in the code", "", "| Code list | Enum | Members in the code | Rows (estimate) | Compared by | Remark |", "|---|---|---|---:|---|---|"]
        out += [f"| {show(x)} | `{x['enum']}` {_place(x)} | {members(x)} | {rows(x)} | {x['compare']} | {_m(x['remark'] or '—')} |" for x in with_] + [""]
    copies = [(x, c) for x in with_ for c in x["copies"]]
    if copies:
        out += ["## Enums that are more than one time in the code", "", "| Enum of the list | Other enum with this name | Differences |", "|---|---|---|"]
        out += [f"| `{x['enum']}` | `{c['enum']}` {_place(c)} | {_m(', '.join(c['differences'])) or 'none'} |" for x, c in copies] + [""]
    if without:
        out += ["## Without an enum", "", "| Code list | Rows (estimate) | Remark |", "|---|---:|---|", *(f"| {show(x)} | {rows(x)} | {_m(x['remark'] or ('its enum is not in the code' if x['asked'] else '—'))} |" for x in without), ""]
    return "\n".join(out).rstrip("\n") + "\n"


def versions(model):
    subjects = model["versions"]
    where = lambda s: _table(model, s["table"], s["data_store"])
    out = _head(model, f"Versions, statuses and dates of {_m(model['database'])}", f"Which version, status or date makes a row of {model['database']} valid, and what the code does with it", "versions.txt")
    out += ["- **Rules:** an agent read them in the code (`inferred`), each with its proof. Nobody tested them in the application.",
            "- **watch:** a point that can surprise a person who changes the data or the code. **no effect:** the data exist, but no code uses them.",
            "- **Searches that find nothing:** the script repeats each search at every build. When one finds a line, this page has the mark \"check again\".", ""]
    out += _again(model, "versions.txt", gone=_gone(x for v in subjects for x in v["rules"] + v["notes"]))
    out += ["## Overview", "", "| Subject | Question | Stored in |", "|---|---|---|"]
    for v in subjects:
        first, more = v["stored"][:3], len(v["stored"]) - 3
        out.append(f"| [{_m(v['name'])}](#{v['key']}) | {_m(v['question'])} | {', '.join(where(s) for s in first) or 'not in a database'}{f' and {more} more' if more > 0 else ''} |")
    notes = [(v, n) for r in ("watch", "known issue", "no effect") for v in subjects for n in v["notes"] if n["result"] == r]
    if notes:
        out += ["", "## Points to know", "", "| Subject | Result | Point | Evidence |", "|---|---|---|---|"]
        out += [f"| [{_m(v['name'])}](#{v['key']}) | {n['result']} | {_m(n['text'])} | {_source(n['evidence'])} |" for v, n in notes]
    for v in subjects:
        out += ["", f'<a id="{v["key"]}"></a>', f"## {_m(v['name'])}", "", _m(v["question"]), ""]
        if v["stored"]:
            out += ["| Data store | Table | Columns |", "|---|---|---|", *(f"| {_m(s['data_store'])} | {where(s)} | {', '.join(f'`{c}`' for c in s['columns']) or '—'} |" for s in v["stored"]), ""]
        if v["values"]:
            out += ["| Value | Meaning |", "|---|---|", *(f"| {_m(x['value'])} | {_m(x['meaning'])} |" for x in v["values"]), ""]
        if v["rules"]:
            out += ["| Rule | Evidence |", "|---|---|", *(f"| {_m(x['text'])} | {_source(x['evidence'])} |" for x in v["rules"]), ""]
        if v["absent"]:
            code = lambda x: "`` " + x.replace("|", "\\|") + " ``"
            out += ["| Search that finds nothing | In | Result |", "|---|---|---|",
                    *(f"| {code(x['search'])} | {code(x['paths'])} | {"**check again**: " + _m(x["found"]) if x['found'] else 'nothing'} |" for x in v["absent"]), ""]
    return "\n".join(out).rstrip("\n") + "\n"
