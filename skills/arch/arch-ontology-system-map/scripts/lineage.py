#!/usr/bin/env python3
"""The lineage of the system map: for each table the components that read or write it, directly or through a cache. Used by build_map.py.

    read_adapter(text, codebases)  -> (the adapters, the problems); a problem is (line, text)
    build(root, onto, adapters)    -> the content of lineage.json, or None when there is no components layer
    markdown(doc)                  -> lineage.md

The direct use comes from the data links of the components layers. For the caches, a person or an agent says in caches.txt with search patterns which
classes are caches, how a cache is filled, and how code reads one. Each pattern has one group: the name that it finds; the pattern of a `member` line has
the groups `member` and `cache`, for a cache that the code reads under another name than its class. In a pattern, `{ICacheFactory}`
stands for each name that a file declares with that type. The code is read as text, without its comments. Standard library only.
"""

import importlib.util
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
FORMAT = "speccen.ontology.lineage/1"
FORMS = {"adapter": "adapter | <name>", "caches": "caches | <codebase> | <files> | <pattern>", "name": "name | <text with *>",
         "member": "member | <codebase> | <files> | <pattern>", "fill": "fill | <pattern>", "related": "related | <pattern>",
         "from": "from | <pattern>", "read": "read | <codebase> | <files> | <pattern>"}
NOT_SEEN = "Not seen: access by reflection or with a dynamic key, a stored procedure, raw SQL, and an `Include` outside the loader of the caches. So a table without a user can be in use."
VERBS = ("`writes` and `reads`: the code shows it. `uses`: the code does not show which one, for example when a component reads rows and then saves changes. "
         "A component can use a cache without using each table behind it.")
TYPE_NAME = re.compile(r"\{([A-Za-z_]\w*)\}")
MOST_NAMES = 10


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCAN = _load(ARCH / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_lineage")


# --- caches.txt ---

def _pattern(text, groups=None):
    try:
        found = re.compile(TYPE_NAME.sub("X", text))
    except re.error as e:
        raise ValueError(f"the pattern is not correct: {e}")
    if groups:
        if set(found.groupindex) != groups or found.groups != len(groups):
            raise ValueError("the pattern has the groups " + " and ".join(f"`{g}`" for g in sorted(groups)) + ", each written as `(?P<name>…)`")
    elif found.groups != 1:
        raise ValueError("a pattern has one group: the name that it finds; write another group as `(?:…)`")
    return text


def read_adapter(text, codebases):
    """`codebases` is {name: its components.json}."""
    adapters, problems, now = [], [], None
    for n, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        line = line.strip()
        if not line or line == "#" or line.startswith("# "):
            continue
        kind, *parts = (p.strip() for p in line.split(" | "))
        try:
            if kind not in FORMS:
                raise ValueError(f"unknown line; a line starts with {', '.join(f'`{k} | `' for k in FORMS)} or `# `")
            through = parts.pop()[len("through: "):] if kind == "fill" and len(parts) == 2 and parts[1].startswith("through: ") else None
            if len(parts) != FORMS[kind].count(" | ") or not all(parts):
                raise ValueError(f"the form is `{FORMS[kind]}`" + (", and then `through: <component>`" if kind == "fill" else ""))
            if kind == "adapter":
                now = {"name": parts[0], "line": n, "caches": [], "name_of_class": "*", "member": [], "fill": [], "related": [], "from": [], "read": []}
                adapters.append(now)
                continue
            if now is None:
                raise ValueError("this line is below an `adapter | <name>` line")
            if kind == "name":
                if parts[0].count("*") != 1:
                    raise ValueError("the text has one `*`: the place of the name that the code uses")
                now["name_of_class"] = parts[0]
                continue
            entry = {"line": n, "pattern": _pattern(parts[-1], {"member", "cache"} if kind == "member" else None)}
            if kind in ("caches", "member", "read"):
                if parts[0] not in codebases:
                    raise ValueError(f"there is no components layer `{parts[0]}`")
                entry |= {"codebase": parts[0], "files": parts[1]}
            if through is not None:
                if not any(c["name"] == through for d in codebases.values() for c in d["components"]):
                    raise ValueError(f"there is no component `{through}`")
                entry["through"] = through
            now[kind].append(entry)
        except ValueError as e:
            problems.append((n, str(e)))
    problems += [(a["line"], f"the adapter `{a['name']}` has no `caches` line") for a in adapters if not a["caches"] and not problems]
    return adapters, problems


# --- the code ---

class Code:
    """The C# files of the codebases, each read one time."""

    def __init__(self, root, onto, codebases):
        self.root, self.docs, self.of, self._text, self._listed, self._components = pathlib.Path(root), codebases, {}, {}, {}, {}
        for name in codebases:
            record = json.loads((onto / "components" / name / "sources.json").read_text(encoding="utf-8")) if (onto / "components" / name / "sources.json").is_file() else {}
            at = record.get("source_root")
            self.of[name] = (at, record.get("exclude") or []) if at and (self.root / at).is_dir() else None

    def path(self, codebase, file):
        """A path of the components layer, from the root of the repository."""
        at = (self.of[codebase] or (None,))[0]
        return file if at in (None, ".") else f"{at}/{file}"

    def files(self, codebase, glob):
        if self.of[codebase] is None:
            return []
        if codebase not in self._listed:
            at, exclude = self.of[codebase]
            self._listed[codebase] = [self.path(codebase, p.relative_to(self.root / at).as_posix()) for p in SCAN.files(self.root / at, "*.cs", exclude)[0]]
        form = SCAN._pattern(glob)
        return [p for p in self._listed[codebase] if form.fullmatch(p)]

    def raw(self, path):
        if path not in self._text:
            try:
                self._text[path] = [(self.root / path).read_text(encoding="utf-8-sig", errors="replace"), None]
            except OSError:
                self._text[path] = ["", ""]
        return self._text[path][0]

    def text(self, path):
        """The code without its comments, with the same offsets."""
        raw = self.raw(path)
        if self._text[path][1] is None:
            self._text[path][1] = SCAN.mask(raw)[0]
        return self._text[path][1]

    def find(self, path, pattern):
        """[(name, offset)]. A file whose text with comments has no hit is not read further. A type that the file does not have matches nothing."""
        types = TYPE_NAME.findall(pattern)
        raw = self.raw(path)
        names = {t: sorted(set(re.findall(rf"\b{t}\s*\??\s+(\w+)", raw))) for t in types}
        form = re.compile(TYPE_NAME.sub(lambda m: "(?:" + ("|".join(names[m[1]]) or r"(?!)") + ")", pattern))
        found = form.finditer(self.text(path)) if form.search(raw) else ()
        return [((m["member"], m["cache"]) if form.groups == 2 else m[1], m.start(1)) for m in found]

    def component(self, codebase, path, offset):
        """The component of a place in a file: the last one that starts before it; else the name of the file."""
        if codebase not in self._components:
            here = self._components[codebase] = {}
            for c in self.docs[codebase]["components"]:
                here.setdefault(self.path(codebase, c["file"]), []).append((c["line"], c["name"]))
        line = self.line(path, offset)
        return max(((at, n) for at, n in self._components[codebase].get(path, []) if at <= line), default=(0, pathlib.PurePosixPath(path).stem))[1]

    def line(self, path, offset):
        return self.raw(path).count("\n", 0, offset) + 1


# --- the lineage ---

def _statement(code, member):
    """The text of a property or method: up to the `;` at the end of a line, or to its closing brace."""
    m = re.search(rf"\s{re.escape(member)}\s*(?:<[^>()]*>)?\s*(?:\([^()]*\))?\s*(=>|\{{)", code)
    if not m:
        return ""
    if m[1] == "{":
        return code[m.end():SCAN.match_brace(code, m.end() - 1)]
    end = re.compile(r";[ \t\r]*(?:\n|$)").search(code, m.end())
    return code[m.end():end.start() if end else len(code)]


def _table(schema, table):
    return f"{schema}.{table}" if schema else str(table)


class Lineage:
    def __init__(self, root, onto, codebases, stores):
        self.code, self.docs, self.stores = Code(root, onto, codebases), codebases, stores
        self.notes, self.warnings, self.caches, self.loaders = [], [], {}, set()
        self.links = [(name, d.get("data_store"), link) for name, d in codebases.items() for link in d["data_links"] if link.get("table")]
        self.models = {}  # by short name; two classes can have the same one
        for name, d in codebases.items():
            for m in d.get("models", []):
                self.models.setdefault((name, m["full_name"].split(".")[-1]), []).append(m)

    def note(self, text):
        if text not in self.notes:
            self.notes.append(text)

    def _nothing(self, entry, what):
        text = f"the pattern of line {entry['line']} of caches.txt finds nothing: {what}"
        self.warnings.append((entry["line"], f"this pattern finds nothing: {what}"))
        self.note(text)

    # - how a cache is filled -

    def _sets(self, entry, name, related):
        """{(store, table)} behind the name of a set that a cache reads, with the tables that arrive as related data."""
        through = entry.get("through")
        out = set()
        for codebase, store, link in self.links:
            if through and link["component"] != through:
                continue
            if name in link["methods"] if through else name in (link["entity"], link["table"]):
                out.add((store, _table(link["schema"], link["table"])))
                if through:
                    self.loaders.add((codebase, through))
                    code = _statement(self.code.text(self.code.path(codebase, link["file"])), name)
                    for r in related:
                        for path in dict.fromkeys(re.findall(r["pattern"], code)):
                            out |= self._related(codebase, store, link["entity"], path, f"{through}.{name}")
        return out

    def _related(self, codebase, store, entity, path, where):
        """The tables of a path of navigation properties, such as `Category.Taxes`."""
        ways = [self._follow(codebase, store, m, path.split(".")) for m in self.models.get((codebase, entity.split(".")[-1]), [])]
        whole = [out for out, stop in ways if not stop]
        if whole and all(x == whole[0] for x in whole):  # classes with one name: the one that has the path, or all give the same tables
            return whole[0]
        stops = sorted({stop for _, stop in ways if stop})
        self.note(f"{where}: the related data `{path}` cannot be followed" + (f" at `{stops[0]}`" if len(stops) == 1 and not whole else ": more classes have the name of the entity" if len(ways) > 1 else ""))
        return ways[0][0] if len(ways) == 1 else set()

    def _follow(self, codebase, store, model, steps):
        """(the tables of the path, the step where it stops)"""
        out = set()
        for step in steps:
            prop = self._property(codebase, model, step)
            model = self._model(codebase, re.findall(r"[\w.]+", prop["type"])[-1], model) if prop else None
            if not model or not model.get("table"):
                return out, step
            out.add((store, _table(model.get("schema"), model["table"])))
        return out, None

    def _model(self, codebase, name, near):
        """The class that a type name in the class `near` means: the one of the same namespace when there are more; None when that is not clear."""
        found = self.models.get((codebase, name.split(".")[-1]), [])
        space = lambda m: m["full_name"].rpartition(".")[0]
        found = [m for m in found if space(m) == space(near)] or found
        return found[0] if len(found) == 1 else None

    def _property(self, codebase, model, name):
        """A property of a class or of a base class."""
        seen = []
        while model and model not in seen:
            seen.append(model)
            for p in model.get("properties", []):
                if p["name"] == name:
                    return p
            model = next((b for b in (self._model(codebase, b.split("<")[0], model) for b in model.get("bases", [])) if b), None)
        return None

    def _fill(self, adapter):
        found = {}
        for entry in adapter["caches"]:
            hits = [(name, entry["codebase"], path) for path in self.code.files(entry["codebase"], entry["files"]) for name, _ in self.code.find(path, entry["pattern"])]
            for name, codebase, path in hits:
                found.setdefault(name, (codebase, path))
            if not hits:
                self._nothing(entry, "no cache in these files")
        members = {}
        for entry in adapter["member"]:
            hits = [x for path in self.code.files(entry["codebase"], entry["files"]) for x, _ in self.code.find(path, entry["pattern"])]
            members |= {member: cache for member, cache in hits if cache in found}
            if not hits:
                self._nothing(entry, "no member with its cache in these files")
        name_of = lambda member: members.get(member) or adapter["name_of_class"].replace("*", member)
        for name, (codebase, path) in sorted(found.items()):
            if name in self.caches:
                self.note(f"{name}: two adapters have this cache; the first one counts")
                continue
            own = {(store, _table(link["schema"], link["table"])) for c, store, link in self.links if c == codebase and link["component"] == name}
            for entry in adapter["fill"]:
                for of in dict.fromkeys(x for x, _ in self.code.find(path, entry["pattern"])):
                    tables = self._sets(entry, of, adapter["related"])
                    own |= tables
                    if not tables:
                        self.note(f"{name}: no table is known for `{of}`")
            others = []
            for entry in adapter["from"]:
                for of in dict.fromkeys(x for x, _ in self.code.find(path, entry["pattern"])):
                    if name_of(of) in found:
                        others.append(name_of(of))
                    else:
                        self.note(f"{name}: no cache is known for `{of}`")
            self.caches[name] = {"codebase": codebase, "file": path, "own": own, "from": sorted(set(others) - {name}), "readers": {}}
        return name_of, found

    # - who reads a cache -

    def _read(self, adapter, name_of, found):
        unknown = set()
        for entry in adapter["read"]:
            hits = 0
            for path in self.code.files(entry["codebase"], entry["files"]):
                for of, offset in self.code.find(path, entry["pattern"]):
                    if name_of(of) not in found:
                        unknown.add(of)
                        continue
                    who = (entry["codebase"], self.code.component(entry["codebase"], path, offset))
                    hits += 1
                    if who[1] not in found:  # a cache that is built from another one is no user
                        self.caches[name_of(of)]["readers"].setdefault(who, (path, self.code.line(path, offset)))
            if not hits:
                self._nothing(entry, "no code that reads a cache in these files")
        if unknown:
            names = sorted(unknown)
            self.note(f"{adapter['name']}: {len(names)} {'name' if len(names) == 1 else 'names'} that the code reads {'is' if len(names) == 1 else 'are'} no known cache: "
                      + ", ".join(f"`{x}`" for x in names[:MOST_NAMES]) + (f" and {len(names) - MOST_NAMES} more" if len(names) > MOST_NAMES else ""))

    def run(self, adapters):
        for a in adapters:
            self._read(a, *self._fill(a))

        def behind(name, seen):
            if name in seen:
                return set()
            seen.add(name)
            return self.caches[name]["own"].union(*(behind(x, seen) for x in self.caches[name]["from"]))

        tables = {(store, name): {"direct": [], "caches": [], "through": {}} for store, names in self.stores.items() for name in names}
        at = lambda key: tables.setdefault(key, {"direct": [], "caches": [], "through": {}})
        for name, c in sorted(self.caches.items()):
            for key in c["own"]:
                at(key)["caches"].append(name)
            for key in behind(name, set()):
                for who, place in c["readers"].items():
                    at(key)["through"].setdefault(who, []).append((name, place))
        for codebase, store, link in self.links:
            table = at((store, _table(link["schema"], link["table"])))
            if link["component"] in self.caches or table["caches"] and (codebase, link["component"]) in self.loaders:
                continue  # it is on the way to the cache
            table["direct"].append({"codebase": codebase, "component": link["component"], "verbs": link.get("verbs") or ["uses"], "methods": link["methods"],
                                    "file": self.code.path(codebase, link["file"]), "line": link["line"], "provenance": link["provenance"]})
        rows = []
        for (store, name), t in sorted(tables.items(), key=lambda x: (x[0][0] or "", x[0][1])):
            through = [{"codebase": c, "component": who, "caches": sorted(n for n, _ in hits), "file": min(hits)[1][0], "line": min(hits)[1][1]} for (c, who), hits in sorted(t["through"].items())]
            rows.append({"data_store": store, "table": name, "direct": sorted(t["direct"], key=lambda d: (d["codebase"], d["component"])), "caches": t["caches"], "through_caches": through})
        for name, of in self.code.of.items():
            if of is None and any(name in (e["codebase"] for e in a["caches"] + a["read"]) for a in adapters):
                self.note(f"the source folder of the codebase {name} is not there, or its place is not stored, so its caches are not known")
        caches = [{"name": n, "codebase": c["codebase"], "file": c["file"], "tables": sorted(t for _, t in c["own"]), "from": c["from"],
                   "readers": [{"codebase": w[0], "component": w[1], "file": p, "line": line} for w, (p, line) in sorted(c["readers"].items())]} for n, c in sorted(self.caches.items())]
        counts = {"tables": len(rows), "used_directly": sum(bool(r["direct"]) for r in rows), "in_caches": sum(bool(r["caches"]) for r in rows),
                  "used_through_caches": sum(bool(r["through_caches"]) for r in rows), "without_known_user": sum(not r["direct"] and not r["caches"] for r in rows),
                  "caches": len(caches), "caches_with_reader": sum(bool(c["readers"]) for c in caches)}
        return {"format": FORMAT, "counts": counts, "adapters": [a["name"] for a in adapters], "tables": rows, "caches": caches, "needs_attention": self.notes}


def codebases_of(onto):
    out = {}
    for path in sorted((pathlib.Path(onto) / "components").glob("*/components.json")):
        out[path.parent.name] = json.loads(path.read_text(encoding="utf-8"))
    return out


def inputs_of(onto):
    """The files of other layers that the lineage reads, from the folder of the ontology."""
    onto = pathlib.Path(onto)
    found = [*(onto / "components").glob("*/components.json"), *(onto / "components").glob("*/sources.json"), *(onto / "data-stores").glob("*/schema.json")]
    return sorted(p.relative_to(onto).as_posix() for p in found)


def names_of_stores(onto):
    """The names of the schemas and tables that the data store layer shows."""
    docs = [json.loads(p.read_text(encoding="utf-8")) for p in sorted((pathlib.Path(onto) / "data-stores").glob("*/schema.json"))]
    return {x for d in docs for t in d["tables"] + d.get("views", []) for x in (t["schema"], t["name"])}


def build(root, onto, codebases, adapters):
    """(the content of lineage.json, the warnings)"""
    stores = {}
    for name in sorted({d["data_store"] for d in codebases.values() if d.get("data_store")}):
        path = pathlib.Path(onto) / "data-stores" / name / "schema.json"
        if path.is_file():
            stores[name] = [f"{t['schema']}.{t['name']}" for t in json.loads(path.read_text(encoding="utf-8"))["tables"]]
    lineage = Lineage(root, pathlib.Path(onto), codebases, stores)
    return lineage.run(adapters), lineage.warnings


# --- lineage.md ---

def _cell(items):
    return ", ".join(items) or "—"


def markdown(doc):
    c = doc["counts"]
    many = len({r["data_store"] for r in doc["tables"]}) > 1
    codebases = {x["codebase"] for r in doc["tables"] for x in r["direct"] + r["through_caches"]}
    who = lambda x: f"`{x['component']}`" + (f" ({x['codebase']})" if len(codebases) > 1 else "")
    # a link has the line in its text too, because not each git website knows the form `#L12`
    lines = ["---", 'type: "Summary"', 'kind: "lineage"', 'description: "For each table: the components that read or write it, directly or through a cache"', "---", "", "# Lineage — from a table to the components that use it", "",
             f"{c['tables']} tables · {c['used_directly']} used directly · {c['in_caches']} in a cache, {c['used_through_caches']} of them used through one · {c['without_known_user']} without a known user · "
             f"{c['caches']} caches, {c['caches_with_reader']} with a reader. Format `{doc['format']}`. The places in the code are in `lineage.json`.", "", VERBS, "", NOT_SEEN, "",
             "Back to the [system map](system-map.md).", ""]
    if not doc["adapters"]:
        lines += ["Only the direct use is known: there is no `caches.txt`, the file that says how the caches of the system work.", ""]
    used = [r for r in doc["tables"] if r["direct"] or r["caches"]]
    lines += ["## Tables", "", "| Table | Direct | In the caches | Users through a cache |", "|---|---|---|---|"]
    for r in used:
        direct = [f"{who(d)} {', '.join(d['verbs'])}" for d in r["direct"]]
        name = f"{r['data_store']} · {r['table']}" if many and r["data_store"] else r["table"]
        lines.append(f"| `{name}` | {'; '.join(direct) or '—'} | {_cell(f'`{x}`' for x in r['caches'])} | {_cell(who(x) for x in r['through_caches'])} |")
    if not used:
        lines += ["| — | — | — | — |"]
    without = [r for r in doc["tables"] if not r["direct"] and not r["caches"]]
    lines += ["", "## Tables without a known user", "", _cell(f"`{r['table']}`" for r in without) if without else "None."]
    if doc["caches"]:
        lines += ["", "## Caches", "", "| Cache | Tables | Built from | Readers |", "|---|---|---|---|"]
        for x in doc["caches"]:
            place = f"[`{x['name']}`](../../../../{urllib.parse.quote(x['file'], safe='/')})"
            lines.append(f"| {place} | {_cell(f'`{t}`' for t in x['tables'])} | {_cell(f'`{n}`' for n in x['from'])} | {_cell(who(r) for r in x['readers'])} |")
    if doc["needs_attention"]:
        lines += ["", "## Needs attention", ""] + [f"- {x}" for x in doc["needs_attention"]]
    return "\n".join(lines) + "\n"
