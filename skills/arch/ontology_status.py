#!/usr/bin/env python3
"""Say for each layer of the system ontology if it still matches the source and the other layers. It writes no file.

    python ontology_status.py [--root <repo-root>] [--json]

The result of a layer is one of these:

    current          what the layer read is the same as at the build
    source changed   a source file, a file of a person or a proof is changed, added or deleted
    layer changed    a layer that this layer read is not the same (its source can be changed too)
    not built yet    a person wrote its file (rules.txt, model.txt, or areas.txt and the other files of the data meaning), and no script built the pages
    not known        there is no stored information, or the source folder is not there

It compares hashes (`sources.json`, ontology_sources.py) and finds each proof again (proof.py); it does not scan code. `current` says that
the inputs are the same. It does not say that a newer toolkit gives the same pages. The result of a data store is always `not known`,
because this command does not connect to a database; it does not change the exit code.

Exit codes: 0 all is current; 3 a layer is not current, or a proof is gone; 2 usage error; 1 the check failed. Standard library only.
"""

import argparse
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
FORMAT = "speccen.architecture.status/1"
CURRENT, SOURCE, LAYER, NOT_KNOWN, NOT_BUILT = "current", "source changed", "layer changed", "not known", "not built yet"
FIRST = 10
SKILLS = {"components": "arch-ontology-components", "domain": "arch-ontology-components-domain",
          "behaviour": "arch-ontology-components-behaviour", "frontend": "arch-ontology-frontend", "rules": "arch-ontology-rules-reading", "data-meaning": "arch-ontology-data-meaning", "system-map": "arch-ontology-system-map"}
GONE = "a proof is gone: read the code again"
MARKED = "its page has a mark \"check again\": correct the lines in its files"
STORE_ADVICE = "this check does not connect to a database; run /speccen:arch-ontology-data-store again after a migration"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


INDEX = _load(HERE / "ontology_index.py", "ontology_index_for_status")
SOURCES = _load(HERE / "ontology_sources.py", "ontology_sources_for_status")
SETTINGS = _load(HERE / "architecture_settings.py", "architecture_settings_for_status")
PROOF = _load(HERE / "proof.py", "proof_for_status")
ENUMS = _load(HERE / "enums.py", "enums_for_status")
ROUTES = _load(HERE / "backend_routes.py", "backend_routes_for_status")
WRITTEN = {"rules": ("rules.txt",), "data-meaning": INDEX.MEANING_FILES, "system-map": ("model.txt",)}  # the files that a person writes first


class Usage(Exception):
    pass


def _json(path):
    try:
        doc = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return doc if isinstance(doc, dict) else None


def _compare(old, new):
    """[(path, what happened)] of two {path: hash}; a hash that is None is a file that is not there."""
    out = []
    for p in sorted({*old, *new}):
        a, b = old.get(p), new.get(p)
        if a != b:
            out.append((p, "added" if a is None else "deleted" if b is None else "changed"))
    return out


def _proofs(doc):
    """Each proof of a layer, wherever it is in the JSON."""
    if isinstance(doc, dict):
        if isinstance(doc.get("proof"), str) and {"line", "gone"} <= set(doc):
            yield doc
        for v in doc.values():
            yield from _proofs(v)
    elif isinstance(doc, list):
        for v in doc:
            yield from _proofs(v)


class Check:
    def __init__(self, root):
        self.root = pathlib.Path(root)
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        if not self.onto.is_dir():
            raise Usage(f"there is no {self.onto}; give the root of the repository, or build a first layer")
        self.reader, self._found, self._hashes = PROOF.Reader(self.root), {}, {}

    def _files(self, source_root, exclude, layer=None):
        """The source files as they are now. The layers of one codebase read the same files: they are read one time."""
        layer = layer if layer == "frontend" else None
        at = (source_root, tuple(exclude), layer)
        if at not in self._found:
            files = SOURCES.source_files(self.root / source_root, exclude, layer)
            self._found[at] = (files, SOURCES.digest(files))
        return self._found[at]

    def _sha(self, main):
        if main not in self._hashes:
            self._hashes[main] = SOURCES.file_sha(self.onto / main)
        return self._hashes[main]

    def _source(self, layer, name, old, row):
        """Compare the source files; returns [(path, change)], or None when the names of the changed files are not known."""
        at = old.get("source_root")
        row["no_source"] = not at or not (self.root / at).is_dir()
        if not at:
            row["reasons"].append("the place of the source folder is not stored: it is outside this repository, or its name is a configuration value")
            return []
        if row["no_source"]:
            row["reasons"].append(f"the source folder {at} is not there")
            return []
        try:
            files, now = self._files(at, old.get("exclude") or [], layer)
        except SOURCES.FRONTEND.Wrong as e:
            row["reasons"].append(str(e))
            row["no_source"] = True
            return []
        if now == old.get("source_sha256"):
            return []
        listed = old if layer in SOURCES.LISTED else _json(self.onto / "components" / name / SOURCES.FILE) or {}
        if listed.get("source_sha256") != old.get("source_sha256") or not isinstance(listed.get("files"), dict):
            row["reasons"].append("source files changed; the components layer is built again after that, so their names are not known")
            return None
        known = listed["files"]
        shown = {SOURCES.key(p) if SOURCES.key(p) in known else p: h for p, h in files.items()}
        return [(p if p.startswith("sha256:") else p if at == "." else f"{at}/{p}", c) for p, c in _compare(known, shown)]

    def _evidence(self, main, row):
        """The proofs of a layer: those that are gone, and how many are not the same as on the page."""
        moved = 0
        for p in _proofs(_json(main) or {}):
            try:
                hit = self.reader.find(p["proof"], p.get("branch"))
            except PROOF.Wrong as e:
                hit = {"line": None, "gone": str(e)}
            if hit["gone"]:
                row["gone"].append({"proof": p["proof"], "why": hit["gone"]})
            moved += hit["line"] != p["line"]
        if moved:
            row["reasons"].append(f"{moved} {'proof is' if moved == 1 else 'proofs are'} gone, or on another line than the page says")
        return moved

    def _searches(self, doc, row):
        """How many searches that must find nothing do not have the same result as on the page."""
        moved = 0
        for x in (x for v in doc.get("versions") or [] for x in v["absent"]):
            try:
                hits = self.reader.search(x["search"], x["paths"])
                now, said = f"{hits[0][0]}:{hits[0][1]}" if hits else None, "finds {}"
            except PROOF.Wrong as e:
                now, said = str(e), "{}"
            if now != x["found"]:
                moved += 1
                row["reasons"].append(f"the search `{x['search']}` must find nothing, and " + (said.format(now) if now else "that is correct again"))
        return moved

    def layer(self, layer, name, main):
        row = {"layer": layer, "name": name, "result": NOT_KNOWN, "reasons": [], "files": {"count": 0, "first": []}, "gone": [], "marks": [], "no_source": False, "only_texts": False}
        if layer == "data-stores":
            row["reasons"].append(STORE_ADVICE)
            return row
        folder = (self.onto / main).parent
        moved = self._evidence(self.onto / main, row) if layer in WRITTEN else 0
        if layer == "data-meaning":  # a table without a line, or a line without a table
            doc = _json(self.onto / main) or {}
            row["marks"] = [m["text"] for m in doc.get("check_again", [])]
            moved += self._searches(doc, row)
        old = _json(folder / SOURCES.FILE)
        if not old or old.get("format") != SOURCES.FORMAT:
            row["reasons"].append("it has no stored information about its inputs; build it one time")
            row["result"] = SOURCE if moved else NOT_KNOWN
            return row
        if old.get("output_sha256") != self._sha(main):
            row["reasons"].append(f"{pathlib.PurePosixPath(main).name} and {SOURCES.FILE} are not from the same build")
            return row
        if old.get("enums_sha256"):
            names = [x["asked"] for x in (_json(self.onto / main) or {}).get("code_lists") or [] if x.get("asked")]
            if ENUMS.digest(ENUMS.read(self.root, self.onto, sorted(set(names)), self.reader.files())) != old["enums_sha256"]:
                row["reasons"].append("an enum of codelists.txt is not the same")
                moved += 1
        if old.get("routes_sha256") and ROUTES.digest(ROUTES.read(self.root, self.onto)) != old["routes_sha256"]:
            row["reasons"].append("a route of a controller action is not the same")
            moved += 1
        layers = [m for m, h in old.get("layers", {}).items() if self._sha(m) != h]
        row["reasons"] += [f"{m} is not the same" for m in layers]
        if layer in INDEX.EVERY:
            new = [m for x in SOURCES.READS[layer]["layers"] for m in sorted(p.relative_to(self.onto).as_posix() for p in (self.onto / x).glob(f"*/{x}.json")) if m not in old.get("layers", {})]
            row["reasons"] += [f"{m} is new" for m in new]
            layers += new
        changed = self._source(layer, name, old, row) if SOURCES.READS[layer]["source"] else []
        own = _compare(old.get("inputs", {}), {i: SOURCES.file_sha(folder / i) for i in old.get("inputs", {})})
        extra = [(f".speccen/architecture/ontology/{pathlib.PurePosixPath(main).parent}/{p}", c) for p, c in own]
        if old.get("taxonomy"):
            at = old["taxonomy"]["path"]
            extra += _compare({at: old["taxonomy"]["sha256"]}, {at: SOURCES.file_sha(self.root / (SETTINGS.taxonomy_file(self.root, at) or at))})
        row["only_texts"] = layer == "behaviour" and bool(own) and changed == [] and not layers and not row["no_source"]
        if changed is None:
            row["files"] = {"count": None, "first": [{"path": p, "change": c} for p, c in extra[:FIRST]]}
        else:
            every = sorted(changed + extra)
            row["files"] = {"count": len(every), "first": [{"path": p, "change": c} for p, c in every[:FIRST]]}
        row["result"] = LAYER if layers else SOURCE if changed is None or changed or extra or moved else NOT_KNOWN if row["no_source"] else CURRENT
        return row


def not_built(onto):
    """[(layer, name, the file of the person)] of the layers that are written and not built yet."""
    return [(layer, name, path) for layer, file, _ in INDEX.LAYERS if layer in WRITTEN for name, path in INDEX.not_built(onto, layer, file, WRITTEN[layer])]


def _next(rows):
    """The skills to run, in order. A layer that reads a layer of the list is also in it."""
    out, ran = [], set()

    def add(r, why):
        ran.add((r["layer"], r["name"]))
        out.append({"skill": f"/speccen:{SKILLS[r['layer']]}", "name": r["name"], "why": why})

    for layer in SKILLS:
        for r in (r for r in rows if r["layer"] == layer):
            before = [x for x in SOURCES.READS[layer]["layers"] if (x, r["name"]) in ran or layer in INDEX.EVERY and any(a == x for a, _ in ran)]
            if r["no_source"]:
                continue  # there is nothing to read
            if r["result"] != CURRENT:
                add(r, r["result"])
            elif before:
                add(r, f"it reads the {' and '.join(before)} layer, which is built again")
            elif r["gone"] or r["marks"]:
                add(r, GONE if r["gone"] else MARKED)
        if layer == "behaviour":
            for r in (r for r in rows if r["layer"] == "domain" and ("behaviour", r["name"]) in ran):
                add(r, "again, for its links to the behaviour pages")
    return out


def check(root, old=None):
    """{"format", "current", "layers": [...], "next": [...]}. `old` is {(layer, name): why} of layers that must be built again for another reason."""
    c, rows = Check(root), []
    for layer, file, _ in INDEX.LAYERS:
        for name, path in INDEX.mains(c.onto, layer, file):
            rows.append(c.layer(layer, name, path.relative_to(c.onto).as_posix()))
    rows += [{"layer": layer, "name": name, "result": NOT_BUILT, "reasons": [], "files": {"count": 0, "first": []}, "gone": [], "marks": [], "no_source": False, "only_texts": False} for layer, name, _ in not_built(c.onto)]
    for r in rows:
        why = (old or {}).get((r["layer"], r["name"]))
        if why:
            r["reasons"].append(why)
            r["result"], r["no_source"] = SOURCE if r["result"] == CURRENT else r["result"], False
    steps = _next(rows)
    for r in rows:
        del r["no_source"]
    return {"format": FORMAT, "current": all(r["layer"] == "data-stores" or (r["result"] == CURRENT and not r["gone"] and not r["marks"]) for r in rows),
            "layers": rows, "next": steps}


def render(doc):
    heads = ("Layer", "Name", "Result", "Changed files")
    cells = [heads] + [(r["layer"], r["name"], r["result"], "?" if r["files"]["count"] is None else str(r["files"]["count"] or "")) for r in doc["layers"]]
    wide = [max(len(c[i]) for c in cells) for i in range(len(heads))]
    lines = ["  ".join(c.ljust(w) for c, w in zip(row, wide)).rstrip() for row in cells]
    lines.insert(1, "  ".join("-" * w for w in wide))
    for r in doc["layers"]:
        files, more = r["files"]["first"], (r["files"]["count"] or 0) - len(r["files"]["first"])
        if r["reasons"] or files or r["gone"] or r["marks"]:
            lines += ["", f"{r['layer']} {r['name']}:"] + [f"  - {x}" for x in r["reasons"]]
            lines += [f"  - {x['change']}: {x['path']}" for x in files] + ([f"  - and {more} more"] if more > 0 else [])
            lines += [f"  - proof gone: {x['proof']} ({x['why']})" for x in r["gone"]] + [f"  - check again: {x}" for x in r["marks"]]
    if doc["next"]:
        lines += ["", "Run, in this order:"] + [f"  {n}. {x['skill']} for {x['name']}: {x['why']}" for n, x in enumerate(doc["next"], 1)]
    return "\n".join(lines or ["There is no layer."])


def main(argv=None):
    parser = argparse.ArgumentParser(description="Say for each layer of the system ontology if it still matches the source and the other layers.")
    parser.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args(argv)
    try:
        doc = check(args.root)
    except Usage as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    except OSError as e:
        print(f"error: the check failed: {e}", file=sys.stderr)
        return 1
    out = json.dumps(doc, indent=1) if args.json else render(doc)
    print(out.encode(sys.stdout.encoding or "utf-8", "backslashreplace").decode(sys.stdout.encoding or "utf-8"))
    return 0 if doc["current"] else 3


if __name__ == "__main__":
    sys.exit(main())
