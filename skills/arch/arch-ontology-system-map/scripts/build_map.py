#!/usr/bin/env python3
"""Check the model of the complete system that a person and an agent wrote, and make the map from it.

    python build_map.py [--root <repo-root>] [--update]

Reads <repo-root>/.speccen/architecture/ontology/system-map/model.txt, finds the line of each evidence (skills/arch/proof.py), and writes next to it:
    system-map.json    the parts and relations (format speccen.ontology.system-map/2)
    system-map.jsonld  the same as linked data
    system-map.md      the same for agents and for the git website
    system-map.html    the same for people, with a picture
    lineage.json, lineage.md  for each table its users, directly or through a cache (lineage.py), when there is a components layer
    sources.json       the hash of the model, for ontology_status.py
and rewrites the ontology's index.md with every layer. caches.txt, beside model.txt, says how the caches work. It never writes these two files, never adds a node or a relation, and never runs or changes the
source. It never fetches a branch.

With --update, a node or relation whose evidence is gone stays, with the mark "check again".

Exit codes: 0 written, 1 errors in model.txt or evidence that is gone (nothing is written), 2 usage error or no model.txt,
3 written, with at least one mark "check again" (only with --update), 4 an address or a configuration value would have been written.
"""

import argparse
import hashlib
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
FORMAT = "speccen.ontology.system-map/2"
LAYER = "system-map"
TYPES = ("person", "application", "module", "service", "job", "pipeline", "library", "cache", "queue", "storage", "database", "external system")
LIFECYCLES = ("active", "being replaced", "new", "planned")
VERBS = ("calls", "reads", "writes", "publishes", "subscribes", "deploys", "uses", "replaces", "part of")
LAYERS_OF_A_NODE = ("components", "data-stores")
FORMS = {"title": "title | <the name of the system>",
         "node": "node | <id> | <label> | <type> | <technology> | <lifecycle> | <hosting> | <owner> | <description> | <evidence>",
         "link": "link | <source> | <verb> | <target> | <detail> | <evidence>"}
OPTIONS = {"title": (), "node": ("layer", "at"), "link": ("via",)}
CAN_BE_EMPTY = {"technology", "hosting", "owner", "detail"}  # written as `-`
CONFIRM = "to confirm"
MOST_COLUMNS, MOST_ROWS = 12, 40

# An address of an environment. The end of a host name is in lower case: `Shop.Access.Internal` is a namespace.
_ENDS = "com|org|eu|be|nl|de|fr|uk|local|lan|corp|intranet|cloud"
ADDRESSES = (("a URL", re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]*://")),
             ("an IP address", re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.]*\w)")),
             ("a host name", re.compile(rf"(?<![\w./\\-])[\w-]+(?:\.[\w-]+)*\.(?:{_ENDS})(?![\w-]|\.\w)|(?<![\w./\\-])[\w-]+(?:\.[\w-]+)+\.(?:net|io|internal|dev|app)(?![\w-]|\.\w)")),
             ("a network folder", re.compile(r"(?<!\\)\\\\[\w.-]+\\")))
_VERSION = re.compile(r"\bversion\W{0,3}\d+(?:\.\d+)+", re.IGNORECASE)


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PROOF = _load(ARCH / "proof.py", "proof_for_map")
VALUES = _load(ARCH / "config_values.py", "config_values_for_map")
OF_SETTINGS = _load(ARCH / "settings_values.py", "settings_values_for_map")
INDEX = _load(ARCH / "ontology_index.py", "ontology_index_for_map")
SETTINGS = _load(ARCH / "architecture_settings.py", "architecture_settings_for_map")
SOURCES = _load(ARCH / "ontology_sources.py", "ontology_sources_for_map")
RENDER = _load(HERE / "render_map.py", "render_map")
LINEAGE = _load(HERE / "lineage.py", "lineage")
MODULES = _load(HERE / "modules.py", "modules")
STORES = _load(ARCH / "table_store.py", "table_store_for_map")


class Fail(Exception):
    """The build stops. `problems` is the list for the person or the agent; no file changed."""

    def __init__(self, problems, code=1):
        super().__init__("\n".join(problems))
        self.problems, self.code = problems, code


# --- model.txt ---

def _lines(text):
    return re.split(r"\r\n|\n|\r", text)


def _record(line):
    """(kind, {the name of a part: its text}) of a line. ValueError says what is wrong with it."""
    kind, *parts = (" ".join(p.split()) for p in line.split(" | "))
    if kind not in FORMS:
        raise ValueError("unknown line; a line starts with `title | `, `node | `, `link | ` or `# `")
    names = re.findall(r"<([^>]+)>", FORMS[kind])
    options = {}
    while len(parts) > len(names):
        name, colon, value = parts.pop().partition(": ")
        if name not in OPTIONS[kind] or not colon or not value or name in options:
            raise ValueError(f"too many parts, or a wrong optional part; the form is `{FORMS[kind]}`" + (f", and then {' and '.join(f'`{o}: …`' for o in OPTIONS[kind])}" if OPTIONS[kind] else "")
                             + "; a text has no ` | `")
        options[name] = value
    if len(parts) != len(names):
        raise ValueError(f"{len(parts) + 1} parts and not {len(names) + 1}; the form is `{FORMS[kind]}`")
    out = dict(zip(names, parts))
    for name, value in out.items():
        if not value:
            raise ValueError(f"the part <{name}> is empty")
        if value == "-":
            if name not in CAN_BE_EMPTY:
                raise ValueError(f"the part <{name}> cannot be `-`")
            out[name] = None
    return kind, {**out, **options}


def _one_of(value, allowed, what):
    if value not in allowed:
        raise ValueError(f"unknown {what} `{value}`; use {', '.join(allowed)}")
    return value


def _evidence(text):
    """`document: <title>`, `branch <name>: <proof>` or a proof (proof.py)."""
    if text.startswith("document: "):
        return {"kind": "document", "title": text[len("document: "):]}
    branch = re.match(r"branch (\S+): (.+)", text)
    proof = {"proof": branch[2] if branch else text, "path": (branch[2] if branch else text).partition(" ~ ")[0].strip(), "line": None, "gone": None}
    return {"kind": "branch", "branch": branch[1], **proof} if branch else {"kind": "code", **proof}


def _confirmed(value):
    """(the value or None, True when a person must confirm it)"""
    if value == CONFIRM:
        return None, True
    if value and value.endswith(f", {CONFIRM}"):
        return value[:-len(CONFIRM) - 2], True
    return value, False


def _node(p):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", p["id"]):
        raise ValueError("an id has only small letters, digits and `-`")
    lifecycle, no_lifecycle = _confirmed(p["lifecycle"])
    owner, no_owner = _confirmed(p["owner"])
    if lifecycle:
        _one_of(lifecycle, LIFECYCLES, "lifecycle")
    layer, at = p.get("layer"), None
    if layer and (layer.partition("/")[0] not in LAYERS_OF_A_NODE or not re.fullmatch(r"[^/\\]+/[^/\\]+", layer) or layer.endswith(("/.", "/.."))):
        raise ValueError("the layer of a node has the form `layer: components/<codebase>` or `layer: data-stores/<name>`")
    if "at" in p:
        found = re.fullmatch(r"(\d{1,2}), ?(\d{1,2})", p["at"])
        at = [int(found[1]), int(found[2])] if found else None
        if not at or not 1 <= at[0] <= MOST_COLUMNS or not 1 <= at[1] <= MOST_ROWS:
            raise ValueError(f"a place has the form `at: <column>,<row>`, from 1,1 to {MOST_COLUMNS},{MOST_ROWS}")
    return {"id": p["id"], "label": p["label"], "anchor": f"n={p['id']}", "type": _one_of(p["type"], TYPES, "type"), "technology": p["technology"], "lifecycle": lifecycle,
            "hosting": p["hosting"], "owner": owner, "description": p["description"], "to_confirm": [k for k, no in (("lifecycle", no_lifecycle), ("owner", no_owner)) if no],
            "layer": layer, "at": at, "evidence": _evidence(p["evidence"])}


def _link(p):
    key = "\n".join(str(p.get(k) or "") for k in ("source", "verb", "target", "via", "detail"))
    own = "rel-" + hashlib.sha1(key.encode("utf-8")).hexdigest()[:8]
    return {"id": own, "source": p["source"], "verb": _one_of(p["verb"], VERBS, "verb"), "target": p["target"], "detail": p["detail"], "via": p.get("via"), "evidence": _evidence(p["evidence"])}


def read_model(text, find, update=False):
    """(the content of system-map.json without its format, the problems, the warnings). A problem is (line, text).
    `find` gives what proof.Reader.find says about an evidence that has a proof."""
    title, nodes, links, problems, warnings, at = None, {}, {}, [], [], {}

    def evidence(n, e):
        if e["kind"] == "document":
            return
        try:
            hit = find(e)
        except PROOF.Wrong as why:
            problems.append((n, f"the evidence: {why}; or it has the form `document: <title>`"))
            return
        if hit:
            if hit["gone"] and not update:
                problems.append((n, f"the evidence is gone: {hit['gone']}"))
            if hit["warning"]:
                warnings.append((n, f"the evidence: {hit['warning']}"))
            e.update({k: hit[k] for k in ("path", "line", "gone")})

    for n, line in enumerate(_lines(text), 1):
        if not line.strip() or line.strip() == "#" or line.strip().startswith("# "):
            continue
        try:
            kind, parts = _record(line.strip())
            entry = parts["the name of the system"] if kind == "title" else _node(parts) if kind == "node" else _link(parts)
        except ValueError as e:
            problems.append((n, str(e)))
            continue
        if kind == "title":
            if title:
                problems.append((n, "the title is there two times"))
            title = entry
            continue
        known = nodes if kind == "node" else links
        if entry["id"] in known:
            problems.append((n, f"the {'id `' + entry['id'] + '`' if kind == 'node' else 'same relation'} is there two times"))
            continue
        known[entry["id"]] = (n, entry)
        evidence(n, entry["evidence"])
        place = tuple(entry.get("at") or ())
        if place and at.setdefault(place, entry["id"]) != entry["id"]:
            problems.append((n, f"the node `{at[place]}` has the same place"))
    if not title:
        problems.append((1, f"there is no title; add `{FORMS['title']}`"))
    used = set()
    for n, r in links.values():
        ends = [r["source"], r["target"]] + ([r["via"]] if r["via"] else [])
        used |= set(ends)
        problems += [(n, f"there is no node with the id `{x}`") for x in dict.fromkeys(ends) if x not in nodes]
        if len(set(ends)) < len(ends):
            problems.append((n, "a relation goes from one node to another one"))
    problems += [(n, f"the node `{x}` has no relation") for x, (n, _) in nodes.items() if x not in used]
    nodes, links = [x for _, x in nodes.values()], [x for _, x in links.values()]
    kinds = lambda k: sum(r["evidence"]["kind"] == k for r in links)
    counts = {"nodes": len(nodes), "relations": len(links), "from_code": kinds("code"), "from_branch": kinds("branch"), "from_document": kinds("document"),
              "to_confirm": sum(len(x["to_confirm"]) for x in nodes), "check_again": sum(bool(x["evidence"].get("gone")) for x in nodes + links)}
    branches = sorted({x["evidence"]["branch"] for x in nodes + links if x["evidence"]["kind"] == "branch"})
    return {"system": title, "counts": counts, "branches": branches, "nodes": nodes, "relations": links}, problems, warnings


# --- what no page can have ---

def private(text, secrets, file="model.txt"):
    """[the line with what is wrong]; the value itself is not in it."""
    out = []
    for n, line in enumerate(_lines(text), 1):
        bare = _VERSION.sub("", line)
        out += [f"{file}:{n}: this line has an address ({what}); name the setting, and not its value" for what, form in ADDRESSES if form.search(bare)][:1]
        if VALUES.found(re.sub(r"\| layer: \S+", "", line), secrets):
            out.append(f"{file}:{n}: this line has a configuration value; name the setting, and not its value")
    return out


# --- the layer ---

def _text(path):
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as e:
        raise Fail([f"{path} cannot be read as UTF-8: {e}"], 2)


def write_layer(onto, root, update=False, settings=None):
    """Check model.txt and write the layer. Returns (the model, the warnings, the written paths). `root` is where a path of an evidence starts;
    `settings` is the folder with the appsettings files, the root when it is not given."""
    onto, root = pathlib.Path(onto), pathlib.Path(root)
    folder = onto / LAYER
    source = folder / "model.txt"
    if not source.is_file():
        raise Fail([f"there is no {source}; write the model first"], 2)
    text = _text(source)
    adapter = _text(folder / "caches.txt") if (folder / "caches.txt").is_file() else ""
    where = pathlib.Path(settings) if settings else root
    secrets = OF_SETTINGS.secrets(where, text + "\n" + adapter)
    wrong = private(text, secrets) + private(adapter, secrets, "caches.txt")
    if wrong:
        raise Fail(wrong, 4)
    reader = PROOF.Reader(root)
    content, problems, warnings = read_model(text, lambda e: reader.find(e["proof"], e.get("branch")), update)
    codebases = LINEAGE.codebases_of(onto)
    adapters, mistakes = LINEAGE.read_adapter(adapter, codebases)
    if problems or mistakes:
        raise Fail([f"model.txt:{n}: {x}" for n, x in sorted(problems)] + [f"caches.txt:{n}: {x}" for n, x in sorted(mistakes)])
    warnings = [f"model.txt:{n}: {x}" for n, x in warnings]
    model = {"format": FORMAT, **content}
    code, stores = LINEAGE.Code(root, onto, codebases), STORES.Stores(onto, codebases)
    model["modules"] = MODULES.build(code, stores)
    pages = {}
    for layer in dict.fromkeys(n["layer"] for n in model["nodes"] if n["layer"]):
        pages[layer] = {kind: f"../{layer}/{file}" for kind, file in (("view", "view.html"), ("summary", "summary.md")) if (onto / layer / file).is_file()}
        if not pages[layer]:
            warnings.append(f"model.txt: the layer {layer} is not there, so its node has no link")
    for one in model["modules"]:
        layer = f"components/{one['codebase']}"
        if (onto / layer / "view.html").is_file():
            pages.setdefault(layer, {"view": f"../{layer}/view.html"})
    files = {"system-map.json": json.dumps(model, indent=1, ensure_ascii=False) + "\n", "system-map.jsonld": RENDER.linked_data(model),
             "system-map.md": RENDER.markdown(model, pages, bool(codebases)), "system-map.html": RENDER.view(model, pages, bool(codebases))}
    if codebases:
        lineage, more = LINEAGE.build(code, stores, adapters)
        warnings += [f"caches.txt:{n}: {x}" for n, x in more]
        files |= {"lineage.json": json.dumps(lineage, indent=1, ensure_ascii=False) + "\n", "lineage.md": LINEAGE.markdown(lineage)}
        every = "\n".join(files.values())
        if VALUES.found(every, secrets):  # the names of the code are public
            secrets = OF_SETTINGS.secrets(where, every)
        shown = LINEAGE.names_of_stores(onto)  # the data store layer has them already
    for file, out in files.items():
        bare = VALUES.without_own_paths(out, [x.partition("/")[2] for x in pages])
        if VALUES.found(re.sub(r'"layer": "[^"]*"', "", bare), secrets - shown if file.startswith("lineage") else secrets):
            raise Fail([f"{file} would contain a configuration value; nothing was written"], 4)
    files["sources.json"] = SOURCES.text(SOURCES.record(LAYER, onto, "", root, more=LINEAGE.inputs_of(onto) if codebases else ()), files["system-map.json"])
    for file in {"lineage.json", "lineage.md"} - set(files):
        (folder / file).unlink(missing_ok=True)
    for file, out in files.items():
        (folder / file).write_bytes(out.encode("utf-8"))  # the same bytes on each computer
    (onto / "index.md").write_bytes(INDEX.build_index(onto).encode("utf-8"))
    return model, warnings, [folder / f for f in files] + [onto / "index.md"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check model.txt and write the map of the complete system.")
    parser.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    parser.add_argument("--update", action="store_true", help='keep a node or relation whose evidence is gone, with the mark "check again"')
    parser.add_argument("--ontology", help="for update_architecture.py: read and write the layers in this folder, and not in the root")
    args = parser.parse_args(argv)
    onto = pathlib.Path(args.ontology or pathlib.Path(args.root) / ".speccen" / "architecture" / "ontology")
    try:
        model, warnings, written = write_layer(onto, args.root, args.update)
    except Fail as e:
        print(f"error: nothing was written, {len(e.problems)} to correct" if e.code == 1 else "error: nothing was written", file=sys.stderr)
        print("\n".join(e.problems), file=sys.stderr)
        return e.code
    for x in warnings + ([] if args.ontology else SETTINGS.after_build(args.root)):
        print(f"warning: {x}", file=sys.stderr)
    c = model["counts"]
    print(f"{model['system']}: {c['nodes']} nodes, {c['relations']} relations ({c['from_code']} from the code, {c['from_branch']} from a branch, {c['from_document']} only from a document), "
          f"{c['to_confirm']} to confirm, {c['check_again']} to check again")
    for path in written:
        print(path)
    print(INDEX.store_line(onto))
    return 3 if c["check_again"] else 0


if __name__ == "__main__":
    sys.exit(main())
