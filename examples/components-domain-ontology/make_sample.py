#!/usr/bin/env python3
"""Build the sample system ontology with all three layers for the invented harbour_events system.

    python -I examples/components-domain-ontology/make_sample.py

It reads the invented codebase of the components sample (../components-ontology/src/) and the invented
harbour_events database of the data-store sample, and writes into ./ontology/ — the same files real runs
write into .speccen/architecture/ontology/:

  data-stores/harbour_events/   with the data-store sample's own builder
  components/harbour_events/    with the components sample's builder (arch-ontology-components' code)
  domain/harbour_events/        with arch-ontology-components-domain's own code: the state rules, with the
                                agent's STE statements from ./proposals.json (copied there, as a real run keeps it)
  index.md                      all three layers

Rerun it after a change to any of the three skills' page writers or views, to the rule model, or to
../components-ontology/src/; tests/arch-ontology checks that the committed output is current.
"""

import hashlib
import importlib.util
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SCRIPTS = ROOT / "skills" / "arch" / "arch-ontology-components-domain" / "scripts"
SOURCE = ROOT / "examples" / "components-ontology" / "src"
CODEBASE = "harbour_events"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build(out):
    """Write the three-layer sample ontology under `out` and return the domain folder."""
    out = pathlib.Path(out)
    components = load(ROOT / "examples" / "components-ontology" / "make_sample.py", "components_sample")
    scan = load(SCRIPTS / "scan_domain.py", "scan_domain_sample")
    model_mod = load(SCRIPTS / "domain_model.py", "domain_model_sample")
    inspect = load(SCRIPTS / "inspect_domain.py", "inspect_domain_sample")
    comp_folder = components.build(out)
    raw = (comp_folder / "components.json").read_bytes()
    comp = json.loads(raw.decode("utf-8"))
    schema = json.loads((out / "data-stores" / comp["data_store"] / "schema.json").read_text(encoding="utf-8"))
    facts = scan.scan(SOURCE)
    proposals = json.loads((HERE / "proposals.json").read_text(encoding="utf-8"))
    model = model_mod.build(facts, comp, schema=schema, proposals=proposals, components_sha256=hashlib.sha256(raw).hexdigest())
    model["codebase"] = CODEBASE
    (out / "domain" / CODEBASE).mkdir(parents=True)
    shutil.copy(HERE / "proposals.json", out / "domain" / CODEBASE / "proposals.json")
    secrets = set(facts["config"]["values"])
    inspect.write_layer(out, model, secrets, sources=inspect.sources_of(out, CODEBASE, ROOT, SOURCE, secrets, store=comp["data_store"]))
    return out / "domain" / CODEBASE


if __name__ == "__main__":
    target = HERE / "ontology"
    if target.exists():
        shutil.rmtree(target)
    print(build(target) / "summary.md")
