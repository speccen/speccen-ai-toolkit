#!/usr/bin/env python3
"""The system ontology's index, shared by every arch-ontology-* skill: one section per layer.

    python ontology_index.py <ontology-root>     rewrite <ontology-root>/index.md and print the store line

Standard library only. Each skill loads this file by path and calls build_index after it writes its
layer, so a write by one skill keeps the other layers' rows. Layers, in order:

    data-stores/<name>/schema.json   (arch-ontology-data-store, format speccen.ontology.data-store/1)
    components/<name>/components.json            (arch-ontology-components,       format speccen.ontology.components/1)
    domain/<name>/domain.json                    (arch-ontology-components-domain, format speccen.ontology.domain/1)
    behaviour/<name>/behaviour.json              (arch-ontology-components-behaviour, format speccen.ontology.behaviour/2)
    frontend/<name>/frontend.json                (arch-ontology-frontend, format speccen.ontology.frontend/1)
    rules/<name>/rules.json                      (arch-ontology-rules-reading, format speccen.ontology.rules-reading/1)
    data-meaning/<data store>/data-meaning.json  (arch-ontology-data-meaning, format speccen.ontology.data-meaning/1)
    system-map/system-map.json                   (arch-ontology-system-map, format speccen.ontology.system-map/2; one for the repository)
"""

import json
import pathlib
import sys

DATA_STORE_FORMAT = "speccen.ontology.data-store/1"
COMPONENTS_FORMAT = "speccen.ontology.components/1"
DOMAIN_FORMAT = "speccen.ontology.domain/1"
BEHAVIOUR_FORMAT = "speccen.ontology.behaviour/2"
RULES_FORMAT = "speccen.ontology.rules-reading/1"
MEANING_FORMAT = "speccen.ontology.data-meaning/1"
MAP_FORMAT = "speccen.ontology.system-map/2"
FRONTEND_FORMAT = "speccen.ontology.frontend/1"
MEANING_FILES = ("areas.txt", "owners.txt", "codelists.txt", "versions.txt")  # what an agent writes about the tables of a data store; each file is optional

# (folder, main file, format) of each layer, in the order in which one layer reads the other
LAYERS = (("data-stores", "schema.json", DATA_STORE_FORMAT), ("components", "components.json", COMPONENTS_FORMAT), ("domain", "domain.json", DOMAIN_FORMAT),
          ("behaviour", "behaviour.json", BEHAVIOUR_FORMAT), ("frontend", "frontend.json", FRONTEND_FORMAT), ("rules", "rules.json", RULES_FORMAT), ("data-meaning", "data-meaning.json", MEANING_FORMAT),
          ("system-map", "system-map.json", MAP_FORMAT))
ONE = {"system-map": "system"}  # a layer that is there one time, with the name that a report gives it: it has no folder for each name
EVERY = ("frontend", "system-map")  # a layer that reads the components layer of each codebase

INDEX_INTRO = """\
The system ontology: facts about this system, written for agents and people, in layers. Each layer
is plain files derived from a source of truth. Every link states its provenance: `declared` (read
from the source, with its location), `inferred` (derived by a rule or a convention, with its
reason) or `certified` (confirmed by a person).

## How to use it

- **Start here**, then open only what the task needs.
- **Data stores:** a data store's `summary.md` lists every table and foreign key — or, when its
  frontmatter says `split: "by-schema"`, lists the schemas and the links between them, with each
  schema's tables and foreign keys in `summary-<schema>.md`; `tables/<schema>.<table>.md` holds one
  table's columns, keys and relations (both directions). Load table pages, not `schema.json`,
  unless you need everything. Data-store facts are all `declared` by the database catalog.
- **Components:** a codebase's `summary.md` lists its components by role, its operations and the tables
  and external APIs each operation reaches; `components/<Name>.md` holds one component's
  operations, calls in and out, and data and API links, each with its provenance and location;
  `models/<Name>.md` holds one model exchanged between components (or an EF Core entity): its
  properties with types and attributes, where it is exchanged, and its entity, table and columns.
- **Domain:** a codebase's domain `summary.md` lists its state rules — lifecycles, transitions,
  cross-field invariants, implicit side effects, hidden visibility, state-dependent behaviour and
  reactions — and what needs attention; `entities/<Entity>.md` holds one entity's state properties and
  every state rule on it, each with where it is enforced and its provenance. A rule's statement is
  an agent's sentence (`inferred`) until the person certifies the rule. The rule format is
  `speccen.ontology.rules/1` (`skills/arch/rule-model.md`).
- **Behaviour:** a codebase's behaviour `summary.md` lists its integration rules — gates, routes,
  rejects, sequences, derived arguments, failures and permissions: the rules that control how one
  component calls the next — and what needs attention; `operations/<Component>.<Operation>.md` explains one operation:
  its steps, the rules that trigger them, the conditions and constraints, and the domain rules and
  data-store constraints in play, each with its provenance.
- **For scripts**, read `schema.json` (format `speccen.ontology.data-store/1`), `components.json`
  (format `speccen.ontology.components/1`), `domain.json` (format `speccen.ontology.domain/1`) or
  `behaviour.json` (format `speccen.ontology.behaviour/2`).
- **For semantic-layer tools**, read a data store's `ossie.json`: the same structure as an Apache
  Ossie 0.3.0.dev0 semantic model, derived from `schema.json` (datasets, fields, keys, relationships).
- **For people**, open a layer's `view.html`: a browsable diagram in one file.
- **Facts, not meaning.** A column named like another table's key is not a relationship unless a
  foreign key says so; a class named like a role is only `inferred` to play it. Row counts are
  engine estimates. Regenerate with `/speccen:arch-ontology-data-store`,
  `/speccen:arch-ontology-components`, `/speccen:arch-ontology-components-domain` or
  `/speccen:arch-ontology-components-behaviour`; never edit
  generated files by hand (`certified.json`, `classification.json` and `proposals.json` are the
  person's and the agent's).
"""


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def _yaml_str(text):
    return json.dumps(str(text), ensure_ascii=False)


def folder(root, layer, name):
    """The folder of one codebase, data store or map."""
    return pathlib.Path(root) / layer if layer in ONE else pathlib.Path(root) / layer / name


def mains(root, layer, filename):
    """[(name, its main file)] of a layer, in the order of the names."""
    if layer in ONE:
        path = pathlib.Path(root) / layer / filename
        return [(ONE[layer], path)] if path.is_file() else []
    return [(path.parent.name, path) for path in sorted((pathlib.Path(root) / layer).glob(f"*/{filename}"))]


def not_built(root, layer, filename, written):
    """[(name, its file)] of a layer for which a person wrote one of the files `written`, and that was never built."""
    root, first = pathlib.Path(root), {}
    for file in written:
        for name, p in [(ONE[layer], root / layer / file)] if layer in ONE else [(p.parent.name, p) for p in (root / layer).glob(f"*/{file}")]:
            if p.is_file() and not (p.parent / filename).is_file():
                first.setdefault(name, p)
    return sorted(first.items())


def _units(root, layer, filename, fmt):
    units = []
    for name, path in mains(root, layer, filename):
        try:
            doc = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if doc.get("format") == fmt:
            units.append((name, doc))
    return units


def _data_store_section(stores):
    lines = ["## Data stores", ""]
    if not stores:
        return lines + ["None yet.", ""]
    lines += ["| Data store | Engine | Schemas | Tables | Views | Foreign keys | Files |", "|---|---|---:|---:|---:|---:|---|"]
    for folder, doc in stores:
        c = doc.get("counts", {})
        lines.append(f"| [`{_cell(doc['database'])}`](data-stores/{folder}/summary.md) | {_cell(doc.get('engine_version', doc.get('engine', '')))} "
                     f"| {c.get('schemas', 0)} | {c.get('tables', 0)} | {c.get('views', 0)} | {c.get('foreign_keys', 0)} "
                     f"| [summary](data-stores/{folder}/summary.md) · [tables](data-stores/{folder}/tables/) · "
                     f"[schema.json](data-stores/{folder}/schema.json) · [view](data-stores/{folder}/view.html)"
                     + (f" · [ossie.json](data-stores/{folder}/ossie.json)" if doc.get("tables") or doc.get("views") else "") + " |")
    return lines + [""]


def _components_section(codebases):
    lines = ["## Components", ""]
    if not codebases:
        return lines + ["None yet.", ""]
    lines += ["| Codebase | Taxonomy | Data store | Components | Operations | Models | Data links | API links | Files |",
              "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for folder, doc in codebases:
        c = doc.get("counts", {})
        store = doc.get("data_store")
        store_cell = f"[`{_cell(store)}`](data-stores/{store}/summary.md)" if store else "—"
        lines.append(f"| [`{_cell(doc.get('codebase', folder))}`](components/{folder}/summary.md) | {_cell(doc.get('taxonomy', ''))} | {store_cell} "
                     f"| {c.get('components', 0)} | {c.get('operations', 0)} | {c.get('models', 0)} | {c.get('data_links', 0)} | {c.get('api_links', 0)} "
                     f"| [summary](components/{folder}/summary.md) · [components](components/{folder}/components/) · [models](components/{folder}/models/) · "
                     f"[components.json](components/{folder}/components.json) · [view](components/{folder}/view.html) |")
    return lines + [""]


def _domain_section(units):
    lines = ["## Domain", ""]
    if not units:
        return lines + ["None yet.", ""]
    lines += ["| Codebase | State properties | Lifecycles | Rules | Needs attention | Files |", "|---|---:|---:|---:|---:|---|"]
    for folder, doc in units:
        c = doc.get("counts", {})
        lines.append(f"| [`{_cell(doc.get('codebase', folder))}`](domain/{folder}/summary.md) | {c.get('state_properties', 0)} "
                     f"| {c.get('lifecycle', 0)} | {c.get('rules', 0)} | {c.get('needs_attention', 0)} "
                     f"| [summary](domain/{folder}/summary.md) · [entities](domain/{folder}/entities/) · "
                     f"[domain.json](domain/{folder}/domain.json) · [view](domain/{folder}/view.html) |")
    return lines + [""]


def _behaviour_section(units):
    lines = ["## Behaviour", ""]
    if not units:
        return lines + ["None yet.", ""]
    lines += ["| Codebase | Operations | Rules | Gates | Routes | Rejects | Sequences | Derived | Failures | Permissions | Needs attention | Files |",
              "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for folder, doc in units:
        c = doc.get("counts", {})
        lines.append(f"| [`{_cell(doc.get('codebase', folder))}`](behaviour/{folder}/summary.md) | {c.get('operations', 0)} | {c.get('rules', 0)} "
                     f"| {c.get('gate', 0)} | {c.get('route', 0)} | {c.get('reject', 0)} | {c.get('sequence', 0)} | {c.get('derive', 0)} "
                     f"| {c.get('failure', 0)} | {c.get('permission', 0)} "
                     f"| {c.get('needs_attention', 0)} | [summary](behaviour/{folder}/summary.md) · [operations](behaviour/{folder}/operations/) · "
                     f"[behaviour.json](behaviour/{folder}/behaviour.json) · [view](behaviour/{folder}/view.html) |")
    return lines + [""]


RULES_INTRO = f"""- **Rules read from code and comments:** an agent read the code and its comments, and wrote the business rules in plain
  English, each with a proof: a file and a text in it. A codebase's `rules.md` lists first the differences, the places where a
  comment or a name says something else than the code does, and then the rules by subject. Each rule is `inferred`. The mark
  "check again" says that the text of a proof is gone. For scripts: `rules.json` (format `{RULES_FORMAT}`).
  `rules.txt` is the agent's file; build the pages again with `/speccen:arch-ontology-rules-reading`.
"""


def _rules_section(units):
    lines = ["## Rules read from code and comments", "",
             "| Codebase | Subjects | Rules | Differences | Check again | Files |", "|---|---:|---:|---:|---:|---|"]
    for folder, doc in units:
        c = doc.get("counts", {})
        lines.append(f"| [`{_cell(doc.get('codebase', folder))}`](rules/{folder}/rules.md) | {c.get('subjects', 0)} | {c.get('rules', 0)} "
                     f"| {c.get('differences', 0)} | {c.get('check_again', 0)} | [rules](rules/{folder}/rules.md) · "
                     f"[rules.json](rules/{folder}/rules.json) · [view](rules/{folder}/view.html) |")
    return lines + [""]


MEANING_INTRO = f"""- **Data meaning:** what each table of a data store is for, by business area (`catalog.md`), and who owns its content and where it comes from
  (`ownership.md`), what the values of a code list are in the code (`codelists.md`), and which version, status or date makes a row valid (`versions.md`). An agent wrote it, and each owner is `documented`, `inferred` or `not known`. Read it before you decide where to change data. For
  scripts: `data-meaning.json` (format `{MEANING_FORMAT}`). Build the pages again with `/speccen:arch-ontology-data-meaning`.
"""


def _meaning_section(units):
    lines = ["## Data meaning", "", "| Data store | Tables | With an area | With an owner group | Owner not known | Check again | Files |", "|---|---:|---:|---:|---:|---:|---|"]
    for folder, doc in units:
        c, at = doc.get("counts", {}), f"data-meaning/{folder}"
        pages = [f"[{text}]({at}/{file})" for text, file, there in (("areas and tables", "catalog.md", doc.get("areas")), ("owners", "ownership.md", doc.get("owner_groups")),
                                                                         ("code lists", "codelists.md", doc.get("code_lists")), ("versions", "versions.md", doc.get("versions"))) if there is not None]
        lines.append(f"| `{_cell(doc.get('database', folder))}` | {c.get('tables', 0)} | {c.get('with_area', 0)} | {c.get('with_owner_group', 0)} | {c.get('owner_not_known', 0)} "
                     f"| {c.get('check_again', 0)} | {' · '.join([*pages, f'[data-meaning.json]({at}/data-meaning.json)'])} |")
    return lines + [""]


FRONTEND_INTRO = f"""- **Frontend:** the components, services and routes of an Angular app. Which screen uses a backend operation: search the name of the operation in
  `api-calls.md`. What a component uses, and who uses it: `features/<folder>.md`; start with `summary.md`. The link from an API call to a controller
  action is `inferred` from the route. For scripts: `frontend.json` (format `{FRONTEND_FORMAT}`). Regenerate with `/speccen:arch-ontology-frontend`.
"""


def _frontend_section(units):
    lines = ["## Frontend", "", "| Frontend | Components | Services | Routes | API calls | With one controller action | Needs attention | Files |", "|---|---:|---:|---:|---:|---:|---:|---|"]
    for folder, doc in units:
        c, at = doc.get("counts", {}), f"frontend/{folder}"
        lines.append(f"| [`{_cell(doc.get('frontend', folder))}`]({at}/summary.md) | {c.get('components', 0)} | {c.get('services', 0)} | {c.get('routes', 0)} | {c.get('api_calls', 0)} "
                     f"| {c.get('matched_calls', 0)} | {c.get('needs_attention', 0)} | [summary]({at}/summary.md) · [API calls]({at}/api-calls.md) · [features]({at}/features/) · [frontend.json]({at}/frontend.json) · [view]({at}/view.html) |")
    return lines + [""]


MAP_INTRO = f"""- **System map:** the parts of the complete system and the relations between them, each with its evidence: a text in a file, or a document.
  Start with `system-map/system-map.md`. A person and an agent wrote it in `model.txt`; a relation of a document only is "documented, not
  found in the code". For scripts: `system-map.json` (format `{MAP_FORMAT}`). Build the pages again with `/speccen:arch-ontology-system-map`.
  To find which components use a table, directly or through a cache, search `system-map/lineage.md` for the name of the table.
"""


def _map_section(doc, lineage):
    c = doc.get("counts", {})
    return ["## System map", "", "| System | Parts | Relations | To confirm | Check again | Files |", "|---|---:|---:|---:|---:|---|",
            f"| {_cell(doc.get('system', ''))} | {c.get('nodes', 0)} | {c.get('relations', 0)} | {c.get('to_confirm', 0)} | {c.get('check_again', 0)} | [system map](system-map/system-map.md) · "
            "[system-map.json](system-map/system-map.json) · [system-map.jsonld](system-map/system-map.jsonld) · [view](system-map/system-map.html)"
            + (" · [lineage](system-map/lineage.md)" if lineage else "") + " |", ""]


def build_index(ontology_root):
    """The text of <ontology-root>/index.md: every layer it finds, in a fixed order."""
    root = pathlib.Path(ontology_root)
    lines = ["---", f"type: {_yaml_str('Index')}", f"kind: {_yaml_str('ontology')}",
             f"description: {_yaml_str('Entry point of the system ontology: its layers and what each holds')}", "---", ""]
    units = {layer: _units(root, layer, file, fmt) for layer, file, fmt in LAYERS}
    rules, frontends = units["rules"], units["frontend"]
    intro = INDEX_INTRO.replace("- **For scripts**", RULES_INTRO + "- **For scripts**") if rules else INDEX_INTRO
    if frontends:
        intro = intro.replace("- **For scripts**", FRONTEND_INTRO + "- **For scripts**", 1)
    meanings = units["data-meaning"]
    if meanings:
        intro = intro.replace("- **For scripts**", MEANING_INTRO + "- **For scripts**")
    maps = units["system-map"]
    if maps:
        intro = intro.replace("- **For scripts**", MAP_INTRO + "- **For scripts**")
    lines += ["# System ontology", "", intro]
    if maps:
        lines += _map_section(maps[0][1], (root / "system-map" / "lineage.md").is_file())
    lines += _data_store_section(units["data-stores"])
    if meanings:
        lines += _meaning_section(meanings)
    lines += _components_section(units["components"])
    domains = units["domain"]
    if domains:
        lines += _domain_section(domains)
    behaviours = units["behaviour"]
    if behaviours:
        lines += _behaviour_section(behaviours)
    if frontends:
        lines += _frontend_section(frontends)
    if rules:
        lines += _rules_section(rules)
    return "\n".join(lines).rstrip("\n") + "\n"


def _plural(n, word):
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def store_line(ontology_root):
    """The durable store's one System ontology line: the layers' unit counts, zero parts left out."""
    root = pathlib.Path(ontology_root)
    stores = len(list((root / "data-stores").glob("*/schema.json")))
    codebases = len(list((root / "components").glob("*/components.json")))
    domains = len(list((root / "domain").glob("*/domain.json")))
    behaviours = len(list((root / "behaviour").glob("*/behaviour.json")))
    rules = len(list((root / "rules").glob("*/rules.json")))
    meanings = len(mains(root, "data-meaning", "data-meaning.json"))
    frontends = len(mains(root, "frontend", "frontend.json"))
    maps = len(mains(root, "system-map", "system-map.json"))
    parts = [p for n, p in ((stores, _plural(stores, "data store")), (codebases, _plural(codebases, "codebase")),
                            (domains, _plural(domains, "domain inventory").replace("inventorys", "inventories")),
                            (behaviours, _plural(behaviours, "behaviour inventory").replace("inventorys", "inventories")),
                            (frontends, _plural(frontends, "frontend")), (rules, _plural(rules, "rules inventory").replace("inventorys", "inventories")),
                            (meanings, _plural(meanings, "data store") + " explained"), (maps, _plural(maps, "system map"))) if n]
    return "- [System ontology](./architecture/ontology/index.md) — " + (", ".join(parts) or "empty")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    root = pathlib.Path(argv[0])
    (root / "index.md").write_bytes(build_index(root).encode("utf-8"))
    print(store_line(root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
