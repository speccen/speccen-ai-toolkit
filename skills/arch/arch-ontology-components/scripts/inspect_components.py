#!/usr/bin/env python3
"""Map a .NET / EF Core codebase into the components layer of the system ontology.

    python inspect_components.py <source-folder> [--name <codebase>] [--taxonomy <file>]
                           [--data-store <name>] [--exclude <pattern>]... [--root <repo-root>]

Reads the C# source as text (it never builds or runs it), classifies the components by the taxonomy
(default: taxonomies/idesign.json), and writes under <repo-root>/.speccen/architecture/ontology/components/<codebase>/:

    components.json              the model (format speccen.ontology.components/1), for scripts
    summary.md             components by role, operations, data and API links, what needs attention
    components/<Name>.md   one component: operations, calls in and out, data and API links
    view.html              a browsable diagram in one file
    sources.json           the hashes of what was read, for ontology_status.py

and rewrites the ontology's index.md with every layer. It reads, never writes, the person's
certified.json and the agent's classification.json in that folder. --data-store joins the data links
to data-stores/<name>/schema.json; when omitted and exactly one data store exists, that one is used.

--exclude leaves files out, by a pattern on the path from <source-folder>: `*` stays in one folder, `**`
goes through folders, for example "**/*.Tests/**". The other layers leave out the same files.

Configuration values (appsettings*.json) are never recorded: only key names. Before writing, every
output is checked for those values; if one is found, nothing is written.

It adds the codebase to .speccen/architecture/settings.json when it is not there yet (architecture_settings.py).
`--ontology <folder>` is for update_architecture.py: the layers are read and written in that folder, and not in <repo-root>.

Exit codes: 0 written, 2 usage or input error, 4 a configuration value would have been written.
"""

import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SKILL = HERE.parent
DEFAULT_TAXONOMY = SKILL / "taxonomies" / "idesign.json"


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
    return (_load(HERE / "scan_csharp.py", "scan_csharp"), _load(HERE / "component_model.py", "component_model"),
            _load(HERE / "render_view.py", "components_render_view"), _load(SKILL.parent / "ontology_index.py", "ontology_index"))


NOT_SECRET_KEYS = {"database", "initial catalog"}   # the database name is a declared fact of the data-store layer


def secret_fragments(values, code_names=()):
    """The configuration values and their parts (a connection string's `key=value` segments) worth
    checking for: at least 8 characters and not a plain word, so 'Information' or 'Development' do not
    trip it. A connection string's database name is left out: the data-store layer records it. A part
    that is exactly one of `code_names`, the folders and the declared namespaces of the source, is left out
    also: that text is a public fact of the code. A part of such a name, or a longer text, is not."""
    out = set()
    for v in values:
        parts = [v]
        for segment in re.split(r"[;,]", v):
            key, sep, val = segment.partition("=")
            if sep and key.strip().lower() in NOT_SECRET_KEYS:
                continue
            parts += [key, val] if sep else [segment]
        for part in parts:
            part = part.strip()
            if len(part) >= 8 and not part.isalpha():
                out.add(part)
    return out - set(code_names)


def _slug(name):
    slug = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    if not slug:
        raise Fail(f"codebase name {name!r} gives an empty folder name", 2)
    return slug


def write_outputs(root, model, secrets, code_names=(), sources=None):
    """Write the codebase's files under <root>/.speccen/architecture/ontology and its index; return the
    written paths. Nothing is written when any output holds a configuration value."""
    return write_layer(pathlib.Path(root) / ".speccen" / "architecture" / "ontology", model, secrets, code_names, sources)


def sources_of(onto, name, root, source, secrets, code_names=(), **more):
    """The record for sources.json (ontology_sources.py), without a path that is a configuration value."""
    values, fragments = _load(SKILL.parent / "config_values.py", "config_values"), secret_fragments(secrets, code_names)
    return _load(SKILL.parent / "ontology_sources.py", "ontology_sources").record(
        "components", onto, _slug(name), root, source, hidden=lambda text: values.found(text, fragments), **more)


def write_layer(onto, model, secrets, code_names=(), sources=None):
    """write_outputs, given the ontology folder itself (the sample writes into examples/). Without `sources`, the layer has no
    sources.json, and ontology_status.py says `not known`."""
    _, model_mod, view_mod, index_mod = _modules()
    onto = pathlib.Path(onto)
    folder = onto / "components" / _slug(model["codebase"])
    files = {"components.json": model_mod.render(model), **model_mod.pages(model), "view.html": view_mod.render(model)}
    values, fragments = _load(HERE.parent.parent / "config_values.py", "config_values"), secret_fragments(secrets, code_names)
    for rel, text in {**files, "view.html": view_mod.dynamic(model)}.items():  # the viewer's own source is no value
        if values.found(values.without_own_paths(text, (folder.name, model.get("data_store"))), fragments):
            raise Fail(f"{rel} would contain a configuration value; nothing was written. If a name that you gave is also a configuration value, give another `--name`", 4)
    (folder / "sources.json").unlink(missing_ok=True)  # an old one is wrong from here on, also when a write below fails
    if sources:
        files["sources.json"] = _load(SKILL.parent / "ontology_sources.py", "ontology_sources").text(sources, files["components.json"])
    for sub in ("components", "models"):
        (folder / sub).mkdir(parents=True, exist_ok=True)
        for page in (folder / sub).glob("*.md"):
            if f"{sub}/{page.name}" not in files:
                page.unlink()
    written = []
    for rel, text in files.items():
        path = folder / rel
        path.write_bytes(text.encode("utf-8"))  # the same bytes on each computer
        written.append(path)
    (onto / "index.md").write_bytes(index_mod.build_index(onto).encode("utf-8"))
    return written + [onto / "index.md"]


def _read_json(path, what):
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except ValueError as e:
        raise Fail(f"{path}: {what} is not valid JSON ({e})", 2)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    args, opts, exclude = [], {}, []
    it = iter(argv)
    for a in it:
        if a in ("-h", "--help"):
            print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
            return 2
        if a in ("--name", "--taxonomy", "--data-store", "--root", "--exclude", "--ontology"):
            opts[a] = next(it, None)
            if not opts[a]:
                print(f"{a} needs a value", file=sys.stderr)
                return 2
            if a == "--exclude":
                exclude.append(opts[a])
        else:
            args.append(a)
    if len(args) != 1:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    try:
        source = pathlib.Path(args[0])
        if not source.is_dir():
            raise Fail(f"{source} is not a folder", 2)
        scan_mod, model_mod, _, index_mod = _modules()
        root = pathlib.Path(opts.get("--root") or ".")
        onto = pathlib.Path(opts.get("--ontology") or root / ".speccen" / "architecture" / "ontology")
        name = opts.get("--name") or source.resolve().name
        try:
            taxonomy = model_mod.load_taxonomy(opts.get("--taxonomy") or DEFAULT_TAXONOMY)
        except (OSError, ValueError) as e:
            raise Fail(f"taxonomy: {e}", 2)
        store = opts.get("--data-store")
        if store is None:
            stores = sorted(p.parent.name for p in (onto / "data-stores").glob("*/schema.json"))
            store = stores[0] if len(stores) == 1 else None
        schema = None
        if store:
            schema = _read_json(onto / "data-stores" / store / "schema.json", "schema.json")
            if schema is None:
                raise Fail(f"no data store {store!r} under {onto / 'data-stores'}", 2)
        folder = onto / "components" / _slug(name)
        certified = _read_json(folder / "certified.json", "certified.json")
        classification = _read_json(folder / "classification.json", "classification.json")
        facts = scan_mod.scan(source, exclude)
        for pattern in facts["exclude"]["unmatched"]:
            print(f"warning: --exclude {pattern!r} matches no file", file=sys.stderr)
        if not facts["types"]:
            raise Fail(f"no C# types found under {source}" + (f" without the {facts['exclude']['files']} files that --exclude leaves out" if exclude else ""), 2)
        model = model_mod.build(facts, taxonomy, name, schema=schema, certified=certified,
                                classification=classification, data_store=store)
        secrets, code_names = set(facts["config"]["values"]), facts["config"]["code_names"]
        values = _load(HERE.parent.parent / "config_values.py", "config_values")
        model = values.left_out(model, secret_fragments(secrets, code_names), keep=("codebase", "data_store", "exclude"))
        if values.places(model):
            model["configuration_values_left_out"] = values.note(values.places(model))
        sources = sources_of(onto, name, root, source, secrets, code_names, exclude=exclude, store=store, taxonomy=opts.get("--taxonomy"))
        written = write_layer(onto, model, secrets, code_names, sources)
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return e.code
    c = model["counts"]
    print(f"{name}: {c['components']} components ({c['unclassified']} unclassified), {c['operations']} operations, "
          f"{c['calls']} calls ({c['disallowed_calls']} not allowed), {c['data_links']} data links, {c['api_links']} API links, "
          f"{len(model['unresolved'])} unresolved, {len(model['stale_certifications'])} stale certifications")
    for path in written:
        print(path)
    print(index_mod.store_line(onto))
    if not opts.get("--ontology"):
        for line in _load(SKILL.parent / "architecture_settings.py", "architecture_settings").after_build(root, name, sources, taxonomy=opts.get("--taxonomy") or False):
            print(f"warning: {line}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
