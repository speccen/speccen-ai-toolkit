#!/usr/bin/env python3
"""The domain layer of the system ontology: state rules built from scan facts, components.json and
schema.json, in the shared rule model (skills/arch/rule_model.py).

    build(facts, components, schema=None, certified=None, proposals=None, components_sha256=None)
    render(model) -> domain.json text            pages(model) -> {relative path: markdown}

Standard library only. Facts only: every rule keeps its enforcement points with file:line (code) or
table and constraint (database), and a provenance; statements come from the agent's proposals.json
and stay `inferred` until the person certifies the rule.
"""

import importlib.util
import html
import json
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
FORMAT = "speccen.ontology.domain/1"
STATE_SUFFIXES = ("Status", "State", "Stage")
STATE_FLAGS = ("IsDeleted", "IsArchived", "IsActive", "IsCancelled", "Deleted")
CONCURRENCY_ATTRS = ("Timestamp", "ConcurrencyCheck")
KIND_ORDER = ("lifecycle", "transition", "invariant", "side-effect", "visibility", "state-dependent", "reaction")
KIND_TITLES = {"lifecycle": "Lifecycles", "transition": "Transitions", "invariant": "Cross-field invariants",
               "side-effect": "Implicit side effects", "visibility": "Hidden visibility",
               "state-dependent": "State-dependent behaviour", "reaction": "Reactions"}
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RM = _load(HERE.parent.parent / "rule_model.py", "rule_model_for_domain")
DT = _load(HERE.parent.parent / "rule_dsl_text.py", "rule_dsl_text_for_domain")


def _base_type(type_text):
    t = (type_text or "").strip().rstrip("?")
    return t.split(".")[-1]


def _code(file, line, text, provenance="declared", reason=None):
    p = {"source": "code", "file": file, "line": line, "text": text, "provenance": provenance}
    if reason:
        p["reason"] = reason
    return p


def _db(table, constraint, text, provenance="declared", reason=None):
    p = {"source": "database", "table": table, "constraint": constraint, "text": text, "provenance": provenance}
    if reason:
        p["reason"] = reason
    return p


class _Rules:
    """Rules by id; a second record with the same id adds its enforcement points and governed elements. The DSL
    text comes from the facts of each record, before they are put together: two different texts give a gap."""

    def __init__(self, **facts):
        self.by_id, self.facts, self.dsl, self.raw, self.more = {}, facts, {}, {}, set()

    def add(self, kind, subject, *, where=None, text=None, governs=(), enforced_at=(), dsl=None, **extra):
        r = RM.make_rule(kind, subject, where=where, text=text, governs=governs, enforced_at=enforced_at)
        have = self._add(r, extra)
        facts = dict(self.facts, **(dsl or {}))
        if kind == "state-dependent":  # its values are one list for the whole method
            raw = self.raw.setdefault(r["id"], [])
            raw += [x for x in facts["raw"] if x not in raw]
            for name, holds in (("more", facts.get("more")), ("object", facts.get("object") is False)):
                if holds:
                    self.more.add((r["id"], name))
            self.dsl[r["id"]] = DT.text(have, **dict(facts, raw=raw, more=(r["id"], "more") in self.more, object=(r["id"], "object") not in self.more))
            return have
        new = DT.text(dict(r, **extra), **facts)
        old = self.dsl.get(r["id"], new)
        if where in ("default", "computed") and "dsl" in old:
            new = new if "dsl" in new else old  # the database holds the value; EF Core repeats it
        places = {(p.get("file"), p.get("line"), p.get("table")) for p in have["enforced_at"] if " → " not in p.get("text", "")}
        self.dsl[r["id"]] = DT.merge(old, new, len(places))
        return have

    def _add(self, r, extra):
        have = self.by_id.get(r["id"])
        if have is None:
            r.update({k: list(v) if isinstance(v, list) else v for k, v in extra.items()})
            self.by_id[r["id"]] = r
            return r
        for g in r["governs"]:
            if g not in have["governs"]:
                have["governs"].append(g)
        for p in r["enforced_at"]:
            if p not in have["enforced_at"]:
                have["enforced_at"].append(p)
        for k, v in extra.items():
            if isinstance(v, list):
                have.setdefault(k, [])
                have[k] += [x for x in v if x not in have[k]]
            else:
                have.setdefault(k, v)
        have["provenance"] = RM.strongest([p["provenance"] for p in have["enforced_at"]])
        return have


# ----------------------------------------------------------------------------------------- inputs

def _entities(components):
    out = {}
    for m in components.get("models", []):
        if m.get("entity") and m.get("table"):
            out[m["name"]] = m
    return out


def _enums(components):
    return {m["name"]: [x["name"] for x in m.get("members", [])] for m in components.get("models", []) if m.get("kind") == "enum"}


def _tables(schema):
    if not schema:
        return {}
    return {f"{t['schema']}.{t['name']}": t for t in schema.get("tables", [])}


def _table_key(entity):
    return f"{entity['schema']}.{entity['table']}" if entity.get("schema") else entity["table"]


def _find_table(tables, entity):
    key = _table_key(entity)
    if key in tables:
        return key, tables[key]
    for k, t in tables.items():
        if t["name"] == entity["table"] or t["name"].lower() == entity["table"].lower():
            return k, t
    return key, None


def _columns_named(expression, columns):
    names = set()
    for c in columns:
        if re.search(rf"(?<![\w.]){re.escape(c)}(?![\w])", expression):
            names.add(c)
    return names


def _values_for(expression, column):
    """Values a check or a filter compares the column with: =, <>, IN (…), = ANY (ARRAY[…])."""
    col = rf"\(?\b{re.escape(column)}\b\)?(?:::\w+)?"
    values = []
    for m in re.finditer(col + r"\s*(?:=|<>|!=)\s*'([^']*)'", expression):
        values.append(m.group(1))
    for m in re.finditer(col + r"\s*(?:IN\s*\(|=\s*ANY\s*\(\s*ARRAY\s*\[)([^\])]*)", expression, re.I):
        values += re.findall(r"'([^']*)'", m.group(1))
    return values


# ------------------------------------------------------------------------------- state properties

def _state_properties(entities, enums, proposals, attention):
    props = {}
    for ename, e in sorted(entities.items()):
        for p in e.get("properties", []):
            t = _base_type(p.get("type"))
            reason = None
            if t in enums:
                reason = f"its type {t} is an enum"
            elif t in ("string", "String") or t in enums:
                if p["name"].endswith(STATE_SUFFIXES) or p["name"] == "StatusCode":
                    reason = "a string named like a state (Status, State, Stage, StatusCode)"
            elif t in ("bool", "Boolean") and p["name"] in STATE_FLAGS:
                reason = f"a bool flag named {p['name']}"
            if t in enums and not reason:
                reason = f"its type {t} is an enum"
            if reason:
                props[f"{ename}.{p['name']}"] = {"entity": ename, "property": p["name"], "type": p.get("type"),
                                                 "provenance": "declared", "reason": reason, "file": p.get("file"),
                                                 "line": p.get("line"), "column": p.get("column")}
    for key, val in sorted(((proposals or {}).get("state_properties") or {}).items()):
        ename, _, pname = key.partition(".")
        e = entities.get(ename)
        prop = next((p for p in (e or {}).get("properties", []) if p["name"] == pname), None)
        if prop is None:
            attention.append(f"Proposed state property `{key}` is not a property of an entity in components.json.")
            continue
        if key not in props:
            props[key] = {"entity": ename, "property": pname, "type": prop.get("type"), "provenance": "inferred",
                          "reason": (val or {}).get("reason", "proposed by the agent"), "file": prop.get("file"),
                          "line": prop.get("line"), "column": prop.get("column")}
    return props


# --------------------------------------------------------------------------------- entity of a write

def _with_bases(name, types):
    """A type with its base classes and interfaces."""
    todo, seen = [name], set()
    while todo:
        x = todo.pop()
        if x not in seen:
            seen.add(x)
            todo += (types.get(x) or {}).get("bases", [])
    return seen


def _is_another(w, entity, types):
    """Whether the code shows that the object of a write or a condition is not this entity: no type that it can have is the
    entity, a base type of it, or derived from it. A type parameter, `object` and `dynamic` can be the entity. An item of an
    own list class can be too, because the scan does not read which items it has."""
    holds = w.get("holds")
    if not holds:
        return False
    of_entity, shown = _with_bases(entity, types), False
    for name in holds["names"]:
        own, known = _with_bases(name, types), name in types
        if name in of_entity or entity in own or not known and (name in ("object", "dynamic") or re.fullmatch(r"T(?:[A-Z]\w*)?", name)):
            return False
        has = any(p["name"] == w["property"] for x in own for p in (types.get(x) or {}).get("properties", []))
        if holds["item"] and known and not has and own - set(types):
            return False
        shown = shown or not holds["item"] or not known or has
    return shown


def _write_entity(w, entities, dbsets, prop_owners, types):
    """(entity, provenance, reason) of the object a write changes, or None."""
    if w.get("initializer_of") in entities:
        return w["initializer_of"], "declared", "object initializer"
    root, _, rest = w["receiver"].partition(".")
    if root == "this" and w["type"] in entities:
        return w["type"], "declared", "a write inside the entity"
    local = (w.get("locals") or {}).get(root) or {}
    if local.get("type") in entities and not rest:
        return local["type"], "declared", f"`{root}` is declared as {local['type']}"
    if local.get("dbset") in dbsets and not rest:
        return dbsets[local["dbset"]], "declared", f"`{root}` comes from DbSet {local['dbset']}"
    if local.get("entry_of") in entities and rest == "Entity":
        return local["entry_of"], "declared", f"`{root}` iterates Entries<{local['entry_of']}>"
    owners = prop_owners.get(w["property"], [])
    if len(owners) == 1 and not rest and not _is_another(w, owners[0], types):
        return owners[0], "inferred", f"the only entity with a property {w['property']}"
    return None


def _certain(fact, entity, dbsets, same_name, saved=False):
    """Whether the method shows that the object of a write or a condition is this entity. In a save hook it must be
    the row that is saved."""
    of = fact.get("object") or {}
    name = dbsets.get(of["dbset"]) if "dbset" in of else of.get("type")
    return name == entity and entity not in same_name and (not saved or bool(of.get("entry")))


def _refused(expression, column):
    """The values that a check compares the column with only to refuse them."""
    col = rf"\(?\b{re.escape(column)}\b\)?(?:::\w+)?"
    refused = set(re.findall(col + r"\s*(?:<>|!=)\s*'([^']*)'", expression))
    return refused - set(_values_for(re.sub(col + r"\s*(?:<>|!=)\s*'[^']*'", "", expression), column))


def _guard_from(guard, var, prop):
    """The source state a guard implies: `x.P != T.V` + throw, or `x.P == T.V` around the write."""
    m = re.search(rf"\b{re.escape(var)}\s*!?\s*\.\s*{re.escape(prop)}\s*(==|!=)\s*(?:{IDENT}\s*\.\s*)?({IDENT}|\"[^\"]*\")", guard["text"])
    if not m:
        return None
    if (m.group(1) == "!=" and guard["kind"] == "guard") or (m.group(1) == "==" and guard["kind"] == "if"):
        return m.group(2).strip('"')
    return None


# ------------------------------------------------------------------------------------------- build

def build(facts, components, schema=None, certified=None, proposals=None, components_sha256=None):
    attention, stale = [], []
    entities, enums, tables = _entities(components), _enums(components), _tables(schema)
    dbsets = {d["property"]: d["entity"] for d in facts.get("dbsets", []) if d["entity"] in entities}
    sets = facts.get("dbsets", [])  # a name that two contexts give to two entities shows no entity
    types = facts.get("types", {})
    certain_sets = {k: v for k, v in dbsets.items() if len({d["entity"] for d in sets if d["property"] == k}) == 1}
    certain = lambda fact, entity, saved=False: _certain(fact, entity, certain_sets, facts.get("same_name", ()), saved)
    prop_owners = {}
    for ename, e in entities.items():
        for p in e.get("properties", []):
            prop_owners.setdefault(p["name"], []).append(ename)
    sprops = _state_properties(entities, enums, proposals, attention)
    operations = {f"{c['name']}.{o['name']}" for c in components.get("components", []) for o in c.get("operations", [])}
    component_names = {c["name"] for c in components.get("components", [])}
    chains = components.get("method_chains") or {}
    calls = components.get("calls", [])
    not_null = {f"{key}.{c['name']}" for key, t in tables.items() for c in t.get("columns", []) if not c.get("nullable", True)}
    rules = _Rules(enums=set(enums), not_null=not_null, classes=set(facts.get("types", {})) - set(enums), own=facts.get("own_members"))
    calls_on = facts.get("calls_on", {})

    def states_of(sp):
        """The type of a state property and its members, as the DSL writes a state."""
        t = _base_type(sp["type"])
        return (t, enums[t]) if t in enums else ("bool" if t in ("bool", "Boolean") else None, ())

    def ops_reaching(method):
        return sorted(k for k in operations if k == method or method in (chains.get(k) or {}).get("reaches", []))

    def column_ref(e, pname):
        prop = next((p for p in e.get("properties", []) if p["name"] == pname), None)
        col = (prop or {}).get("column")
        return (f"{_table_key(e)}.{col}" if col else None), col

    # --- writes to state properties -> transitions
    transitions, exits, written_at, receivers_at, uncertain = {}, {}, {}, {}, set()
    for w in facts.get("writes", []):
        hit = _write_entity(w, entities, dbsets, prop_owners, types)
        if not hit:
            continue
        ename, eprov, ereason = hit
        key = f"{ename}.{w['property']}"
        if key not in sprops:
            continue
        sp = sprops[key]
        e = entities[ename]
        writer = f"{w['type']}.{w['method']}"
        var = w["receiver"].split(".")[0]
        point_prov = RM.weakest([eprov, sp["provenance"]])
        base_point = _code(w["file"], w["line"], w["text"], point_prov, None if point_prov == "declared" else ereason if eprov != "declared" else sp["reason"])
        receivers_at.setdefault((w["type"], w["method"], w["file"]), {})[w["at"]] = w["receiver"]
        guards = [{"kind": g["kind"], "text": g["text"], "line": g["line"], "file": w["file"], "throws": g["throws"],
                   **({"chained": True} if g.get("chained") else {})} for g in w["guards"]]
        from_states = sorted({s for s in (_guard_from(g, var, w["property"]) for g in w["guards"]) if s})
        enum_t = _base_type(sp["type"])
        resolved = []  # (value, provenance, operations, extra points, reason)
        if w["value_kind"] == "literal":
            resolved.append((str(w["value"]), point_prov, ops_reaching(writer), [], None))
        elif w["value_kind"] == "member" and w["value"]["type"] == enum_t and w["value"]["member"] in enums.get(enum_t, []):
            resolved.append((w["value"]["member"], point_prov, ops_reaching(writer), [], None))
        elif w["value_kind"] == "parameter":
            idx = w["params"].index(w["value"]) if w["value"] in w.get("params", []) else None
            incoming = [c for c in calls if c.get("to") == writer]
            if not incoming:
                attention.append(f"`{key}` is written from parameter `{w['value']}` of `{writer}` "
                                 f"(`{w['file']}:{w['line']}`), and no caller is recorded: the value is unknown.")
                resolved.append(("unknown", point_prov, ops_reaching(writer), [], "no caller recorded"))
            for c in incoming:
                inv = next((i for i in facts.get("invocations", []) if i["file"] == c.get("file") and i["line"] == c.get("line")
                            and i["member"] == writer.split(".")[1]), None)
                arg = None
                if inv is not None and idx is not None:
                    named = [a for a in inv["args"] if re.match(rf"{re.escape(w['value'])}\s*:", a)]
                    arg = named[0].split(":", 1)[1].strip() if named else (inv["args"][idx] if idx < len(inv["args"]) else None)
                value = None
                if arg is not None:
                    lm = re.fullmatch(r'"([^"\\]*)"', arg)
                    mm = re.fullmatch(rf"({IDENT})\s*\.\s*({IDENT})", arg)
                    if lm:
                        value = lm.group(1)
                    elif mm and mm.group(1) == enum_t and mm.group(2) in enums.get(enum_t, []):
                        value = mm.group(2)
                prov = RM.weakest([point_prov, c.get("provenance", "inferred")])
                caller_point = _code(c["file"], c["line"], f"{c['from']} → {writer}({', '.join(inv['args']) if inv else '…'})",
                                     prov, None if prov == "declared" else "the call link is inferred")
                if value is None:
                    attention.append(f"`{key}` is written from parameter `{w['value']}` of `{writer}`; the caller "
                                     f"`{c['from']}` (`{c['file']}:{c['line']}`) passes `{arg}`, which is not traced further.")
                    resolved.append(("unknown", prov, ops_reaching(c["from"]), [caller_point], "value not traced further than one call"))
                else:
                    resolved.append((value, prov, ops_reaching(c["from"]), [caller_point], None))
        else:
            attention.append(f"`{key}` is written with `{w['value_text']}` at `{w['file']}:{w['line']}`: the value is unknown.")
            resolved.append(("unknown", point_prov, ops_reaching(writer), [], "value is an expression"))
        written_at.setdefault((w["type"], w["method"], w["file"], key), {})[w["at"]] = {x[0] for x in resolved}
        col_ref, _ = column_ref(e, w["property"])
        for value, prov, ops, extra_points, why in resolved:
            p = dict(base_point, provenance=prov)
            if prov != "declared" and "reason" not in p:
                p["reason"] = why or "derived through an inferred link"
            governs = [{"type": "property", "ref": key}] + ([{"type": "column", "ref": col_ref}] if col_ref else []) + \
                      [{"type": "method", "ref": writer}] + [{"type": "operation", "ref": o} for o in ops]
            if w["type"] in entities and not ops:
                attention.append(f"`{key}` is written in the entity method `{writer}`: entity methods are not traced to operations.")
            r = rules.add("transition", f"{key}->{value}", where=writer, governs=governs, enforced_at=[p] + extra_points,
                          dsl={"path": w["path"], "enum": states_of(sp), "value": w["value_text"], "object": certain(w, ename),
                               "changed": w["changed"], "components": calls_on.get(w["type"]),
                               "parameter": w["value"] if w["value_kind"] == "parameter" else None},
                          value=value, guards=guards, **({"from": from_states} if from_states else {}))
            transitions.setdefault(key, []).append(r["id"])
            if not certain(w, ename):
                uncertain.add(r["id"])
            # the exits before every write of this rule: its text states them, so a reaction does not
            here = [(i["line"], i["text"]) for i in w["path"] if i.get("exit")]
            exits[r["id"]] = [i for i in exits.get(r["id"], here) if i in here]

    def of_another_type(x):
        attention.append(f"`{x['entity']}`: `{x['file']}:{x['line']}` configures a part of the entity that is another type; this layer does not record it.")

    # --- states and lifecycles
    for key, sp in sorted(sprops.items()):
        e = entities[sp["entity"]]
        tkey, table = _find_table(tables, e)
        col = sp.get("column")
        states, order, shown = {}, [], set()  # `shown`: the states with a certain source

        def add_state(v, src, sure=True):
            if sure:
                shown.add(v)
            if v not in states:
                states[v] = []
                order.append(v)
            if src not in states[v]:
                states[v].append(src)
        enum_t = _base_type(sp["type"])
        for member in enums.get(enum_t, []):
            add_state(member, f"enum {enum_t}")
        if _base_type(sp["type"]) in ("bool", "Boolean"):
            add_state("true", "bool")
            add_state("false", "bool")
        for rid in transitions.get(key, []):
            r = rules.by_id[rid]
            if r["value"] != "unknown":
                add_state(r["value"], f"written at {r['enforced_at'][0]['file']}:{r['enforced_at'][0]['line']}", rid not in uncertain)
        held = None
        if table and col:
            for chk in table.get("check_constraints", []):
                for v in _values_for(chk["expression"], col):
                    add_state(v, f"check {chk['name']}", v not in _refused(chk["expression"], col))
            for ix in table.get("indexes", []):
                if ix.get("filter"):
                    for v in _values_for(ix["filter"], col):
                        add_state(v, f"index filter {ix['name']}", v not in _refused(ix["filter"], col))
            for fk in table.get("foreign_keys", []):
                if fk["columns"] == [col]:
                    held = f"{fk['references']['schema']}.{fk['references']['table']}"
        for chk in (x for x in facts.get("ef", []) if x["rule"] == "check" and x["entity"] == sp["entity"] and col and not x.get("other")):
            for v in _values_for(chk["text"], col):
                add_state(v, f"check {chk['name']} (EF, {chk['file']}:{chk['line']})", v not in _refused(chk["text"], col))
        if held:
            attention.append(f"`{key}`: the full set of states is held as data in `{held}`; the ontology does not read it.")
        hook_written = any(w["property"] == sp["property"] and (sp["entity"] in h["entities"] or
                                                                (_write_entity(w, entities, dbsets, prop_owners, types) or ("",))[0] == sp["entity"])
                           for h in facts.get("save_hooks", []) for w in h["writes"] if not w.get("after_save"))
        if not transitions.get(key) and not hook_written:
            attention.append(f"`{key}` is a state property that no recorded write changes.")
        written = {rules.by_id[r]["value"] for r in transitions.get(key, [])}
        checked = {v for v, srcs in states.items() if any(s.startswith("check") or s.startswith("index") for s in srcs)}
        for member in enums.get(enum_t, []):
            if member not in written and member not in checked:
                attention.append(f"`{key}`: enum member `{member}` is not written by any recorded write and no check names it.")
        allowed = {v for chk in (table or {}).get("check_constraints", []) for v in _values_for(chk["expression"], col or "")
                   if len(_columns_named(chk["expression"], [c["name"] for c in table.get("columns", [])])) == 1}
        for v in sorted(written - {"unknown"}):
            if allowed and v not in allowed:
                attention.append(f"`{key}`: the code writes `{v}`, which a check constraint on `{tkey}.{col}` does not allow.")
        points = [_code(sp["file"], sp["line"], f"{sp['entity']}.{sp['property']}", sp["provenance"],
                        None if sp["provenance"] == "declared" else sp["reason"])] if sp.get("file") else []
        col_ref = f"{tkey}.{col}" if col else None
        governs = [{"type": "entity", "ref": sp["entity"]}, {"type": "property", "ref": key}] + \
                  ([{"type": "column", "ref": col_ref}] if col_ref else [])
        rules.add("lifecycle", key, governs=governs, enforced_at=points, dsl={"enum": states_of(sp), "shown": shown},
                  states=[{"value": v, "sources": states[v]} for v in order],
                  transitions=sorted(transitions.get(key, [])), held_as_data=held)

    # --- invariants: guards over two members of one entity, checks over two columns
    for w in facts.get("writes", []):
        hit = _write_entity(w, entities, dbsets, prop_owners, types)
        if not hit:
            continue
        ename = hit[0]
        var = w["receiver"].split(".")[0]
        for g in w["guards"]:
            if g["kind"] == "exit":
                continue
            members = set(re.findall(rf"\b{re.escape(var)}\s*!?\s*\.\s*({IDENT})", g["text"]))
            members &= {p["name"] for p in entities[ename].get("properties", [])}
            if len(members) >= 2:
                rules.add("invariant", ename, text=g["text"],
                          governs=[{"type": "entity", "ref": ename}] + [{"type": "property", "ref": f"{ename}.{m}"} for m in sorted(members)]
                          + [{"type": "method", "ref": f"{w['type']}.{w['method']}"}],
                          enforced_at=[_code(w["file"], g["line"], g["text"])], condition=g["text"],
                          dsl={"path": g.get("path"), "object": certain(w, ename), "components": calls_on.get(w["type"])},
                          throws=g["throws"])
    for ename, e in sorted(entities.items()):
        tkey, table = _find_table(tables, e)
        colmap = {p.get("column"): p["name"] for p in e.get("properties", []) if p.get("column")}
        columns = [c["name"] for c in (table or {}).get("columns", [])] or list(colmap)
        checks, off, conditional, parts = {}, set(), set(), set()
        for chk in (table or {}).get("check_constraints", []):
            checks.setdefault(chk["name"], []).append(_db(tkey, chk["name"], chk["expression"]))
            checks[chk["name"]].append(("expr", chk["expression"]))
            if not chk.get("enforced", True):
                off.add(chk["name"])
        for chk in (x for x in facts.get("ef", []) if x["rule"] == "check" and x["entity"] == ename):
            if chk.get("other") and chk["name"] not in checks:
                of_another_type(chk)
                continue
            if chk.get("conditional") and chk["name"] not in checks:
                conditional.add(chk["name"])
            if not chk.get("whole"):
                parts.add(chk["name"])
            checks.setdefault(chk["name"], []).append(_code(chk["file"], chk["line"], chk["text"]))
            checks[chk["name"]].append(("expr", chk["text"]))
        for name, items in sorted(checks.items()):
            exprs = [x[1] for x in items if isinstance(x, tuple)]
            named = set().union(*(_columns_named(x, columns) for x in exprs))
            if len(named) < 2:
                continue
            points = [x for x in items if isinstance(x, dict)]
            rules.add("invariant", ename, where=name,
                      governs=[{"type": "entity", "ref": ename}, {"type": "table", "ref": tkey}] +
                              [{"type": "column", "ref": f"{tkey}.{c}"} for c in sorted(named)],
                      enforced_at=points, condition=exprs[0], dsl={"conditions": exprs, "off": name in off, "conditional": name in conditional,
                                                                                 "parts": name in parts})

    # --- side effects
    for hook in facts.get("save_hooks", []):
        where = f"{hook['type']}.{hook['method']}"
        soft = any(w["receiver"].split(".")[-1] != "Entity" and w["property"] == "State" and w["value_text"].endswith("Modified")
                   and any("EntityState.Deleted" in g["text"] and g["kind"] != "exit" for g in w["guards"]) for w in hook["writes"])
        keeps = [(w["path"], w.get("row"), w.get("held", set())) for w in hook["writes"] if w["property"] == "State" and re.fullmatch(r"(?:\w+\.)*EntityState\.Modified", w["value_text"]) and not w.get("gone")]
        for w in hook["writes"]:
            hit = _write_entity(w, entities, dbsets, prop_owners, types)
            targets = [hit[0]] if hit else []
            if not hit and w["property"] != "State":
                targets = [x for x in hook["entities"] if x in entities and not _is_another(w, x, types)]
            for ename in targets:
                if not any(p["name"] == w["property"] for p in entities[ename]["properties"]):
                    continue
                if w.get("after_save"):
                    attention.append(f"`{ename}.{w['property']}`: `{where}` writes it after the save (`{w['file']}:{w['line']}`); that save does not store the value.")
                    continue
                is_soft = soft and w["value_text"] == "true" and any("EntityState.Deleted" in g["text"] and g["kind"] != "exit" for g in w["guards"])
                effect = "soft delete: a delete sets this flag and keeps the row" if is_soft else "set on every save"
                leaves = [{"text": g["text"], "throws": g["throws"]} for g in w["guards"] if g["throws"] or g["kind"] == "exit"]
                when = [g["text"] for g in w["guards"] if not g["throws"] and g["kind"] != "exit"]
                rules.add("side-effect", f"{ename}.{w['property']}", where=where,
                          governs=[{"type": "property", "ref": f"{ename}.{w['property']}"}, {"type": "method", "ref": where}],
                          enforced_at=[_code(w["file"], w["line"], w["text"])], effect=effect, when=when, **({"exits": leaves} if leaves else {}),
                          dsl={"path": w["path"], "value": w["value_text"], "object": certain(w, ename, saved=True), "late": w.get("late"),
                               "kept": any(row == w.get("row") and held <= w.get("held", set()) and all(i in w["path"] for i in k) for k, row, held in keeps), "components": calls_on.get(w["type"])},
                          hook=hook["kind"])
    for ename, e in sorted(entities.items()):
        tkey, table = _find_table(tables, e)
        colmap = {p.get("column"): p["name"] for p in e.get("properties", []) if p.get("column")}
        for c in (table or {}).get("columns", []):
            subject = f"{ename}.{colmap.get(c['name'], c['name'])}"
            ptype = next((p.get("type") for p in e.get("properties", []) if p.get("column") == c["name"]), None)
            boolean = {"boolean": _base_type(ptype) in ("bool", "Boolean") or c.get("type") in ("bit", "boolean")}
            if c.get("default") is not None:
                rules.add("side-effect", subject, where="default", dsl=boolean,
                          governs=[{"type": "column", "ref": f"{tkey}.{c['name']}"}],
                          enforced_at=[_db(tkey, f"default of {c['name']}", str(c["default"]))], effect=f"database default {c['default']}")
            if c.get("computed"):
                rules.add("side-effect", subject, where="computed",
                          governs=[{"type": "column", "ref": f"{tkey}.{c['name']}"}],
                          enforced_at=[_db(tkey, f"computed {c['name']}", c["computed"].get("expression", ""))],
                          effect=f"computed by the database: {c['computed'].get('expression', '')}")
        for p in e.get("properties", []):
            for a in p.get("attributes", []):
                aname = a.get("name") if isinstance(a, dict) else str(a)
                if _base_type(aname) in CONCURRENCY_ATTRS:
                    rules.add("side-effect", f"{ename}.{p['name']}", where="concurrency-token",
                              governs=[{"type": "property", "ref": f"{ename}.{p['name']}"}],
                              enforced_at=[_code(p.get("file") or e["file"], p.get("line") or e["line"], f"[{aname}] {p['name']}")],
                              effect="concurrency token: the database changes it on every update and a stale write fails")
    for x in facts.get("ef", []):
        if x["entity"] not in entities or not x.get("property"):
            continue
        if x.get("other"):
            if x["rule"] != "HasConversion":
                of_another_type(x)
            continue
        subject, around = f"{x['entity']}.{x['property']}", {"conditional": x.get("conditional")}
        ptype = next((p.get("type") for p in entities[x["entity"]].get("properties", []) if p["name"] == x["property"]), None)
        around["boolean"] = _base_type(ptype) in ("bool", "Boolean")
        if x["rule"] in ("HasDefaultValue", "HasDefaultValueSql"):
            rules.add("side-effect", subject, where="default", governs=[{"type": "property", "ref": subject}], dsl=around,
                      enforced_at=[_code(x["file"], x["line"], f"{x['rule']}({x['text']})")], effect=f"default value {x['text']}")
        elif x["rule"] == "HasComputedColumnSql" or x["rule"].startswith("ValueGeneratedOn"):
            rules.add("side-effect", subject, where="computed", governs=[{"type": "property", "ref": subject}], dsl=around,
                      enforced_at=[_code(x["file"], x["line"], f"{x['rule']}({x['text']})")], effect="value generated by the database")
        elif x["rule"] in ("IsConcurrencyToken", "IsRowVersion"):
            rules.add("side-effect", subject, where="concurrency-token", governs=[{"type": "property", "ref": subject}], dsl=around,
                      enforced_at=[_code(x["file"], x["line"], f"{x['rule']}()")],
                      effect="concurrency token: the database changes it on every update and a stale write fails")
            if x["text"] not in ("", "true"):
                rules.dsl[f"side-effect:{subject}@concurrency-token"] = {"dsl_gap": f"The code has `{x['rule']}({x['text']})`."}

    # --- visibility
    for x in facts.get("ef", []):
        if x["rule"] == "query-filter" and x["entity"] in entities and x.get("other"):
            of_another_type(x)
        elif x["rule"] == "query-filter" and x["entity"] in entities:
            rules.add("visibility", x["entity"], where="query-filter", governs=[{"type": "entity", "ref": x["entity"]}],
                      dsl={"conditional": x.get("conditional")},
                      enforced_at=[_code(x["file"], x["line"], x["text"])],
                      effect="every EF Core query on this entity reads only the rows that match the filter, unless it calls IgnoreQueryFilters")
    for ename, e in sorted(entities.items()):
        tkey, table = _find_table(tables, e)
        for ix in (table or {}).get("indexes", []):
            if ix.get("filter"):
                rules.add("visibility", ename, where=ix["name"], governs=[{"type": "entity", "ref": ename}, {"type": "table", "ref": tkey}],
                          enforced_at=[_db(tkey, ix["name"], ix["filter"], "inferred",
                                           "a filtered index does not hide rows; it shows that queries read the rows that match its filter")],
                          effect=("unique among the rows that match the filter" if ix.get("unique") else
                                  "indexes only the rows that match the filter"))

    # --- state-dependent behaviour (the state side only), not the guards of a recorded transition
    guard_texts = {(w["type"], w["method"], g["text"]) for w in facts.get("writes", []) for g in w["guards"] if g["kind"] != "exit"}
    for c in facts.get("conditions", []):
        if c["type"] not in component_names:
            continue
        w = {"receiver": c["receiver"], "property": c["property"], "type": c["type"], "locals": None, "holds": c.get("holds")}
        local_types = {}
        for wr in facts.get("writes", []):
            if wr["type"] == c["type"] and wr["method"] == c["method"]:
                local_types = wr.get("locals") or {}
                break
        w["locals"] = local_types or _method_locals(facts, c)
        hit = _write_entity(w, entities, dbsets, prop_owners, types)
        if not hit:
            continue
        key = f"{hit[0]}.{c['property']}"
        if key not in sprops or (c["form"] == "if" and (c["type"], c["method"], c["text"]) in guard_texts):
            continue
        where = f"{c['type']}.{c['method']}"
        rules.add("state-dependent", key, where=where,
                  governs=[{"type": "property", "ref": key}, {"type": "component", "ref": c["type"]}, {"type": "method", "ref": where}],
                  enforced_at=[_code(c["file"], c["line"], c["text"], hit[1], None if hit[1] == "declared" else hit[2])],
                  values=c["values"], form=c["form"], dsl={"raw": c["raw"], "more": c.get("more"), "object": certain(c, hit[0])})

    # --- reactions: an event raised in the method of a transition
    handlers = {}
    for h in facts.get("events", {}).get("handlers", []):
        handlers.setdefault(h["event"], []).append(h["name"])
    for raise_ in facts.get("events", {}).get("raises", []):
        writer = f"{raise_['type']}.{raise_['method']}"
        for key, ids in transitions.items():
            for rid in ids:
                t = rules.by_id[rid]
                if rid.endswith(f"@{writer}") and t["value"] != "unknown":
                    # the change is certain when it is always before the event and no other change is between them
                    writes = written_at.get((raise_["type"], raise_["method"], raise_["file"], key), {})
                    of = receivers_at.get((raise_["type"], raise_["method"], raise_["file"]), {})
                    # a write that never runs before the event, or that a later write always replaces, has no pair with it
                    if not any(t["value"] in values and at in raise_["before"] and not any(
                            at < o and of[o] == of[at] and not of[o].startswith("new ") and t["value"] not in writes[o] for o, _ in raise_["after"] if o in writes) for at, values in writes.items()):
                        continue
                    last = any(t["value"] in writes.get(at, ()) and all(not at < o < end or v == {t["value"]} for o, v in writes.items())
                               for at, end in raise_["after"])
                    rules.add("reaction", f"{key}->{t['value']}=>{raise_['event']}",
                              governs=[{"type": "property", "ref": key}, {"type": "method", "ref": writer}],
                              enforced_at=[_code(raise_["file"], raise_["line"], f"{raise_['verb']}(new {raise_['event']}(…))")],
                              dsl={"path": raise_["path"], "certain": last, "object": rid not in uncertain, "components": calls_on.get(raise_["type"]),
                                   "written": exits.get(rid, []) if "dsl" in rules.dsl[rid] else [], "enum": states_of(sprops[key])},
                              event=raise_["event"], transition=rid, handlers=sorted(handlers.get(raise_["event"], [])))

    # --- STE explanations, from the facts only
    hooked = {r["id"].split(":", 1)[1].rsplit("@", 1)[0] for r in rules.by_id.values()
              if r["kind"] == "side-effect" and r.get("hook")}
    for r in rules.by_id.values():
        r["explanation"] = explain(r, hooked)
        r.update(rules.dsl[r["id"]])

    # --- statements, certification
    statements = ((proposals or {}).get("statements") or {})
    for rid, text in sorted(statements.items()):
        if rid in rules.by_id:
            rules.by_id[rid]["statement"] = {"text": text, "provenance": "inferred"}
        else:
            stale.append(rid)
    for rid in sorted(set((certified or {}).get("certified") or [])):
        if rid in rules.by_id:
            r = rules.by_id[rid]
            r["provenance"] = "certified"
            if r["statement"]:
                r["statement"]["provenance"] = "certified"
        else:
            stale.append(rid)
    for rid in sorted(set(stale)):
        attention.append(f"Stale id `{rid}`: no rule has it any more.")

    all_rules = sorted(rules.by_id.values(), key=lambda r: r["id"])
    for r in all_rules:
        r["governs"] = sorted(r["governs"], key=lambda g: (g["type"], g["ref"]))
    counts = {k: sum(1 for r in all_rules if r["kind"] == k) for k in KIND_ORDER}
    counts.update({"state_properties": len(sprops), "entities": len({p["entity"] for p in sprops.values()}),
                   "rules": len(all_rules), "needs_attention": len(dict.fromkeys(attention))})
    return {"format": FORMAT, "rule_format": RM.FORMAT, "codebase": components.get("codebase"),
            "components_sha256": components_sha256, "data_store": components.get("data_store"),
            "counts": counts,
            "state_properties": [dict(v, key=k) for k, v in sorted(sprops.items())],
            "rules": all_rules, "needs_attention": list(dict.fromkeys(attention)), "stale": sorted(set(stale))}


def _c(x):
    return f"`{x}`"


def _names(items):
    items = [_c(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _leaves(guard):
    """The sentence about a condition that leaves before a write."""
    return (f"It throws {_c(guard['throws'])} when" if guard.get("throws") else "It does not do this when") + f" {_c(guard['text'])} is true."


def explain(r, hooked=()):
    """One STE explanation of a rule, from its facts only: short active sentences, code in backticks."""
    kind, subject = r["kind"], r["id"].split(":", 1)[1]
    if kind not in KIND_ORDER:
        return DT.explanation(r)
    where = subject.rsplit("@", 1)[1] if "@" in subject else None
    ops = [g["ref"] for g in r["governs"] if g["type"] == "operation"]
    methods = [g["ref"] for g in r["governs"] if g["type"] == "method"]
    first = r["enforced_at"][0] if r["enforced_at"] else {}
    out = []
    if kind == "lifecycle":
        prop = subject
        states = [s["value"] for s in r.get("states", [])]
        noun = "state" if len(states) == 1 else "states"
        out.append(f"{_c(prop)} has {len(states)} known {noun}: {', '.join(_c(x) for x in states)}." if states
                   else f"{_c(prop)} has no known states.")
        if r.get("held_as_data"):
            out.append(f"The database holds the full list of states in {_c(r['held_as_data'])}. The ontology does not read it.")
        n = len(r.get("transitions", []))
        out.append(("Only a save hook changes it. See its side effects." if prop in hooked else "No recorded write changes it.") if n == 0 else f"{n} recorded writes change it." if n > 1 else "1 recorded write changes it.")
    elif kind == "transition":
        prop, value = subject.split("@")[0].split("->")
        writer = where
        out.append(f"{_c(writer)} sets {_c(prop)} to {_c(value)}." if value != "unknown"
                   else f"{_c(writer)} sets {_c(prop)} to a value that the code does not show.")
        callers = [p["text"].split(" → ")[0] for p in r["enforced_at"][1:] if " → " in p.get("text", "")]
        for c in callers:
            out.append(f"The value comes from {_c(c)}.")
        guards = r.get("guards", [])
        for g in guards:
            if g.get("throws") or g["kind"] == "exit":
                out.append(_leaves(g))
            elif g["kind"] == "if":
                out.append(f"It does this only when {_c(g['text'])} is true.")
            elif g["kind"] == "case":
                out.append(f"It does this in {_c(g['text'])}.")
            elif g["kind"] == "else":
                out.append("It does this in an else branch.")
        if not guards:
            out.append("No guard checks the current state.")
        if not ops:
            out.append("No recorded operation starts it.")
        elif len(ops) == 1:
            out.append(f"The operation {_c(ops[0])} starts it.")
        else:
            out.append(f"The operations {_names(ops)} start it.")
    elif kind == "invariant":
        cond = r.get("condition", "")
        if r.get("throws"):
            out.append(f"{_c(methods[0] if methods else 'The code')} throws {_c(r['throws'])} when {_c(cond)} is true.")
        elif first.get("source") == "database" or where:
            table = next((g["ref"] for g in r["governs"] if g["type"] == "table"), None)
            out.append(f"The database refuses a row{' of ' + _c(table) if table else ''} unless {_c(cond)} is true.")
        else:
            out.append(f"{_c(methods[0] if methods else 'The code')} acts only when {_c(cond)} is true.")
    elif kind == "side-effect":
        prop = subject.rsplit("@", 1)[0]
        effect = r.get("effect", "")
        if where == "default":
            if first.get("source") == "database":
                col = first["constraint"].replace("default of ", "")
                out.append(f"The database sets {_c(col)} to {_c(first['text'])} when an insert gives no value.")
            else:
                out.append(f"EF Core gives {_c(prop)} a default value: {_c(first.get('text', ''))}.")
        elif where == "computed":
            if first.get("source") == "database":
                col = first["constraint"].replace("computed ", "")
                out.append(f"The database calculates {_c(col)} from {_c(first['text'])}.")
            else:
                out.append(f"The database generates the value of {_c(prop)}.")
        elif where == "concurrency-token":
            out.append(f"The database changes {_c(prop)} on each update. An update with an old value fails.")
        elif effect.startswith("soft delete"):
            entity = prop.split(".")[0]
            out.append(f"A delete of {_c(entity)} does not remove the row. {_c(where)} sets {_c(prop)} to `true`.")
        else:
            out.append(f"Each save sets {_c(prop)}. {_c(where)} does this.")
            for w in r.get("when", []):
                out.append("It does this in an else branch." if w == "else" else f"It does this in {_c(w)}." if w.startswith("case ") else f"It does this when {_c(w)} is true.")
            out += [_leaves(x) for x in r.get("exits", [])]
    elif kind == "visibility":
        entity = subject.split("@")[0]
        if where == "query-filter":
            out.append(f"Every EF Core query on {_c(entity)} reads only rows where {_c(first.get('text', ''))} is true.")
        else:
            out.append(f"The index {_c(where)} covers only rows where {_c(first.get('text', ''))} is true. It does not hide rows.")
    elif kind == "state-dependent":
        prop = subject.split("@")[0]
        values = r.get("values") or []
        out.append(f"{_c(where)} acts differently for these values of {_c(prop)}: {', '.join(_c(v) for v in values)}." if values
                   else f"{_c(where)} checks {_c(prop)} and acts on its value.")
    elif kind == "reaction":
        head, event = subject.split("=>")
        prop, value = head.split("->")
        writer = methods[0] if methods else "The code"
        out.append(f"When {_c(prop)} becomes {_c(value)}, {_c(writer)} publishes {_c(event)}.")
        handlers = r.get("handlers") or []
        out.append("No handler is known." if not handlers else
                   f"{_c(handlers[0])} handles it." if len(handlers) == 1 else f"{_names(handlers)} handle it.")
    return " ".join(out)


def _method_locals(facts, cond):
    """Parameters of the condition's method, from the base scan types (for methods with no write)."""
    t = facts.get("types", {}).get(cond["type"]) or {}
    for m in t.get("methods", []):
        if m["name"] == cond["method"]:
            return {p["name"]: {"type": _base_type(p["type"])} for p in m.get("params", [])}
    return cond.get("locals") or {}


# ------------------------------------------------------------------------------------------ render

def render(model):
    return json.dumps(model, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


def _yaml(text):
    return json.dumps(str(text), ensure_ascii=False)


def _cell(text):
    return str(text if text is not None else "").replace("|", "\\|").replace("\n", " ")


def _front(**fields):
    return "---\n" + "".join(f"{k}: {_yaml(v)}\n" for k, v in fields.items()) + "---\n"


def _where(points):
    out = []
    for p in points:
        if p["source"] == "code":
            out.append(f"`{p['file']}:{p['line']}`")
        else:
            out.append(f"`{p['table']}` {p['constraint']}")
    return ", ".join(out)


def _entity_of(rule):
    subject = rule["id"].split(":", 1)[1]
    return re.split(r"[.@#]", subject, maxsplit=1)[0]


def summary_page(model):
    c = model["counts"]
    lines = [_front(type="Summary", kind="domain", codebase=model["codebase"],
                    description=f"State rules of {model['codebase']}: lifecycles, transitions, invariants, side effects, visibility, state-dependent behaviour and reactions"),
             f"# Domain — `{model['codebase']}`", "",
             f"{c['entities']} entities with state · {c['state_properties']} state properties · {c['rules']} rules · "
             f"{c['needs_attention']} need attention. Rule format `{model['rule_format']}` (see `skills/arch/rule-model.md`). "
             f"Read from `components.json` with SHA-256 `{model['components_sha256']}`.", "",
             "Facts, not verdicts: every rule lists where it is enforced and how that is known (`declared`, `inferred`, "
             "`certified`). A statement is the agent's sentence and stays `inferred` until the person certifies the rule. "
             "The fenced blocks give the same rules in the rule DSL (see `skills/arch/rule-dsl.md`).", "",
             "## Lifecycles", "", "| Entity | State property | States | Transitions | Held as data |", "|---|---|---|---|---|"]
    for r in (x for x in model["rules"] if x["kind"] == "lifecycle"):
        ent = _entity_of(r)
        lines.append(f"| [`{ent}`](entities/{ent}.md) | `{r['id'].split(':', 1)[1]}` | {', '.join('`' + s['value'] + '`' for s in r['states']) or '—'} "
                     f"| {len(r['transitions'])} | {('`' + r['held_as_data'] + '`') if r.get('held_as_data') else '—'} |")
    lines.append("")
    lines += DT.markdown([r for r in model["rules"] if r["kind"] == "lifecycle"])
    lines += ["## Rules by kind", ""]
    for kind in KIND_ORDER[1:]:
        rs = [x for x in model["rules"] if x["kind"] == kind]
        lines += [f"### {KIND_TITLES[kind]}", ""]
        if not rs:
            lines += ["None found.", ""]
            continue
        lines += ["| Rule | Explanation | Statement | Provenance | Where |", "|---|---|---|---|---|"]
        for r in rs:
            ent = _entity_of(r)
            st = r["statement"]["text"] if r["statement"] else "no statement"
            lines.append(f"| [`{_cell(r['id'])}`](entities/{ent}.md) | {_cell(r.get('explanation', ''))} | {_cell(st)} | {r['provenance']} "
                         f"| {_cell(_where(r['enforced_at']))} |")
        lines.append("")
        lines += DT.markdown(rs)
    lines += ["## Needs attention", ""]
    lines += [f"- {n}" for n in model["needs_attention"]] or ["Nothing."]
    return "\n".join(lines).rstrip("\n") + "\n"


def entity_page(model, entity, targets=None):
    rs = [r for r in model["rules"] if _entity_of(r) == entity]
    props = [p for p in model["state_properties"] if p["entity"] == entity]
    cb = model["codebase"]
    lines = [_front(type="Entity", kind="entity-domain", id=entity, codebase=cb,
                    description=f"State rules of {entity}: {len(props)} state properties, {len(rs)} rules"),
             f"# `{entity}` — state rules", "",
             f"Model: [`{entity}`](../../../components/{cb}/models/{entity}.md) in the components layer.", ""]
    if props:
        lines += ["## State properties", "", "| Property | Type | How it is known |", "|---|---|---|"]
        lines += [f"| `{p['property']}` | `{_cell(p['type'])}` | {p['provenance']} — {_cell(p['reason'])} |" for p in props]
        lines.append("")
    for kind in KIND_ORDER:
        kr = [r for r in rs if r["kind"] == kind]
        if not kr:
            continue
        lines += [f"## {KIND_TITLES[kind]}", ""]
        for r in kr:
            lines += [f"<a id=\"r={html.escape(r['id'], quote=True)}\"></a>", f"### `{r['id']}`", "", f"- Explanation: {r.get('explanation', '')}", f"- Provenance: **{r['provenance']}**"]
            if r.get("dsl"):
                lines += ["- DSL:", ""] + DT.fenced(r["dsl"], "  ") + [""]
            elif r.get("dsl_gap"):
                lines.append(f"- DSL: no text. {r['dsl_gap']}")
            if r["statement"]:
                lines.append(f"- Statement ({r['statement']['provenance']}): {r['statement']['text']}")
            if kind == "lifecycle":
                lines.append("- States: " + "; ".join(f"`{s['value']}` ({', '.join(s['sources'])})" for s in r["states"]))
                if r.get("held_as_data"):
                    lines.append(f"- The full set of states is held as data in `{r['held_as_data']}`; the ontology does not read it.")
                if r["transitions"]:
                    lines.append("- Transitions: " + ", ".join(f"`{t}`" for t in r["transitions"]))
            if kind == "transition":
                lines.append(f"- To: `{r['value']}`" + (f"; from: {', '.join('`' + f + '`' for f in r['from'])}" if r.get("from") else ""))
                for g in r.get("guards", []):
                    lines.append(f"- Guard ({g['kind']}): `{g['text']}` at `{g['file']}:{g['line']}`" + (f", throws `{g['throws']}`" if g.get("throws") else ""))
            for k in ("condition", "effect", "values", "event", "handlers", "when"):
                if r.get(k):
                    v = r[k]
                    lines.append(f"- {k.capitalize()}: " + (", ".join(f"`{x}`" for x in v) if isinstance(v, list) else f"`{v}`" if k == "condition" else str(v)))
            ops = [g["ref"] for g in r["governs"] if g["type"] == "operation"]
            if ops:
                if "behaviour" in (targets or {}):
                    lines.append("- Operations: " + ", ".join(f"[`{o}`](../../../behaviour/{cb}/operations/{o}.md)" for o in ops))
                else:
                    lines.append("- Operations: " + ", ".join(f"[`{o}`](../../../components/{cb}/components/{o.split('.')[0]}.md)" for o in ops))
            other = [f"{g['type']} `{g['ref']}`" for g in r["governs"] if g["type"] != "operation"]
            if other:
                lines.append("- Governs: " + ", ".join(other))
            lines.append("- Enforced at:")
            for p in r["enforced_at"]:
                loc = f"`{p['file']}:{p['line']}`" if p["source"] == "code" else f"`{p['table']}` {p['constraint']}"
                lines.append(f"  - {loc} — `{_cell(p['text'])}` ({p['provenance']}{', ' + p['reason'] if p.get('reason') else ''})")
            lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def pages(model, targets=None):
    entities = sorted({p["entity"] for p in model["state_properties"]} | {_entity_of(r) for r in model["rules"]})
    out = {"summary.md": summary_page(model)}
    for e in entities:
        out[f"entities/{e}.md"] = entity_page(model, e, targets)
    return out
