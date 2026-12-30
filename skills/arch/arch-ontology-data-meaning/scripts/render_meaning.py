#!/usr/bin/env python3
"""The pages of the data meaning layer: catalog.md (areas and tables) and ownership.md (source of truth and owner).

    catalog(model, tables) -> Markdown; `tables` is {name: the table of schema.json}
    ownership(model)       -> Markdown

Standard library only. The same input gives the same text.
"""

import importlib.util
import json
import pathlib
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
_m = RULES._m


def _head(model, title, description, file):
    return ["---", "type: Reference", 'kind: "data-meaning"', f"description: {json.dumps(description, ensure_ascii=False)}", "---", "", f"# {title}", "",
            f"Generated from `{file}`. Do not edit this page: change `{file}`, and build it again with `/speccen:arch-ontology-data-meaning`.", ""]


def _table(model, table):
    page = urllib.parse.quote(PAGES.page_name(*table.split(".", 1)))
    return f"[`{table}`](../../data-stores/{urllib.parse.quote(model['data_store'])}/tables/{page})"


def _source(evidence):
    if evidence is None:
        return "—"
    if evidence["kind"] == "document":
        return f"document: {_m(evidence['title'])}"
    if evidence["gone"]:
        return f"**{AGAIN.lower()}**: `{evidence['proof'].replace('`', chr(39)).replace('|', chr(92) + '|')}`"
    name = pathlib.PurePosixPath(evidence["path"]).name
    return f"[`{name}:{evidence['line']}`]({RULES.source_link(evidence).replace('(', '%28').replace(')', '%29')})"


def _again(model, file, gone=()):
    marks = [m for m in model["check_again"] if m["file"] == file]
    if not marks and not gone:
        return []
    return [f"## {AGAIN}", "", "The code or the database changed after this was written. A person or an agent looks at each line, and corrects the file.", "",
            *(f"- The proof is gone: {_m(x['text'])} `{x['evidence']['proof'].replace('`', chr(39))}`" for x in gone),
            *(f"- {file}{':' + str(m['line']) if m['line'] else ''}: {_m(m['text']).replace(chr(92) + '`', '`')}" for m in marks), ""]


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
    names = {a["key"]: a["name"] for a in areas}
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
            out.append(f"| {_table(model, t['table'])} | {_m(t['meaning'])} | {'—' if rows is None else f'{rows:,}'} | {len(used_by.get(t['table'], ()))} |" + (owner if groups else ""))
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
    out += _again(model, "owners.txt", [x for g in groups for x in g["proofs"] + g["notes"] if (x["evidence"] or {}).get("gone")])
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
