#!/usr/bin/env python3
"""Map the state rules of a .NET / EF Core codebase into the domain layer of the system ontology.

    python inspect_domain.py <source-folder> --name <codebase> [--data-store <name>] [--root <repo-root>]

Reads the C# source as text (it never builds or runs it) together with the components layer that
arch-ontology-components wrote for the same codebase, and the data store's schema.json, and writes under
<repo-root>/.speccen/architecture/ontology/domain/<codebase>/:
    domain.json            the state rules (format speccen.ontology.domain/1, rules in speccen.ontology.rules/1)
    summary.md             lifecycles, the rules by kind, what needs attention
    entities/<Entity>.md   one entity: its state properties and every state rule on it
    view.html              a page for people: one state diagram per lifecycle, the rule tables
and rewrites the ontology's index.md with every layer. It reads, never writes, the person's certified.json
and the agent's proposals.json in that folder. --name defaults to the source folder's name; the
components layer components/<codebase>/components.json must exist. --data-store defaults to the one the
components layer names. Configuration values are never recorded: every output is checked for them first.

Exit codes: 0 written, 2 usage or input error, 4 a configuration value would have been written.
"""

import hashlib
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ARCH = HERE.parent.parent
USAGE = __doc__.strip().split("\n\n")[1].strip()
COMPONENTS_FORMAT = "speccen.ontology.components/1"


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
    return (_load(HERE / "scan_domain.py", "scan_domain"), _load(HERE / "domain_model.py", "domain_model"),
            _load(HERE / "render_domain_view.py", "render_domain_view"), _load(ARCH / "ontology_index.py", "ontology_index"),
            _load(ARCH / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_for_domain"))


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


def write_layer(onto, model, secrets):
    """Write the domain files of one codebase under <onto>/domain/<codebase>/ and rebuild the index;
    nothing is written when any output holds a configuration value."""
    _, model_mod, view_mod, index_mod, comp_mod = _modules()
    onto = pathlib.Path(onto)
    folder = onto / "domain" / _slug(model["codebase"])
    targets = _load(ARCH / "ontology_links.py", "ontology_links_for_domain").view_targets(onto, _slug(model["codebase"]), model.get("data_store"))
    targets.pop("domain", None)
    files = {"domain.json": model_mod.render(model), **model_mod.pages(model, targets), "view.html": view_mod.render(model, targets)}
    fragments = comp_mod.secret_fragments(secrets)
    # code, a text of the DSL, and JSON around them, write some characters of a value with a backslash
    for _ in range(2):
        fragments |= {json.dumps(f, ensure_ascii=False)[1:-1] for f in fragments}
    one_line = lambda x: " ".join(x.split())  # a rule can write the white space of a value in another way
    fragments = {f for f in map(one_line, fragments) if f}
    for rel, text in files.items():
        text = one_line(text)
        for frag in fragments:
            if frag in text:
                raise Fail(f"{rel} would contain a configuration value; nothing was written. If a name that you gave is also a configuration value, give another `--name`", 4)
    (folder / "entities").mkdir(parents=True, exist_ok=True)
    for page in (folder / "entities").glob("*.md"):
        if f"entities/{page.name}" not in files:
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
    args, opts = [], {}
    it = iter(argv)
    for a in it:
        if a in ("-h", "--help"):
            print(USAGE, file=sys.stderr)
            return 2
        if a in ("--name", "--data-store", "--root"):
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
        onto = root / ".speccen" / "architecture" / "ontology"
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
        store = opts.get("--data-store") or components.get("data_store")
        schema = None
        if store:
            schema = _read_json(onto / "data-stores" / store / "schema.json", "schema.json")
            if schema is None:
                raise Fail(f"no data store {store!r} under {onto / 'data-stores'}", 2)
        folder = onto / "domain" / _slug(name)
        certified = _read_json(folder / "certified.json", "certified.json")
        proposals = _read_json(folder / "proposals.json", "proposals.json")
        facts = scan_mod.scan(source)
        secrets = set(facts["config"]["values"])
        fragments = comp_mod.secret_fragments(secrets)
        values = _load(ARCH / "config_values.py", "config_values")
        facts = values.left_out(facts, fragments, keep=("config",))
        model = model_mod.build(facts, components, schema=schema, certified=certified, proposals=proposals,
                                components_sha256=hashlib.sha256(raw).hexdigest())
        model = values.left_out(model, fragments, keep=("data_store",))
        model["codebase"] = name
        if values.places(model):
            model["needs_attention"].append(values.note(values.places(model)))
            model["counts"]["needs_attention"] += 1
        written = write_layer(onto, model, secrets)
    except Fail as e:
        print(f"error: {e}", file=sys.stderr)
        return e.code
    c = model["counts"]
    print(f"{name}: {c['entities']} entities with state, {c['state_properties']} state properties, {c['rules']} rules "
          f"({c['transition']} transitions, {c['invariant']} invariants, {c['side-effect']} side effects, "
          f"{c['visibility']} visibility, {c['state-dependent']} state-dependent, {c['reaction']} reactions), "
          f"{c['needs_attention']} need attention, {len(model['stale'])} stale")
    for path in written:
        print(path)
    print(index_mod.store_line(onto))
    return 0


if __name__ == "__main__":
    sys.exit(main())
