#!/usr/bin/env python3
"""Map the integration rules of a .NET / EF Core codebase into the behaviour layer of the system ontology.

    python inspect_behaviour.py <source-folder> --name <codebase> [--data-store <name>] [--root <repo-root>] [--texts-only]

Reads the C# source as text (it never builds or runs it) together with the components layer that
arch-ontology-components wrote for the same codebase (required), the domain layer that
arch-ontology-components-domain wrote (when it exists) and the data store's schema.json, and writes under
<repo-root>/.speccen/architecture/ontology/behaviour/<codebase>/:
    behaviour.json                       the integration rules and operations (format speccen.ontology.behaviour/2,
                                         rules in speccen.ontology.rules/1)
    summary.md                           the operations, the rules by kind, what needs attention
    operations/<Component>.<Operation>.md   one operation: its steps, the rules that trigger them, the conditions
                                         and constraints, and the invariants in play
    view.html                            a page for people: one card per operation, the rule tables
    sources.json                         the hashes of what was read, for ontology_status.py
and rewrites the ontology's index.md with every layer. It reads, never writes, the person's certified.json
and the agent's proposals.json in that folder. Configuration values are never recorded: every output is
checked for them first.

`--texts-only` reads the behaviour.json that is there, applies certified.json and proposals.json again and writes all files, the same as a full run on
the same source. It reads no C# file: only the settings files, for the check on configuration values. It stops with exit code 2, and changes nothing,
when the components layer, the domain layer or the data store is not the one that behaviour.json was made from.

`--ontology <folder>` is for update_architecture.py: the layers are read and written in that folder, and not in <repo-root>.

Exit codes: 0 written, 2 usage or input error, 4 a configuration value would have been written.
"""

import hashlib
import importlib.util
import json
import pathlib
import re
import sys
import time

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
USAGE = __doc__.strip().split("\n\n")[1].strip()
COMPONENTS_FORMAT = "speccen.ontology.components/1"
DOMAIN_FORMAT = "speccen.ontology.domain/1"


class Fail(Exception):
    def __init__(self, message, code=1):
        super().__init__(message)
        self.code = code


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _modules():
    return (_load(HERE / "scan_behaviour.py", "scan_behaviour"), _load(HERE / "behaviour_model.py", "behaviour_model"),
            _load(HERE / "render_behaviour_view.py", "render_behaviour_view"), _load(ARCH / "ontology_index.py", "ontology_index"),
            _load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_for_behaviour"))


def _slug(name):
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    if not slug:
        raise Fail(f"codebase name {name!r} gives an empty folder name", 2)
    return slug


def _read_json(path, what):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Fail(f"{path}: {what} is not valid JSON ({e})", 2)


def sources_of(onto, name, root, source, secrets, code_names=(), **more):
    """The record for sources.json (ontology_sources.py), without a path that is a configuration value."""
    values, fragments = _load(ARCH / "config_values.py", "config_values"), _modules()[-1].secret_fragments(secrets, code_names)
    kept = _load(ARCH / "ontology_sources.py", "ontology_sources")
    out = kept.record("behaviour", onto, _slug(name), root, source, hidden=lambda text: values.found(text, fragments), **more)
    public = sorted(kept.key(x) for x in _modules()[-1].secret_fragments(secrets) - fragments)  # for --texts-only, which does not read the names of the code
    return {**out, "names_in_settings": public} if public else out


def write_layer(onto, model, secrets, code_names=(), sources=None):
    """Write the behaviour files of one codebase under <onto>/behaviour/<codebase>/ and rebuild the index;
    nothing is written when any output holds a configuration value. Without `sources`, the layer has no sources.json, and
    ontology_status.py says `not known`."""
    _, model_mod, view_mod, index_mod, comp_mod = _modules()
    onto = pathlib.Path(onto)
    folder = onto / "behaviour" / _slug(model["codebase"])
    links = _load(ARCH / "ontology_links.py", "ontology_links_for_behaviour")
    targets = links.view_targets(onto, _slug(model["codebase"]), model.get("data_store"))
    targets.pop("behaviour", None)
    targets["tables"] = links.store_tables(onto, model.get("data_store"))
    files = {"behaviour.json": model_mod.render(model), **model_mod.pages(model, targets), "view.html": view_mod.render(model, targets)}
    values, fragments = _load(ARCH / "config_values.py", "config_values"), comp_mod.secret_fragments(secrets, code_names)
    for rel, text in files.items():
        if values.found(values.without_own_paths(text, (folder.name, model.get("data_store"))), fragments):
            raise Fail(f"{rel} would contain a configuration value; nothing was written. If a name that you gave is also a configuration value, give another `--name`", 4)
    (folder / "operations").mkdir(parents=True, exist_ok=True)
    (folder / "sources.json").unlink(missing_ok=True)  # an old one is wrong from here on, also when a write below fails
    if sources:
        files["sources.json"] = _load(ARCH / "ontology_sources.py", "ontology_sources").text(sources, files["behaviour.json"])
    for page in (folder / "operations").glob("*.md"):
        if f"operations/{page.name}" not in files:
            page.unlink()
    written = []
    for rel, text in files.items():
        path = folder / rel
        path.write_bytes(text.encode("utf-8"))  # the same bytes on each computer
        written.append(path)
    (onto / "index.md").write_bytes(index_mod.build_index(onto).encode("utf-8"))
    return written + [onto / "index.md"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    args, opts = [a for a in argv if a != "--texts-only"], {}
    texts_only = len(args) < len(argv)
    it, args = iter(args), []
    for a in it:
        if a in ("-h", "--help"):
            print(USAGE, file=sys.stderr)
            return 2
        if a in ("--name", "--data-store", "--root", "--ontology"):
            opts[a] = next(it, None)
            if opts[a] is None:
                print(f"{a} needs a value", file=sys.stderr)
                return 2
        else:
            args.append(a)
    if len(args) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        source = pathlib.Path(args[0])
        if not source.is_dir():
            raise Fail(f"{source} is not a folder", 2)
        scan_mod, model_mod, _, index_mod, comp_mod = _modules()
        root = pathlib.Path(opts.get("--root") or ".")
        onto = pathlib.Path(opts.get("--ontology") or root / ".speccen" / "architecture" / "ontology")
        name = opts.get("--name") or source.resolve().name
        comp_path = onto / "components" / _slug(name) / "components.json"
        if not comp_path.is_file():
            raise Fail(f"no components layer for {name!r} ({comp_path}): run /speccen:arch-ontology-components first", 2)
        raw = comp_path.read_bytes()
        try:
            components = json.loads(raw.decode("utf-8"))
        except ValueError as e:
            raise Fail(f"{comp_path} is not valid JSON ({e}): run /speccen:arch-ontology-components again", 2)
        if components.get("format") != COMPONENTS_FORMAT:
            raise Fail(f"{comp_path} is not format {COMPONENTS_FORMAT}: run /speccen:arch-ontology-components again", 2)
        dom_path = onto / "domain" / _slug(name) / "domain.json"
        domain, dom_sha = None, None
        if dom_path.is_file():
            dom_raw = dom_path.read_bytes()
            try:
                domain = json.loads(dom_raw.decode("utf-8"))
            except ValueError as e:
                raise Fail(f"{dom_path} is not valid JSON ({e}): run /speccen:arch-ontology-components-domain again", 2)
            if domain.get("format") != DOMAIN_FORMAT:
                raise Fail(f"{dom_path} is not format {DOMAIN_FORMAT}: run /speccen:arch-ontology-components-domain again", 2)
            dom_sha = hashlib.sha256(dom_raw.replace(b"\r\n", b"\n")).hexdigest()
        store = opts.get("--data-store") or components.get("data_store")
        schema = None
        if store:
            schema = _read_json(onto / "data-stores" / store / "schema.json", "schema.json")
            if schema is None:
                raise Fail(f"no data store {store!r} under {onto / 'data-stores'}", 2)
        folder = onto / "behaviour" / _slug(name)
        certified = _read_json(folder / "certified.json", "certified.json")
        proposals = _read_json(folder / "proposals.json", "proposals.json")
        if texts_only:
            model, secrets, code_names, sources = again(onto, folder, name, source, store, hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), dom_sha, certified, proposals)
            return report(onto, name, root, model, write_layer(onto, model, secrets, code_names, sources), opts)
        started = time.monotonic()

        def say(text):
            print(f"[{time.monotonic() - started:4.0f} s] {text}", file=sys.stderr, flush=True)
        facts = scan_mod.scan(source, components.get("exclude") or (), say)  # the files that the components layer leaves out
        old = scan_mod.CS.old_names(facts, components)
        if old:
            raise Fail(f"the components layer has one name for more than one class ({', '.join(old[:3])}): it comes from an older version of the "
                       "toolkit. Run /speccen:arch-ontology-components again, and then this script.", 2)
        secrets, code_names = set(facts["config"]["values"]), facts["config"]["code_names"]
        fragments = comp_mod.secret_fragments(secrets, code_names)
        values = _load(ARCH / "config_values.py", "config_values")
        facts = values.left_out(facts, fragments, keep=("config",))
        say("make the rules")
        model = model_mod.build(facts, components, domain=domain, schema=schema, certified=certified, proposals=proposals,
                                components_sha256=hashlib.sha256(raw.replace(b"\r\n", b"\n")).hexdigest(), domain_sha256=dom_sha)
        model = without_values(model, fragments, name)
        sources = sources_of(onto, name, root, source, secrets, code_names, exclude=components.get("exclude") or (), store=store)
        say("write the pages")
        written = write_layer(onto, model, secrets, code_names, sources)
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return e.code
    return report(onto, name, root, model, written, opts)


def without_values(model, fragments, name):
    """The model without configuration values, and with a line that says so."""
    values = _load(ARCH / "config_values.py", "config_values")
    model = values.left_out(model, fragments, keep=("data_store",))
    model["codebase"] = name
    if values.places(model):
        model["needs_attention"].append(values.note(values.places(model)))
        model["counts"]["needs_attention"] += 1
    return model


def again(onto, folder, name, source, store, components_sha, domain_sha, certified, proposals):
    """The model of behaviour.json with the texts of now, and what `write_layer` needs beside it: (model, the values, the names of the code, the
    record for sources.json)."""
    scan_mod, model_mod, _, _, comp_mod = _modules()
    kept, values = _load(ARCH / "ontology_sources.py", "ontology_sources"), _load(ARCH / "config_values.py", "config_values")
    build = "; build the layer one time without --texts-only"
    main = folder / "behaviour.json"
    if not main.is_file():
        raise Fail(f"there is no {main}{build}", 2)
    doc, old = _read_json(main, "behaviour.json"), _read_json(folder / kept.FILE, kept.FILE) or {}
    if doc.get("format") != model_mod.FORMAT:
        raise Fail(f"{main} is not format {model_mod.FORMAT}{build}", 2)
    if old.get("output_sha256") != kept.file_sha(main):
        raise Fail(f"{main} and {kept.FILE} are not from the same build{build}", 2)
    if doc.get("codebase") != name:
        raise Fail(f"{main} is for the codebase {doc.get('codebase')!r}{build}", 2)
    if doc.get("components_sha256") != components_sha or doc.get("domain_sha256") != domain_sha:
        raise Fail(f"the components layer or the domain layer changed after the last build{build}", 2)
    schema = [m for m in old.get("layers", {}) if m.startswith("data-stores/")]
    if schema != ([f"data-stores/{store}/schema.json"] if store else []) or any(old["layers"][m] != kept.file_sha(onto / m) for m in schema):
        raise Fail(f"the data store {store or 'of the last build'} is not the one of the last build{build}", 2)
    secrets, known = set(scan_mod.CS.configuration_values(source)), set(old.get("names_in_settings", ()))
    code_names = {x for x in comp_mod.secret_fragments(secrets) if kept.key(x) in known}
    model = model_mod.unpack(doc)
    model["needs_attention"] = [x for x in model["needs_attention"] if not x.startswith(values.NOTE)]
    model = without_values(model_mod.with_texts(model, certified, proposals), comp_mod.secret_fragments(secrets, code_names), name)
    old["inputs"] = {i: kept.file_sha(folder / i) for i in kept.READS["behaviour"]["inputs"]}
    return model, secrets, code_names, {k: v for k, v in old.items() if k not in ("format", "output_sha256")}


def report(onto, name, root, model, written, opts):
    index_mod, c = _modules()[3], model["counts"]
    print(f"{name}: {c['operations']} operations, {c['rules']} rules ({c['gate']} gates, {c['route']} routes, {c['reject']} rejects, "
          f"{c['sequence']} sequences, {c['derive']} derived arguments, {c['failure']} failures, {c['permission']} permissions), {c['needs_attention']} need attention, {c['stale']} stale")
    for path in written:
        print(path)
    print(index_mod.store_line(onto))
    if not opts.get("--ontology"):
        for line in _load(ARCH / "architecture_settings.py", "architecture_settings").after_build(root):
            print(f"warning: {line}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
