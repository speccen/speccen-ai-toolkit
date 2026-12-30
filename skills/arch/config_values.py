#!/usr/bin/env python3
"""Leave the configuration values of a codebase out of what a scan found, shared by the layers that are read from code.

    left_out(data, values, keep) -> the same data, with `configuration_value_left_out` in the place of each value
    places(model)                -> how many times that word is in a model
    note(count)                  -> the line for "Needs attention", or None when no value was left out
    found(text, values)          -> whether a text of an output has a value, in any of its forms
    private(text, values, file)  -> the lines of a person's file with an address or a value: what is wrong, without the value
    without_own_paths(text, names) -> the text of an output without the names in the links to the ontology's own files

`values` are the fragments that a command must not write (inspect_components.secret_fragments). A fragment is also found
in the form that code, a text of the DSL or JSON gives it, and with other white space. The check of each output by the
commands stays behind this: when a value is still there, nothing is written. Standard library only.
"""

import html
import importlib.util
import json
import pathlib
import re

_spec = importlib.util.spec_from_file_location("ontology_index_for_values", pathlib.Path(__file__).resolve().parent / "ontology_index.py")
INDEX = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(INDEX)
WORD = "configuration_value_left_out"
NOTE = "The code has a text that is also a configuration value"

# An address of an environment. The end of a host name is in lower case: `Shop.Access.Internal` is a namespace.
_ENDS = "com|org|eu|be|nl|de|fr|uk|local|lan|corp|intranet|cloud"
ADDRESSES = (("a URL", re.compile(r"\b[A-Za-z][A-Za-z0-9+.-]*://")),
             ("an IP address", re.compile(r"(?<![\w.])(?:\d{1,3}\.){3}\d{1,3}(?![\w.]*\w)")),
             ("a host name", re.compile(rf"(?<![\w./\\-])[\w-]+(?:\.[\w-]+)*\.(?:{_ENDS})(?![\w-]|\.\w)|(?<![\w./\\-])[\w-]+(?:\.[\w-]+)+\.(?:net|io|internal|dev|app)(?![\w-]|\.\w)")),
             ("a network folder", re.compile(r"(?<!\\)\\\\[\w.-]+\\")))
_VERSION = re.compile(r"\bversion\W{0,3}\d+(?:\.\d+)+", re.IGNORECASE)


def variants(values):
    """The fragments, also in the forms of code: a quote as `""` (a verbatim text), a brace as `{{` (a text with parts),
    and with the backslashes that a text of code and JSON around it have."""
    out = set(values)
    out |= {v.replace('"', '""') for v in out}
    out |= {v.replace("{", "{{").replace("}", "}}") for v in out}
    for _ in range(2):
        out |= {json.dumps(v, ensure_ascii=False)[1:-1] for v in out}
    return {v for v in out if v.strip()}


def left_out(data, values, keep=()):
    """A copy of data without the values, also in the keys of a dict. What is under a top-level key of `keep` stays."""
    shapes = sorted({r"\s+".join(re.escape(x) for x in v.split()) for v in variants(values)}, key=lambda x: (-len(x), x))
    if not shapes:
        return data
    pattern = re.compile("|".join(shapes))

    def clean(x):
        if isinstance(x, str):
            return pattern.sub(WORD, x)
        if isinstance(x, dict):
            return {clean(k): clean(v) for k, v in x.items()}
        if isinstance(x, (list, tuple, set, frozenset)):
            return type(x)(clean(v) for v in x)
        return x

    return {**clean({k: v for k, v in data.items() if k not in keep}), **{k: data[k] for k in keep if k in data}}


def found(text, values):
    text = " ".join(text.split())
    forms = {" ".join(v.split()) for v in variants(values)}
    return any(v in text for v in forms | {html.escape(v) for v in forms})


def private(text, values, file, leave=None):
    """[the line with what is wrong]; the value itself is not in it. `leave` is a pattern of a part that can have a value."""
    out = []
    for n, line in enumerate(re.split(r"\r\n|\n|\r", text), 1):
        bare = _VERSION.sub("", line)
        out += [f"{file}:{n}: this line has an address ({what}); name the setting, and not its value" for what, form in ADDRESSES if form.search(bare)][:1]
        if found(re.sub(leave, "", line) if leave else line, values):
            out.append(f"{file}:{n}: this line has a configuration value; name the setting, and not its value")
    return out


def without_own_paths(text, names):
    """A text for `found`: `../components/<name>/` becomes `../components/_/`, for each of these names of a codebase or a data
    store. Only a relative link of the ontology itself has this form; the same name in another place stays."""
    names = "|".join(re.escape(n) for n in sorted({n for n in names if n}, key=lambda n: (-len(n), n)))
    layers = "|".join(re.escape(folder) for folder, *_ in INDEX.LAYERS)
    return re.sub(rf"(?<=\.\./)({layers})/(?:{names})/", r"\1/_/", text) if names else text


def places(model):
    return json.dumps(model, ensure_ascii=False, default=str).count(WORD)


def note(count):
    if not count:
        return None
    where = "place" if count == 1 else "places"
    return f"{NOTE}. This layer has `{WORD}` in its place, in {count} {where}; the value itself is not written."
