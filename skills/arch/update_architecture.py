#!/usr/bin/env python3
"""Bring an existing architecture analysis up to date without a person, on a computer or in a pipeline.

    python update_architecture.py --root <repo-root> [--check | --accept-version | --init] [--jobs <1-3>] [--report <file>]

It reads .speccen/architecture/settings.json (architecture_settings.py), and then:
    1. reads each database again whose connection variable is set
    2. builds the layers that are old (ontology_status.py) and the layers that read them, with the scripts of the skills
    3. finds all proofs again; a rule whose proof is gone stays, with the mark "check again"
    4. builds the start page
    5. writes a report in Markdown, on the screen and in the file of --report

    --check           only say what is old and which proofs are gone; no layer changes, and it opens no database
    --accept-version  build all layers with this version of the toolkit, and then store its number
    --init            write settings.json for an analysis that has none, from its layers; it adds only what is missing, and shows an entry that a
                      person must complete (exit code 3)
    --jobs            how many codebases it builds at the same time, 2 when it is not given; the result is the same

A layer that does not exist is not made: a person starts the first analysis. Only when a person wrote its rules.txt, its model.txt or a file of the data meaning (areas.txt), it is built. It never asks a question, never commits, and never writes a file
of a person. Each layer is built in a temporary folder and replaces the old files after success. When a layer fails, its old files
stay, and the layers that read it are not built. When only the row estimates or the version of a database are different, its files stay.

Exit codes: 0 all is current or updated; 1 failed; 2 usage or settings error; 3 a person must look: a proof is gone or a certified rule no
longer exists (with --check also: a layer is old; with --init: an entry is not complete); 4 a layer would have a configuration value, and is not written.
Standard library only; a database needs the driver of the data store skill. How to use it in a pipeline: update-architecture.md.
"""

import argparse
import concurrent.futures
import importlib.util
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import threading

HERE = pathlib.Path(__file__).resolve().parent
MOST = 20  # names in one list of the report
OF_A_PERSON = {"rules.txt", "areas.txt", "owners.txt", "codelists.txt", "notes.txt", "versions.txt", "codelist-values.json", "model.txt", "caches.txt", "certified.json", "proposals.json", "classification.json"}
SCRIPTS = {"data-stores": "arch-ontology-data-store/scripts/inspect_datastore.py", "components": "arch-ontology-components/scripts/inspect_components.py",
           "domain": "arch-ontology-components-domain/scripts/inspect_domain.py", "behaviour": "arch-ontology-components-behaviour/scripts/inspect_behaviour.py",
           "frontend": "arch-ontology-frontend/scripts/inspect_frontend.py", "rules": "arch-ontology-rules-reading/scripts/build_rules.py", "data-meaning": "arch-ontology-data-meaning/scripts/build_meaning.py",
           "system-map": "arch-ontology-system-map/scripts/build_map.py"}
WITH_MARKS = ("rules", "data-meaning", "system-map")  # exit code 3: written, with a mark "check again"
TITLES = {"data-stores": "Data store", "components": "Components", "domain": "Domain", "behaviour": "Behaviour", "frontend": "Frontend", "rules": "Rules", "data-meaning": "Data meaning", "system-map": "System map"}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


STATUS = _load(HERE / "ontology_status.py", "ontology_status_for_update")
SETTINGS = _load(HERE / "architecture_settings.py", "architecture_settings_for_update")
INDEX, SOURCES = STATUS.INDEX, STATUS.SOURCES
MAIN = {layer: file for layer, file, _ in INDEX.LAYERS}
LAYER_OF = {f"/speccen:{skill}": layer for layer, skill in STATUS.SKILLS.items()}


class Stop(Exception):
    def __init__(self, message, code):
        super().__init__(message)
        self.code = code


# --- small parts ---

def message(stderr):
    """What a script said about its error. The text of an unexpected error is left out: it can have a value."""
    lines = [x for x in stderr.splitlines() if x.strip() and not x.startswith("warning: ")]
    if lines and lines[0].startswith("error: "):
        lines[0] = lines[0][len("error: "):]
        return " ".join(lines[:MOST]) + (f" and {len(lines) - MOST} more" if len(lines) > MOST else "")
    kind = re.match(r"[\w.]+", lines[-1]) if lines and lines[0].startswith("Traceback") else None
    return "unexpected error" + (f" ({kind[0]})" if kind else "") + "; run the skill of this layer to see it"


def _files(folder):
    return {p.relative_to(folder).as_posix() for p in folder.rglob("*") if p.is_file()}


def _replace(built, folder, before):
    """Bring a layer from its temporary folder to its place. `before`: the files that were there when the build started; the build removed those
    that are missing now. sources.json is first removed and last written: after a crash in between, the layer is `not known`. Returns True
    when a file changed."""
    now = _files(built)
    new = [p for p in sorted(now) if pathlib.PurePosixPath(p).name not in OF_A_PERSON
           and not ((folder / p).is_file() and (folder / p).read_bytes() == (built / p).read_bytes())]
    gone = sorted(p for p in before - now if pathlib.PurePosixPath(p).name not in OF_A_PERSON)
    if not new and not gone:
        return False
    if SOURCES.FILE in now:
        (folder / SOURCES.FILE).unlink(missing_ok=True)
        new = [p for p in new if p != SOURCES.FILE] + [SOURCES.FILE]
    for p in gone:
        (folder / p).unlink(missing_ok=True)
    for p in new:
        (folder / p).parent.mkdir(parents=True, exist_ok=True)
        (folder / p).write_bytes((built / p).read_bytes())
    return True


def _structure(doc):
    """A database without what changes each day: the estimates of its rows and its version."""
    if not doc:
        return None
    bare = lambda items: [{k: v for k, v in x.items() if k != "row_estimate"} for x in items]
    return {**doc, "engine_version": None, "notes": [n for n in doc.get("notes", []) if not n.startswith("row estimates")],
            "tables": bare(doc.get("tables", [])), "views": bare(doc.get("views", []))}


def _code(text):
    return "`" + " ".join(str(text).split()).replace("`", "'").replace("|", "\\|") + "`"


def _text(text):
    return re.sub(r"([\\`*_\[\]<>|#])", r"\\\1", " ".join(str(text).split()))


def _some(items):
    return items[:MOST] + ([f"- and {len(items) - MOST} more"] if len(items) > MOST else [])


def difference(what, before, after):
    """The lines of the report about new and removed names."""
    out = []
    for title, names in ((f"New {what}", after - before), (f"Removed {what}", before - after)):
        if names:
            out += ["", f"**{title}: {len(names)}**", ""] + _some([f"- {_code(n)}" for n in sorted(names)])
    return out


# --- the update ---

class Update:
    def __init__(self, root, settings, temp, jobs=1):
        self.jobs, self.lock = jobs, threading.Lock()
        self.root, self.settings, self.temp = pathlib.Path(root), settings, pathlib.Path(temp) if temp else None
        self.onto = self.root / ".speccen" / "architecture" / "ontology"
        self.codebases = {SETTINGS.slug(c["name"]): c for c in settings["codebases"]}
        self.frontends = {SETTINGS.slug(c["name"]): c for c in settings.get("frontends", [])}
        self.before, self.built, self.left_out, self.failed, self.leak = {}, [], [], {}, False
        self.only_texts = set()  # the behaviour layers of which only the sentences or the certified rules changed

    def doc(self, layer, name):
        return STATUS._json(INDEX.folder(self.onto, layer, name) / MAIN[layer]) or {}

    def names(self, layer):
        return [name for name, _ in INDEX.mains(self.onto, layer, MAIN[layer])]

    def ready(self):
        """Stop when the settings do not fit the layers that exist."""
        stores = {s["name"] for s in self.settings["data_stores"]}
        without = [f"data-stores/{n}" for n in self.names("data-stores") if n not in stores]
        without += [f"{layer}/{n}" for layer in ("components", "domain", "behaviour") for n in self.names(layer) if n not in self.codebases]
        without += [f"frontend/{n}" for n in self.names("frontend") if n not in self.frontends]
        if without:
            raise Stop(f"settings.json has no entry for {', '.join(without)}; add it, or run this script one time with --init", 2)
        for n, c in enumerate(self.settings.get("frontends", []), 1):
            if not (self.root / c["source"]).is_dir():
                raise Stop(f"settings.json: the source folder of frontend number {n} is not there", 2)
        for n, c in enumerate(self.settings["codebases"], 1):
            if not (self.root / c["source"]).is_dir():
                raise Stop(f"settings.json: the source folder of codebase number {n} is not there", 2)
            if c.get("taxonomy") and not (self.root / c["taxonomy"]).is_file():
                raise Stop(f"settings.json: the taxonomy file of codebase number {n} is not there", 2)
            if c.get("data_store") and c["data_store"] not in self.names("data-stores"):
                raise Stop(f"settings.json: the data store of codebase number {n} is not there", 2)

    def old(self, every=False):
        """{(layer, name): why} of the layers that are old for a reason that ontology_status.py cannot see."""
        if every:
            return {(layer, n): "all layers are built with this version of the toolkit" for layer in STATUS.SKILLS for n in self.names(layer)}
        out = {}
        for name, c in self.codebases.items():
            other = SETTINGS.differs(c, STATUS._json(self.onto / "components" / name / SOURCES.FILE) or {})
            if other:
                why = f"settings.json has another value for {', '.join(other)} than the last build, or the last build did not store it"
                out |= {(layer, name): why for layer in ("components", "domain", "behaviour")}
        for name, c in self.frontends.items():
            kept = STATUS._json(self.onto / "frontend" / name / SOURCES.FILE)
            other = [k for k in ("source", "exclude") if kept and c[k] != (kept.get("source_root") if k == "source" else kept.get("exclude") or [])]
            if other:
                out["frontend", name] = f"settings.json has another value for {', '.join(other)} than the last build"
        return out

    # - build -

    def _run(self, layer, name, *args):
        """Run the script of a skill. Returns True when it wrote the layer."""
        print(f"{TITLES[layer]}: {name}", file=sys.stderr, flush=True)
        got = subprocess.run([sys.executable, str(HERE / SCRIPTS[layer]), *map(str, args)], stdin=subprocess.DEVNULL, capture_output=True,
                             text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
        if got.returncode == 0 or (layer in WITH_MARKS and got.returncode == 3):
            return True
        with self.lock:
            self.leak |= got.returncode == 4
        text = message(got.stderr)
        for folder in {str(self.temp), str(self.temp.resolve())}:
            text = text.replace(folder, "")
        self.failed[layer, name] = text
        return False

    def _done(self, layer, name, before, changed):
        with self.lock:
            if (layer, name) not in self.before:
                self.before[layer, name] = before
                self.built.append((layer, name, changed))
            elif changed:
                self.built = [(a, b, c or (a, b) == (layer, name)) for a, b, c in self.built]

    def stores(self, every):
        for s in self.settings["data_stores"]:
            name, variable = s["name"], s.get("connection_env")
            if name not in self.names("data-stores"):
                self.left_out.append(("data-stores", name, "it does not exist yet; a person starts the first analysis"))
            elif not variable:
                self.left_out.append(("data-stores", name, "settings.json has no `connection_env` for it"))
            elif not os.environ.get(variable, "").strip():
                self.left_out.append(("data-stores", name, f"the variable `{variable}` is not set"))
            else:
                self._store(s, name, every)

    def _store(self, s, name, every):
        root = self.temp / f"store-{name}"
        stage, real = root / ".speccen" / "architecture" / "ontology" / "data-stores" / name, self.onto / "data-stores" / name
        shutil.copytree(real, stage)
        before, old = _files(stage), self.doc("data-stores", name)
        if not self._run("data-stores", name, "--engine", s["engine"], "--conn-env", s["connection_env"], "--root", root, "--no-settings"):
            return
        if [p.name for p in stage.parent.iterdir()] != [name]:
            self.failed["data-stores", name] = f"the variable `{s['connection_env']}` opens another database"
        elif every or _structure(old) != _structure(STATUS._json(stage / MAIN["data-stores"])):
            self._done("data-stores", name, old, _replace(stage, real, before))
        else:
            self.left_out.append(("data-stores", name, "its structure is the same"))

    def _args(self, layer, name, stage):
        if layer in INDEX.ONE:
            return ["--root", self.root, "--ontology", stage, "--update"]
        if layer in ("rules", "data-meaning"):
            return [name, "--root", self.root, "--ontology", stage, "--update"]
        if layer == "frontend":
            c = self.frontends[name]
            return [self.root / c["source"], "--name", c["name"], "--root", self.root, "--ontology", stage, *(x for p in c["exclude"] for x in ("--exclude", p))]
        c = self.codebases[name]
        out = [self.root / c["source"], "--name", c["name"], "--root", self.root, "--ontology", stage]
        if layer == "components":
            out += [x for p in c["exclude"] for x in ("--exclude", p)]
            out += ["--taxonomy", self.root / c["taxonomy"]] if c.get("taxonomy") else []
            out += ["--data-store", c["data_store"]] if c.get("data_store") else []
        return out

    def layers(self, plan):
        """Build the steps of ontology_status.py. The layers of one codebase keep their order; no layer reads another codebase, so
        codebases are built at the same time. The report has the order of the plan."""
        last = [s for s in plan if LAYER_OF[s["skill"]] in INDEX.EVERY]  # it reads each codebase
        order = {at: n for n, at in reversed(list(enumerate((LAYER_OF[s["skill"]], s["name"]) for s in plan)))}
        self._all([s for s in plan if s not in last], "ontology")
        self._all(last, "ontology-last")
        self.built.sort(key=lambda b: order.get(b[:2], -1))
        self.failed = dict(sorted(self.failed.items(), key=lambda x: order.get(x[0], -1)))

    def _all(self, plan, folder):
        names = list(dict.fromkeys(s["name"] for s in plan))
        for n in range(len(names)):  # before the first build: a copy while another build writes can be half a file
            shutil.copytree(self.onto, self.temp / f"{folder}-{n}")
        with concurrent.futures.ThreadPoolExecutor(self.jobs) as pool:
            for done in [pool.submit(self._codebase, [s for s in plan if s["name"] == name], self.temp / f"{folder}-{n}") for n, name in enumerate(names)]:
                done.result()

    def _codebase(self, plan, stage):
        """Build the layers of one codebase in their order, in its own copy of the ontology."""
        for step in plan:
            layer, name = LAYER_OF[step["skill"]], step["name"]
            again = layer == "domain" and any(b[:2] == (layer, name) for b in self.built)
            reads = SOURCES.READS[layer]
            store = self.doc("components", name).get("data_store") if reads["store"] else None
            needs = [(x, name) for x in reads["layers"] if layer not in INDEX.EVERY] + ([("data-stores", store)] if store else []) + ([("behaviour", name)] if again else [])
            stop = next((x for x in needs if x in self.failed), None)
            if (layer, name) in self.failed or (again and stop):
                continue
            if stop:
                self.failed[layer, name] = f"not built, because {TITLES[stop[0]]} {stop[1]} failed"
                continue
            built, real = INDEX.folder(stage, layer, name), INDEX.folder(self.onto, layer, name)
            before, old = _files(built), self.doc(layer, name)
            args = self._args(layer, name, stage)
            fast = (layer, name) in self.only_texts and self._run(layer, name, *args, "--texts-only")
            if not fast:  # a layer that it reads can be another one after this update: then the source is read
                self.failed.pop((layer, name), None)
            if fast or self._run(layer, name, *args):
                self._done(layer, name, old, _replace(built, real, before))
            else:  # the build can stop in the middle of its files
                shutil.rmtree(built)
                shutil.copytree(real, built)

    def finish(self):
        """The index of the layers and the start page."""
        if any(changed for _, _, changed in self.built):
            index, text = self.onto / "index.md", INDEX.build_index(self.onto).encode("utf-8")
            if not index.is_file() or index.read_bytes() != text:
                index.write_bytes(text)
        got = subprocess.run([sys.executable, str(HERE / "render_start_page.py"), "--root", str(self.root)], stdin=subprocess.DEVNULL,
                             capture_output=True, text=True, encoding="utf-8", errors="replace", env={**os.environ, "PYTHONIOENCODING": "utf-8", "PYTHONDONTWRITEBYTECODE": "1"})
        if got.returncode:
            self.failed["start page", ""] = message(got.stderr)

    # - report -

    def person(self, rows=()):
        """What a person must look at: [line]. `rows` of a check has the proofs as they are now; without it, the pages are up to date."""
        out, gone = [], {(r["name"], g["proof"]) for r in rows for g in r["gone"]}
        for name in self.names("rules"):
            doc, page = self.doc("rules", name), f"[rules of {_text(name)}](.speccen/architecture/ontology/rules/{name}/rules.md)"
            for kind, key in (("Rule", "text"), ("Difference", "title")):
                for r in doc.get("rules" if kind == "Rule" else "differences", []):
                    for p in STATUS._proofs(r):
                        if p["gone"] or (name, p["proof"]) in gone:
                            out.append(f"- {kind} to check again, in the {page}: {_text(r[key])} The proof is gone: {_code(p['proof'])}")
        for name in self.names("data-meaning"):
            doc, at = self.doc("data-meaning", name), f".speccen/architecture/ontology/data-meaning/{name}"
            said = [("Owner", "owners", "ownership.md", x) for g in doc.get("owner_groups") or [] for x in g["proofs"] + g["notes"]]
            said += [("Rule", "versions", "versions.md", x) for v in doc.get("versions") or [] for x in v["rules"] + v["notes"]]
            for kind, what, page, x in said:
                if (x["evidence"] or {}).get("gone") or (name, (x["evidence"] or {}).get("proof")) in gone:
                    out.append(f"- {kind} to check again, in the [{what} of {_text(name)}]({at}/{page}): {_text(x['text'])} The proof is gone: {_code(x['evidence']['proof'])}")
            for m in doc.get("check_again", []):
                out.append(f"- To check again in {_code(m['file'] + (':' + str(m['line']) if m['line'] else ''))} of {_text(name)}: {_text(m['text'])}")
        for name in self.names("system-map"):
            doc, page = self.doc("system-map", name), "[system map](.speccen/architecture/ontology/system-map/system-map.md)"
            names = {n["id"]: n["label"] for n in doc.get("nodes", [])}
            said = [("Part", n["label"], n["evidence"]) for n in doc.get("nodes", [])]
            said += [("Relation", f"{names.get(r['source'])} {r['verb']} {names.get(r['target'])}", r["evidence"]) for r in doc.get("relations", [])]
            for kind, what, e in said:
                if e.get("gone") or (name, e.get("proof")) in gone:
                    out.append(f"- {kind} to check again, in the {page}: {_text(what)}. The evidence is gone: {_code(e['proof'])}")
        for layer in ("components", "domain", "behaviour"):
            for name in self.names(layer):
                doc = self.doc(layer, name)
                out += [f"- Certified, but no longer in the code: {_code(x)} ({TITLES[layer]} {_text(name)}, certified.json)" for x in doc.get("stale_certifications") or doc.get("stale") or []]
        return out

    def _names(self, name, layer, doc):
        """(operations, permissions) of a layer."""
        if layer == "behaviour":
            return {o["id"] for o in doc.get("operations", [])}, {r["id"].partition(":")[2] for r in doc.get("rules", []) if r.get("kind") == "permission"}
        return {f"{c['name']}.{o['name']}" for c in doc.get("components", []) for o in c.get("operations", [])}, set()

    def report(self, person):
        lines = ["# Update of the architecture analysis", ""]
        changed = [b for b in self.built if b[2]]
        lines.append(f"{len(changed)} {'layer has' if len(changed) == 1 else 'layers have'} new files." if changed else "No layer has new files.")
        if self.failed:
            lines += ["", "## Failed", ""] + [f"- {TITLES.get(layer, 'Start page')} {_text(name)}: {_text(why)}" for (layer, name), why in self.failed.items()]
        if person:
            lines += ["", "## A person must look", ""] + _some(person)
        if self.built:
            lines += ["", "## Built again", "", "| Layer | Name | Counts |", "|---|---|---|"]
            for layer, name, new in self.built:
                old, now = self.before[layer, name].get("counts") or {}, self.doc(layer, name).get("counts") or {}
                counts = [f"{k.replace('_', ' ').replace('-', ' ')} {old.get(k, 0)} -> {v}" for k, v in now.items() if isinstance(v, int) and v != old.get(k, 0)]
                lines.append(f"| {TITLES[layer]} | {_text(name)} | {', '.join(counts) or ('the same counts' if new else 'no change')} |")
            for layer, name, _ in self.built:
                if layer == "behaviour" or (layer == "components" and name not in self.names("behaviour")):
                    old, now = self._names(name, layer, self.before[layer, name]), self._names(name, layer, self.doc(layer, name))
                    more = difference("operations", old[0], now[0]) + difference("permissions", old[1], now[1])
                    lines += ["", f"### {_text(name)}"] + more if more else []
        if self.left_out:
            lines += ["", "## Left out", ""] + [f"- {TITLES[layer]} {_text(name)}: {why}" for layer, name, why in self.left_out]
        return "\n".join(lines) + "\n"


def check_report(doc, person):
    old = [r for r in doc["layers"] if r["layer"] != "data-stores" and r["result"] != STATUS.CURRENT]
    lines = ["# Check of the architecture analysis", "", "Nothing is changed. " + (f"{len(old)} {'layer is' if len(old) == 1 else 'layers are'} out of date." if old else "All layers are current.")]
    if person:
        lines += ["", "## A person must look", ""] + _some(person)
    if old:
        lines += ["", "## Out of date", ""]
        for r in old:
            count = r["files"]["count"]
            lines.append(f"- {TITLES[r['layer']]} {_text(r['name'])}: {r['result']}" + (f", {count} {'file' if count == 1 else 'files'}" if count else "")
                         + (f" ({_text('; '.join(r['reasons']))})" if r["reasons"] else ""))
    return "\n".join(lines) + "\n"


# --- the command ---

def _taxonomy_name():
    return json.loads((HERE / "arch-ontology-components" / "taxonomies" / "idesign.json").read_text(encoding="utf-8"))["name"]


def missing(root):
    """What settings.json does not have: [(list, entry, None or why a person must complete it)]."""
    onto, out = pathlib.Path(root) / ".speccen" / "architecture" / "ontology", []
    have = SETTINGS.read(root) or {"data_stores": [], "codebases": []}
    names = {key: {SETTINGS.slug(x["name"]) for x in have[key]} for key in ("data_stores", "codebases")}
    for file in sorted((onto / "data-stores").glob("*/schema.json")):
        if file.parent.name not in names["data_stores"]:
            out.append(("data_stores", {"name": file.parent.name, "engine": (STATUS._json(file) or {}).get("engine"), "connection_env": None}, None))
    for file in sorted((onto / "components").glob("*/components.json")):
        if file.parent.name in names["codebases"]:
            continue
        doc, sources = STATUS._json(file) or {}, STATUS._json(file.parent / SOURCES.FILE) or {}
        name, own = doc.get("codebase") or file.parent.name, doc.get("taxonomy") != _taxonomy_name()
        try:
            out.append(("codebases", SETTINGS.codebase(name, sources, own, root), None))
        except SETTINGS.Wrong as e:
            path = SETTINGS.taxonomy_file(root, (sources.get("taxonomy") or {}).get("path"))
            out.append(("codebases", {"name": name, "source": sources.get("source_root") or "<the source folder, from the root of the repository>",
                                      "exclude": doc.get("exclude") or [], "taxonomy": path or ("<the taxonomy file, from the root of the repository>" if own else None),
                                      "data_store": doc.get("data_store")}, str(e)))
    for file in sorted((onto / "frontend").glob("*/frontend.json")):
        if file.parent.name not in {SETTINGS.slug(x["name"]) for x in have.get("frontends", [])}:
            doc, sources = STATUS._json(file) or {}, STATUS._json(file.parent / SOURCES.FILE) or {}
            at = sources.get("source_root")
            out.append(("frontends", {"name": file.parent.name, "source": at or "<the folder with angular.json, from the root of the repository>", "exclude": doc.get("exclude") or []},
                        None if at else f"{file.parent.name} is not in settings.json: its source folder is outside this repository, or its name is a configuration value"))
    return out


def for_a_person(todo):
    """The text about the entries that a person must complete, or an empty text."""
    lines = [x for key, entry, why in todo if why for x in (why + ". Fill in this entry, and add it to `" + ("codebases" if key == "codebases" else key) + "`:", json.dumps(entry, ensure_ascii=False))]
    return "\n".join(lines)


def init(root):
    """Write the settings of an analysis that has none. Returns (the text for the person, the exit code)."""
    onto = pathlib.Path(root) / ".speccen" / "architecture" / "ontology"
    if not onto.is_dir():
        raise Stop(f"there is no {onto}; build a first layer", 2)
    todo = missing(root)
    if not todo and SETTINGS.read(root) is None:
        raise Stop("there is no data store and no components layer; build a first layer", 2)
    SETTINGS.start(root)
    for key, entry, why in todo:
        if not why:
            SETTINGS._add(root, key, entry)
    person = for_a_person(todo)
    lines = [f"written: {SETTINGS.path(root)}", "Add the name of the connection variable (`connection_env`) for a database that an update must read."]
    if not SETTINGS.read(root).get("toolkit_version"):
        lines.append("It is not known which toolkit version built the layers. Run this script one time with --accept-version: it builds all layers again.")
    return "\n".join(lines + ([person] if person else [])), 3 if person else 0


def _print(text, file=None):
    file = file or sys.stdout
    kind = getattr(file, "encoding", None) or "utf-8"
    print(text.encode(kind, "backslashreplace").decode(kind), file=file)


def _finish(text, args):
    if args.report:
        pathlib.Path(args.report).write_bytes(text.encode("utf-8"))
    _print(text)


def run(args):
    root = pathlib.Path(args.root)
    if args.init:
        text, code = init(root)
        _print(text)
        return code
    settings = SETTINGS.read(root)
    if settings is None:
        raise Stop(f"there is no {SETTINGS.path(root)}; run this script one time with --init", 2)
    now = SETTINGS.toolkit_version()
    if now and settings.get("toolkit_version") != now and not args.accept_version:
        raise Stop(f"settings.json: {SETTINGS.version_text(settings)}, and this is {now}. Install the version that built them, or run "
                   "this script one time with --accept-version: it builds all layers again", 2)
    if args.check:
        u = Update(root, settings, None)
        u.ready()
        doc = STATUS.check(root, u.old())
        person = u.person(doc["layers"])
        _finish(check_report(doc, person), args)
        return 3 if person or not doc["current"] else 0
    lock = root / ".speccen" / "architecture" / "update.lock"
    try:
        os.close(os.open(lock, os.O_CREAT | os.O_EXCL))
    except FileExistsError:
        raise Stop(f"another update is running. If that is not so, an update was interrupted: remove {lock}", 1)
    try:
        with tempfile.TemporaryDirectory() as temp:
            u = Update(root, settings, temp, args.jobs)
            u.ready()
            u.stores(args.accept_version)
            other = u.old(args.accept_version)
            doc = STATUS.check(root, other)
            plan = doc["next"]
            u.only_texts = {(r["layer"], r["name"]) for r in doc["layers"] if r["only_texts"]} - set(other)
            u.layers([s for s in plan if s["why"] != STATUS.GONE])  # built with its mark already; only a person can go on
            if args.accept_version and not u.failed and now:
                SETTINGS.write(root, {**settings, "toolkit_version": now})
            u.finish()
            person = u.person()
            _finish(u.report(person), args)
            return 4 if u.leak else 1 if u.failed else 3 if person else 0
    finally:
        lock.unlink(missing_ok=True)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Bring an existing architecture analysis up to date without a person.")
    parser.add_argument("--root", required=True, help="the root of the repository")
    one = parser.add_mutually_exclusive_group()
    one.add_argument("--check", action="store_true", help="only say what is old and which proofs are gone; change no layer")
    one.add_argument("--accept-version", action="store_true", help="build all layers with this version of the toolkit, and store its number")
    one.add_argument("--init", action="store_true", help="write settings.json for an analysis that has none")
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=2, help="how many codebases it builds at the same time (default: 2)")
    parser.add_argument("--report", metavar="FILE", help="write the report also to this file")
    try:
        args = parser.parse_args(argv)
    except SystemExit as e:
        return e.code or 0
    try:
        return run(args)
    except (Stop, SETTINGS.Wrong, STATUS.Usage) as e:
        _print(f"error: {e}", sys.stderr)
        return getattr(e, "code", 2)
    except OSError as e:
        _print(f"error: the update failed: {e.strerror or type(e).__name__}: {e.filename or ''}", sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
