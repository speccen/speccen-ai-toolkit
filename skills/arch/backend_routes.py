#!/usr/bin/env python3
"""The routes of the controller actions of all codebases, for the frontend layer. The components layer says which controllers there are; this
file reads their public methods, the route attributes and the general patterns (`MapHttpRoute`, `MapControllerRoute`, `MapRoute`) from the C# source as text.

    read(root, onto) -> {"routes": [{"codebase", "operation", "file", "line", "route", "verbs", "from": attribute or pattern}], "not_read": [codebase]}
    digest(found)    -> one hash; the status check compares it (ontology_sources.py)
    match(found, method, address) -> [route], more than one when the code does not say which one it is

Not read: minimal APIs (`app.MapGet`), a route that is made while the program runs, and OData. Standard library only.
"""

import functools
import hashlib
import importlib.util
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SCAN = _load(HERE / "arch-ontology-components" / "scripts" / "scan_csharp.py", "scan_csharp_for_routes")
VERBS = ("get", "post", "put", "delete", "patch", "head", "options")
_TEXT = re.compile(r'@?"((?:[^"\\]|\\.)*)"')
_MAPS = re.compile(r"\b(?:MapHttpRoute|MapControllerRoute|MapRoute|MapDefaultControllerRoute)\s*\(")
UNKNOWN = "{…}"
# a public method; a constructor has no type before its name, and a property no `(` after it
_ACTION = re.compile(r"\bpublic\s+(?!static\b|class\b|record\b|delegate\b)[\w.<>\[\],?\s]*?[\w>\]?]\s+(\w+)\s*(?:<[^>()]*>)?\s*\(")


def _json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def _attributes(code, struct, at):
    """[(name, its text between the brackets)] of the attributes directly before the declaration at `at`."""
    start = max(struct.rfind(c, 0, at) for c in ";{}") + 1
    out = []
    for m in SCAN.ATTRIBUTE_BLOCK.finditer(struct, start, at):
        inner, text = struct[m.start(1):m.end(1)], code[m.start(1):m.end(1)]
        cuts, depth = [0], 0
        for i, c in enumerate(inner):
            depth += (c in "([{") - (c in ")]}")
            if c == "," and not depth:
                cuts.append(i + 1)
        for a, b in zip(cuts, [*(c - 1 for c in cuts[1:]), len(inner)]):
            name = re.match(r"\s*(?:\w+\.)*(\w+)", inner[a:b])
            if name:
                out.append((re.sub(r"Attribute$", "", name[1]), text[a:b]))
    return out


def _first_text(text):
    """The first text of an attribute; `nameof(X)` and texts with a `+` between them are one text."""
    text = re.sub(r"\bnameof\s*\(\s*(?:\w+\s*\.\s*)*(\w+)\s*\)", r'"\1"', text)
    m = re.search(_TEXT.pattern + r"(?:\s*\+\s*" + _TEXT.pattern.replace("(", "(?:", 1) + ")*", text)
    return "".join(_TEXT.findall(m[0])) if m else None


def _join(*parts):
    return "/".join(p.strip("/") for p in parts if p and p.strip("/"))


def _patterns(files):
    """[(template, the names that can be left out)] of the general routes."""
    out = []
    for path in files:
        raw = path.read_bytes().decode("utf-8-sig", "replace")
        if not _MAPS.search(raw):
            continue
        code, struct = SCAN.mask(raw)
        for m in _MAPS.finditer(struct):
            if "MapDefaultControllerRoute" in m[0]:
                out.append(("{controller=Home}/{action=Index}/{id?}", ()))
                continue
            depth, end = 1, m.end()
            while end < len(struct) and depth:
                depth += (struct[end] in "([{") - (struct[end] in ")]}")
                end += 1
            args = code[m.end():end - 1]
            named = re.search(r'\b(?:routeTemplate|pattern|url|template)\s*:\s*@?"([^"]*)"', args)
            texts = _TEXT.findall(args)
            template = named[1] if named else texts[1] if len(texts) > 1 else None
            if template is not None and "{controller" in template:
                out.append((template, tuple(re.findall(r"\b(\w+)\s*=\s*(?:RouteParameter|UrlParameter)\.Optional", args)) + tuple(re.findall(r'\b(action)\s*=\s*"', args))))
    return list(dict.fromkeys(out))


def _verbs(attributes):
    out = set()
    for name, text in attributes:
        m = re.fullmatch(r"Http(\w+)", name)
        if m and m[1].lower() in VERBS:
            out.add(m[1].lower())
        elif name == "AcceptVerbs":
            out |= {x.lower() for x in _TEXT.findall(text)}
    return sorted(out)


class _Controller:
    def __init__(self, name):
        self.name, self.attributes, self.bases, self.files, self.actions = name, [], [], [], []


def _controllers(doc, source):
    """The controllers of a codebase that the components layer knows, with the attributes of the class and of each action."""
    out, texts = [], {}
    for c in doc.get("components", []):
        cls = c.get("full_name", c["name"]).split(".")[-1].split("<")[0]
        if not cls.endswith("Controller"):
            continue
        one = _Controller(cls)
        for file in dict.fromkeys([c["file"], *(o.get("file") or c["file"] for o in c.get("operations", []))]):
            if file not in texts:
                path = source / file
                texts[file] = SCAN.mask(path.read_bytes().decode("utf-8-sig", "replace")) if path.is_file() else ("", "")
            code, struct = texts[file]
            spaces = list(re.finditer(r"\bnamespace\s+([\w.]+)", struct))
            for m in re.finditer(rf"\bclass\s+{re.escape(cls)}\b(?:\s*<[^>]*>)?([^{{;]*)\{{", struct):
                space = next((n[1] for n in reversed(spaces) if n.start() < m.start()), "")
                if space and not c.get("full_name", "").startswith(space):
                    continue
                one.attributes += _attributes(code, struct, m.start())
                one.bases += [x.split(".")[-1] for x in re.findall(r"[A-Za-z_][\w.]*", m[1].partition("where")[0])]
                end, at, depth = SCAN.match_brace(struct, m.end() - 1), m.end(), 0
                for x in _ACTION.finditer(struct, m.end(), end):
                    depth += struct.count("{", at, x.start()) - struct.count("}", at, x.start())
                    at = x.start()
                    if not depth and x[1] != cls:
                        one.actions.append((x[1], file, struct.count("\n", 0, x.start(1)) + 1, _attributes(code, struct, x.start()), f"{c['name']}.{x[1]}"))
        out.append(one)
    return out


def _class_routes(one, every, seen=()):
    """(prefixes, routes) of the class, or of its base class when it has none itself."""
    prefixes = [t for n, x in one.attributes if n == "RoutePrefix" for t in [_first_text(x)] if t is not None]
    routes = [t for n, x in one.attributes if n == "Route" for t in [_first_text(x)] if t is not None]
    if not prefixes and not routes:
        for base in (every[b] for b in one.bases if b in every and b not in (*seen, one.name)):
            return _class_routes(base, every, (*seen, one.name))
    return prefixes, routes


def _expand(one, every, patterns):
    short = one.name[:-len("Controller")]
    prefixes, routes = _class_routes(one, every)
    for name, file, line, attributes, operation in one.actions:
        if any(n == "NonAction" for n, _ in attributes):
            continue
        action = next((t for n, x in attributes if n == "ActionName" for t in [_first_text(x)] if t), name)
        fill = lambda t: re.sub(r"[\[{]action[\]}]", action, re.sub(r"[\[{]controller[\]}]", short, t, flags=re.IGNORECASE), flags=re.IGNORECASE)
        verbs = _verbs(attributes)
        own = [(t, _verbs([(n, x)])) for n, x in attributes if n == "Route" or re.fullmatch(r"Http\w+", n) for t in [_first_text(x)] if t is not None]
        fact = {"operation": operation, "file": file, "line": line}
        if own:
            for t, verb in own:
                bases = [""] if t.startswith(("/", "~/")) else (prefixes or routes or [""])
                for base in bases:
                    yield {**fact, "route": fill(_join(base, t.lstrip("~"))), "verbs": verb or verbs, "from": "attribute"}
        elif routes:
            for t in routes:
                yield {**fact, "route": fill(t.lstrip("~/") if t.startswith("~") else _join(prefixes[0] if prefixes else "", t)), "verbs": verbs, "from": "attribute"}
        else:
            for template, optional in patterns:
                t = re.sub(r"\{controller(=[^}]*)?\}", short, template)
                t = re.sub(r"\{(\w+)(=[^}]*)?\}", lambda m: "{" + m[1] + "?}" if m[1] in optional or m[2] else m[0], t)
                if "{action" in t:
                    yield {**fact, "route": re.sub(r"\{action\??\}", action, t), "verbs": verbs, "from": "pattern"}
                verb = verbs or [v for v in VERBS if name.lower().startswith(v)]
                if "{action}" not in t and verb:  # the kind of request chooses the action
                    yield {**fact, "route": re.sub(r"\{action\?\}/?", "", t).rstrip("/"), "verbs": verb, "from": "pattern"}


def read(root, onto):
    root, onto, out, not_read = pathlib.Path(root), pathlib.Path(onto), [], []
    for path in sorted((onto / "components").glob("*/components.json")):
        doc, name = _json(path), path.parent.name
        kept = _json(path.parent / "sources.json")
        at = kept.get("source_root")
        if not at or not (root / at).is_dir():
            not_read.append(name)
            continue
        source = root / at
        every = _controllers(doc, source)
        if not every:
            continue
        names = [p for p in kept.get("files", {}) if p.endswith(".cs") and not p.startswith("sha256:")]
        likely = [p for p in names if re.search(r"(Program|Startup\w*|\w*Route\w*|\w*Config\w*|\w*Global\w*|\w*Extensions?|\w*WebApi\w*)(\.asax)?\.cs$|(^|/)App_Start/", p)]
        patterns = _patterns([source / p for p in likely if (source / p).is_file()]) or _patterns([source / p for p in names if (source / p).is_file()])
        by_name = {c.name: c for c in every}
        for one in every:
            for r in _expand(one, by_name, patterns):
                out.append({"codebase": name, **r, "file": r["file"] if at == "." else f"{at}/{r['file']}"})
    unique = {json.dumps(r, sort_keys=True): r for r in out}
    return {"routes": [unique[k] for k in sorted(unique)], "not_read": not_read}


def digest(found):
    return hashlib.sha256(json.dumps(found, sort_keys=True).encode("utf-8")).hexdigest()


# --- the match ---

@functools.lru_cache(maxsize=None)
def _route_parts(route):
    """[(literal in lower case, or None for a parameter, whether it can be left out)]"""
    clean = re.sub(r"\{[^{}]*\}", lambda m: "{?}" if m[0].endswith("?}") or "=" in m[0] or m[0].startswith("{*") else "{}", route)
    return [(None if "{" in p else p.lower(), p == "{?}") for p in clean.split("/") if p]


def _fits(route, address):
    """How many literal parts are the same; None when the route is another one."""
    if len(address) > len(route):
        return None
    if any(not optional for _, optional in route[len(address):]):
        return None
    same = 0
    for (literal, _), have in zip(route, address):
        if literal is None:
            continue
        if have is None:
            return None  # a part that is only known at run time says nothing about a fixed name
        if have != literal:
            return None
        same += 1
    return same


def match(found, method, address):
    """The routes that an address of the frontend can have. A first part that is not known is the address of the server; it can also have the start
    of the route, and then a route with this end counts when no route fits completely."""
    text = re.sub(r"^[A-Za-z][\w+.-]*://[^/]*", "", address.partition("?")[0])
    open_ = text.startswith(UNKNOWN)
    if open_:
        text = text[len(UNKNOWN):]
    parts = [None if "{" in p else p.lower() for p in text.split("/") if p]
    if not any(parts):
        return []
    hits = []
    for r in found["routes"]:
        if method and r["verbs"] and method.lower() not in r["verbs"]:
            continue
        route = _route_parts(r["route"])
        same = _fits(route, parts)
        if same:
            hits.append(((1, same, r["from"] == "attribute"), r))
        elif open_:
            for skip in range(1, len(route)):
                same = _fits(route[skip:], parts)
                if same:
                    hits.append(((0, same, r["from"] == "attribute"), r))
                    break
    best = max((s for s, _ in hits), default=None)
    out = {}
    for s, r in hits:
        if s == best:
            out.setdefault((r["codebase"], r["operation"]), r)
    return [out[k] for k in sorted(out)]
