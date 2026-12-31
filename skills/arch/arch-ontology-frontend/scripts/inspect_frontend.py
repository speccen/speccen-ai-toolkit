#!/usr/bin/env python3
"""Map an Angular project into the frontend layer of the system ontology: its units, how they use each other, its routes, and which backend operation each
API call reaches.

    python inspect_frontend.py <frontend-folder> [--name <name>] [--root <repo-root>] [--exclude <pattern>]...

<frontend-folder> has the angular.json. The project must have its node_modules: this script reads the source with the TypeScript and the Angular compiler
that are in it (read_frontend.mjs, with Node). It installs nothing, builds nothing and runs no code of the app.

Written to .speccen/architecture/ontology/frontend/<name>/: summary.md, api-calls.md, one page for each feature folder in features/, frontend.json and
sources.json. An API call is matched to the controller actions of each codebase in the components layer (backend_routes.py); the match is `inferred`.

Exit codes: 0 written; 1 the reader failed; 2 usage error, no Angular project, no Node, or a package is missing; 4 an output has a configuration value.
After an error nothing is written. Standard library only.
"""

import argparse
import importlib.util
import json
import pathlib
import re
import shutil
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parents[1]
LAYER, MAIN, UNKNOWN = "frontend", "frontend.json", "{…}"
MANY_UNITS, MANY_CALLS = 6, 3  # a member of a service with more units above it and more API calls below it than this is a central service
SCREEN = ("component", "directive", "pipe", "guard", "interceptor")
GROUPS = {"features", "modules", "pages", "views", "areas", "components", "libs"}  # a folder with one of these names has the feature folders


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


FILES = _load(ARCH / "frontend_files.py", "frontend_files_for_frontend")
ROUTES = _load(ARCH / "backend_routes.py", "backend_routes_for_frontend")
INDEX = _load(ARCH / "ontology_index.py", "ontology_index_for_frontend")
SOURCES = _load(ARCH / "ontology_sources.py", "ontology_sources_for_frontend")
SETTINGS = _load(ARCH / "architecture_settings.py", "architecture_settings_for_frontend")
VALUES = _load(ARCH / "config_values.py", "config_values_for_frontend")
COMPONENTS = _load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_for_frontend")
RENDER = _load(HERE / "render_frontend.py", "render_frontend")
VIEW = _load(HERE / "render_frontend_view.py", "render_frontend_view")
FORMAT = INDEX.FRONTEND_FORMAT


class Fail(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def read(folder, files, hidden):
    """The facts of read_frontend.mjs."""
    node = shutil.which("node")
    if not node:
        raise Fail("Node is not found; this skill needs it to run the TypeScript compiler of the project", 2)
    got = subprocess.run([node, str(HERE / "read_frontend.mjs")], input=json.dumps({"folder": str(folder.resolve()), "files": files, "hidden": hidden}).encode("utf-8"), capture_output=True)
    try:
        facts = json.loads(got.stdout.decode("utf-8")) if got.returncode in (0, 3) else None
    except ValueError:
        facts = None
    if facts and "missing" in facts:
        raise Fail(f"{' and '.join(facts['missing'])} is not in the node_modules of {folder}. Install the packages of the project first (for example with `npm ci`); this skill installs nothing", 2)
    if facts is None:
        lines = [x for x in got.stderr.decode("utf-8", "replace").splitlines() if re.match(r"\w*Error\b", x)]
        raise Fail("the reader stopped" + (f": {lines[0][:200]}" if lines else ""))
    return facts


def configuration(folder):
    """The values of the environment files and the runtime configuration files."""
    out = set()
    for path, at in FILES.settings(folder).items():
        text = at.read_text(encoding="utf-8-sig", errors="replace")
        if path.endswith(".json"):
            try:
                found = {"keys": [], "values": []}
                ROUTES.SCAN._config(json.loads(text), "", found)
                out |= set(found["values"])
                continue
            except ValueError:
                pass
        out |= {m[2] for m in re.finditer(r"""(?<!from )(?<!import )(["'`])((?:(?!\1)[^\\\n]|\\.)*)\1""", text)}
    return out


# --- the model ---

def feature(path, roots):
    root = max((r for r in roots if path.startswith(f"{r}/")), key=len, default="")
    parts = path[len(root):].strip("/").split("/")[:-1]
    if parts[:1] == ["app"]:
        parts = parts[1:]
    deep = 2 if parts and parts[0] in GROUPS and len(parts) > 1 else 1
    return "/".join(parts[:deep]) or "app"


def starters(owner, facts, kinds):
    """[(unit, the path from its member to the call)] of the first units with a place on the screen that reach this member; when there is none, the last
    units above it. The path is a shortest one.

    A member of a base class or an interface with more than one class below it says not which class runs. Then the search stays with the class that it
    comes from (`for_`): the units that make an object of that class, or that call the member on it."""
    class_of, name_of = lambda m: m.rpartition(".")[0] or m, lambda m: m.rpartition(".")[2]
    callers, below, above = facts["callers"], facts["below"], facts["above"]
    start = (owner, None)
    paths, todo, found, ends = {start: [owner]}, [start], {}, {}
    while todo:
        later = []
        for at in todo:
            m, for_ = at
            cls = class_of(m) if class_of(m) in kinds else m if m in kinds else class_of(m)
            if kinds.get(cls) in SCREEN:
                found.setdefault(cls, paths[at])
                continue
            if for_:
                up = [(x, for_ if class_of(x) in above[for_] else None) for x in callers.get(m, ()) if class_of(x) in above[for_]]
                up += [(x, None) for x in callers.get(f"{for_}.{name_of(m)}", ())]
            else:
                up = [(x, None) for c in (cls, *below.get(cls, ())) for x in callers.get(m if c == cls else f"{c}.{name_of(m)}", ()) if c == cls or f"{c}.{name_of(m)}" not in facts["overrides"]]
                if cls not in kinds:  # a plain base class: its members are members of the units below it
                    for u in (u for u in below.get(cls, ()) if kinds.get(u) in SCREEN):
                        found.setdefault(u, [f"{u}.{name_of(m)}", *paths[at]])
            for x in facts["overrides"].get(m, ()):
                one = len(below.get(class_of(x), ())) == 1
                up += [(x, for_ or (None if one else cls))]
                if not one:
                    up += [(u, None) for u in facts["makers"].get(cls, ())]
            up = [x for x in dict.fromkeys(up) if x not in paths]
            if not up and cls in kinds:
                ends.setdefault(cls, paths[at])
            for x in up:
                paths[x] = [x[0], *paths[at]]
            later += up
        todo = sorted(later, key=lambda x: (x[0], x[1] or ""))
    return sorted((found or ends).items())


def central_members(every):
    """The members of central services: many units use them, and they lead to many different calls. Units send all their changes to such a service, and only
    the running program knows which of them leads to which call. A function that many units use for one call is not one. `every` has the starters of each call."""
    units, calls = {}, {}
    for n, found in enumerate(every):
        for unit, path in found:
            for m in path[1:]:  # the last one makes the call itself
                units.setdefault(m, set()).add(unit)
                calls.setdefault(m, set()).add(n)
    return {m for m in units if len(units[m]) > MANY_UNITS and len(calls[m]) > MANY_CALLS}


def complete_routes(facts):
    """The routes with the path from the start of the app, also through `children` and `loadChildren`."""
    by_id, out = {r["id"]: r for r in facts["routes"]}, []
    roots = [r for r in facts["routes"] if r["parent"] not in by_id]
    lazy = {r["loads"] for r in facts["routes"] if r["loads"]}

    def in_file(file):
        own = [r for r in roots if r["file"] == file]
        return own or [r for r in roots if r["file"] in facts["imports"].get(file, ()) and r["file"] not in lazy]

    under = {id(r) for f in lazy for r in in_file(f)}

    def add(r, path, guards, seen):
        full, guards = "/".join(x for x in (path, r["path"]) if x), [*guards, *r["guards"]]
        children = [c for c in facts["routes"] if c["parent"] == r["id"]] + (in_file(r["loads"]) if r["loads"] and r["loads"] not in seen else [])
        if r["component"] or r["redirect"] is not None or not children:
            out.append({"path": f"/{full}", "component": r["component"], "guards": list(dict.fromkeys(guards)), "redirect": r["redirect"], "file": r["file"], "line": r["line"]})
        for c in children:
            add(c, full, guards, seen | {r["loads"]})

    for r in roots:
        if id(r) not in under:
            add(r, "", [], frozenset())
    return sorted(out, key=lambda r: (r["path"], r["file"], r["line"]))


def screens(units, routes):
    """{unit: the routes whose page shows it, directly or through other units}"""
    shown = {}
    for u in units:
        for x in [*u["uses"], *u["opens"]]:
            shown.setdefault(u["name"], set()).add(x["unit"])
    out = {}
    for r in routes:
        seen, todo = set(), [r["component"]] if r["component"] else []
        while todo:
            one = todo.pop()
            if one not in seen:
                seen.add(one)
                out.setdefault(one, set()).add(r["path"])
                todo += shown.get(one, ())
    return {k: sorted(v) for k, v in out.items()}


def build(name, facts, backend, roots, exclude):
    units = sorted(facts["units"], key=lambda u: u["name"])
    kinds = {u["name"]: u["kind"] for u in units}
    routes = complete_routes(facts)
    for u in units:
        own = u["injects"]
        u["injects"], u["injects_other"] = [x for x in own if x in kinds], sorted({*u["injects_other"], *(x for x in own if x not in kinds)})
        u["feature"] = feature(u["file"], roots)
    seen_on = screens(units, routes)
    for u in units:
        u["routes"] = seen_on.get(u["name"], [])
    calls = []
    every = [starters(c["owner"], facts, kinds) for c in facts["calls"]]
    central = central_members(every)
    for c, found in zip(facts["calls"], every):
        address = re.sub(rf"^[a-z][\w+.-]*://[^/{{]*", "", c["address"].replace("\0", UNKNOWN), flags=re.IGNORECASE)
        other = address != c["address"].replace("\0", UNKNOWN)
        address = address.partition("?")[0]
        address = address[len(UNKNOWN):] if address.startswith(UNKNOWN + "/") and c["generated"] else address
        hits = [] if other else ROUTES.match(backend, c["method"], (UNKNOWN if c["generated"] else "") + address)
        calls.append({"method": (c["method"] or "?").upper(), "address": address or "/", "other_server": other, "file": c["file"], "line": c["line"], "generated": c["generated"], "function": c["owner"],
                      "operations": [{**{k: h[k] for k in ("codebase", "operation", "file", "line", "route")}, "provenance": "inferred", "reason": f"the same route ({h['from']})"} for h in hits],
                      "started_by": [{"unit": u, "through": next((m for m in p[1:] if m in central), None), "path": p} for u, p in found]})
    calls.sort(key=lambda c: (c["address"], c["method"], c["file"], c["line"]))
    attention = []
    say = lambda kind, text, c: attention.append({"kind": kind, "text": text, "file": c["file"], "line": c["line"]})
    for c in calls:
        what = f"{c['method']} {c['address']}"
        if c["other_server"]:
            say("other-server", f"{what} goes to a server with a fixed address in the code", c)
        elif not re.sub(r"\{[^{}]*\}|/", "", c["address"]):
            say("address", f"The address of a call in {c['function']} is only known when the program runs", c)
        elif not c["operations"]:
            say("no-action", f"No controller action was found for {what}", c)
        elif len(c["operations"]) > 1:
            say("more-actions", f"{what} fits more than one controller action: {', '.join(o['operation'] for o in c['operations'])}", c)
        if not c["started_by"]:
            say("no-user", f"No unit was found that starts {what} ({c['function']})", c)
    for n in facts["notes"]:
        say(n["kind"], "This template cannot be read completely" if n["kind"] == "template" else "This selector cannot be read", n)
    if backend["not_read"]:
        attention.append({"kind": "not-read", "text": f"The source of {', '.join(backend['not_read'])} was not found, so its routes were not read", "file": None, "line": None})
    count = lambda k: sum(u["kind"] == k for u in units)
    counts = {"units": len(units), "components": count("component"), "directives": count("directive"), "pipes": count("pipe"), "services": count("service"), "guards": count("guard"),
              "interceptors": count("interceptor"), "routes": len(routes), "api_calls": len(calls), "matched_calls": sum(len(c["operations"]) == 1 for c in calls), "needs_attention": len(attention)}
    return {"format": FORMAT, "frontend": name, "framework": "Angular", "source_roots": roots, "exclude": list(exclude), "generated_files": facts["generated"], "counts": counts, "units": units, "routes": routes,
            "api_calls": calls, "needs_attention": attention}


def write_layer(onto, name, root, source, exclude=()):
    """Returns (the model, the record for sources.json, the written paths)."""
    onto, root, source = pathlib.Path(onto), pathlib.Path(root), pathlib.Path(source)
    try:
        roots, files, hidden = FILES.roots(source), FILES.files(source, exclude), FILES.settings(source)
    except FILES.Wrong as e:
        raise Fail(str(e), 2)
    facts = read(source, [p for p in files if p.endswith(".ts")], [p for p in hidden if p.endswith(".ts")])
    backend = ROUTES.read(root, onto)
    secrets = COMPONENTS.secret_fragments(configuration(source))
    model = VALUES.left_out(build(name, facts, backend, roots, exclude), secrets, keep=("frontend",))
    note = VALUES.note(VALUES.places(model))
    if note:
        model["needs_attention"].append({"kind": "value", "text": note, "file": None, "line": None})
        model["counts"]["needs_attention"] += 1
    links = RENDER.Links(onto, SOURCES._from_root(source, root))
    out = {MAIN: json.dumps(model, indent=1, ensure_ascii=False) + "\n", **RENDER.pages(model, links), "view.html": VIEW.view(model, onto, SOURCES._from_root(source, root))}
    for file, text in out.items():
        if VALUES.found(VIEW.dynamic(text) if file == "view.html" else text, secrets):
            raise Fail(f"{file} would contain a configuration value", 4)
    record = SOURCES.record(LAYER, onto, name, root, source, exclude=exclude, hidden=lambda text: VALUES.found(text, secrets),
                            more=[p.relative_to(onto).as_posix() for p in sorted((onto / "components").glob("*/components.json"))])
    record["routes_sha256"] = ROUTES.digest(backend)
    out["sources.json"] = SOURCES.text(record, out[MAIN])
    folder = onto / LAYER / name
    if (folder / "features").is_dir():
        shutil.rmtree(folder / "features")
    for file, text in out.items():
        (folder / file).parent.mkdir(parents=True, exist_ok=True)
        (folder / file).write_bytes(text.encode("utf-8"))
    (onto / "index.md").write_bytes(INDEX.build_index(onto).encode("utf-8"))
    return model, record, [folder / f for f in ("view.html", "summary.md", "api-calls.md", MAIN)] + [folder / "features", onto / "index.md"]


def main(argv=None):
    parser = argparse.ArgumentParser(description="Map an Angular project into the frontend layer of the system ontology.")
    parser.add_argument("source", help="the folder with the angular.json")
    parser.add_argument("--name", help="the name of the frontend (default: the name of the folder)")
    parser.add_argument("--root", default=".", help="the root of the repository (default: this folder)")
    parser.add_argument("--exclude", action="append", default=[], metavar="PATTERN", help="leave these files out, for example src/app/old/*")
    parser.add_argument("--ontology", help="for update_architecture.py: read and write the layers in this folder, and not in the root")
    args = parser.parse_args(argv)
    source, root = pathlib.Path(args.source), pathlib.Path(args.root)
    onto = pathlib.Path(args.ontology or root / ".speccen" / "architecture" / "ontology")
    try:
        name = SETTINGS.slug(args.name or source.resolve().name)
        if not name:
            raise Fail("this name gives no folder", 2)
        model, record, written = write_layer(onto, name, root, source, args.exclude)
    except (Fail, FILES.Wrong) as e:
        print(f"error: {e}; nothing was written", file=sys.stderr)
        return getattr(e, "code", 2)
    for line in [] if args.ontology else SETTINGS.after_build(root, frontend=(name, record)):
        print(f"warning: {line}", file=sys.stderr)
    c = model["counts"]
    print(f"{name}: {c['components']} components, {c['services']} services, {c['directives'] + c['pipes'] + c['guards'] + c['interceptors']} other units, {c['routes']} routes, "
          f"{c['api_calls']} API calls ({c['matched_calls']} with one controller action), {c['needs_attention']} need attention")
    for path in written:
        print(path)
    print(INDEX.store_line(onto))
    return 0


if __name__ == "__main__":
    sys.exit(main())
