#!/usr/bin/env python3
"""The behaviour layer of the system ontology: integration rules on the call chains of a codebase, and one
explained operation per operation of the components layer, in the shared rule model (skills/arch/rule_model.py).

    build(facts, components, domain=None, schema=None, certified=None, proposals=None,
          components_sha256=None, domain_sha256=None)
    render(model) -> behaviour.json text          pages(model) -> {relative path: markdown}
    unpack(document) -> the model again           with_texts(model, certified, proposals) -> its texts applied again

The file has each list of steps one time, in `step_lists`: a step or an operation has the id of its list in `steps_id`. The model in memory
has the lists in place, in `steps`.

Standard library only. Facts only: every rule keeps its enforcement points with file:line and a provenance;
a rule that rests on two links has the weaker provenance; statements come from the agent's proposals.json
and stay `inferred` until the person certifies the rule.
"""

import importlib.util
import html
import http
import json
import pathlib
import re
import urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
FORMAT = "speccen.ontology.behaviour/2"
KIND_ORDER = ("gate", "route", "reject", "sequence", "derive", "failure", "permission")
KIND_TITLES = {"gate": "Gates", "route": "Routes", "reject": "Rejects", "sequence": "Sequences", "derive": "Derived arguments",
               "failure": "Failures", "permission": "Permissions"}
ATTRIBUTES = ("Required", "Range", "StringLength", "MinLength", "MaxLength", "RegularExpression", "EmailAddress")
IN_PLAY_KINDS = ("lifecycle", "invariant", "side-effect", "visibility")
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
MEMBER = re.compile(r"(?<![\w.])(?P<recv>" + IDENT + r")\s*!?\s*\.\s*(?P<prop>" + IDENT + r")\b(?!\s*\()")
ATTRIBUTE_REASON = "model binding enforces the attribute; the code does not show the check"
VALIDATOR_REASON = "the operation takes the model; the code does not show where the validator runs"
ACCESS_REASON = "the framework enforces the attribute; the code does not show the check"
CALLS_REASON = "the action calls the operation"
ROLES = re.compile(r'Roles\s*=\s*"([^"]*)"')
TABLE_REASON = "the chain reaches its table"
MOST_STEPS = 2000  # of the step tree of an operation; after it, a method that is in the tree already is not opened again
MANY_RULES = 50  # an operation with more rules refers to the table of all rules, and does not repeat them
LIST_KEYS = ("flows", "step_lists")  # of the file: a dict with one record on each line


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


RM = _load(HERE.parent.parent / "rule_model.py", "rule_model_for_behaviour")
DT = _load(HERE.parent.parent / "rule_dsl_text.py", "rule_dsl_text_for_behaviour")


def _c(x):
    return f"`{x}`"


def _names(items):
    items = [_c(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def _code(file, line, text, provenance="declared", reason=None):
    p = {"source": "code", "file": file, "line": line, "text": text, "provenance": provenance}
    if reason:
        p["reason"] = reason
    return p


# ------------------------------------------------------------------------------------------ build

class _Layer:
    """The components layer, indexed for lookups."""

    def __init__(self, components, types):
        self.doc, self.types = components, types
        self.comps = {c["name"]: c for c in components.get("components", [])}
        self.calls = {c["id"]: c for c in components.get("calls", [])}
        self.chains = components.get("method_chains", {})
        self.models = {m["name"]: m for m in components.get("models", [])}
        self.iface = {}
        for c in self.comps.values():
            for e in c.get("contract", []):
                if e.get("interface"):
                    self.iface.setdefault(e["interface"], set()).add(c["name"])
        self.ops = [f"{c['name']}.{o['name']}" for c in components.get("components", []) for o in c.get("operations", [])]
        self.reach = {op: {op} | set(self.chains.get(op, {}).get("reaches", [])) for op in self.ops}
        self.entity_table = {m["name"]: f"{m['schema']}.{m['table']}" for m in components.get("models", [])
                             if m.get("entity") and m.get("schema") and m.get("table")}

    def resolve(self, type_name, caller=None):
        """The component of a type. A private class is no component for a caller outside the class that holds it."""
        if not type_name:
            return None
        if type_name in self.comps:
            return type_name
        hits = self.iface.get(type_name, set())
        found = next(iter(hits)) if len(hits) == 1 else None
        holder = self.types.get(found, {}).get("private_in")
        return None if holder and holder not in (caller, *self.types.get(caller, {}).get("inside", ())) else found

    def ops_reaching(self, methods):
        methods = set(methods)
        return sorted(op for op in self.ops if self.reach[op] & methods)

    def overloads(self, to, index, count):
        """Whether the operations with one name give the argument at this place to different parameters."""
        comp, member = to.split(".", 1)
        found = self.comps.get(comp, {})
        params = [((e.get("signature") or {}).get("parameters")) or [] for e in found.get("contract", []) + found.get("operations", []) if e["name"] == member]
        return len({p[index]["name"] for p in params if len(p) >= count and index < len(p)}) > 1

    def parameter(self, call_ids, to, index):
        for cid in call_ids:
            sig = (self.calls.get(cid) or {}).get("signature") or {}
            params = sig.get("parameters") or []
            if index < len(params):
                return params[index]["name"]
        comp, member = to.split(".", 1)
        for e in self.comps.get(comp, {}).get("contract", []):
            params = ((e.get("signature") or {}).get("parameters")) or []
            if e["name"] == member and index < len(params):
                return params[index]["name"]
        return f"argument{index + 1}"


class _Runs:
    """Which method runs for a call of an own method: a class has the methods of its base classes, and the last override wins."""

    def __init__(self, facts):
        self.facts, self.methods, self._line = facts, {}, {}
        for m in facts["methods"]:
            self.methods.setdefault((m["type"], m["method"]), []).append(m)

    def line(self, t):
        """A class and its base classes in the source, the nearest first."""
        if t not in self._line:
            types = self.facts["types"]
            self._line[t] = [x for x in _family(self.facts, t) if x == t or types[x]["kind"] != "interface"] or [t]
        return self._line[t]

    def find(self, run, t, name, base=False):
        """The classes that have the method, for a call in the text of `t` on an object of the class `run`: the last override,
        and the nearest class above `t` when not each of its overloads has that override."""
        line = self.line(run) if t in self.line(run) else self.line(t)
        at = line.index(t) + bool(base)
        owner = next((k for k in range(at, len(line)) if (line[k], name) in self.methods), None)
        if base:
            return [line[owner]] if owner is not None else []
        over = next((k for k in range(len(line) if owner is None else owner) if any(m["overrides"] for m in self.methods.get((line[k], name), []))), None)
        if over is None:
            return [line[owner]] if owner is not None else []
        overloads = 0 if owner is None else len(self.methods[(line[owner], name)])
        return [line[over], *([line[owner]] if overloads > 1 else [])]


def _owners(facts, runs):
    """(type, method) → the public methods whose own calls reach it (itself when public). An inherited public method counts for
    each class that has it: `First.Run` runs `Step.Run` and its own `First.Execute`."""
    owners = {}
    for t in {m["type"] for m in facts["methods"]} | {n for n, x in facts["types"].items() if x["kind"] != "interface" and x["bases"]}:
        line = runs.line(t)
        for name in {m["name"] for x in line for m in facts["types"].get(x, {}).get("methods", []) if m["public"]}:
            seen = {(x, name) for x in runs.find(t, t, name)}
            todo = list(seen)
            while todo:
                at = todo.pop()
                for s in (s for m in runs.methods.get(at, []) for s in m["sites"] if s["receiver"] is None):
                    new = {(x, s["member"]) for x in runs.find(t, at[0], s["member"], s.get("base", False))} - seen
                    seen |= new
                    todo += new
            for reached in seen:
                owners.setdefault(reached, set()).add(f"{t}.{name}")
    return {k: sorted(v) for k, v in owners.items()}


def _all_properties(facts, models, name, seen=()):
    """The properties of a model, with the ones of its base classes."""
    bases = facts["types"].get(name, {}).get("bases", []) if name not in seen else []
    return [p for b in bases for p in _all_properties(facts, models, b, (*seen, name))] + models.get(name, {}).get("properties", [])


def _family(facts, name, seen=()):
    """A type and its base types, as far as the source has them."""
    if name in seen or name not in facts["types"]:
        return []
    out = [name]
    for b in facts["types"][name]["bases"]:
        out += [x for x in _family(facts, b, (*seen, *out)) if x not in out]
    return out


def _result_types(layer, x):
    """The names of the types that a call can return, without `Task`, type arguments and `?`: one for each result of the
    overloads that take its number of arguments; None stands for a list or a tuple."""
    comp, member = x["to"].split(".", 1)
    found, count = layer.comps.get(comp, {}), len(x["site"]["args"])
    signatures = []
    for e in found.get("contract", []) + found.get("operations", []):
        params = (e.get("signature") or {}).get("parameters") or []
        many = any(p.get("modifier") == "params" for p in params)
        needed = sum(p.get("default") is None and p.get("modifier") != "params" for p in params)
        if e["name"] == member and needed <= count and (many or count <= len(params)):
            signatures.append(e["signature"])
    out = set()
    for sig in signatures or [layer.calls[cid].get("signature") or {} for cid in x["calls"]]:
        m = re.fullmatch(r"([\w.]+)\s*(?:<.*>)?\s*\??", ((sig.get("returns") or {}).get("unwrapped") or "").strip(), re.S)
        out.add(m[1].split(".")[-1] if m else None)
    return out


def _contexts(facts):
    return {n for n, t in facts["types"].items() if any(b == "DbContext" or b.endswith("DbContext") for b in t["bases"])} | set(facts.get("contexts", []))


def _state_links(cond, method, facts, domain_rules, state_props):
    """Domain rules a condition reads: the lifecycle of each state property it names, and the
    state-dependent rule at the same method."""
    out = []
    if not domain_rules:
        return out
    types = {}
    for p in facts["types"].get(method["type"], {}).get("methods", []):
        if (p["name"], p["line"]) == (method["method"], method["line"]):
            types.update({x["name"]: (x.get("type") or "").rstrip("?") for x in p["params"]})
    for name, info in (method.get("locals") or {}).items():
        if info.get("type"):
            types.setdefault(name, info["type"].rstrip("?"))
    for m in MEMBER.finditer(cond):
        key = f"{types.get(m.group('recv'), '')}.{m.group('prop')}"
        if key not in state_props:
            continue
        for rid in (f"lifecycle:{key}", f"state-dependent:{key}@{method['type']}.{method['method']}"):
            if rid in domain_rules and rid not in [x[0] for x in out]:
                out.append((rid, f"the condition reads `{key}`"))
    return out


def _point_links(file, line, domain_rules):
    out = []
    for rid, r in domain_rules.items():
        lines = {(p.get("file"), p.get("line")) for p in r.get("enforced_at", [])}
        file_of = next((p.get("file") for p in r.get("enforced_at", []) if p.get("file")), None)
        lines |= {(file_of, g.get("line")) for g in r.get("guards") or []}
        if (file, line) in lines and r["kind"] in ("invariant", "transition", "state-dependent"):
            out.append((rid, "the same enforcement point"))
    return out


def build(facts, components, domain=None, schema=None, certified=None, proposals=None, components_sha256=None, domain_sha256=None):
    """The behaviour layer's model (behaviour.json) for one codebase."""
    layer = _Layer(components, facts["types"])
    runs = _Runs(facts)
    owners = _owners(facts, runs)
    contexts = _contexts(facts)
    domain_rules = {r["id"]: r for r in (domain or {}).get("rules", [])}
    state_props = {p["key"] for p in (domain or {}).get("state_properties", [])}
    methods, overloads = {}, {}  # a method is its type, its name and its place between the overloads
    for m in facts["methods"]:
        same = overloads.setdefault((m["type"], m["method"]), [])
        methods[(m["type"], m["method"], len(same))] = m
        same.append(m)

    def holds_line(m, file, line):
        """Whether a line that is in one of the overloads of a method is in this one."""
        same = overloads[(m["type"], m["method"])]
        return len(same) == 1 or m is max((x for x in same if x["file"] == file and x["line"] <= line), key=lambda x: x["line"], default=None)

    attention, rules, sites_out, site_rules = [], {}, [], {}
    if domain is None:
        attention.append("No domain layer: run `/speccen:arch-ontology-components-domain` to link the rules to state rules.")
    writes = {}
    for rid, r in sorted(domain_rules.items()):
        if r["kind"] in ("transition", "reaction"):
            for g in r["governs"]:
                if g["type"] == "method":
                    writes.setdefault(g["ref"], []).append(r)

    def state_changes(method):
        out = []
        for r in sorted(writes.get(method, []), key=lambda r: (r["kind"] != "transition", r["id"])):
            prop = next((g["ref"] for g in r["governs"] if g["type"] == "property"), None)
            if r["kind"] == "transition":
                value = r.get("value")
            else:
                value = domain_rules.get(r.get("transition"), {}).get("value")
            change = {"rule": r["id"], "kind": r["kind"], "property": prop, "value": value, "provenance": r["provenance"]}
            if r["kind"] == "reaction":
                change["event"] = r.get("event")
            out.append(change)
        return out

    dsl_of = {}  # the DSL text comes from the facts of each record, before two places are put together
    enums = {n for n, x in layer.models.items() if x.get("kind") == "enum"}
    components_of = {n: {k for k, v in t["receivers"].items() if v.rstrip("?") in facts["types"]} for n, t in facts["types"].items()}
    in_order = lambda xs: list(dict.fromkeys(x["to"] for x in sorted(xs, key=lambda x: x["site"]["close"])))
    known = {"enums": enums, "classes": set(facts["types"]) - enums, "own": facts.get("own_members"),
             "types": {f"{x['name']}.{p['name']}": (p.get("type") or "") + "?" * bool(p.get("nullable") and not (p.get("type") or "?").endswith("?"))
                       for x in layer.models.values() for p in _all_properties(facts, layer.models, x["name"])}}

    def add(kind, subject, where=None, text=None, governs=(), enforced_at=(), site_keys=(), dsl=None, **extra):
        r = RM.make_rule(kind, subject, where=where, text=text, governs=governs, enforced_at=enforced_at)
        points = {(p.get("file"), p.get("line")) for p in rules.get(r["id"], {}).get("enforced_at", []) + r["enforced_at"]}
        new = DT.text(dict(r, **extra), **known, **(dsl or {}))
        dsl_of[r["id"]] = DT.merge(dsl_of.get(r["id"], new), new, len(points))
        if r["id"] in rules:
            old = rules[r["id"]]
            for g in r["governs"]:
                if g not in old["governs"]:
                    old["governs"].append(g)
            for p in r["enforced_at"]:
                if p not in old["enforced_at"]:
                    old["enforced_at"].append(p)
            for k in ("stops", "protects", "undoes", "always"):  # the calls of each place
                if extra.get(k) and old.get(k) is not None:
                    old[k] = sorted({*old[k], *extra[k]})
            return old
        r.update(extra)
        rules[r["id"]] = r
        for key in site_keys:
            site_rules.setdefault(key, []).append(r["id"])
        return r

    def op_governs(ms, provenance=None, reason=None):
        out = []
        for op in layer.ops_reaching(ms):
            g = {"type": "operation", "ref": op}
            if provenance:
                g["provenance"] = provenance
            if reason:
                g["reason"] = reason
            out.append(g)
        return out

    controllers = {n for n in layer.comps if facts["types"].get(n, {}).get("controller")}
    calls_from = {}
    for c in layer.calls.values():
        calls_from.setdefault(c["from"], []).append(c)

    def entered(action):
        """The operations that an action of a controller calls, itself or through other components, each with its provenance."""
        found, seen, todo = {}, {action}, [(action, "declared")]
        while todo:
            at, so_far = todo.pop(0)
            for c in sorted(calls_from.get(at, []), key=lambda c: c["id"]):
                provenance = RM.weakest([so_far, c["provenance"]])
                if c["to"] in layer.reach:
                    found[c["to"]] = provenance if c["to"] not in found else found[c["to"]]
                elif c["to"] not in seen:
                    seen.add(c["to"])
                    todo.append((c["to"], provenance))
        return [{"type": "operation", "ref": op, "provenance": p, "reason": CALLS_REASON} for op, p in sorted(found.items())]

    def call_governs(call_ids):
        return [{"type": "call", "ref": cid[len("call:"):], "provenance": layer.calls[cid]["provenance"]} for cid in call_ids]

    # ---- resolve every site to a component call
    resolved = {}
    for (t, name, n), m in methods.items():
        own = owners.get((t, name), [])
        for s in m["sites"]:
            if s["receiver"] is None:
                continue
            target = layer.resolve(s["receiver_type"], t)
            if target is None or target in contexts or target == t:
                continue
            to = f"{target}.{s['member']}"
            call_ids = [f"call:{o}->{to}" for o in own if f"call:{o}->{to}" in layer.calls]
            if not call_ids:
                attention.append(f"`{t}.{name}` at {m['file']}:{s['line']}: the call to `{to}` matches no call record of the components layer.")
                continue
            resolved[(t, name, n, s["index"])] = {"to": to, "calls": call_ids, "site": s}
            sites_out.append({"from": f"{t}.{name}", "to": to, "file": m["file"], "line": s["line"], "calls": call_ids})

    # ---- the result types that hold a fault: the declaration shows it, or a test of the code on a result of the type
    holds = {n: None for n in facts["types"] if any(facts["types"][x].get("fault") for x in _family(facts, n))}
    for (t, name, n, _), x in sorted(resolved.items()):
        tested, kinds = (x["site"].get("use") or {}).get("tests"), _result_types(layer, x)
        kind = next(iter(kinds)) if len(kinds) == 1 else None  # with more overloads, the type that the code tests is not certain
        if tested and kind and kind not in holds:
            holds[kind] = f"the code reads `{tested}` of a `{kind}` at {methods[(t, name, n)]['file']}:{x['site']['line']}; its declaration is not in the source"

    def comp_sites(*key):
        return [resolved[(*key, s["index"])] for s in methods[key]["sites"] if (*key, s["index"]) in resolved]

    # ---- gates, routes, rejects, sequences, derives per method
    answers = {}  # check → HTTP answer → the places of the guard clauses of controllers
    failures = {}  # how each overload of a method handles a failed call
    for (t, name, n), m in sorted(methods.items(), key=lambda x: x[0]):
        here = f"{t}.{name}"
        own = owners.get((t, name), [here] if m["public"] else [])
        csites = comp_sites(t, name, n)
        if not own or not csites and not m["exits"]:
            continue
        ops = op_governs(own)
        file, mine = m["file"], components_of.get(t)
        # a call on a component of the codebase that this layer does not know, for example one with two classes
        unknown = [s for s in m["sites"] if s["receiver"] in (mine or ()) and (t, name, n, s["index"]) not in resolved
                   and s["receiver_type"].rstrip("?") not in contexts]

        def links_for(cond, line):
            out = _state_links(cond, m, facts, domain_rules, state_props) + _point_links(file, line, domain_rules)
            seen, res = set(), []
            for rid, reason in out:
                if rid not in seen:
                    seen.add(rid)
                    res.append({"id": rid, "reason": reason})
            return res

        def finish(r):
            if r.get("links"):
                for link in r["links"]:
                    link["provenance"] = RM.weakest([r["provenance"], domain_rules[link["id"]]["provenance"]])
            return r

        for ci, chain in enumerate(m["chains"]):
            per_branch = {}
            for x in csites:
                if x["site"]["branch"] and x["site"]["branch"][0] == ci:
                    per_branch.setdefault(x["site"]["branch"][1], []).append(x)
            if not per_branch:
                continue
            callee_sets = {bi: tuple(sorted({x["to"] for x in xs})) for bi, xs in per_branch.items()}
            if len(per_branch) >= 2 and len(set(callee_sets.values())) > 1:
                branches = [{"when": b["when"], "line": b["line"], "calls": sorted({x["to"] for x in per_branch.get(bi, [])}),
                             **({"falls_through": b["falls_through"]} if b.get("falls_through") else {})}
                            for bi, b in enumerate(chain["branches"])]
                for b, following in zip(branches[-2::-1], branches[:0:-1]):
                    if b.get("falls_through"):
                        b["calls"] = following["calls"]
                nested = next((b["line"] for bi, b in enumerate(chain["branches"]) for s in m["sites"]
                               if b["start"] <= s["offset"] < b["end"] and (s["branch"] != [ci, bi] or s["deeper"]["branch"] or s["receiver"] is None)),
                              next((b["line"] for b, x in zip(chain["branches"], branches) if b.get("leaves") and not x["calls"]), None))
                hidden = next((b["line"] for b, x in zip(chain["branches"], branches) if b["hidden"] or b["other"]
                               or any(b["start"] <= s["offset"] < b["end"] for s in unknown)), None)
                order = [in_order(per_branch[bi]) if bi in per_branch else b["calls"] for bi, b in enumerate(branches)]
                xs = [x for v in per_branch.values() for x in v]
                r = add("route", here, text=chain["expr"],
                        governs=ops + call_governs(sorted({c for x in xs for c in x["calls"]}))
                        + [{"type": "component", "ref": c} for c in sorted({t} | {x["to"].split(".")[0] for x in xs})],
                        enforced_at=[_code(file, chain["line"], chain["expr"])],
                        site_keys=[(file, x["site"]["line"], x["to"]) for x in xs], condition=chain["expr"], branches=branches,
                        dsl={"path": chain["path"], "nested": nested, "hidden": hidden, "order": order, "components": mine},
                        links=links_for(chain["expr"], chain["line"]))
                finish(r)
                continue
            for bi, xs in per_branch.items():
                b = chain["branches"][bi]
                if chain["kind"] == "switch":
                    cond = f"{chain['expr']} == {b['when'][5:]}" if b["when"].startswith("case ") else f"{chain['expr']} matches no case"
                else:
                    cond = f"!({chain['expr']})" if b["when"] == "else" else b["when"]
                more = {}
                if chain["kind"] == "if" and (chain["branches"][1:bi] if b["when"] == "else" else bi):
                    more["earlier"] = [y["when"] for y in (chain["branches"][1:bi] if b["when"] == "else" else chain["branches"][:bi])]
                first = bi
                while chain["kind"] == "switch" and first and chain["branches"][first - 1].get("falls_through"):
                    first -= 1
                if first < bi:
                    more["shared_with"] = [f"{chain['expr']} == {y['when'][5:]}" if y["when"].startswith("case ") else
                                           f"{chain['expr']} matches no case" for y in chain["branches"][first:bi]]
                for x in xs:
                    r = add("gate", f"{here}->{x['to']}", text=cond,
                            governs=ops + call_governs(x["calls"]) + [{"type": "component", "ref": c} for c in sorted({t, x["to"].split(".")[0]})],
                            enforced_at=[_code(file, b["line"], cond)], site_keys=[(file, x["site"]["line"], x["to"])],
                            dsl={"path": x["site"]["path"], "components": mine}, condition=cond, calls=[x["to"]], links=links_for(cond, b["line"]), **more)
                    finish(r)
        for e in m["exits"]:
            if t in controllers and e["answer"]:
                answers.setdefault(_check(e["condition"]), {}).setdefault(e["answer"], []).append(f"{file}:{e['line']}")
            later = [x for x in csites if x["site"]["offset"] > e["offset"] and (not e["inner"] or x["site"]["offset"] < e["inner"][1])]
            if not later and not (t in controllers and ops and e["answer"] in (401, 403)):  # a permission guards the action itself
                continue
            # an exit of a lambda has its own rule when another exit of the method has the same condition
            again = e["inner"] and any(x is not e and x["condition"] == e["condition"] and x["inner"] != e["inner"] for x in m["exits"])
            guarded = [] if t not in controllers or ops else list({g["ref"]: g for o in own for g in entered(o) if any(
                g["ref"] == x["to"] or g["ref"] in {y["ref"] for y in entered(x["to"])} for x in later)}.values())
            r = add("reject", here, text=" ".join([e["condition"], *(sorted({x["to"] for x in later}) if again else [])]),
                    governs=ops + guarded + call_governs(sorted({c for x in later for c in x["calls"]})) + [{"type": "component", "ref": t}],
                    enforced_at=[_code(file, e["line"], e["condition"])], condition=e["condition"],
                    dsl={"path": e["path"], "components": mine}, throws=e["throws"], returns=e["returns"], stops=sorted({x["to"] for x in later}),
                    links=links_for(e["condition"], e["line"]), **({"answer": e["answer"]} if t in controllers and e["answer"] else {}))
            r["exit_line"] = e["line"]
            if e["inner"]:
                r["leaves"] = e["inner"][0]
            finish(r)
        for ti, tr in enumerate(m["tries"]):
            in_part = lambda part, i=None: [x for x in csites if x["site"]["block"] and x["site"]["block"]["try"] == ti
                                            and x["site"]["block"]["part"] == part and (i is None or x["site"]["block"]["catch"] == i)]
            # a call of an own method in a handler can call more components
            own_call = lambda part, i=None: next((s["line"] for s in m["sites"] if s["receiver"] is None and s["block"] and s["block"]["try"] == ti
                                                  and s["block"]["part"] == part and (i is None or s["block"]["catch"] == i)), None)
            unseen = lambda c: next((s["line"] for s in unknown if c["start"] <= s["offset"] < c["end"]), None)
            in_try = tr["hidden"] or unseen({"start": tr["try"][0], "end": tr["try"][1]})
            protects = in_part("try")
            later = next((x["to"] for x in protects if not x["site"].get("waits") and
                          any(((layer.calls[cid].get("signature") or {}).get("returns") or {}).get("async") for cid in x["calls"])), None)
            for i, c in enumerate(tr["catches"]):
                undo = in_part("catch", i)
                if not undo:
                    if c["silent"]:
                        guarded = _names(sorted({x["to"] for x in protects})) if protects else "no component call"
                        attention.append(f"`{here}` at {file}:{c['line']}: `{c['header']}` around {guarded} calls no component and does not rethrow.")
                    continue
                xs = protects + undo
                inner = next((x["site"]["line"] for x in xs if x["site"]["deeper"]["block"]), None)
                earlier = [k["type"] or "Exception" for k in tr["catches"][:i]]
                add("sequence", here, where="catch", text=c["header"],
                    governs=ops + call_governs(sorted({cid for x in xs for cid in x["calls"]}))
                    + [{"type": "component", "ref": cc} for cc in sorted({t} | {x["to"].split(".")[0] for x in xs})],
                    enforced_at=[_code(file, c["line"], c["header"])], site_keys=[(file, x["site"]["line"], x["to"]) for x in undo],
                    dsl={"path": tr["path"], "throws": c["throws"], "nested": inner or tr["more"] or in_try or c["more"] or own_call("catch", i) or c["hidden"] or unseen(c) or (c["line"] if c.get("unclear") else None),
                         "earlier": earlier, "later": later, "components": mine,
                         "order": {"protects": in_order(protects), "undoes": in_order(undo), "always": []}},
                    **({"filter": c["filter"]} if c.get("filter") else {}), **({"throws_other": c["throws"]} if c["throws"] else {}),
                    catches=c["type"], protects=sorted({x["to"] for x in protects}), undoes=sorted({x["to"] for x in undo}),
                    rethrows=c["rethrows"])
            if tr["finally"]:
                always = in_part("finally")
                if always:
                    xs = protects + always
                    inner = next((x["site"]["line"] for x in xs if x["site"]["deeper"]["block"]), None)
                    add("sequence", here, where="finally", text="finally",
                        governs=ops + call_governs(sorted({cid for x in xs for cid in x["calls"]}))
                        + [{"type": "component", "ref": cc} for cc in sorted({t} | {x["to"].split(".")[0] for x in xs})],
                        enforced_at=[_code(file, tr["finally"]["line"], "finally")], site_keys=[(file, x["site"]["line"], x["to"]) for x in always],
                        dsl={"path": tr["path"], "nested": inner or tr["more"] or in_try or tr["finally"]["more"] or own_call("finally") or tr["finally"]["hidden"] or unseen(tr["finally"]),
                             "later": later, "components": mine,
                             "order": {"protects": in_order(protects), "undoes": [], "always": in_order(always)}},
                        protects=sorted({x["to"] for x in protects}), always=sorted({x["to"] for x in always}))
        by_index = {x["site"]["index"]: x for x in csites}
        for x in csites:
            for i, a in enumerate(x["site"]["args"]):
                source = by_index.get(a["source"]) if a["kind"] == "local-from-call" else None
                if a["kind"] == "local-from-call" and source is None or a["kind"] not in ("local-from-call", "expression"):
                    continue
                param = layer.parameter(x["calls"], x["to"], i)
                prov = RM.weakest([layer.calls[cid]["provenance"] for cid in x["calls"]] + ["declared"])
                add("derive", f"{here}->{x['to']}.{param}",
                    governs=ops + call_governs(x["calls"]) + [{"type": "component", "ref": c} for c in sorted({t, x["to"].split(".")[0]})],
                    enforced_at=[_code(file, x["site"]["line"], a["text"], prov)], site_keys=[(file, x["site"]["line"], x["to"])],
                    dsl={"path": x["site"]["path"], "source_path": source["site"]["path"] if source else [], "changed": a.get("changed"),
                         "again": a.get("again"), "calculated": a.get("calculated"),
                         "overloads": layer.overloads(x["to"], i, len(x["site"]["args"])), "components": mine},
                    argument=a["text"], parameter=param, source=source["to"] if source else None)

        # what the method does when a call fails
        handled = []
        for x in csites:
            use, kinds = x["site"]["use"], _result_types(layer, x)
            kind = next((k for k in sorted(kinds - {None}) if k in holds), None)
            if not kind:
                continue
            at = f"`{here}` at {file}:{x['site']['line']}"
            if not kinds <= set(holds):
                attention.append(f"{at}: the scan cannot tell which overload of `{x['to']}` it calls; only some of them return a result that can hold a fault.")
                continue
            if use["does"] == "other":
                attention.append(f"{at}: the scan cannot tell what it does with a fault of `{x['to']}`.")
                continue
            if use["does"] == "ignore":
                attention.append(f"{at}: does not look at the result of `{x['to']}`, which can hold a fault.")
            handled.append((x, "fault", [], {k: use[k] for k in ("does", "to", "throws") if use.get(k)}, use.get("line") or x["site"]["line"],
                            {"nested": use.get("more")}, holds[kind]))
        for ti, tr in enumerate(m["tries"]):
            protects = [x for x in csites if x["site"]["block"] and x["site"]["block"]["try"] == ti and x["site"]["block"]["part"] == "try"]
            for i, c in enumerate(tr["catches"]):
                if not c["does"] or any(x["site"]["block"] and (x["site"]["block"]["try"], x["site"]["block"]["catch"]) == (ti, i) for x in csites):
                    continue  # the block does more, or it calls a component: that is a `sequence`
                more = {**c["does"], **({"filter": c["filter"]} if c.get("filter") else {}),
                        **({"earlier": [k["type"] or "Exception" for k in tr["catches"][:i]]} if i else {})}
                for x in protects:
                    # an exception of a call that the `try` does not wait for does not come to the `catch`
                    if not x["site"].get("waits") and any(((layer.calls[cid].get("signature") or {}).get("returns") or {}).get("async") for cid in x["calls"]):
                        continue
                    skips = next((y["to"] for y in protects if y["site"]["offset"] > x["site"]["close"]), None) if more["does"] == "ignore" else None
                    handled.append((x, "exception", [c["type"]] if c["type"] else [], more, c["line"], {"nested": tr["more"], "skips": skips}, None))
        failures.setdefault((t, here), []).extend((ops, file, mine, *x) for x in handled)

    # ---- failures: two ways for one call, also in two overloads, have the way in the id
    for (t, here), handled in failures.items():
        ways = {}
        for *_, x, on, types, how, _line, _more, _reason in handled:
            ways.setdefault((x["to"], on, *types), set()).add((how["does"], how.get("to")))
        for ops, file, mine, x, on, types, how, line, more, reason in handled:
            several = len(ways[(x["to"], on, *types)]) > 1
            add("failure", f"{here}->{x['to']}", where=on, text=" ".join([*types, *([how["does"], how.get("to") or ""] if several else [])]).strip() or None,
                governs=ops + call_governs(x["calls"]) + [{"type": "component", "ref": c} for c in sorted({t, x["to"].split(".")[0]})],
                enforced_at=[_code(file, line, {"ignore": "ignores", "return": "returns", "translate": "translates"}[how["does"]] + f" the {on}",
                                   *(("inferred", reason) if reason else ()))],
                site_keys=[(file, x["site"]["line"], x["to"])], dsl={"path": x["site"]["path"], "components": mine, **more},
                call=x["to"], on=on, types=types, **how)

    # ---- validators and request attributes
    takers = {}
    for mdl in layer.models.values():
        for e in mdl.get("exchanged", []):
            if e["direction"] == "takes":
                takers.setdefault(mdl["name"], []).append(e["method"])
    for v in facts["validators"]:
        taken = sorted(set(takers.get(v["model"], [])))
        if not taken:
            attention.append(f"Validator `{v['name']}` ({v['file']}:{v['line']}) checks `{v['model']}`, which no operation or contract method takes.")
            continue
        points = [_code(v["file"], s["line"], s["text"]) for s in v["rules"]] or [_code(v["file"], v["line"], v["name"])]
        add("reject", v["model"], where=v["name"],
            governs=[{"type": "operation", "ref": op, "provenance": "inferred", "reason": VALIDATOR_REASON} for op in taken if op in layer.ops]
            + [{"type": "method", "ref": op} for op in taken if op not in layer.ops] + [{"type": "model", "ref": v["model"]}],
            enforced_at=points, dsl={"nested": next((s["line"] for s in v["rules"] if s.get("conditional")), None)},
            validator=v["name"], checks=[s["text"] for s in v["rules"]])
    contained = {c for mdl in layer.models.values() for c in mdl.get("contains", [])}
    for mdl in sorted(layer.models.values(), key=lambda x: x["name"]):
        if mdl.get("entity") or mdl.get("kind") == "enum":
            continue
        attributed = [(p, a) for p in mdl.get("properties", []) for a in p.get("attributes", []) if a["name"] in ATTRIBUTES]
        if not attributed:
            continue
        taken = sorted(op for op in set(takers.get(mdl["name"], [])) if op in layer.ops)
        if not taken:
            if not mdl.get("exchanged") and mdl["name"] not in contained:
                attention.append(f"Model `{mdl['name']}` has validation attributes, but no operation takes it and no exchanged model contains it.")
            continue
        for p, a in attributed:
            text = f"[{a['name']}({a['arguments']})]" if a.get("arguments") else f"[{a['name']}]"
            add("reject", f"{mdl['name']}.{p['name']}", where=a["name"],
                governs=[{"type": "operation", "ref": op, "provenance": "inferred", "reason": ATTRIBUTE_REASON} for op in taken]
                + [{"type": "model", "ref": mdl["name"]}, {"type": "property", "ref": f"{mdl['name']}.{p['name']}"}],
                enforced_at=[_code(p.get("file") or mdl["file"], p.get("line") or mdl["line"], text)],
                attribute=text, model=mdl["name"], property=p["name"])

    # ---- authorization attributes, and the operations without one next to operations that have one
    contracts, open_actions = {}, {}
    for comp in layer.comps.values():
        family = [facts["types"][n] for n in _family(facts, comp["name"])]
        if not family:
            continue
        on_type = [(a, x["file"]) for x in family for a in x["access"]]
        members = {o["name"]: o for o in comp.get("operations", [])}
        if comp["name"] in controllers:  # the actions of a controller that owns no operations
            members.update({m["name"]: {} for x in family if x["kind"] != "interface" for m in x["methods"] if m["public"] and m["name"] not in members})
        for name, o in members.items():
            op = f"{comp['name']}.{name}"
            calls = [] if op in layer.reach else entered(op)
            silent = op not in layer.reach and not calls  # an action that reaches no operation
            contract = facts["types"].get((o.get("contract") or "").split(".")[0]) or family[0]
            forms = {}  # one for each overload
            for x in family:
                for meth in x["methods"]:
                    if meth["name"] == name:
                        form = forms.setdefault(tuple(p["type"] for p in meth["params"]), {"access": list(on_type), "at": None})
                        form["access"] += [(a, x["file"]) for a in meth.get("access", [])]
                        if x is contract or not form["at"]:
                            form["at"] = f"{x['file']}:{meth['line']}"
            stated = [{(a["name"], a["arguments"]) for a, _ in form["access"]} for form in forms.values()]
            for form in forms.values():
                found = {"Authorize" if a.get("class") else a["name"] for a, _ in form["access"]}
                contracts.setdefault(contract["name"], {}).setdefault(comp["name"], {})[form["at"]] = (op, found, silent)
                if silent:
                    continue
                if "AllowAnonymous" in found and comp["name"] in controllers:
                    open_actions.setdefault(comp["name"], {})[name] = form["at"]
                for a, file in form["access"]:
                    if a["name"] != "AllowAnonymous" and "AllowAnonymous" in found:
                        continue  # the framework lets each caller in
                    text = f"[{a['name']}({a['arguments']})]" if a["arguments"] else f"[{a['name']}]"
                    roles = ROLES.fullmatch(a["arguments"] or "")
                    names = [x.strip() for x in roles[1].split(",") if x.strip()] if roles else []
                    if a["name"] == "AllowAnonymous":
                        key, says = None, {"anonymous": True}
                    elif a.get("class"):
                        key, says = text, {"attribute": text, "attribute_class": a["class"]}
                    elif names or not a["arguments"]:
                        key = " || ".join(f'user.Role == "{x}"' for x in names) or "user.IsAuthenticated"
                        says = {"condition": key, "outcome": "NotAuthorized"}
                    else:
                        key, says = text, {"attribute": text}
                    if calls:
                        says["enters"] = [g["ref"] for g in calls]
                    add("permission", op, text=key,
                        governs=[*(calls or [{"type": "operation", "ref": op, "provenance": "inferred", "reason": ACCESS_REASON}]), {"type": "component", "ref": comp["name"]}],
                        enforced_at=[_code(file, a["line"], text)], dsl={"overloads": any(x != stated[0] for x in stated)}, operation=op, **says)
    for contract, classes in contracts.items():
        if any("Authorize" in found for members in classes.values() for _, found, _ in members.values()):
            for name, members in classes.items():
                count = sum(bool(found) for _, found, _ in members.values())
                within = f" in `{name}`" if len(classes) > 1 else ""
                for at, (op, found, silent) in members.items():
                    if not found and not silent:
                        attention.append(f"`{op}` at {at} has no authorization attribute; {count} of {len(members)} {'operations' if op in layer.reach else 'actions'} of `{contract}`{within} have one.")
    for name, actions in sorted(open_actions.items()):
        attention.append(f"`{name}` at {facts['types'][name]['file']}:{facts['types'][name]['line']}: `AllowAnonymous` lets each caller use "
                         f"{_names(sorted(actions))}, without a sign-in.")
    for check, places in sorted(answers.items()):
        if len(places) > 1 and {401, 403} & set(places):
            attention.append(f"The check `{check}` has different HTTP answers: "
                             + "; ".join(f"{status} at {', '.join(sorted(where))}" for status, where in sorted(places.items())) + ".")

    # ---- event handler chains
    handlers = {}
    for h in facts["events"].get("handlers", []):
        handlers.setdefault(h["event"], []).append(h)
    raised_in = {}
    for raise_ in facts["events"].get("raises", []):
        raised_in.setdefault((raise_["type"], raise_["method"]), []).append(raise_)
        for h in handlers.get(raise_["event"], []):
            handle = f"{h['name']}.Handle"
            own = owners.get((raise_["type"], raise_["method"]), [f"{raise_['type']}.{raise_['method']}"])
            chain = layer.chains.get(handle, {})
            reaction = [rid for rid, r in domain_rules.items() if r["kind"] == "reaction" and rid.endswith("=>" + raise_["event"])
                        and {"type": "method", "ref": f"{raise_['type']}.{raise_['method']}"} in r["governs"]]
            r = add("sequence", f"{raise_['event']}=>{handle}",
                    governs=op_governs(own) + [{"type": "component", "ref": h["name"]}, {"type": "method", "ref": handle},
                                               {"type": "method", "ref": f"{raise_['type']}.{raise_['method']}"}],
                    enforced_at=[_code(raise_["file"], raise_["line"], f"{raise_['verb']}(new {raise_['event']}(…))"),
                                 _code(h["file"], h["line"], f"INotificationHandler<{raise_['event']}>")],
                    event=raise_["event"], handler=handle, raised_by=f"{raise_['type']}.{raise_['method']}",
                    reaches=chain.get("reaches", []), tables=chain.get("tables", []),
                    links=[{"id": rid, "reason": "the domain reaction raises the event"} for rid in reaction])
            finish_links = r.get("links") or []
            for link in finish_links:
                link["provenance"] = RM.weakest([r["provenance"], domain_rules[link["id"]]["provenance"]])

    for r in rules.values():
        r["explanation"] = explain(r)
        r.update(dsl_of[r["id"]])

    # ---- operations
    size = {"steps": 0, "methods": set()}  # of the tree of one operation

    given = {}  # the calls of a method that gets a component as an argument: they have no place in the code of the caller
    for c in layer.calls.values():
        if c.get("given_to"):
            given.setdefault((c["from_component"], c["file"], c["line"]), {}).setdefault(c["to"], c)

    def steps(t, name, path, run=None, base=False):
        """The steps of a method, for an object of the class `run`, that can have the method from a base class."""
        size["methods"].add((t, name))
        return [i for x in runs.find(run or t, t, name, base) for n, m in enumerate(overloads.get((x, name), [])) for i in steps_of(m, (x, name, n), path, run or t)]

    def inner(t, name, path, run=None, base=False):
        """The steps of a called method. A tree with many steps shows the steps of a method one time."""
        if size["steps"] > MOST_STEPS and (t, name) in size["methods"]:
            return {"steps": [], "repeated": True}
        return {"steps": steps(t, name, path, run, base)}

    def steps_of(m, method, path, run):
        (t, name, _), items = method, []
        for line in sorted({s["line"] for s in m["sites"]}):
            for to, c in sorted(given.get((run, m["file"], line), {}).items()):
                size["steps"] += 1
                step = {"call": f"{t}.{name}->{to}", "to": to, "file": m["file"], "line": line, "given_to": c["given_to"], "rules": []}
                if state_changes(to):
                    step["state_changes"] = state_changes(to)
                items.append((line + 0.5, {**step, **({"cycle": True, "steps": []} if to in path else inner(*to.split(".", 1), path + [to]))}))
        for s in m["sites"]:
            key = (*method, s["index"])
            size["steps"] += 1
            if s["receiver"] is None:
                found = runs.find(run, t, s["member"], s.get("base", False))
                own_method = f"{found[0] if found else t}.{s['member']}"
                own = {"method": own_method, "file": m["file"], "line": s["line"],
                       **({"steps": []} if own_method in path else inner(t, s["member"], path + [own_method], run, s.get("base", False)))}
                if state_changes(own_method):
                    own["state_changes"] = state_changes(own_method)
                items.append((s["line"], own))
            elif key in resolved:
                x = resolved[key]
                to = x["to"]
                ids = sorted(set(site_rules.get((m["file"], s["line"], to), [])))
                step = {"call": f"{t}.{name}->{to}", "to": to, "file": m["file"], "line": s["line"], "rules": ids}
                if state_changes(to):
                    step["state_changes"] = state_changes(to)
                if to in path:
                    step["cycle"] = True
                    step["steps"] = []
                else:
                    step.update(inner(*to.split(".", 1), path + [to]))
                items.append((s["line"], step))
        for r in rules.values():
            if r["kind"] == "reject" and r.get("exit_line") and r["id"].split(":", 1)[1].split("#")[0] == f"{t}.{name}":
                line = next((p["line"] for p in r["enforced_at"] if p["file"] == m["file"] and holds_line(m, p["file"], p["line"])), None)
                if line:
                    items.append((line, {"exit": "throw" if r.get("throws") else "return", "condition": r["condition"],
                                         "file": m["file"], "line": line, "rules": [r["id"]]}))
        for raise_ in raised_in.get((t, name), []):
            if not holds_line(m, raise_["file"], raise_["line"]):
                continue
            for h in handlers.get(raise_["event"], []):
                handle = f"{h['name']}.Handle"
                rid = RM.rule_id("sequence", f"{raise_['event']}=>{handle}")
                items.append((raise_["line"], {"event": raise_["event"], "handler": handle, "file": raise_["file"], "line": raise_["line"],
                                               "rules": [rid], **({"steps": []} if handle in path else inner(h["name"], "Handle", path + [handle]))}))
        items.sort(key=lambda x: x[0])
        return [i for _, i in items]

    def rule_ids_in(tree, acc):
        for s in tree:
            for rid in s.get("rules", []):
                if rid not in acc:
                    acc.append(rid)
            rule_ids_in(s.get("steps", []), acc)
        return acc

    tables_of = {}
    for tbl in (schema or {}).get("tables", []):
        tables_of[f"{tbl['schema']}.{tbl['name']}"] = tbl

    def rule_tables(r):
        out = set()
        for g in r.get("governs", []):
            if g["type"] == "entity" and g["ref"] in layer.entity_table:
                out.add(layer.entity_table[g["ref"]])
            elif g["type"] == "property" and g["ref"].split(".")[0] in layer.entity_table:
                out.add(layer.entity_table[g["ref"].split(".")[0]])
            elif g["type"] == "column":
                out.add(g["ref"].rsplit(".", 1)[0])
            elif g["type"] == "table":
                out.add(g["ref"])
        return out

    operations = []
    for op in dict.fromkeys(layer.ops):  # one page for all overloads
        t, name = op.split(".", 1)
        m = methods.get((t, name, 0), {})
        size.update(steps=0, methods=set())
        tree = steps(t, name, [op])
        ids = rule_ids_in(tree, [])
        ids += sorted(rid for rid, r in rules.items() if rid not in ids and any(g["type"] == "operation" and g["ref"] == op for g in r["governs"]))
        chain = layer.chains.get(op, {})
        reach = set(layer.reach.get(op, {op}))
        reach |= {f"{tt}.{mm}" for (tt, mm), own in owners.items() for r in list(reach) if r in own}
        tables = set(chain.get("tables", []))
        play = []
        for rid, r in sorted(domain_rules.items()):
            if any(g["type"] == "operation" and g["ref"] == op for g in r["governs"]):
                play.append({"layer": "domain", "id": rid, "kind": r["kind"], "provenance": r["provenance"], "reason": "the rule names the operation"})
            elif r["kind"] == "state-dependent" and rid.rsplit("@", 1)[-1] in reach:
                play.append({"layer": "domain", "id": rid, "kind": r["kind"], "provenance": "declared", "reason": "the chain reaches its method"})
            elif r["kind"] in IN_PLAY_KINDS and rule_tables(r) & tables:
                play.append({"layer": "domain", "id": rid, "kind": r["kind"], "provenance": "inferred", "reason": TABLE_REASON})
        for tname in sorted(tables):
            tbl = tables_of.get(tname)
            if not tbl:
                continue
            for c in tbl.get("check_constraints", []):
                play.append({"layer": "data-store", "table": tname, "constraint": c["name"], "kind": "check", "text": c.get("expression", ""),
                             "provenance": "inferred", "reason": TABLE_REASON})
            for u in tbl.get("unique_constraints", []):
                play.append({"layer": "data-store", "table": tname, "constraint": u["name"], "kind": "unique", "text": ", ".join(u.get("columns", [])),
                             "provenance": "inferred", "reason": TABLE_REASON})
            for f in tbl.get("foreign_keys", []):
                ref = f.get("references", {})
                play.append({"layer": "data-store", "table": tname, "constraint": f["name"], "kind": "foreign key",
                             "text": f"({', '.join(f.get('columns', []))}) → {ref.get('schema')}.{ref.get('table')} ({', '.join(ref.get('columns', []))})",
                             "provenance": "inferred", "reason": TABLE_REASON})
        operations.append({"id": op, "component": t, "method": name, "file": m.get("file"), "line": m.get("line"),
                           "steps": tree, "rules": ids, "tables": sorted(tables), "apis": chain.get("apis", []), "in_play": play})

    flows = _Flows(facts, layer, contexts, overloads, rules, site_rules, resolved, handlers)
    for o in operations:
        o["flow"] = flows.open(*o["id"].split(".", 1))
    attention += flows.follow()

    alone = {}  # the rules that no operation reaches, per component
    for r in rules.values():
        if not any(g["type"] == "operation" for g in r["governs"]):
            name = re.split(r"[.#@]|->|=>", r["id"].split(":", 1)[1])[0]
            alone[name] = alone.get(name, 0) + 1
    alone = {"count": sum(alone.values()), "components": [{"component": k, "rules": v} for k, v in sorted(alone.items(), key=lambda x: (-x[1], x[0]))[:10]]}

    model = {"format": FORMAT, "flows": flows.found, "rule_format": RM.FORMAT, "codebase": components.get("codebase"),
             "components_sha256": components_sha256, "domain_sha256": domain_sha256,
             "data_store": components.get("data_store"), "operations": operations,
             "rules": [rules[k] for k in sorted(rules)], "sites": sorted(sites_out, key=lambda s: (s["from"], s["file"], s["line"], s["to"])),
             "needs_attention": sorted(set(attention)), "rules_on_no_operation": alone}
    for r in model["rules"]:
        r.pop("exit_line", None)
    for o in operations:
        o["explanation"] = explain_operation(model, o)
    return with_texts(model, certified, proposals)


NO_RULE = "proposals.json has a statement for `"


def with_texts(model, certified, proposals):
    """The model with the certified rules and the sentences of these two files, and without those of an earlier build."""
    rules = {r["id"]: r for r in model["rules"]}
    for r in rules.values():
        r["provenance"], r["statement"] = r.pop("provenance_in_code", r["provenance"]), None
    certified_ids = list((certified or {}).get("certified", []))
    for rid in set(certified_ids) & set(rules):
        rules[rid].update(provenance="certified", provenance_in_code=rules[rid]["provenance"])
    attention = [x for x in model["needs_attention"] if not x.startswith(NO_RULE)]
    for rid, text in sorted(((proposals or {}).get("statements", {}) or {}).items()):
        if rid in rules:
            rules[rid]["statement"] = {"text": text, "provenance": "certified" if rules[rid]["provenance"] == "certified" else "inferred"}
        else:
            attention.append(f"{NO_RULE}{rid}`, which is not a rule of this layer.")
    model["needs_attention"] = sorted(set(attention))
    model["stale"] = sorted(i for i in certified_ids if i not in rules)
    model["counts"] = {**{k: sum(r["kind"] == k for r in rules.values()) for k in KIND_ORDER}, "operations": len(model["operations"]), "rules": len(rules),
                       "needs_attention": len(model["needs_attention"]), "stale": len(model["stale"])}
    return model


# ------------------------------------------------------------------------------------------ the flows of the diagrams

class _Flows:
    """The steps of each method that an operation reaches, joined to components, rules, events and other classes.
    A flow has the id `Type.Method`, or `Type.Method#2` for the second overload, and `Base.Method@Type` when an object of
    another class runs an inherited method: that class selects the overrides. A step that runs a method has the ids of the
    flows in `opens`. A call that the components layer does not have is `"record": false` and has no rule."""

    def __init__(self, facts, layer, contexts, overloads, rules, site_rules, resolved, handlers):
        self.layer, self.contexts, self.overloads, self.site_rules, self.handlers = layer, contexts, overloads, site_rules, handlers
        self.facts, self.found, self.todo, self.missing = facts, {}, [], {}
        self.recorded = {(overloads[(t, name)][n]["file"], x["site"]["line"], x["to"]) for (t, name, n, _), x in resolved.items()}
        self.at = {}  # the rules of a method by their place
        for r in rules.values():
            subject = re.split(r"[#@]|->", r["id"].split(":", 1)[1])[0]
            for p in r["enforced_at"]:
                if p.get("file"):
                    self.at.setdefault((subject, p["file"], p["line"]), []).append(r["id"])
        self.classes = {n for n, t in facts["types"].items() if t["kind"] != "interface"}
        self.by_name = {}
        for (t, name), same in overloads.items():
            self.by_name.setdefault(name, []).extend((t, n, m) for n, m in enumerate(same) if t in self.classes)

    @staticmethod
    def _id(t, name, n, run):
        return f"{t}.{name}" + (f"#{n + 1}" if n else "") + (f"@{run}" if run != t else "")

    def _running(self, t):
        """The class of the object: for an abstract class, the only class below it that is not abstract."""
        if self.facts["types"].get(t, {}).get("abstract"):
            below = [x for x in self.classes if x != t and t in _family(self.facts, x) and not self.facts["types"][x].get("abstract")]
            return below[0] if len(below) == 1 else t
        return t

    def _overridden(self, t, name, count):
        """The classes below a class that have another version of its method."""
        return sorted(x for x in self.classes if x != t and t in _family(self.facts, x)
                      and any(m["overrides"] and (count is None or self._fits(m, count)) for m in self.overloads.get((x, name), [])))

    @staticmethod
    def _fits(m, count):
        low, high = m["arity"]
        return low <= count and (high is None or count <= high)

    def _lines(self, t):
        """A class and its base classes."""
        return [x for x in _family(self.facts, t) if x in self.classes]

    def _find(self, run, t, name, count, base=False):
        """(the class that has the method, the places of its overloads that fit), for a call in the text of `t` on an object
        of the class `run`: the nearest class above that has it, or the class below it that overrides it."""
        fit = lambda x: [n for n, m in enumerate(self.overloads.get((x, name), [])) if count is None or self._fits(m, count)]
        owner = next((x for x in self._lines(t)[base:] if fit(x)), None)
        if not base and (owner is None or len(fit(owner)) == 1):
            for x in self._lines(run):
                if x == owner:
                    break
                own = [n for n in fit(x) if self.overloads[(x, name)][n]["overrides"]]
                if own:
                    return x, own
        return owner, fit(owner) if owner else []

    def _open(self, owner, name, places, run):
        self.todo += [(owner, name, n, run) for n in places]
        return [self._id(owner, name, n, run) for n in places]

    def open(self, t, name):
        """The ids of the flows of an operation: all its overloads."""
        run = self._running(t)
        owner, places = self._find(run, t, name, None)
        return self._open(owner, name, places, run)

    def _one(self, run, t, name, count, base=False, may_be_below=False):
        """(the class that has the method, the keys of a step that runs it): `opens` when one overload fits, else `unsure`."""
        owner, places = self._find(run, t, name, count, base)
        other = [] if base or not may_be_below else self._overridden(run, name, count)
        if other:
            return owner or t, {"opens": [], "unsure": f"the scan cannot tell which class runs: {' and '.join(other[:3])}{' and more' if len(other) > 3 else ''} can override this method"}
        if len(places) > 1:
            return owner, {"opens": [], "unsure": f"the scan cannot tell which of {len(places)} overloads runs"}
        if not places:
            return t, {"opens": [], "unsure": f"the scan does not find this method in {t}"}
        return owner, {"opens": self._open(owner, name, places, run)}

    def follow(self):
        """Fill `found` with every flow that can be reached; the lines about calls without a record."""
        while self.todo:
            t, name, n, run = self.todo.pop()
            key = self._id(t, name, n, run)
            if key in self.found:
                continue
            m = self.overloads[(t, name)][n]
            self.found[key] = flow = {"method": f"{t}.{name}", "file": m["file"], "line": m["line"], "steps": []}
            for s in m["flow"]:
                step = getattr(self, "_" + s["kind"])(s, t, name, m, run)
                for x in step if isinstance(step, list) else [step] if step else []:
                    flow["steps"].append({"kind": s["kind"], "line": s["line"], "when": s["when"], **({"repeats": s["repeats"]} if s.get("repeats") else {}), **x})
        return [f"`{t}`: the components layer has no record of {len(at)} component {'call' if len(at) == 1 else 'calls'} of this class (on a "
                "component of a base class, or on a component that a method gets as an argument). The sequence diagrams show them; no rule covers them." for t, at in sorted(self.missing.items())]

    def _component(self, type_name, caller):
        """The component of a type; the type itself when more than one class has it, or only a private class of another class."""
        return self.layer.resolve(type_name, caller) or (type_name if self.layer.iface.get(type_name) else None)

    def _call(self, s, t, name, m, run):
        target = self._component(s["type"], t)
        if target is None or target in self.contexts or target in (t, run):
            return None
        to = f"{target}.{s['member']}"
        if self.layer.resolve(s["type"], t) is None:
            n = len(self.layer.iface[s["type"]])
            return {"to": to, "rules": [], "opens": [], "unsure": f"the scan cannot tell which of {n} classes runs" if n > 1 else "the only class that the scan finds is private in another class"}
        run = self._running(target)
        known = any((x, s["member"]) in self.overloads for x in self._lines(run)) or self._overridden(target, s["member"], None)
        if not known and self.layer.comps[target].get("role") == "unclassified":
            return None  # an extension method on a data object, such as `query.ToModel()`: not a call of a component
        place = (m["file"], s["line"], to)
        step = {"to": to, **({"handed": True} if s.get("handed") else {}), "record": place in self.recorded, "rules": sorted(set(self.site_rules.get(place, []))), **self._one(run, target, s["member"], s["count"], may_be_below=True)[1]}
        if not step["record"]:
            self.missing.setdefault(t, set()).add((m["file"], s["line"], to))
        return step

    def _own(self, s, t, name, m, run):
        owner, step = self._one(run, t, s["member"], s["count"], bool(s.get("base")), may_be_below=bool(self.facts["types"].get(run, {}).get("abstract")))
        return {"method": f"{owner}.{s['member']}", **({"handed": True} if s.get("handed") else {}), **step}

    def _given(self, s, t, name, m, run):
        gives = {int(i): self._component(x, t) for i, x in s["gives"].items()}
        gives = {i: x for i, x in gives.items() if x and x not in self.contexts}
        if not gives:
            return None
        on = s.get("on") or (s["class"] if s["class"] in self.classes else None)  # the type of the object, or the class
        fits = [(c, n) for c, n, x in self.by_name.get(s["member"], []) if self._fits(x, s["count"]) and (not on or on in _family(self.facts, c) or c in _family(self.facts, on))
                and all(i < len(x["takes"]) and self._component(x["takes"][i], t) == g for i, g in gives.items())]
        above = [x for x in self._lines(on) if any(c == x for c, _ in fits)] if on else []
        fits = [f for f in fits if f[0] == above[0]] if above else fits  # the nearest class that has it
        out = {"kind": "other", "method": s["member"], "gives": sorted(set(gives.values())), "opens": []}
        if len(fits) == 1:
            out.update(method=f"{fits[0][0]}.{s['member']}", opens=self._open(fits[0][0], s["member"], [fits[0][1]], on if above else fits[0][0]))
        else:
            out["unsure"] = f"the scan cannot tell which of {len(fits)} methods runs" if fits else "the scan does not find this method in the source"
        return out

    def _stop(self, s, t, name, m, run):
        at = f"{t}.{name}"
        ids = [r for r in self.at.get((at, m["file"], s["line"]), []) if r.split(":", 1)[0] in ("reject", "failure")]
        if not ids and s.get("clause"):
            ids = [r for r in self.at.get((at, m["file"], s["clause"]), []) if r.split(":", 1)[0] in ("failure", "sequence")]
        return {"ends": s["ends"], "value": s["value"], "condition": s["condition"], "rules": sorted(set(ids))}

    def _caught(self, s, t, name, m, run):
        ids = [r for r in self.at.get((f"{t}.{name}", m["file"], s["line"]), []) if r.split(":", 1)[0] in ("failure", "sequence")]
        return {"exception": s["exception"], "ignored": s["ignored"], **({"filter": s["filter"]} if s.get("filter") else {}), "rules": sorted(set(ids))}

    def _raise(self, s, t, name, m, run):
        return [{"kind": "event", "event": s["event"], "handler": f"{h['name']}.Handle", "rules": [RM.rule_id("sequence", f"{s['event']}=>{h['name']}.Handle")],
                 **self._one(h["name"], h["name"], "Handle", None)[1]} for h in self.handlers.get(s["event"], [])]


# ------------------------------------------------------------------------------------------ explain

def _check(condition):
    """The methods that a condition calls, so that the same check with other arguments is one check; the condition itself without a call."""
    calls = re.findall(r"(\w+)\s*(?:<[^<>()]*>\s*)?\(", condition)
    return " ".join(sorted(set(calls))) or condition


def explain(r):
    """One STE explanation of an integration rule, from its facts only: short active sentences, code in backticks."""
    kind, subject = r["kind"], r["id"].split(":", 1)[1].split("#")[0]
    if kind not in KIND_ORDER or kind in ("failure", "permission"):
        return DT.explanation(r)
    out = []
    if kind == "gate":
        frm, to = subject.split("->")
        earlier = r.get("earlier", [])
        out.append(f"{_c(frm)} calls {_c(to)} only when {' or '.join(_c(x) for x in r.get('shared_with', []) + [r['condition']])} is true"
                   + (f" and {_names(earlier)} {'is' if len(earlier) == 1 else 'are'} false." if earlier else "."))
    elif kind == "route":
        frm = subject
        out.append(f"{_c(frm)} chooses the next call by {_c(r['condition'])}.")
        for b in r.get("branches", []):
            calls = b["calls"]
            target = f"it calls {_names(calls)}" if calls else "it calls no component"
            if b["when"] == "else":
                out.append(f"Otherwise, {target}.")
            elif b["when"].startswith("case ") or b["when"] == "default":
                out.append(f"For {_c(b['when'])}, {target}.")
            else:
                out.append(f"When {_c(b['when'])} is true, {target}.")
    elif kind == "reject":
        if r.get("validator"):
            n = len(r.get("checks", []))
            out.append(f"{_c(r['validator'])} validates {_c(subject.split('@')[0])} with {n} {'rule' if n == 1 else 'rules'}.")
            ops = [g["ref"] for g in r["governs"] if g["type"] == "operation"]
            if ops:
                out.append(f"The {'operation' if len(ops) == 1 else 'operations'} {_names(ops)} {'takes' if len(ops) == 1 else 'take'} this model.")
        elif r.get("attribute"):
            out.append(f"{_c(r['model'] + '.' + r['property'])} has the attribute {_c(r['attribute'])}.")
            out.append("Model binding can reject a request that breaks it.")
        else:
            frm = subject
            if r.get("throws"):
                out.append(f"{_c(frm)} throws {_c(r['throws'])} when {_c(r['condition'])} is true.")
            else:
                out.append(f"{'A ' + r['leaves'] + ' in ' if r.get('leaves') else ''}{_c(frm)} returns early when {_c(r['condition'])} is true.")
            if r.get("answer"):
                out.append(f"The caller gets the HTTP answer {r['answer']} ({http.HTTPStatus(r['answer']).phrase}).")
            stops = r.get("stops", [])
            if len(stops) == 1:
                out.append(f"Then it does not call {_c(stops[0])}.")
            elif stops:
                out.append(f"Then the {len(stops)} later component calls do not happen.")
    elif kind == "sequence":
        if r.get("event"):
            out.append(f"{_c(r['raised_by'])} publishes {_c(r['event'])}. {_c(r['handler'])} handles it.")
            if r.get("reaches"):
                out.append(f"The handler reaches {_names(r['reaches'])}.")
        elif r.get("undoes") is not None:
            frm = subject.split("@")[0]
            caught = f"`{r['catches']}`" if r.get("catches") else "an error"
            protects = _names(r["protects"]) if r.get("protects") else "the guarded code"
            out.append(f"When {caught} occurs in {protects}, {_c(frm)} calls {_names(r['undoes'])}.")
            if r.get("rethrows"):
                out.append("Then it throws the error again.")
            elif r.get("throws_other"):
                out.append(f"Then it throws {_c(r['throws_other'])}.")
        else:
            frm = subject.split("@")[0]
            protects = _names(r["protects"]) if r.get("protects") else "the guarded code"
            out.append(f"After {protects}, {_c(frm)} always calls {_names(r['always'])}.")
    elif kind == "derive":
        frm, to = subject.split("->")
        callee = to.rsplit(".", 1)[0]
        out.append(f"{_c(frm)} passes {_c(r['argument'])} to {_c(callee)} as {_c(r['parameter'])}.")
        out.append(f"The value comes from {_c(r['source'])}." if r.get("source") else "The caller calculates the value.")
    return " ".join(out)


def _all_steps(tree):
    for s in tree:
        yield s
        yield from _all_steps(s.get("steps", []))


def explain_operation(model, op, rules=True):
    """One STE explanation of an operation's behaviour, built from its steps, rules and in-play facts only. Without `rules`, it has their number and not
    their sentences."""
    by_id = {r["id"]: r for r in model["rules"]}
    calls = set()

    def walk(tree):
        for s in tree:
            if s.get("to"):
                calls.add(s["to"])
            walk(s.get("steps", []))
    walk(op["steps"])
    out = [f"{_c(op['id'])} reaches {len(calls)} component {'method' if len(calls) == 1 else 'methods'}."]
    seen = set()
    for s in _all_steps(op["steps"]):
        for ch in s.get("state_changes", []):
            if ch["kind"] == "transition" and (ch["property"], ch["value"]) not in seen:
                seen.add((ch["property"], ch["value"]))
                out.append(f"It sets {_c(ch['property'])} to {_c(ch['value'])}.")
            elif ch["kind"] == "reaction" and ch.get("event") not in seen:
                seen.add(ch.get("event"))
                out.append(f"This raises {_c(ch['event'])}.")
    if rules:
        out += [by_id[rid]["explanation"] for rid in op["rules"] if rid in by_id]
    else:
        out.append(f"{len(op['rules'])} rules control it. The table of the rules explains each of them.")
    if op["tables"]:
        out.append(f"It reaches the {'table' if len(op['tables']) == 1 else 'tables'} {_names(op['tables'])}.")
    dom = sum(1 for p in op["in_play"] if p["layer"] == "domain")
    store = sum(1 for p in op["in_play"] if p["layer"] == "data-store")
    if dom or store:
        out.append(f"{dom} domain {'rule' if dom == 1 else 'rules'} and {store} data-store "
                   f"{'constraint' if store == 1 else 'constraints'} are in play.")
    if not op["rules"]:
        out.append("No integration rule controls it.")
    return " ".join(out)


# ------------------------------------------------------------------------------------------ render

def name_lists(operations):
    """Give each list of steps an id, `steps_id`: the method that it belongs to, with `~2` for a second list of the same method (another way to it can
    have a cycle, or another class that runs)."""
    ids, used = {}, {}

    def name(owner, steps):
        for s in steps:
            s.pop("steps_id", None)
            if s.get("steps"):
                s["steps_id"] = name(s.get("to") or s.get("method") or s["handler"], s["steps"])
        content = (owner, json.dumps([{k: v for k, v in s.items() if k != "steps"} for s in steps], ensure_ascii=False, sort_keys=True))
        if content not in ids:
            used[owner] = used.get(owner, 0) + 1
            ids[content] = owner + (f"~{used[owner]}" if used[owner] > 1 else "")
        return ids[content]

    for o in operations:
        o.pop("steps_id", None)
        if o["steps"]:
            o["steps_id"] = name(o["id"], o["steps"])


def size_of(steps, enough=3):
    """The number of steps in a tree; it stops to count at `enough`."""
    n = 0
    for _ in _all_steps(steps):
        n += 1
        if n >= enough:
            break
    return n


def is_shared(s):
    """Whether the steps of a step are worth a link in place of the same steps again."""
    return bool(s.get("steps_id")) and size_of(s["steps"]) >= 3


def _pack(model):
    lists = {}

    def slim(x):
        if x.get("steps_id") and x["steps_id"] not in lists:
            lists[x["steps_id"]] = None  # its place, before its own steps
            lists[x["steps_id"]] = [slim(s) for s in x["steps"]]
        return {k: v for k, v in x.items() if k != "steps"}
    operations = [{k: v for k, v in slim(o).items() if k != "explanation"} for o in model["operations"]]
    return {**model, "operations": operations, "step_lists": lists}


def unpack(document):
    """The model of a behaviour.json, as `build` gives it."""
    lists, done = document["step_lists"], {}

    def steps(x):
        at = x.get("steps_id")
        if at is None:
            return []
        if at not in done:
            done[at] = [s if s.get("exit") else {**s, "steps": steps(s)} for s in lists[at]]
        return done[at]
    model = {k: v for k, v in document.items() if k != "step_lists"}
    model["operations"] = [{**o, "steps": steps(o)} for o in document["operations"]]
    for o in model["operations"]:
        o["explanation"] = explain_operation(model, o)
    return model


def render(model):
    """The text of behaviour.json: one record on each line, so that a change of one rule is a change of one line."""
    name_lists(model["operations"])
    line = lambda x: json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    parts = []
    for k, v in sorted(_pack(model).items()):
        if v and isinstance(v, list):
            v = "[\n" + ",\n".join(f"  {line(x)}" for x in v) + "\n ]"
        elif v and k in LIST_KEYS:
            v = "{\n" + ",\n".join(f"  {line(i)}:{line(x)}" for i, x in sorted(v.items())) + "\n }"
        else:
            v = line(v)
        parts.append(f" {line(k)}:{v}")
    return "{\n" + ",\n".join(parts) + "\n}\n"


def _yaml(text):
    return json.dumps(str(text), ensure_ascii=False)


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def _front(**fields):
    return "---\n" + "".join(f"{k}: {_yaml(v)}\n" for k, v in fields.items()) + "---\n"


def _where(points):
    return "; ".join(f"`{p['file']}:{p['line']}` ({p['provenance']})" if p.get("file") else f"{p.get('text', '')} ({p['provenance']})" for p in points)


def _enc(x):
    return urllib.parse.quote(str(x), safe="")


def _entity_of(rule_id):
    return re.split(r"[.@#]", rule_id.split(":", 1)[1], maxsplit=1)[0]


def _domain_link(model, rid):
    """A domain rule id as a link to its entity page anchor, when a domain layer was read."""
    if not model.get("domain_sha256"):
        return f"`{rid}`"
    return f"[`{rid}`](../../../domain/{model['codebase']}/entities/{_entity_of(rid)}.md#r={_enc(rid)})"


def _call_link(model, qualified):
    comp = qualified.split(".", 1)[0]
    return f"[`{qualified}`](../../../components/{model['codebase']}/components/{comp}.md)"


def twice(trees):
    """The ids of the lists that these trees have more than one time."""
    seen, twice, todo = set(), set(), list(trees)
    while todo:
        for s in todo.pop():
            if is_shared(s) and s["steps_id"] in seen:
                twice.add(s["steps_id"])
                continue
            seen.add(s.get("steps_id"))
            todo.append(s.get("steps", []))
    return twice


def _step_lines(tree, depth, by_id, model=None, twice=(), shown=None):
    """`twice` has the ids of the lists that come back; the second time, a link to the first place is enough."""
    lines, shown = [], set() if shown is None else shown
    for s in tree:
        pad, first = "  " * depth, len(lines)
        tags = "".join(f" · `{rid}`" for rid in s.get("rules", []))
        if s.get("to"):
            note = " (cycle)" if s.get("cycle") else ""
            target = _call_link(model, s["to"]) if model else f"`{s['to']}`"
            how = f"gives a component to `{s['given_to']}`, which calls" if s.get("given_to") else "calls"
            lines.append(f"{pad}- {how} {target} at `{s['file']}:{s['line']}`{note}{tags}")
        elif s.get("method"):
            lines.append(f"{pad}- runs its own method `{s['method']}` at `{s['file']}:{s['line']}`")
        elif s.get("exit"):
            verb = "throws" if s["exit"] == "throw" else "returns"
            lines.append(f"{pad}- {verb} when `{s['condition']}` is true, at `{s['file']}:{s['line']}`{tags}")
        elif s.get("event"):
            lines.append(f"{pad}- publishes `{s['event']}`; `{s['handler']}` handles it, at `{s['file']}:{s['line']}`{tags}")
        for ch in s.get("state_changes", []):
            rule = _domain_link(model, ch["rule"]) if model else f"`{ch['rule']}`"
            if ch["kind"] == "transition":
                lines.append(f"{pad}  - sets `{ch['property']}` to `{ch['value']}` — {rule} ({ch['provenance']})")
            else:
                lines.append(f"{pad}  - raises `{ch['event']}` when `{ch['property']}` becomes `{ch['value']}` — {rule} ({ch['provenance']})")
        if s.get("repeated"):
            lines.append(f"{pad}  - its steps are above")
        at = s.get("steps_id")
        if at in twice:
            if at in shown:
                lines.append(f"{pad}  - [its steps are above](#s={_enc(at)})")
                continue
            shown.add(at)
            lines[first] = lines[first].replace("- ", f'- <a id="s={html.escape(at, quote=True)}"></a>', 1)
        lines += _step_lines(s.get("steps", []), depth + 1, by_id, model, twice, shown)
    return lines


def summary_page(model):
    c = model["counts"]
    by_id = {r["id"]: r for r in model["rules"]}
    lines = [_front(type="Summary", kind="ontology-behaviour", codebase=model["codebase"],
                    description=f"Integration rules of {model['codebase']}: {c['rules']} rules on {c['operations']} operations"),
             f"# Behaviour — {model['codebase']}", "",
             "The integration rules of this codebase: the business rules that control how one component calls the next. "
             "Every rule lists where the code enforces it, with its provenance. A statement is an agent's sentence "
             "(`inferred`) until the person certifies the rule. Format: `speccen.ontology.rules/1` (`skills/arch/rule-model.md`). "
             "The fenced blocks give the same rules in the rule DSL (`skills/arch/rule-dsl.md`).", "",
             f"Read from `components.json` (SHA-256 `{model['components_sha256']}`)"
             + (f" and `domain.json` (SHA-256 `{model['domain_sha256']}`)." if model["domain_sha256"] else "; no domain layer."), "",
             "| Rules | " + " | ".join(KIND_TITLES[k] for k in KIND_ORDER) + " | Operations | Needs attention |",
             "|" + "---:|" * (len(KIND_ORDER) + 3),
             f"| {c['rules']} | {' | '.join(str(c[k]) for k in KIND_ORDER)} | {c['operations']} | {c['needs_attention']} |", "",
             "## Operations", "", "| Operation | Rules | Tables | In play | Page |", "|---|---:|---|---:|---|"]
    for o in model["operations"]:
        lines.append(f"| `{o['id']}` | {len(o['rules'])} | {', '.join(f'`{t}`' for t in o['tables']) or '—'} | {len(o['in_play'])} "
                     f"| [{o['id']}](operations/{o['id']}.md) |")
    lines.append("")
    for kind in KIND_ORDER:
        rs = [r for r in model["rules"] if r["kind"] == kind]
        if not rs:
            continue
        lines += [f"## {KIND_TITLES[kind]}", "", "| Rule | Explanation | Where | Provenance |", "|---|---|---|---|"]
        for r in rs:
            lines.append(f"| <a id=\"r={html.escape(r['id'], quote=True)}\"></a>`{_cell(r['id'])}` | {_cell(r['explanation'])} | {_cell(_where(r['enforced_at']))} | {r['provenance']} |")
        lines.append("")
        lines += DT.markdown(rs)
    alone = model.get("rules_on_no_operation") or {"count": 0}
    if alone["count"]:
        more = ", ".join(f"`{x['component']}` ({x['rules']})" for x in alone["components"])
        lines += ["## Rules on no operation", "",
                  f"{alone['count']} of {c['rules']} rules {'is' if alone['count'] == 1 else 'are'} on no operation: {more}"
                  + (", and other components" if sum(x["rules"] for x in alone["components"]) < alone["count"] else "") + ".",
                  "No operation page shows these rules. The code is not used by an operation, or the scan cannot follow a call to it. So a short operation page can be incomplete.", ""]
    lines += ["## Needs attention", ""] + ([f"- {n}" for n in model["needs_attention"]] or ["Nothing."]) + [""]
    if model["stale"]:
        lines += ["## Stale certifications", ""] + [f"- `{s}`" for s in model["stale"]] + [""]
    return "\n".join(lines)


def _depends(model, r):
    return "; ".join(f"{_domain_link(model, l['id'])} ({l['provenance']})" for l in r.get("links") or []) or "—"


def _said(r):
    return r["statement"]["text"] if r.get("statement") else "—"


def operation_page(model, o):
    by_id = {r["id"]: r for r in model["rules"]}
    cb = model["codebase"]
    lines = [_front(type="Operation", kind="ontology-behaviour", codebase=cb, operation=o["id"],
                    description=f"How {o['id']} behaves: {len(o['rules'])} integration rules, {len(o['in_play'])} rules and constraints in play"),
             f"# {o['id']}", "", f"[Summary](../summary.md) · [Component](../../../components/{cb}/components/{o['component']}.md)", "",
             o["explanation"] if len(o["rules"]) <= MANY_RULES else explain_operation(model, o, rules=False), "", "## Steps", ""]
    lines += _step_lines(o["steps"], 0, by_id, model, twice([o["steps"]])) or ["No component call."]
    lines += ["", "## Rules triggering the behaviour", ""]
    rs = [by_id[i] for i in o["rules"] if i in by_id]
    if len(rs) > MANY_RULES:
        lines += [f"{len(rs)} rules control this operation. The [summary](../summary.md) has the explanation, the place, the provenance and the DSL of each rule: search for its id there.", "",
                  "| Rule | Depends on | Statement |", "|---|---|---|"]
        lines += [f"| `{_cell(r['id'])}` | {_cell(_depends(model, r))} | {_cell(_said(r))} |" for r in rs]
        rs = []
    elif rs:
        lines += ["| Rule | Kind | Explanation | Where | Provenance | Depends on | Statement |", "|---|---|---|---|---|---|---|"]
        for r in rs:
            lines.append(f"| `{_cell(r['id'])}` | {r['kind']} | {_cell(r['explanation'])} | {_cell(_where(r['enforced_at']))} | {r['provenance']} "
                         f"| {_cell(_depends(model, r))} | {_cell(_said(r))} |")
    else:
        lines.append("No integration rule controls this operation.")
    lines.append("")
    dsl = DT.markdown(rs)
    if dsl:
        lines += ["## Rules in the DSL", ""] + dsl
    lines += ["## Conditions and constraints", ""]
    conds = [r for r in rs if r.get("condition")]
    checks = [r for r in rs if r.get("validator") or r.get("attribute")]
    store = [p for p in o["in_play"] if p["layer"] == "data-store"]
    if conds or checks or store:
        lines += ["| Source | Condition or constraint | Where | Provenance |", "|---|---|---|---|"]
        for r in conds:
            lines.append(f"| `{_cell(r['id'])}` | `{_cell(r['condition'])}` | {_cell(_where(r['enforced_at']))} | {r['provenance']} |")
        for r in checks:
            text = r.get("attribute") or "; ".join(r.get("checks", []))
            lines.append(f"| `{_cell(r['id'])}` | `{_cell(text)}` | {_cell(_where(r['enforced_at']))} | {r['provenance']} |")
        store_folder = model.get("data_store")
        for p in store:
            link = f"[`{p['table']}`](../../../data-stores/{store_folder}/tables/{p['table']}.md)" if store_folder else f"`{p['table']}`"
            lines.append(f"| {link} {p['kind']} `{_cell(p['constraint'])}` | `{_cell(p['text'])}` | database | {p['provenance']} — {p['reason']} |")
    elif len(o["rules"]) <= MANY_RULES:
        lines.append("None recorded.")
    if len(o["rules"]) > MANY_RULES:
        lines += ["", "The conditions of the rules are in the [summary](../summary.md)."]
    lines += ["", "## Invariants in play", ""]
    dom = [p for p in o["in_play"] if p["layer"] == "domain"]
    if dom:
        lines += ["| Domain rule | Kind | Link provenance | Why it is in play |", "|---|---|---|---|"]
        for p in dom:
            lines.append(f"| {_cell(_domain_link(model, p['id']))} | {p['kind']} | {p['provenance']} | {p['reason']} |")
        lines += ["", f"The domain rules are on the entity pages in [the domain layer](../../../domain/{cb}/entities/)."]
    elif model["domain_sha256"] is None:
        lines.append("No domain layer was read. Run `/speccen:arch-ontology-components-domain`, then run this skill again.")
    else:
        lines.append("No domain rule is in play.")
    lines.append("")
    return "\n".join(lines)


def pages(model, targets=None):
    name_lists(model["operations"])
    out = {"summary.md": summary_page(model)}
    for o in model["operations"]:
        out[f"operations/{o['id']}.md"] = operation_page(model, o)
    return out
