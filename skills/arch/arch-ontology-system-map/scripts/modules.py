#!/usr/bin/env python3
"""The modules of each codebase for the system map: a module is a project (`.csproj`) that has a component. Used by build_map.py.

    build(code, stores) -> [{"codebase", "without_project", "modules", "relations"}]; `code` is lineage.Code, and `stores` table_store.Stores

The relations come from the components layer: the calls between components of two modules, and the data links to a database: then `target` is null,
and `data_store` has its name, or null when it is not known.
Each has its number and the first place in the code. The references are those of the project file. A codebase with fewer than FEWEST modules is not in the list. Standard library only.
"""

import pathlib
import re

FEWEST = 3


class _Projects:
    """The project of a file: the nearest `.csproj` in its folder or above it, not above the source folder."""

    def __init__(self, folder):
        self.folder, self.at, self.paths = folder, {}, {}

    def of(self, file):
        for parent in pathlib.PurePosixPath(file).parents:
            if parent not in self.at:
                self.at[parent] = min((self.folder / parent).glob("*.csproj"), default=None)
            if self.at[parent]:
                self.paths.setdefault(self.at[parent].stem, self.at[parent])
                return self.at[parent].stem
        return None

    def references(self, name):
        text = re.sub(r"<!--.*?-->", "", self.paths[name].read_text(encoding="utf-8-sig", errors="replace"), flags=re.S)
        named = {re.split(r"[\\/]", x)[-1].removesuffix(".csproj") for x in re.findall(r"<ProjectReference\s[^>]*?Include\s*=\s*[\"']([^\"']+)", text)}
        return sorted(n for n in named if n in self.paths and n != name)


def build(code, stores):
    out = []
    for name, doc in code.docs.items():
        if code.of[name] is None:
            continue
        projects = _Projects(code.root / code.of[name][0])
        module_of = {c["name"]: projects.of(c["file"]) for c in doc["components"]}
        modules = {m: [c for c, own in module_of.items() if own == m] for m in sorted({m for m in module_of.values() if m})}
        if len(modules) < FEWEST:
            continue
        calls, data = {}, {}
        for c in doc["calls"]:
            a, b = module_of.get(c["from_component"]), module_of.get(c["to_component"])
            if a and b and a != b:
                calls.setdefault((a, b), []).append((c["file"], c["line"]))
        for link in doc["data_links"]:
            if module_of.get(link["component"]) and link.get("table"):
                store, table = stores.find(name, link["schema"], link["table"])
                data.setdefault((module_of[link["component"]], store), []).append((table, link))
        relations = [{"source": a, "verb": "calls", "target": b, "count": len(at), "path": code.path(name, min(at)[0]), "line": min(at)[1]} for (a, b), at in calls.items()]
        for (a, store), links in data.items():
            verbs = {v for _, link in links for v in link.get("verbs") or ["uses"]}
            file, line = min((link["file"], link["line"]) for _, link in links)
            relations.append({"source": a, "verb": " and ".join(v for v in ("reads", "writes") if v in verbs) or "uses", "target": None, "data_store": store,
                              "count": len({table for table, _ in links}), "path": code.path(name, file), "line": line})
        if relations:
            out.append({"codebase": name, "without_project": sum(m is None for m in module_of.values()),
                        "modules": [{"name": m, "components": len(own), "references": projects.references(m)} for m, own in modules.items()],
                        "relations": sorted(relations, key=lambda r: (r["source"], r["target"] or "", r.get("data_store") or "", r["verb"]))})
    return out


def rows(names, pairs):
    """[[name]]: the caller above the module that it calls. In a circle of calls, the call that closes the circle does not count."""
    calls = {n: sorted(b for a, b in pairs if a == n and b in names) for n in names}
    callers = {n: sum(b == n for _, b in pairs) for n in names}
    order, state = [], {}
    for start in sorted(names, key=lambda n: (callers[n], n)):
        stack = [(start, iter(calls[start]))] if start not in state else []
        state.setdefault(start, "open")
        while stack:
            n, rest = stack[-1]
            b = next(rest, None)
            if b is None:
                state[n] = "done"
                order.append(n)
                stack.pop()
            elif b not in state:
                state[b] = "open"
                stack.append((b, iter(calls[b])))
            elif state[b] == "open":
                calls[n] = [x for x in calls[n] if x != b]
    depth = dict.fromkeys(names, 0)
    for n in reversed(order):
        for b in calls[n]:
            depth[b] = max(depth[b], depth[n] + 1)
    return [[n for n in names if depth[n] == d] for d in range(max(depth.values(), default=-1) + 1)]
