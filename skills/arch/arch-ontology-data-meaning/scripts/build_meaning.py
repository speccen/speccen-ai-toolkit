#!/usr/bin/env python3
"""Check what an agent wrote about the tables of a data store, and make its pages.

    python build_meaning.py <data-store> [--root <repo-root>] [--update]

Reads in <repo-root>/.speccen/architecture/ontology/data-meaning/<data-store>/, each file only when it is there:
    areas.txt     the business areas, and what each table is for
    owners.txt    the source of truth and the owner of the content of each table
    codelists.txt the small tables with fixed values, with the enum of the code; notes.txt has the differences that were examined
    versions.txt  the versions, statuses and dates that make a row valid
    codelist-values.json  the rows of the code lists that a person approved (read_rows.py)
and the tables of data-stores/<data-store>/schema.json. It writes next to them:
    data-meaning.json                 for scripts (format speccen.ontology.data-meaning/1)
    catalog.md, ownership.md, codelists.md, versions.md      the page of each file
    sources.json                      the hashes of what was read, for ontology_status.py
and rewrites the ontology's index.md with every layer. It never writes the .txt files, and never connects to a database.

With --update, a change of the code or the database does not stop the build: a proof that is gone, a search that finds a line, a table without a
line and a line without a table get the mark "check again". A mistake in a file still stops it.

Exit codes: 0 written, 1 a mistake in a file (nothing is written), 2 usage error, no file or no data store, 3 written, with at least one
mark "check again" (only with --update), 4 an address or a configuration value would have been written.
"""

import argparse
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
LAYER, MAIN = "data-meaning", "data-meaning.json"
PROVENANCE = ("documented", "inferred", "not known")
LATER = "later"
AREA_FORMS = {"## ": "## <key> | <name> | <meaning>", "table": "<table> | <meaning>", LATER: "later | <tables>"}
OWNER_FORMS = {"## ": "## <key> | <source of truth> | <owner of the content> | <provenance> | <how the data arrive>", "tables": "tables | <tables>",
               "proof": "proof | <text> | <proof>", "note": "note | <text> | <proof, or ->", LATER: "later | <tables>"}
VERSION_FORMS = {"## ": "## <key> | <name> | <question>", "stored": "stored | <table> | <columns>", "value": "value | <value> | <meaning>", "rule": "rule | <text> | <proof>",
                 "note": "note | <result> | <text> | <proof, or ->", "absent": "absent | <search> | <paths>"}
LIST_FORM, NOTE_FORM = "<table, or table.column> | <enum, or -> | <remark>", "<table, or table.column> | <result> | <note>"
RESULTS, NOTE_RESULTS, COMPARE = ("no effect", "watch", "known issue"), ("no effect", "correct", "watch"), ("number", "name")
VALUES_FILE, VALUES_FORMAT = "codelist-values.json", "speccen.ontology.codelist-values/1"
EMPTY = {"none", "unknown", "notspecified", "undefined"}  # a member with one of these names and the value 0 stands for "no value"
PAGES = {"areas.txt": "catalog.md", "owners.txt": "ownership.md", "codelists.txt": "codelists.md", "versions.txt": "versions.md"}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROOF = _load(ARCH / "proof.py", "proof_for_meaning")
VALUES = _load(ARCH / "config_values.py", "config_values_for_meaning")
OF_SETTINGS = _load(ARCH / "settings_values.py", "settings_values_for_meaning")
INDEX = _load(ARCH / "ontology_index.py", "ontology_index_for_meaning")
SETTINGS = _load(ARCH / "architecture_settings.py", "architecture_settings_for_meaning")
ENUMS = _load(ARCH / "enums.py", "enums_for_meaning")
SOURCES = _load(ARCH / "ontology_sources.py", "ontology_sources_for_meaning")
RENDER = _load(HERE / "render_meaning.py", "render_meaning")
FORMAT, FILES = INDEX.MEANING_FORMAT, INDEX.MEANING_FILES


class Fail(Exception):
    """The build stops. `problems` is the list for the person or the agent; no file changed."""

    def __init__(self, problems, code=1):
        super().__init__("\n".join(problems))
        self.problems, self.code = problems, code


# --- the lines of a file ---

def _parts(line, form):
    """The parts of a line, without its first word. ValueError says what is wrong."""
    parts, count = [" ".join(p.split()) for p in line.split(" | ")], form.count(" | ") + 1
    if len(parts) != count:
        raise ValueError(f"{len(parts)} parts and not {count}; the form is `{form}`, and a text has no ` | `")
    if not all(parts):
        raise ValueError("a part is empty")
    return parts


def _heading(line, form, keys):
    key, *rest = _parts(line[3:], form[3:])
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", key):
        raise ValueError(f"the key `{key}` has only small letters, numbers and `-`")
    if key in keys:
        raise ValueError(f"the key `{key}` is there two times")
    return key, rest


def _lines(text):
    """(number, line) of each line that is not empty and not a comment."""
    for n, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        if line.strip() and not re.match(r"\s*#(?!#)", line):
            yield n, line.strip()


def _names(text):
    return [x for x in (p.strip() for p in text.split(",")) if x]


def _or_none(text):
    return None if text == "-" else text


class Part:
    """One file: its problems, its marks "check again", and which table belongs to which line."""

    def __init__(self, file, tables, reader, update):
        self.file, self.tables, self.reader, self.update = file, tables, reader, update
        self.problems, self.marks, self.warnings, self.given = [], [], [], []

    def wrong(self, n, text):
        self.problems.append((n, text))

    def changed(self, n, text):
        """Something that a change of the code or the database can do: a problem, or a mark in an update."""
        if self.update:
            self.marks.append({"file": self.file, "line": n or None, "text": text})
        else:
            self.wrong(n, text)

    def evidence(self, n, text):
        """`document: <title>` or a proof (proof.py)."""
        if text.startswith("document: "):
            return {"kind": "document", "title": text[len("document: "):]}
        out = {"kind": "code", "proof": text, "path": text.partition(" ~ ")[0].strip(), "line": None, "gone": None}
        try:
            hit = self.reader.find(text)
        except PROOF.Wrong as e:
            self.wrong(n, f"the proof: {e}; or it has the form `document: <title>`")
            return out
        if hit["gone"] and not self.update:
            self.wrong(n, f"the proof is gone: {hit['gone']}")
        if hit["warning"]:
            self.warnings.append((n, f"the proof: {hit['warning']}"))
        return {**out, **{k: hit[k] for k in ("path", "line", "gone")}}

    def table(self, n, name, tables=None):
        """The one table of a name, or None: then it is a problem or a mark."""
        hits = [] if name.endswith("*") else self._hits(name, tables)
        if len(hits) != 1:
            self.changed(n, f"`{name}` can be {', '.join(hits)}: write the schema also" if hits else f"`{name}` is no table of this data store")
        return hits[0] if len(hits) == 1 else None

    def _hits(self, name, tables=None):
        """The tables of a name: `table`, `schema.table`, or one of them with `*` at the end. Exactly, and then without capitals."""
        star, name, tables = name.endswith("*"), name.rstrip("*"), self.tables if tables is None else tables
        for same in (str, str.casefold):
            wanted = same(name)
            fits = (lambda x: same(x).startswith(wanted)) if star else (lambda x: same(x) == wanted)
            hits = [t for t in tables if fits(t)] or [t for t in tables if fits(t.partition(".")[2])]
            if hits:
                return hits
        return []

    def divide(self, places):
        """{table: the value of its line}, from self.given = [(line number, name, value)]. `places` is the word for a table with two lines."""
        own, stars, seen = {}, {}, {}
        for n, name, value in self.given:
            hits = self._hits(name)
            if name.casefold() in seen and name.endswith("*"):
                self.wrong(n, f"`{name}` is in {places} (line {seen[name.casefold()]} and this one)")
            seen.setdefault(name.casefold(), n)
            if not hits:
                self.changed(n, f"`{name}` is no table of this data store")
            elif name.endswith("*"):
                full = any(t.casefold().startswith(name[:-1].casefold()) for t in hits)
                for t in hits:  # the longest name wins; a name with a schema says more than one without
                    stars.setdefault(t, []).append((full, len(name), n, value))
            elif len(hits) > 1:
                self.changed(n, f"`{name}` can be {', '.join(hits)}: write the schema also")
            elif hits[0] in own:
                self.wrong(n, f"{hits[0]} is in {places} (line {own[hits[0]][0]} and this one)")
            else:
                own[hits[0]] = (n, value)
        out = {t: own[t][1] if t in own else max(stars[t], key=lambda x: x[:2])[3] for t in self.tables if t in own or t in stars}
        for t in self.tables:
            if t not in out:
                self.changed(0, f"{t} has no line")
        return out


def read_areas(text, part):
    """({"areas": ...}, {table: (area, meaning)}, the tables for later)"""
    areas, key = {}, None
    for n, line in _lines(text):
        try:
            if line.startswith("##"):
                key, (name, meaning) = _heading(line, AREA_FORMS["## "], areas)
                areas[key] = {"key": key, "name": name, "meaning": meaning, "at": n}
                continue
            name, meaning = _parts(line, AREA_FORMS["table"])
            if name == LATER:
                part.given += [(n, x, None) for x in _names(meaning)]
            elif key is None:
                raise ValueError("a table is below an area: `## <key> | <name> | <meaning>`")
            else:
                part.given.append((n, name, (key, meaning)))
        except ValueError as e:
            part.wrong(n, str(e))
    for a in areas.values():
        at = a.pop("at")
        if not any(v and v[0] == a["key"] for _, _, v in part.given):
            part.wrong(at, f"the area `{a['key']}` has no table")
    found = part.divide("two lines")
    return list(areas.values()), {t: v for t, v in found.items() if v}, [t for t, v in found.items() if not v]


def read_owners(text, part):
    """(the groups, {table: group}, the tables for later)"""
    groups, group = {}, None
    for n, line in _lines(text):
        try:
            if line.startswith("##"):
                group = None
                key, (source, owner, provenance, how) = _heading(line, OWNER_FORMS["## "], groups)
                group = groups[key] = {"key": key, "source": _or_none(source), "owner": _or_none(owner), "provenance": provenance, "how": _or_none(how), "proofs": [], "notes": [], "at": n}
                if provenance not in PROVENANCE:
                    raise ValueError(f"unknown provenance `{provenance}`; use {', '.join(PROVENANCE)}")
                if (provenance == "not known") != (owner == "-"):
                    raise ValueError("the owner is `-` when the provenance is `not known`, and only then: never write a guess")
                continue
            kind = line.partition(" | ")[0].strip()
            if kind == LATER:
                part.given += [(n, x, None) for x in _names(_parts(line, OWNER_FORMS[LATER])[1])]
                continue
            if kind not in OWNER_FORMS:
                raise ValueError("unknown line; a line starts with `## `, `tables | `, `proof | `, `note | ` or `later | `")
            if not groups:
                raise ValueError(f"a line is below a group: `{OWNER_FORMS['## ']}`")
            _, *rest = _parts(line, OWNER_FORMS[kind])
            if group is None:
                continue  # the heading has a mistake, and that is in the list
            if kind == "tables":
                part.given += [(n, x, group["key"]) for x in _names(rest[0])]
            else:
                group[f"{kind}s"].append({"text": rest[0], "evidence": None if kind == "note" and rest[1] == "-" else part.evidence(n, rest[1])})
        except ValueError as e:
            part.wrong(n, str(e))
    for g in groups.values():
        at = g.pop("at")
        if not any(v == g["key"] for _, _, v in part.given):
            part.wrong(at, f"the group `{g['key']}` has no table")
        if g["owner"] and not g["proofs"]:
            part.warnings.append((at, f"the group `{g['key']}` has an owner and no `proof` line"))
    found = part.divide("two groups")
    return list(groups.values()), {t: v for t, v in found.items() if v}, [t for t, v in found.items() if not v]


def _one_of(value, allowed, what):
    if value not in allowed:
        raise ValueError(f"unknown {what} `{value}`; use {', '.join(allowed)}")
    return value


def read_versions(text, part, name, stores):
    """The subjects. `stores(id)` gives {table: the table of schema.json} of another data store, or None."""
    subjects, subject = {}, None

    def stored(n, table, wanted):
        other, colon, rest = table.partition(": ")
        store, tables = (other, stores(other)) if colon else (name, part.tables)
        if tables is None:
            raise ValueError(f"there is no data store `{other}` in the ontology")
        hit = part.table(n, rest if colon else table, tables)
        if not hit:
            return
        have, columns = [c["name"] for c in tables[hit]["columns"]], []
        for w in _names(wanted):
            fits = [c for c in have if (c.startswith(w[:-1]) if w.endswith("*") else c.endswith(w[1:]) if w.startswith("*") else c == w)]
            if not fits:
                part.changed(n, f"{hit} has no column `{w}`")
            columns += [c for c in fits if c not in columns]
        subject["stored"].append({"data_store": store, "table": hit, "columns": columns})

    for n, line in _lines(text):
        try:
            if line.startswith("##"):
                subject = None
                key, (title, question) = _heading(line, VERSION_FORMS["## "], subjects)
                subject = subjects[key] = {"key": key, "name": title, "question": question, "stored": [], "values": [], "rules": [], "notes": [], "absent": []}
                continue
            kind = line.partition(" | ")[0].strip()
            if kind not in VERSION_FORMS:
                raise ValueError("unknown line; a line starts with `## `, " + ", ".join(f"`{k} | `" for k in list(VERSION_FORMS)[1:]))
            if not subjects:
                raise ValueError(f"a line is below a subject: `{VERSION_FORMS['## ']}`")
            if subject is None:
                continue  # the heading has a mistake, and that is in the list
            if kind == "absent":  # a search can have ` | ` in it
                search, bar, paths = line.partition(" | ")[2].rpartition(" | ")
                if not bar or not search.strip() or not paths.strip():
                    raise ValueError(f"the form is `{VERSION_FORMS['absent']}`")
                item = {"search": search.strip(), "paths": " ".join(paths.split()), "found": None}
                try:
                    hits = part.reader.search(item["search"], item["paths"])
                except PROOF.Wrong as e:
                    if str(e).startswith("it is not"):
                        raise ValueError(str(e))
                    item["found"] = str(e)
                    part.changed(n, f"the search proves nothing: {e}")
                else:
                    if hits:
                        item["found"] = f"{hits[0][0]}:{hits[0][1]}"
                        part.changed(n, f"the search must find nothing, and finds {item['found']}" + (f" and {len(hits) - 1} more" if len(hits) > 1 else ""))
                subject["absent"].append(item)
                continue
            _, *rest = _parts(line, VERSION_FORMS[kind])
            if kind == "stored":
                stored(n, *rest)
            elif kind == "value":
                subject["values"].append({"value": rest[0], "meaning": rest[1]})
            elif kind == "rule":
                subject["rules"].append({"text": rest[0], "evidence": part.evidence(n, rest[1])})
            else:
                subject["notes"].append({"result": _one_of(rest[0], RESULTS, "result"), "text": rest[1], "evidence": None if rest[2] == "-" else part.evidence(n, rest[2])})
        except ValueError as e:
            part.wrong(n, str(e))
    return list(subjects.values())


def _place(part, n, text):
    """(table, column or None) of `table` or `table.column`; None when there is no such place."""
    if not part._hits(text) and "." in text:
        table, _, column = text.rpartition(".")
        hits = part._hits(table)
        if len(hits) == 1 and column in [c["name"] for c in part.tables[hits[0]]["columns"]]:
            return hits[0], column
        part.changed(n, f"`{text}` is no table and no column of this data store")
        return None
    hit = part.table(n, text)
    return (hit, None) if hit else None


def compare_rows(item, rows):
    """What is only in the table, only in the enum, or has another name in the enum. `compare` says if the numbers or the names are the same thing."""
    plain = lambda x: re.sub(r"[\W_]", "", x.casefold())
    item.update(rows=rows, only_in_table=[], only_in_enum=[], other_name=[], not_compared=[])
    if item["members"] is None:
        return
    by_name = item["compare"] == "name"
    members, seen = {}, set()
    for m in item["members"]:
        if by_name or isinstance(m[1], int):
            members.setdefault(plain(m[0]) if by_name else str(m[1]), []).append(m)
        else:
            item["not_compared"].append(ENUMS.text(m))
    for number, name in rows:
        key = plain(name) if by_name else number
        seen.add(key)
        if key not in members:
            item["only_in_table"].append(f"{number} = {name}")
        elif not by_name and plain(name) not in {plain(m[0]) for m in members[key]}:
            item["other_name"].append(f"{number}: `{name}` and `{members[key][0][0]}`")
    item["only_in_enum"] = [ENUMS.text(m) for k, ms in members.items() if k not in seen for m in ms if not (m[1] in (0, None) and plain(m[0]) in EMPTY)]


def read_codelists(text, notes, part, note_part, enums, values=None):
    """The code lists. `enums(names)` gives the enums of the code with these names (enums.py); None when only the tables and columns matter.
    `values` is the content of codelist-values.json."""
    lists, lines = {}, []
    for n, line in _lines(text):
        try:
            parts = [" ".join(p.split()) for p in re.split(r"(?<= )\|(?= |$)", line)]
            options = {}
            while len(parts) > 3 and parts[-1].partition(": ")[0] in ("compare", "columns"):
                key, _, options[key] = parts.pop().partition(": ")
            compare, columns = options.get("compare", "number"), _names(options.get("columns", "")) or None
            if columns and (len(columns) != 2 or columns[0] == columns[1]):
                raise ValueError("the form is `columns: <column with the id>, <column with the name>`")
            if len(parts) not in (2, 3) or not parts[0] or not parts[1]:
                raise ValueError(f"the form is `{LIST_FORM}`, and then `compare: name` when the code uses the texts, and `columns: <id>, <name>` to read its rows; a text has no ` | `")
            _one_of(compare, COMPARE, "way to compare")
            lines.append((n, parts[0], _or_none(parts[1]), (parts + [""])[2], compare, columns))
        except ValueError as e:
            part.wrong(n, str(e))
    found = enums(sorted({x[2] for x in lines if x[2]})) if enums else {}
    for n, name, enum, remark, compare, columns in lines:
        places = [(t, None) for t in part._hits(name)] if name.endswith("*") else [p for p in [_place(part, n, name)] if p]
        if name.endswith("*") and not places:
            part.changed(n, f"`{name}` is no table of this data store")
        copies = found.get(enum, [])
        if enums and enum and not copies:
            part.changed(n, f"there is no enum `{enum}` in the code")
        exact = [e for e in copies if e["name"] == enum]
        one = (exact or copies or [None])[0]
        others = [e for e in found.get((enum or "").rpartition(".")[2], []) if one and e is not one]
        if not exact and any(ENUMS.differences(one, e) for e in copies):
            part.changed(n, f"the code has more than one enum `{enum}`, and they are not the same: write the full name of one ({', '.join(dict.fromkeys(e['name'] for e in copies))})")
        for table, column in places:
            if (table, column) in lists:
                part.wrong(n, f"{table}{'.' + column if column else ''} is there two times")
                continue
            lists[table, column] = {"table": table, "column": column, "asked": enum, "enum": one and one["name"], "path": one and one["path"], "line": one and one["line"], "members": one and one["members"],
                                    "copies": [{"enum": e["name"], "path": e["path"], "line": e["line"], "differences": ENUMS.differences(one, e)} for e in others],
                                    "compare": compare, "remark": remark or None, "notes": [], "columns": columns, "rows": None}
            if columns:
                missing = columns if column else [c for c in columns if c not in [x["name"] for x in part.tables[table]["columns"]]]
                if missing:
                    part.changed(n, f"{table} has no column `{missing[0]}`" if not column else "only a table has rows to read, and not a column")
                have = ((values or {}).get("lists") or {}).get(table)
                if have and have["columns"] == columns:
                    compare_rows(lists[table, column], have["rows"])
    for n, line in _lines(notes):
        try:
            name, result, note = _parts(line, NOTE_FORM)
            _one_of(result, NOTE_RESULTS, "result")
            place = _place(note_part, n, name)
            if place and place not in lists:
                raise ValueError(f"`{name}` is not in codelists.txt")
            if place:
                lists[place]["notes"].append({"result": result, "text": note})
        except ValueError as e:
            note_part.wrong(n, str(e))
    return list(lists.values())


# --- the layer ---

def _text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        raise Fail([f"{path} cannot be read as UTF-8: {e}"], 2)


def _gone(doc):
    return [x for g in [*(doc["owner_groups"] or []), *(doc["versions"] or [])] for x in g.get("proofs", []) + g.get("rules", []) + g["notes"] if (x["evidence"] or {}).get("gone")]


def write_layer(onto, name, root, update=False, settings=None):
    """Check the files of data-meaning/<name>/ and write the layer. Returns (the model, the warnings, the written paths).
    `root` is where a proof path starts; `settings` is the folder with the appsettings files, the root when it is not given."""
    onto, root = pathlib.Path(onto), pathlib.Path(root)
    folder = onto / LAYER / name
    if name in ("", ".", "..") or re.search(r"[/\\]", name):
        raise Fail([f"`{name}` is not the name of a data store"], 2)
    texts = {f: _text(folder / f) for f in FILES if (folder / f).is_file()}
    if not texts:
        raise Fail([f"there is no {' or '.join(FILES)} in {folder}; write one of them first"], 2)
    if "codelists.txt" in texts and (folder / "notes.txt").is_file():
        texts["notes.txt"] = _text(folder / "notes.txt")
    read_stores = {}

    def store_of(one):
        """(the document of a data store, its tables), or None"""
        if one not in read_stores:
            try:
                doc = json.loads((onto / "data-stores" / one / "schema.json").read_text(encoding="utf-8")) if re.fullmatch(r"[\w-][\w.-]*", one) else None
                read_stores[one] = doc and (doc, {f"{t['schema']}.{t['name']}": t for t in doc["tables"]})
            except (OSError, ValueError, KeyError, TypeError):
                read_stores[one] = None
        return read_stores[one]

    if not store_of(name):
        raise Fail([f"there is no data store {name} in the ontology; run /speccen:arch-ontology-data-store first"], 2)
    store, tables = store_of(name)
    for other in re.findall(r"^\s*stored \| (\S+): ", texts.get("versions.txt", ""), re.MULTILINE):
        store_of(other)
    # The data store layer has these names already. SQL writes them also in brackets and in quotes.
    known = {x for one, got in read_stores.items() if got for x in (one, got[0]["database"])}
    for a, z in (("", ""), ("[", "]"), ('"', '"')):
        for t in (t for got in read_stores.values() if got for t in got[0]["tables"]):
            schema, table = f"{a}{t['schema']}{z}", f"{a}{t['name']}{z}"
            known |= {schema, table, f"{schema}.{table}"}
    secrets = OF_SETTINGS.secrets(pathlib.Path(settings) if settings else root, "\n".join(texts.values())) - known
    private = [x for f, text in texts.items() for x in VALUES.private(text, secrets, f)]
    if private:
        raise Fail(private, 4)

    reader, parts, content = PROOF.Reader(root), [], {}
    for file, read in (("areas.txt", read_areas), ("owners.txt", read_owners)):
        if file in texts:
            part = Part(file, tables, reader, update)
            content[file] = read(texts[file], part)
            parts.append(part)
    lists, versions, enums, read_on = None, None, {}, None
    if "codelists.txt" in texts:
        part, note_part = Part("codelists.txt", tables, reader, update), Part("notes.txt", tables, reader, update)
        values = None
        if (folder / VALUES_FILE).is_file():
            try:
                values = json.loads(_text(folder / VALUES_FILE))
            except ValueError:
                values = {}
            if values.get("format") != VALUES_FORMAT or values.get("database") != store["database"]:
                raise Fail([f"{VALUES_FILE} is not of this database or cannot be read; read the rows again with read_rows.py, or remove it"], 2)
        lists = read_codelists(texts["codelists.txt"], texts.get("notes.txt", ""), part, note_part, lambda names: enums.update(ENUMS.read(root, onto, names, reader.files())) or enums, values)
        parts += [part, note_part]
        read_on = values and values["read_on"]
    if "versions.txt" in texts:
        part = Part("versions.txt", tables, reader, update)
        versions = read_versions(texts["versions.txt"], part, name, lambda one: (store_of(one) or (None, None))[1])
        parts.append(part)
    line = lambda p, n, x: f"{p.file}:{n}: {x}" if n else f"{p.file}: {x}"
    problems = [line(p, n, x) for p in parts for n, x in sorted(p.problems, key=lambda x: (x[0] or sys.maxsize, x[1]))]
    if problems:
        if any(x.endswith("has no line") for x in problems):
            problems.append("write a line for each table; a table for another round has a line `later | <tables>`")
        raise Fail(problems)
    areas, area_of, later = content.get("areas.txt", (None, {}, []))
    groups, group_of, without = content.get("owners.txt", (None, {}, []))
    model = {"format": FORMAT, "data_store": name, "database": store["database"], "counts": {}, "areas": areas, "owner_groups": groups,
             "code_lists": lists, "rows_read_on": read_on, "versions": versions,
             "tables": [{"table": t, "area": area_of.get(t, (None, None))[0], "meaning": area_of.get(t, (None, None))[1], "owner_group": group_of.get(t)} for t in tables],
             "later": {"areas": later, "owners": without}, "check_again": [m for p in parts for m in p.marks]}
    model["counts"] = {"tables": len(tables), "areas": len(areas or []), "with_area": len(area_of), "owner_groups": len(groups or []), "with_owner_group": len(group_of),
                       "owner_not_known": sum(g["owner"] is None for g in groups or [] for t in group_of.values() if t == g["key"]), "code_lists": len(lists or []), "versions": len(versions or []),
                       "check_again": len(model["check_again"]) + len(_gone(model))}
    files = {MAIN: json.dumps(model, indent=1, ensure_ascii=False) + "\n"}
    if areas is not None:
        files["catalog.md"] = RENDER.catalog(model, tables)
    if groups is not None:
        files["ownership.md"] = RENDER.ownership(model)
    if lists is not None:
        files["codelists.md"] = RENDER.codelists(model, tables)
    if versions is not None:
        files["versions.md"] = RENDER.versions(model)
    for file, out in files.items():
        if VALUES.found(out, secrets):
            raise Fail([f"{file} would contain a configuration value; nothing was written"], 4)
    files["sources.json"] = SOURCES.text(
        {**SOURCES.record(LAYER, onto, name, root, more=[f"data-stores/{x}/schema.json" for x in sorted(read_stores) if read_stores[x]]),
         **({"enums_sha256": ENUMS.digest(enums)} if enums else {})}, files[MAIN])
    for file in set(PAGES.values()) - set(files):
        (folder / file).unlink(missing_ok=True)
    for file, out in files.items():
        (folder / file).write_bytes(out.encode("utf-8"))  # the same bytes on each computer
    (onto / "index.md").write_bytes(INDEX.build_index(onto).encode("utf-8"))
    return model, [line(p, n, x) for p in parts for n, x in p.warnings], [folder / f for f in files] + [onto / "index.md"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the files of the data meaning of a data store and write data-meaning.json and its pages.")
    parser.add_argument("data_store", help="the name of the folder under .speccen/architecture/ontology/data-stores/")
    parser.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    parser.add_argument("--update", action="store_true", help='keep what does not match the code or the database now, with the mark "check again"')
    parser.add_argument("--ontology", help="for update_architecture.py: read and write the layers in this folder, and not in the root")
    args = parser.parse_args(argv)
    onto = pathlib.Path(args.ontology or pathlib.Path(args.root) / ".speccen" / "architecture" / "ontology")
    try:
        model, warnings, written = write_layer(onto, args.data_store, args.root, args.update)
    except Fail as e:
        print(f"error: nothing was written, {len(e.problems)} to correct" if e.code == 1 else "error: nothing was written", file=sys.stderr)
        print("\n".join(e.problems), file=sys.stderr)
        return e.code
    for x in warnings + ([] if args.ontology else SETTINGS.after_build(args.root)):
        print(f"warning: {x}", file=sys.stderr)
    c = model["counts"]
    said = ([f"{c['with_area']} with an area ({c['areas']} areas)"] if model["areas"] is not None else []) + (
        [f"{c['with_owner_group']} with an owner group ({c['owner_groups']} groups, {c['owner_not_known']} tables with an owner that is not known)"] if model["owner_groups"] is not None else []) + [
        f"{c[k]} {what}" for k, what in (("code_lists", "code lists"), ("versions", "subjects about versions")) if model[k] is not None]
    print(f"{args.data_store}: {c['tables']} tables, {', '.join(said)}, {c['check_again']} to check again")
    for path in written:
        print(path)
    print(INDEX.store_line(onto))
    return 3 if c["check_again"] else 0


if __name__ == "__main__":
    sys.exit(main())
