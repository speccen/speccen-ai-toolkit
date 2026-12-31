#!/usr/bin/env python3
"""Links between the layers of the system ontology, shared by every layer's view and pages.

    anchor(key, element_id)                  -> the id of an element: "<key>=<element id>"
    href(path, key, element_id)              -> "<path>#<key>=<percent-encoded element id>"
    view_targets(onto, codebase, data_store) -> {layer: relative path of its view.html}, only views that exist
    store_tables(onto, data_store)           -> the "schema.table" names the data store's schema.json holds

Keys: c= component, o= operation, m= model, t= table (the JavaScript viewers' deep links), e= entity, r= rule,
d= difference between a comment and the code, n= node and l= relation of the system map, u= unit and p= page of a frontend.
Standard library only.
"""

import json
import pathlib
import urllib.parse

LAYERS = ("components", "data-store", "domain", "behaviour", "rules")


def anchor(key, element_id):
    """The id of an element, exact: a browser matches it against the percent-decoded fragment."""
    return f"{key}={element_id}"


def href(path, key, element_id):
    """A link to an element of the view at `path` (relative); an empty path links inside the same page."""
    return f"{path or ''}#{key}={urllib.parse.quote(str(element_id), safe='')}"


def view_targets(onto, codebase, data_store):
    """The views of the other layers that exist on disk, as paths relative to a layer folder
    (<onto>/<layer>/<name>/): a link is written only to a view that exists."""
    onto = pathlib.Path(onto)
    candidates = {"components": ("components", codebase), "domain": ("domain", codebase), "behaviour": ("behaviour", codebase),
                  "rules": ("rules", codebase)}
    if data_store:
        candidates["data-store"] = ("data-stores", data_store)
    out = {}
    for layer, (folder, name) in candidates.items():
        if name and (onto / folder / name / "view.html").is_file():
            out[layer] = f"../../{folder}/{name}/view.html"
    return out


def store_tables(onto, data_store):
    """The tables a link may point at: those of the data store's schema.json; none when it does not exist."""
    path = pathlib.Path(onto) / "data-stores" / str(data_store) / "schema.json"
    if not data_store or not path.is_file():
        return set()
    return {f"{t['schema']}.{t['name']}" for t in json.loads(path.read_text(encoding="utf-8")).get("tables", [])}
