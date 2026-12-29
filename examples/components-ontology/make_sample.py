#!/usr/bin/env python3
"""Build the sample system ontology in this folder: an invented .NET / EF Core codebase over the
invented harbour_events database.

    python -I examples/components-ontology/make_sample.py

The codebase in ./src/ does not exist anywhere else; it is laid out by Löwy's IDesign Method
(Clients, Managers, Engines, ResourceAccess, Utilities) and uses EF Core over the tables of the
data-store sample (../data-store-ontology/). This script writes, into ./ontology/ — the same files a
real run writes into .speccen/architecture/ontology/:

  data-stores/harbour_events/   with the data-store sample's own builder, so the table links work
  components/harbour_events/    with arch-ontology-components' own code, default taxonomy
  index.md                      both layers

Rerun it after a change to either skill's page writers or viewers, or to ./src/;
tests/arch-ontology checks that the committed output is current.
"""

import importlib.util
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SCRIPTS = ROOT / "skills" / "arch" / "arch-ontology-components" / "scripts"
CODEBASE = "harbour_events"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build(out):
    """Write the sample ontology under `out` and return the codebase's folder."""
    out = pathlib.Path(out)
    store = load(ROOT / "examples" / "data-store-ontology" / "make_sample.py", "data_store_sample")
    scan = load(SCRIPTS / "scan_csharp.py", "scan_csharp")
    model_mod = load(SCRIPTS / "component_model.py", "component_model")
    inspect = load(SCRIPTS / "inspect_components.py", "inspect_components")
    store_folder = store.build(out)
    schema = json.loads((store_folder / "schema.json").read_text(encoding="utf-8"))
    facts = scan.scan(HERE / "src")
    taxonomy = model_mod.load_taxonomy(inspect.DEFAULT_TAXONOMY)
    model = model_mod.build(facts, taxonomy, CODEBASE, schema=schema, data_store=store_folder.name)
    secrets = set(facts["config"]["values"])
    inspect.write_layer(out, model, secrets, sources=inspect.sources_of(out, CODEBASE, ROOT, HERE / "src", secrets, store=store_folder.name))
    return out / "components" / CODEBASE


if __name__ == "__main__":
    target = HERE / "ontology"
    if target.exists():
        shutil.rmtree(target)
    print(build(target) / "view.html")
