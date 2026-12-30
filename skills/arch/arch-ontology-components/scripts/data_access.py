#!/usr/bin/env python3
"""Find which EF Core entities a class reads or writes, from the facts of scan_csharp.scan. Used by component_model.

    DataAccess(facts, registrations, entities)
      .of(type)          -> (links, notes): one link for each entity, and what the code does not show
      .covers(type, m)   -> whether a call on this type is data access on a context, so not a call between components
      .files(context)    -> the files of a context and of its base contexts, for HasDefaultSchema

An access is a DbSet of a context, or `Set<T>()` on it. The context can be a field, a constructor parameter, a variable
that the method makes, or a field of a base class; and its declared type can be an interface that a context implements.

    declared   the code names a concrete context, or the interface has a registration, and the code names the entity
    inferred   an interface without a registration, or an entity that goes through a type parameter of a helper

Each link has `verbs`: `writes` when a statement shows that it changes rows, `reads` when it shows only a query, else `uses`. A query
of whole entities before a SaveChanges in the same public method is `uses`: the method can change what it read.

Nothing is guessed: when several contexts are possible, or an entity is not known, there is a note and no link. Standard
library only.
"""

import re

OF_ONE_TYPE = re.compile(r"(?:[\w.]+\.)?(?:IQueryable|DbSet)\s*<\s*([\w.]+)\s*>")

WRITES = re.compile(r"(?:Add|AddRange|Update|UpdateRange|Remove|RemoveRange|ExecuteUpdate|ExecuteDelete)(?:Async)?|AddOrUpdate")
NOT_SHOWN = re.compile(r"(?:Attach|AttachRange|Entry|FromSql\w*|SqlQuery\w*)")
NOT_TRACKED = re.compile(r"AsNoTracking\w*|(?:Select|Any|All|Count|LongCount|Sum|Min|Max|Average)(?:Async)?")


def verb(call, saves):
    """What one access does with its table. `saves`: the public method also calls SaveChanges."""
    then = call.get("then", [])
    if any(WRITES.fullmatch(x) for x in then):
        return "writes"
    if not then and not call.get("query") or call.get("elsewhere") or any(NOT_SHOWN.fullmatch(x) for x in then):
        return "uses"
    return "reads" if not saves or any(NOT_TRACKED.fullmatch(x) for x in then) else "uses"


def _short(type_text):
    return (type_text or "").strip().rstrip("?").split("<", 1)[0].split(".")[-1]


def in_reach(caller, target):
    """Whether the code of a class can name another class: a private nested class only inside the class that holds it."""
    own = f"{caller['namespace']}.{caller['name']}" if caller["namespace"] else caller["name"]
    return not target["private"] or target["inside"][-1] in (own, *caller["inside"])


def fits(method, count):
    """Whether a method can have this number of arguments; None is a number that is not known."""
    low, high = method["arity"]
    return count is None or low <= count and (high is None or count <= high)


class DataAccess:
    def __init__(self, facts, registrations, entities):
        self.types, self.registrations, self.entities = facts["types"], registrations, entities
        self.lines, self.behind, self._files, self.of_context = {}, {}, {}, {}
        for full, c in facts["ef"]["context_types"].items():  # two contexts can share a short name: then both count
            self.of_context.setdefault(c["name"], []).append(self.types[full])
            line = self.lines.setdefault(c["name"], [c["name"]])
            line += [x for x in c["chain"] if x not in line]
            self._files.setdefault(c["name"], []).extend(c["files"])
            for i in c["interfaces"]:
                self.behind.setdefault(i, set()).add(c["name"])
        self.sets = {}
        for d in facts["ef"]["dbsets"]:
            self.sets.setdefault((d["context"], d["property"]), {}).setdefault(d["entity"], d)
        self.own_methods = {}
        for t in facts["types"].values():
            self.own_methods.setdefault(t["name"], set()).update(m["name"] for m in t["methods"])

    def files(self, context):
        return self._files.get(context, [])

    def covers(self, type_name, member):
        """True for a DbSet, Set<T>(), SaveChanges and the other members of EF Core. A method that the context class itself
        declares is a call when it goes through an interface, as before."""
        if type_name in self.lines:
            return True
        contexts = self.behind.get(type_name)
        return bool(contexts) and (member.startswith("SaveChanges") or not any(
            member in self.own_methods.get(x, ()) for c in contexts for x in self.lines[c]))

    def of(self, t):
        links, notes = {}, {}
        for at, m in self.public(t):
            self._read(t, m, links, notes, at)
        for g in t["getters"]:
            if not self._read(t, g, links, notes):
                self._through_a_helper(t, g, links)
        return links, list(notes.values())

    # ------------------------------------------------------------------------------------ one method or property

    def _read(self, t, m, links, notes, at=0):
        """Add the links and notes of a method; whether there was one."""
        open_types, any_ = {*t["generics"], *m.get("generics", ())}, False
        calls = list(self.calls(t, m, at))
        saves = any(c["member"].startswith("SaveChanges") for _, _, c, _, _ in calls)
        for owner, where, c, bind, via in calls:
            type_name = _short(bind.get(c["type"], c["type"]))
            if type_name not in self.lines and type_name not in self.behind:
                continue
            found = self._entity(t, type_name, c, bind, open_types | {*owner["generics"], *where.get("generics", ())})
            if not found:
                continue
            any_, loc = True, {"file": where["file"], "line": c["line"]}
            if "note" in found:
                notes.setdefault((m["name"], found["member"], type_name),
                                 {"from": f"{t['name']}.{m['name']}", "member": found["member"], "type": type_name, "reason": found["note"], **loc})
                continue
            if found.pop("bound"):
                found["access"] = "inferred"
                found["access_reason"] += f"; {found['entity']} is the type argument of {via['text'] if via else 'the base class'}"
                loc = via["at"] if via else loc
            self._add(links, m, {**found, **loc}, verb(c, saves))
        return any_

    def family(self, t):
        """A class and its base classes in the source, the nearest first, each with what its type parameters stand for."""
        return [(t, {}), *((self.types[a["type"]], a["generics"]) for a in t["ancestors"])]

    def public(self, t):
        """(place in `family`, method) for the public methods of a class: its own, then those that it only inherits."""
        out = []
        for k, (of, _) in enumerate(self.family(t)):
            above = [m for _, m in out]
            out += [(k, m) for m in sorted(of["methods"], key=lambda m: (m["file"], m["line"]))
                    if m["public"] and (not k or not any(x["name"] == m["name"] and len(x["params"]) == len(m["params"]) for x in above))]
        return out

    def runs(self, t, at, name, count, base=False):
        """(place in `family`, method) for a call of an own method, on an object of the class `t`, in the text of the class at the
        place `at`: the overloads that fit in the nearest class that has one, each replaced by its last override. Without a
        certain number of arguments, or when none fits, all overloads."""
        line = self.family(t)
        named = [(k, [m for m in line[k][0]["methods"] if m["name"] == name]) for k in range(at + base, len(line))]
        named = [(k, ms) for k, ms in named if ms]
        k, found = next(((k, fit) for k, ms in named if (fit := [m for m in ms if fits(m, count)])), named[0] if named else (0, []))
        out = []
        for m in found:
            types, last = [p["type"] for p in m["params"]], [(k, m)]
            for nearer in range(0 if not base else k, k):
                same = [x for x in line[nearer][0]["methods"] if x["name"] == name and x["override"] and len(x["params"]) == len(types)]
                if same:
                    last = [(nearer, x) for x in [y for y in same if [p["type"] for p in y["params"]] == types] or same]
                    break
            out += [x for x in last if x not in out]
        return out

    def calls(self, t, m, at=0):
        """(class, method, call, what the type parameters stand for, the call that gave them) for the calls of a method, with those
        of the methods of the class and of its base classes that it runs. `at` is the place of the method in `family`."""
        line = self.family(t)
        todo, seen = [(at, m, line[at][1], None)], {(id(m), ()), (id(m), tuple(m.get("generics", ())))}
        while todo:
            k, where, bind, via = todo.pop()
            for c in where["calls"]:
                if c["receiver"] is not None:
                    yield line[k][0], where, c, bind, via
                    continue
                args = tuple(bind.get(g, g) for g in c["generics"])
                here = {"text": f"{c['member']}<{', '.join(args)}>()", "at": {"file": where["file"], "line": c["line"]}} if args else None
                for of, helper in self.runs(t, k, c["member"], c["count"], c.get("base", False)):
                    for g in c["gives"]:  # a component that an own method gets, and calls
                        for member in self.on_argument(t, of, helper, g):
                            yield line[k][0], where, {"receiver": c["member"], "member": member, "line": c["line"], "invocation": True, "generics": [], "type": g["type"],
                                                      "given_to": f"{t['name']}.{c['member']}"}, bind, via
                    if (id(helper), args) in seen:
                        continue
                    seen.add((id(helper), args))
                    given = dict(zip(helper["generics"], args)) if len(args) == len(helper["generics"]) else {}
                    todo.append((of, helper, {**line[of][1], **given}, via or here))

    def on_argument(self, t, at, m, argument, seen=()):
        """The members that a method calls on one of its arguments, also when it gives it to another own method."""
        ps = [p for p in m["params"] if p.get("modifier") != "this"]
        p = next((p for p in ps if p["name"] == argument["param"]), None) if argument["param"] else ps[argument["at"]] if argument["at"] < len(ps) else None
        if not p or (id(m), p["name"]) in seen:
            return []
        out = list(m.get("on_parameters", {}).get(p["name"], []))
        for c in m["calls"]:
            for x in c.get("passes", ()) if c["receiver"] is None else ():
                if x["name"] == p["name"]:
                    for of, helper in self.runs(t, at, c["member"], c["count"], c.get("base", False)):
                        out += self.on_argument(t, of, helper, x, (*seen, (id(m), p["name"])))
        return list(dict.fromkeys(out))

    def _entity(self, t, type_name, c, bind, open_types):
        """The entity, context and provenance of one call on a context; a note when the code does not show them; else None."""
        if c["member"] == "Set" and len(c["generics"]) == 1:
            arg = c["generics"][0]
            entity, member = _short(bind.get(arg, arg)), f"Set<{_short(bind.get(arg, arg))}>"
            if entity in open_types:
                return None
            if entity not in self.entities:
                return {"note": f"{entity} is not a known entity: no DbSet and no mapping", "member": member}
            context, prov, reason = self._context(t, type_name, lambda x: any(k[0] == x and entity in v for k, v in self.sets.items()), True)
            return {"note": reason, "member": member} if context is None else {"entity": entity, "context": context, "bound": arg in bind, "access": prov, "access_reason": reason}
        possible = [type_name] if type_name in self.lines else self.behind[type_name]
        if not any((x, c["member"]) in self.sets for p in possible for x in self.lines[p]):
            return None
        context, prov, reason = self._context(t, type_name, lambda x: (x, c["member"]) in self.sets, False)
        if context is None:
            return {"note": reason, "member": c["member"]}
        found = next((self.sets[x, c["member"]] for x in self.lines[context] if (x, c["member"]) in self.sets), {})
        if len(found) != 1:
            return {"note": f"{context}.{c['member']} has {len(found)} possible entities", "member": c["member"]}
        return {"entity": next(iter(found)), "context": context, "bound": False, "access": prov, "access_reason": reason}

    def _context(self, t, type_name, declares, any_common):
        """(context, provenance, reason) for the declared type of the object, or (None, None, reason)."""
        if type_name in self.lines:
            return type_name, "declared", f"concrete context {type_name}"
        reg = self.registrations.get(type_name)
        if reg and reg["implementation"] in self.lines:
            return reg["implementation"], "declared", f"{type_name} is registered at {reg['file']}:{reg['line']}"
        contexts = sorted(self.behind[type_name])
        if len(contexts) == 1:
            hidden = self.of_context[contexts[0]]
            if not any(in_reach(t, x) for x in hidden):
                return None, None, f"the only context that implements {type_name} is private in {_short(hidden[0]['inside'][-1])}"
            return contexts[0], "inferred", f"only context that implements {type_name} (not registered)"
        common = [x for x in self.lines[contexts[0]] if all(x in self.lines[c] for c in contexts)]
        hit = next((x for x in common if declares(x)), common[0] if common and any_common else None)
        if hit:
            return hit, "inferred", f"common context of the {len(contexts)} contexts that implement {type_name} (not registered)"
        return None, None, f"{len(contexts)} contexts implement {type_name}, none registered, and they have no common base context with this data"

    def _through_a_helper(self, t, g, links):
        """A property of the type IQueryable<T> or DbSet<T> that calls a generic helper of the class for the same T."""
        of = OF_ONE_TYPE.fullmatch(g["returns"])
        entity = _short(of[1]) if of else None
        for c in g["calls"] if entity in self.entities and entity not in t["generics"] else ():
            if c["receiver"] is None and [_short(x) for x in c["generics"]] == [entity] and self.runs(t, 0, c["member"], None):
                self._add(links, g, {"entity": entity, "context": None, "access": "inferred", "file": g["file"], "line": c["line"],
                                     "access_reason": f"the property has the type {g['returns']} and calls {c['member']}<{entity}>(), which does not show a context"})
                return

    @staticmethod
    def _add(links, m, found, does="uses"):
        """One link for each entity: the first access, or the first declared one."""
        link = links.get(found["entity"])
        methods, verbs = (link["methods"], link["verbs"]) if link else ([], set())
        verbs.add(does)
        if not link or link["access"] == "inferred" and found["access"] == "declared":
            links[found["entity"]] = {**found, "methods": methods, "verbs": verbs}
        if m["name"] not in methods:
            methods.append(m["name"])
