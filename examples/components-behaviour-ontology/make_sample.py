#!/usr/bin/env python3
"""Build the sample system ontology with all five layers for the invented harbour_events system.

    python -I examples/components-behaviour-ontology/make_sample.py

It reads the invented codebase of the components sample (../components-ontology/src/) and the invented
harbour_events database of the data-store sample, and writes into ./ontology/ — the same files real runs
write into .speccen/architecture/ontology/:

  data-stores/, components/, domain/   with the domain sample's builder (which uses the other samples' builders)
  behaviour/harbour_events/            with arch-ontology-components-behaviour's own code: the integration rules
                                       and one page per operation, with the agent's STE statements from
                                       ./proposals.json (copied there, as a real run keeps it)
  rules/harbour_events/                with arch-ontology-rules-reading's own code, from ./rules.txt (copied there): the rules
                                       in plain English, and the places where a comment and the code disagree
  domain/, behaviour/                  written again at the end, so they link to the views that came after them
  index.md                             all five layers

Rerun it after a change to any of the five skills' page writers or views, to the rule model, or to
../components-ontology/src/; tests/arch-ontology checks that the committed output is current.
"""

import hashlib
import importlib.util
import json
import pathlib
import shutil

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
SCRIPTS = ROOT / "skills" / "arch" / "arch-ontology-components-behaviour" / "scripts"
SOURCE = ROOT / "examples" / "components-ontology" / "src"
CODEBASE = "harbour_events"


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build(out):
    """Write the five-layer sample ontology under `out` and return the behaviour folder."""
    out = pathlib.Path(out)
    domain = load(ROOT / "examples" / "components-domain-ontology" / "make_sample.py", "domain_sample")
    scan = load(SCRIPTS / "scan_behaviour.py", "scan_behaviour_sample")
    model_mod = load(SCRIPTS / "behaviour_model.py", "behaviour_model_sample")
    inspect = load(SCRIPTS / "inspect_behaviour.py", "inspect_behaviour_sample")
    dom_folder = domain.build(out)
    comp_raw = (out / "components" / CODEBASE / "components.json").read_bytes()
    dom_raw = (dom_folder / "domain.json").read_bytes()
    comp = json.loads(comp_raw.decode("utf-8"))
    schema = json.loads((out / "data-stores" / comp["data_store"] / "schema.json").read_text(encoding="utf-8"))
    facts = scan.scan(SOURCE)
    proposals = json.loads((HERE / "proposals.json").read_text(encoding="utf-8"))
    model = model_mod.build(facts, comp, domain=json.loads(dom_raw.decode("utf-8")), schema=schema, proposals=proposals,
                            components_sha256=hashlib.sha256(comp_raw).hexdigest(), domain_sha256=hashlib.sha256(dom_raw).hexdigest())
    model["codebase"] = CODEBASE
    (out / "behaviour" / CODEBASE).mkdir(parents=True)
    shutil.copy(HERE / "proposals.json", out / "behaviour" / CODEBASE / "proposals.json")
    secrets = set(facts["config"]["values"])
    sources = inspect.sources_of(out, CODEBASE, ROOT, SOURCE, secrets, store=comp["data_store"])
    inspect.write_layer(out, model, secrets, sources=sources)
    rules = load(ROOT / "skills" / "arch" / "arch-ontology-rules-reading" / "scripts" / "build_rules.py", "build_rules_sample")
    (out / "rules" / CODEBASE).mkdir(parents=True)
    shutil.copy(HERE / "rules.txt", out / "rules" / CODEBASE / "rules.txt")
    rules.write_layer(out, CODEBASE, ROOT, settings=SOURCE)
    # both layers again, now that the later views exist: the domain operations link to the behaviour view, and both name the rules view
    inspect.write_layer(out, model, secrets, sources=sources)
    inspect_domain = load(ROOT / "skills" / "arch" / "arch-ontology-components-domain" / "scripts" / "inspect_domain.py", "inspect_domain_sample")
    inspect_domain.write_layer(out, json.loads(dom_raw.decode("utf-8")), secrets, sources=inspect_domain.sources_of(out, CODEBASE, ROOT, SOURCE, secrets, store=comp["data_store"]))
    return out / "behaviour" / CODEBASE


if __name__ == "__main__":
    target = HERE / "ontology"
    if target.exists():
        shutil.rmtree(target)
    print(build(target) / "summary.md")
