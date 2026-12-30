#!/usr/bin/env python3
"""Which database has a table: one answer for each script that shows the tables of a codebase (lineage.py and modules.py of the system map).

settings.json has one data store for each codebase, but a codebase can use more than one database. So `find` looks in the data store of the
codebase first. When the table is not there and exactly one other data store has it, it is that one. In each other case the data store is
not known, and `why` says it: this module never guesses. It compares names as the components layer does: exactly, and then without a difference between
capitals and small letters. Standard library only.
"""

import importlib.util
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


MODEL = _load(HERE / "arch-ontology-components" / "scripts" / "component_model.py", "component_model_for_table_store")


def name_of(schema, table):
    return f"{schema}.{table}" if schema else str(table)


class Stores:
    def __init__(self, onto, codebases):
        """`codebases` is {name: its components.json}."""
        self.docs = {p.parent.name: json.loads(p.read_text(encoding="utf-8")) for p in sorted((pathlib.Path(onto) / "data-stores").glob("*/schema.json"))}
        self.own = {name: d.get("data_store") for name, d in codebases.items()}
        self._found = {}

    def tables(self, store):
        """The tables of a data store; none when its file is not there."""
        return [name_of(t["schema"], t["name"]) for t in self.docs.get(store, {}).get("tables", [])]

    def find(self, codebase, schema, table):
        """(the data store or None, the name of the table as the data store writes it)"""
        return self._look(codebase, schema, table)[0]

    def why(self, codebase, schema, table):
        """Why the data store is not known, or None. The text is for the codebase when its data store is not there, and else for the table."""
        return self._look(codebase, schema, table)[1]

    def _look(self, codebase, schema, table):
        key = (codebase, schema, table)
        if key not in self._found:
            self._found[key] = self._search(*key)
        return self._found[key]

    def _search(self, codebase, schema, table):
        own, name = self.own.get(codebase), name_of(schema, table)
        if not self.docs or own and own not in self.docs:
            return (None, name), f"the data store of the codebase {codebase} is not in the ontology, so the data store of its tables is not known"
        hits = {store: hit for store, doc in self.docs.items() if (hit := MODEL._table_match(doc, schema, table)[1])}
        if own in hits:
            return (own, name_of(*hits[own])), None
        if len(hits) == 1:
            store, hit = next(iter(hits.items()))
            return (store, name_of(*hit)), None
        return (None, name), f"the table `{name}` of the codebase {codebase} is " + (f"not in its own data store, but in {' and in '.join(sorted(hits))}, so its data store is not known" if hits else "in no data store")
