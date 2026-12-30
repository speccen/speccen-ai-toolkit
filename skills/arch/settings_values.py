#!/usr/bin/env python3
"""The configuration values that no page of a layer can have, for the layers that an agent writes (rules, system map).

    secrets(root, text) -> the values of each appsettings*.json below `root`, without the values that are public names of the code

The code is read only when a value looks like one of its names. config_values.found(text, secrets) then says if a text has one.
Standard library only.
"""

import importlib.util
import json
import os
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


VALUES = _load(HERE / "config_values.py", "config_values_for_settings_values")
COMPONENTS = _load(HERE / "arch-ontology-components" / "scripts" / "inspect_components.py", "inspect_components_for_settings_values")
SCAN = _load(HERE / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_settings_values")


def _walk(root):
    for folder, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in SCAN.SKIP)
        yield pathlib.Path(folder), files


def _settings_values(root):
    out = {"keys": [], "values": []}
    for folder, files in _walk(root):
        for name in files:
            if re.fullmatch(r"appsettings.*\.json", name, re.IGNORECASE):
                try:
                    SCAN._config(json.loads((folder / name).read_text(encoding="utf-8-sig")), "", out)
                except (OSError, ValueError):
                    continue
    return set(out["values"])


def _code_names(root):
    """The folders and the declared namespaces: public facts of the code."""
    root, out = root.resolve(), {root.resolve().name}
    for folder, files in _walk(root):
        out |= set(folder.relative_to(root).parts)
        for name in files:
            if name.endswith(".cs"):
                out |= set(re.findall(r"^\s*namespace\s+([\w.]+)", (folder / name).read_text(encoding="utf-8-sig", errors="replace"), re.MULTILINE))
    return out


def secrets(root, text):
    """The values that no output can have. The code is read only when a value looks like one of its names."""
    values = _settings_values(root)
    secrets = COMPONENTS.secret_fragments(values)
    return COMPONENTS.secret_fragments(values, _code_names(root)) if VALUES.found(text, secrets) else secrets
