#!/usr/bin/env python3
"""Build the components layer of the system ontology from scanned facts and a component taxonomy.

Standard library only. Input: the facts of scan_csharp.scan, a taxonomy (taxonomies/*.json), and
optionally the data store's schema.json, the person's certified.json and the agent's
classification.json. Output: components.json (format speccen.ontology.components/1) and its markdown pages.

Every link carries a provenance:
  declared   read from the code with its file:line — a DI registration, an explicit EF Core
             table mapping, an exact schema.json match, a literal HttpClient base address
  inferred   derived by a rule or convention, with its reason — a role from a name or folder,
             a single implementer of an unregistered interface, a DbSet-name table, a match on
             case only, a role the agent proposed in classification.json
  certified  its id is listed in certified.json (the person confirmed it)
"""

import importlib.util
import json
import pathlib
import re
import urllib.parse

_SPEC = importlib.util.spec_from_file_location("data_access_for_components", pathlib.Path(__file__).resolve().parent / "data_access.py")
_ACCESS = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_ACCESS)

FORMAT = "speccen.ontology.components/1"
ROLE_FIELDS = ("name", "recognise", "owns_operations", "accesses_data", "accesses_external", "may_call")
RECOGNISE = ("suffixes", "folders", "namespaces", "base_types")
ENGINE_DEFAULT_SCHEMA = {"postgresql": "public", "sqlserver": "dbo"}
MODEL_RECOGNISE = RECOGNISE + ("ef_entity", "kinds")
STYLE_KEYS = ("fill",)
HEX = re.compile(r"#[0-9A-Fa-f]{6}")
NOT_COMPONENT_BASES = {"IEntityTypeConfiguration", "ModelSnapshot", "Migration", "DbContextOptions", "Profile"}
MODEL_KINDS = ("class", "record", "struct", "enum")
MODEL_SUFFIXES = ("ViewModel", "Dto", "DTO", "Request", "Response", "Model", "Contract", "Command", "Result")
MAPPING_ORDER = ("snapshot", "configuration", "fluent", "attribute")
UNCLASSIFIED = "unclassified"


# ---------------------------------------------------------------------------------------- taxonomy

def load_taxonomy(path):
    """A taxonomy file, checked: every role has the fields, every may_call names a role."""
    doc = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    if not isinstance(doc, dict) or not isinstance(doc.get("name"), str) or not isinstance(doc.get("roles"), list) or not doc["roles"]:
        raise ValueError(f"{path}: a taxonomy needs a name and a non-empty roles list")
    names = [r.get("name") for r in doc["roles"] if isinstance(r, dict)]
    if len(names) != len(doc["roles"]) or len(set(names)) != len(names) or UNCLASSIFIED in names:
        raise ValueError(f"{path}: role names must be unique and not '{UNCLASSIFIED}'")
    for role in doc["roles"]:
        missing = [f for f in ROLE_FIELDS if f not in role]
        if missing:
            raise ValueError(f"{path}: role {role['name']} lacks {', '.join(missing)}")
        unknown = [k for k in role["recognise"] if k not in RECOGNISE]
        if unknown:
            raise ValueError(f"{path}: role {role['name']} has unknown recognise rules {', '.join(unknown)}")
        bad = [c for c in role["may_call"] if c not in names]
        if bad:
            raise ValueError(f"{path}: role {role['name']} may_call names unknown roles {', '.join(bad)}")
        style = role.get("style")
        if "style" in role and not (isinstance(style, dict) and set(style) <= set(STYLE_KEYS)
                                    and isinstance(style.get("fill"), str) and HEX.fullmatch(style["fill"])):
            raise ValueError(f"{path}: role {role['name']} style must be an object with a #RRGGBB fill")
        if not isinstance(role.get("visible", True), bool):
            raise ValueError(f"{path}: role {role['name']} visible must be true or false")
    rest = doc.get(UNCLASSIFIED, {})
    if not isinstance(rest, dict) or set(rest) - {"visible"} or not isinstance(rest.get("visible", True), bool):
        raise ValueError(f"{path}: {UNCLASSIFIED} must be an object with only `visible`, true or false")
    model_roles = doc.get("model_roles", [])
    if not isinstance(model_roles, list):
        raise ValueError(f"{path}: model_roles must be a list")
    seen = set()
    for role in model_roles:
        if not isinstance(role, dict) or not isinstance(role.get("name"), str) or not isinstance(role.get("recognise"), dict):
            raise ValueError(f"{path}: every model role needs a name and a recognise object")
        if role["name"] in seen or role["name"] == UNCLASSIFIED:
            raise ValueError(f"{path}: model role names must be unique and not '{UNCLASSIFIED}'")
        seen.add(role["name"])
        unknown = [k for k in role["recognise"] if k not in MODEL_RECOGNISE]
        if unknown:
            raise ValueError(f"{path}: model role {role['name']} has unknown recognise rules {', '.join(unknown)}")
    return doc


def _short(type_text):
    return (type_text or "").strip().rstrip("?").split("<", 1)[0].split(".")[-1]


def classify(t, taxonomy, base_contexts=None):
    """(role, provenance, reason) by the first role with a matching rule; base types first within a role. `base_contexts`
    has the base contexts of a context that derives from another one, so a DbContext rule names that class too."""
    bases = {_short(b) for b in t["bases"]}
    folders = t["file"].split("/")[:-1]
    segments = t["namespace"].split(".") if t["namespace"] else []
    for role in taxonomy["roles"]:
        rec = role["recognise"]
        for b in rec.get("base_types", []):
            if b in bases or any(x.endswith(b) and b == "DbContext" for x in bases):
                return role["name"], "declared", f"derives from {b}"
            if b == "DbContext" and base_contexts:
                return role["name"], "declared", f"derives from {b} through {', '.join(base_contexts)}"
        for s in rec.get("suffixes", []):
            if t["name"].endswith(s):
                return role["name"], "inferred", f"name ends in {s}"
        for f in rec.get("folders", []):
            if f in folders:
                return role["name"], "inferred", f"in folder {f}/"
        for n in rec.get("namespaces", []):
            if n in segments:
                return role["name"], "inferred", f"namespace segment {n}"
    return UNCLASSIFIED, None, "no taxonomy rule matches"


def classify_model(t, taxonomy, entity_names):
    """(role, provenance, reason) for a model by the taxonomy's model_roles; entity, kind and base-type rules are declared."""
    bases = {_short(b) for b in t["bases"]}
    folders = t["file"].split("/")[:-1]
    segments = t["namespace"].split(".") if t["namespace"] else []
    for role in taxonomy.get("model_roles", []):
        rec = role["recognise"]
        if rec.get("ef_entity") and t["name"] in entity_names:
            return role["name"], "declared", "an EF Core entity"
        if t["kind"] in rec.get("kinds", []):
            return role["name"], "declared", f"a C# {t['kind']}"
        for b in rec.get("base_types", []):
            if b in bases:
                return role["name"], "declared", f"derives from {b}"
        for x in rec.get("suffixes", []):
            if t["name"].endswith(x):
                return role["name"], "inferred", f"name ends in {x}"
        for f in rec.get("folders", []):
            if f in folders:
                return role["name"], "inferred", f"in folder {f}/"
        for n in rec.get("namespaces", []):
            if n in segments:
                return role["name"], "inferred", f"namespace segment {n}"
    return UNCLASSIFIED, None, "no model role rule matches"


# ---------------------------------------------------------------------------------------- build

def _is_component(t, entity_names, taxonomy, contexts, is_context=False):
    """A class with behaviour — dependencies, methods or a property that reads a context — or one a base-type rule names (a DbContext).
    Records, structs, enums and property-only classes are data: model candidates, not components."""
    if t["kind"] != "class" or t["name"] in entity_names:
        return False
    bases = {_short(b) for b in t["bases"]}
    if bases & NOT_COMPONENT_BASES:
        return False
    if t["dependencies"] or t["methods"] or any(_short(c["type"]) in contexts for g in t["getters"] for c in g["calls"]):
        return True
    rule_bases = {b for r in taxonomy["roles"] for b in r["recognise"].get("base_types", [])}
    return any(x == b or x.endswith(b) for x in bases for b in rule_bases) or is_context and "DbContext" in rule_bases




def _norm(name):
    return name.replace("_", "").lower()


def _resolve(type_name, components, interfaces_impl, registrations, holder=lambda name: None):
    """(target component, provenance, reason) for a dependency's declared type, or (None, None, reason). `holder` gives
    the class that holds a component as a private class, when the caller is outside it."""
    name = _short(type_name)
    if name in components:
        return name, "declared", "concrete type"
    reg = registrations.get(name)
    if reg and reg["implementation"] in components:
        return reg["implementation"], "declared", f"registered at {reg['file']}:{reg['line']}"
    impls = sorted(interfaces_impl.get(name, ()))
    if len(impls) == 1 and holder(impls[0]):
        return None, None, f"the only implementer of {name} is private in {holder(impls[0])}"
    if len(impls) == 1:
        return impls[0], "inferred", f"only implementer of {name} (not registered)"
    if impls:
        return None, None, f"{len(impls)} implementers of {name}, none registered"
    return None, None, f"{name} is not a component"


def _table_match(schema_doc, sch, table):
    if not schema_doc:
        return None, None
    names = [(o["schema"], o["name"]) for o in schema_doc.get("tables", []) + schema_doc.get("views", [])]
    if (sch, table) in names:
        return "exact", (sch, table)
    folded = [n for n in names if (n[0].lower(), n[1].lower()) == ((sch or "").lower(), table.lower())]
    if len(folded) == 1:
        return "case-only", folded[0]
    return "unmatched", None


def _chain(start, out_calls, method_tables, method_apis):
    """The methods `start` reaches through calls, whether the walk meets a cycle, and the tables and APIs at its end."""
    reaches, cycle, stack = set(), False, [(start, (start,))]
    while stack:
        node, path = stack.pop()
        for nxt in out_calls.get(node, []):
            if nxt in path:
                cycle = True
                continue
            if nxt not in reaches:
                reaches.add(nxt)
                stack.append((nxt, path + (nxt,)))
    nodes = {start} | reaches
    return {"reaches": sorted(reaches), "cycle": cycle,
            "tables": sorted({x for n in nodes for x in method_tables.get(n, [])}),
            "apis": sorted({x for n in nodes for x in method_apis.get(n, [])})}


def build(facts, taxonomy, codebase, schema=None, certified=None, classification=None, data_store=None):
    """The components layer's model (components.json) for one codebase."""
    types = facts["types"]
    roles = {r["name"]: r for r in taxonomy["roles"]}
    ef = facts["ef"]
    entity_names = {d["entity"] for d in ef["dbsets"]} | {m["entity"] for m in ef["mappings"]} | {g["entity"] for g in ef["gaps"]}
    context_names = {x for c in ef["context_types"].values() for x in (c["name"], *c["interfaces"])}
    full_name = {id(t): full for full, t in types.items()}
    comp_types = {t["name"]: t for t in sorted(types.values(), key=lambda t: (t["name"], t["namespace"]))
                  if _is_component(t, entity_names, taxonomy, context_names, full_name[id(t)] in ef["context_types"])}
    # Model candidates by key: the short name, or the full name when two candidates share a short name.
    by_short = {}
    for t in sorted(types.values(), key=lambda t: (t["name"], t["namespace"])):
        if t["name"] in comp_types or t["kind"] not in MODEL_KINDS or {_short(b) for b in t["bases"]} & NOT_COMPONENT_BASES:
            continue
        by_short.setdefault(t["name"], []).append(t)
    candidates, key_of = {}, {}
    for short, ts in by_short.items():
        for t in ts:
            full = f"{t['namespace']}.{short}" if t["namespace"] else short
            key = short if len(ts) == 1 else full
            candidates[key], key_of[full] = t, key

    def refs(type_text, ns):
        """The model keys a type text mentions; a shared short name resolves by the qualified text,
        else by the mentioning type's namespace, else to every candidate of that name."""
        out = []
        for ident in re.findall(r"[A-Za-z_][\w.]*", type_text or ""):
            short = ident.split(".")[-1]
            ts = by_short.get(short)
            if not ts:
                continue
            fulls = [f"{t['namespace']}.{short}" if t["namespace"] else short for t in ts]
            if len(fulls) > 1:
                pick = [f for f in fulls if f == ident or f.endswith("." + ident)] if "." in ident else []
                if len(pick) != 1:
                    same = [f for f in fulls if f.rsplit(".", 1)[0] == ns]
                    pick = same if len(same) == 1 else fulls
                fulls = pick
            for f in fulls:
                if key_of[f] not in out:
                    out.append(key_of[f])
        return out

    def sig(method, ns):
        return (refs(" ".join(p["type"] for p in method["params"]), ns), refs(method.get("returns"), ns))

    def signature(method, ns):
        """The full signature of a method: its text, generics, ordered parameters and return type."""
        rtype = (method.get("returns") or "").strip()
        task = re.fullmatch(r"(?:System\.Threading\.Tasks\.)?(?:Task|ValueTask)(?:\s*<\s*(.+)\s*>)?", rtype)
        unwrapped = (task.group(1).strip() if task.group(1) else None) if task else (None if rtype == "void" else rtype)
        parameters = [{"name": x["name"], "type": x["type"], "modifier": x.get("modifier"), "nullable": bool(x.get("nullable")),
                       "default": x.get("default"), "models": refs(x["type"], ns)} for x in method["params"]]
        generics = method.get("generics") or []
        text = (f"{rtype} {method['name']}" + (f"<{', '.join(generics)}>" if generics else "") + "("
                + ", ".join((f"{x['modifier']} " if x["modifier"] else "") + f"{x['type']} {x['name']}"
                            + (f" = {x['default']}" if x["default"] is not None else "") for x in parameters) + ")")
        return {"text": text, "generics": generics, "parameters": parameters,
                "returns": {"type": rtype, "unwrapped": unwrapped, "async": bool(task), "models": refs(rtype, ns)}}

    interfaces = {}
    for t in types.values():
        if t["kind"] == "interface":
            interfaces.setdefault(t["name"], []).append(t)

    def interface_of(base, ns):
        """The scanned interface a base-list entry names: by qualified text, else the mentioning namespace."""
        cands = interfaces.get(_short(base), [])
        if len(cands) > 1:
            exact = [i for i in cands if f"{i['namespace']}.{i['name']}" == base or f"{i['namespace']}.{i['name']}".endswith("." + base)]
            same = [i for i in cands if i["namespace"] == ns]
            cands = exact or same or cands
        return cands[0] if cands else None

    def contract(t):
        """The service contract: the methods of the scanned interfaces the class implements (and their base
        interfaces), declared; else the class's public methods, inferred."""
        seen, order = set(), []

        def visit(bases, ns):
            for b in bases:
                i = interface_of(b, ns)
                key = (i["namespace"], i["name"]) if i else None
                if i and key not in seen:
                    seen.add(key)
                    order.append(i)
                    visit(i["bases"], i["namespace"])
        visit(t["bases"], t["namespace"])
        if order:
            return [{"name": m["name"], "interface": i["name"], "file": m["file"], "line": m["line"], "provenance": "declared",
                     "signature": signature(m, i["namespace"])} for i in order for m in i["methods"]]
        return [{"name": m["name"], "interface": None, "file": m["file"], "line": m["line"], "provenance": "inferred",
                 "reason": "no codebase interface: public methods", "signature": signature(m, t["namespace"])}
                for m in sorted(t["methods"], key=lambda m: (m["file"], m["line"])) if m["public"]]

    def contract_link(entries, sig_):
        same = [e for e in entries if e["interface"] and e["name"] == sig_["name"]
                and [x["type"] for x in e["signature"]["parameters"]] == [x["type"] for x in sig_["parameters"]]]
        return f"{same[0]['interface']}.{same[0]['name']}" if same else None
    classification = classification or {}

    components = {}
    for name, t in comp_types.items():
        role, prov, reason = classify(t, taxonomy, ef["context_types"].get(full_name[id(t)], {}).get("chain"))
        if role == UNCLASSIFIED:
            proposal = classification.get(f"{t['namespace']}.{t['source_name']}", classification.get(name))
            if isinstance(proposal, str):
                proposal = {"role": proposal}
            if isinstance(proposal, dict) and proposal.get("role") in roles:
                role, prov = proposal["role"], "inferred"
                reason = "classification.json" + (f": {proposal['reason']}" if proposal.get("reason") else "")
        if role == UNCLASSIFIED and t["kind"] != "class":
            continue
        owns = role in roles and roles[role]["owns_operations"]
        entries = contract(t)
        components[name] = {
            "name": name, "full_name": f"{t['namespace']}.{t['source_name']}" if t["namespace"] else t["source_name"], "kind": t["kind"],
            "role": role, "role_provenance": prov, "role_reason": reason, "file": t["file"], "line": t["line"],
            "dependencies": sorted({_short(d.get("uses", d["type"])) for d in t["dependencies"]}),
            "contract": entries,
            "operations": [{"name": m["name"], "file": m["file"], "line": m["line"], "takes": sig(m, t["namespace"])[0], "returns": sig(m, t["namespace"])[1],
                            "signature": signature(m, t["namespace"]),
                            "contract": contract_link(entries, {"name": m["name"], **signature(m, t["namespace"])})}
                           for m in sorted(t["methods"], key=lambda m: (m["file"], m["line"])) if owns and m["public"]],
        }

    type_names = {t["name"] for t in types.values()}
    interfaces_impl = {}
    for name, t in comp_types.items():
        if name in components:
            for b in t["bases"]:
                if _short(b) in type_names or re.match(r"I[A-Z]", _short(b)):  # a class of a library is no interface
                    interfaces_impl.setdefault(_short(b), set()).add(name)
    registrations = {}
    for r in facts["registrations"]:
        if r.get("service"):
            registrations.setdefault(r["service"], r)
    contexts = {c["name"] for c in ef["contexts"]}
    access = _ACCESS.DataAccess(facts, registrations, entity_names)
    default_schema = {d["file"]: d["schema"] for d in ef["default_schemas"]}
    engine_default = ENGINE_DEFAULT_SCHEMA.get((schema or {}).get("engine"))

    calls, data, apis, unresolved = {}, {}, {}, []
    clients = [c for c in facts["http_clients"] if c.get("use") != "create"]
    created = {(c["file"], c["assigned_to"]): c for c in facts["http_clients"] if c.get("use") == "create"}

    def api_for(comp, field):
        t = comp_types[comp]
        hit = created.get((t["file"], field))
        if hit:
            return hit["name"], f"CreateClient(\"{hit['name']}\") at {hit['file']}:{hit['line']}"
        for c in clients:
            if c.get("implementation") == comp:
                return c["name"], f"typed client registered at {c['file']}:{c['line']}"
        return comp, "an HttpClient without a named registration"

    for name in sorted(components):
        t, comp = comp_types[name], components[name]
        links, notes = access.of(t)
        holder = lambda x, t=t: None if _ACCESS.in_reach(t, comp_types[x]) else _short(comp_types[x]["inside"][-1])
        data.update({(name, entity): link for entity, link in links.items()})
        unresolved += notes
        given = []  # the calls of a method that gets a component of this class as an argument

        def record(frm, target, member, prov, reason, loc, **more):
            cid = f"call:{frm}->{target}.{member}"
            if cid in calls:
                return
            fr, tr = comp["role"], components[target]["role"]
            allowed = None if UNCLASSIFIED in (fr, tr) else tr in roles[fr]["may_call"]
            tm = next((x for x in comp_types[target]["methods"] if x["name"] == member and x["public"]), None)
            takes, returns = sig(tm, comp_types[target]["namespace"]) if tm else ([], [])
            calls[cid] = {"id": cid, "from": frm, "to": f"{target}.{member}", "from_component": name, "to_component": target,
                          "provenance": prov, "reason": reason, "allowed": allowed, "takes": takes, "returns": returns,
                          "signature": signature(tm, comp_types[target]["namespace"]) if tm else None, **more, **loc}

        for at, m in access.public(t):
            frm = f"{name}.{m['name']}"
            fluent = {}  # the first call of a fluent chain → the provenance up to here; without an entry, the chain is not followed
            for _, where, c, bind, _ in access.calls(t, m, at):
                ctype = _short(bind.get(c["type"], c["type"]))
                loc, chain = {"file": where["file"], "line": c["line"]}, (id(where), c.get("chain"))
                if c.get("follows") and chain not in fluent:
                    continue
                before = fluent.pop(chain, None)
                if c.get("gap"):
                    if ctype and _resolve(ctype, components, interfaces_impl, registrations, holder)[2].endswith("is not a component"):
                        continue  # an extension method on data
                    line = {"from": frm, "member": c["member"], "type": ctype, "reason": f"the chain stops: {c['gap']}", **loc}
                    unresolved += [line] if line not in unresolved else []  # two overloads can run the same own method
                    continue
                if ctype in contexts or access.covers(ctype, c["member"]):
                    continue  # data access on a context (see data_access.py), not a call between components
                if ctype in ("HttpClient", "IHttpClientFactory"):
                    api, reason = api_for(name, c["receiver"])
                    key = (name, api)
                    link = apis.get(key)
                    if not link:
                        link = apis[key] = {"component": name, "api": api, "reason": reason, "methods": [], **loc}
                    if m["name"] not in link["methods"]:
                        link["methods"].append(m["name"])
                    continue
                if not c["invocation"]:
                    continue
                target, prov, reason = _resolve(ctype, components, interfaces_impl, registrations, holder)
                known = ctype.startswith("I") and reason.endswith("registered") or (c.get("lazy") or "is private in" in reason) and ctype in type_names
                reason += f", through Lazy<{ctype}>" if c.get("lazy") else ""
                if target is None:
                    if known:
                        unresolved.append({"from": frm, "member": c["member"], "type": ctype, "reason": reason, **loc})
                    continue
                if c.get("given_to"):
                    given.append((frm, target, c["member"], c["given_to"], loc))
                    continue
                if before == "inferred" and prov == "declared":
                    prov, reason = "inferred", f"{reason}; the chain before it is inferred"
                if c.get("chain") is not None:
                    fluent[chain] = prov
                for g in c.get("gives", ()):
                    for of, helper in access.runs(comp_types[target], 0, c["member"], c["count"]):
                        for member in access.on_argument(comp_types[target], of, helper, g):
                            to, _, why = _resolve(g["type"], components, interfaces_impl, registrations, holder)
                            if to:
                                given.append((frm, to, member, f"{target}.{c['member']}", loc))
                            elif why.endswith("registered"):
                                unresolved.append({"from": frm, "member": member, "type": _short(g["type"]), "reason": why, **loc})
                if target != name:
                    record(frm, target, c["member"], prov, reason, loc)
        for frm, target, member, to, loc in given:  # after the direct calls, which say more
            has = any(m["name"] == member for of, _ in access.family(comp_types[target]) for m in of["methods"])
            if has and target != name:  # else a member of `object`, or an extension method
                record(frm, target, member, "inferred", f"given to {to}, which calls it", loc, given_to=to)

    def gap(entity):
        """Why the table of an entity is not known, with its place, or None: an attribute that does not show the name, or two
        entities with one name that the code maps to different tables, so a link by name could show the wrong one."""
        mappings = [m for m in ef["mappings"] if m["entity"] == entity]
        unread = next((g for g in ef["gaps"] if g["entity"] == entity), None)
        if unread and not mappings:
            return {"entity": entity, "reason": f"the attribute [{unread['attribute']}] does not show its table: {unread['reason']}",
                    "file": unread["file"], "line": unread["line"]}
        same_name = sorted(full for full, t in types.items() if t["name"] == entity and t["kind"] in ("class", "record"))
        if len(same_name) < 2 or not mappings:
            return None
        mapped = {m["type"] for m in mappings}
        stored = {d["type"] for d in ef["dbsets"] if d["entity"] == entity and d["context"] in contexts and d["type"]}
        tables = {m["table"].lower() for m in mappings}
        schemas = {m["schema"].lower() for m in mappings if m["schema"]}
        if len(mapped) > 1 and (len(tables) > 1 or len(schemas) > 1) or None not in mapped and stored - mapped:
            return {"entity": entity, "reason": f"{' and '.join(same_name)} have the same name, and the code does not map them to the same table",
                    "file": mappings[0]["file"], "line": mappings[0]["line"]}
        return None

    def entity_table(entity, of=None):
        """Where an entity is stored: mapping (declared) or DbSet name (inferred), then matched to schema.json. `of` is the context
        of the link; without one, the context that has the DbSet."""
        if entity in gaps:
            return {"context": of, "schema": None, "table": None, "mapping_source": None, "mapping_kind": None, "mapping_provenance": None,
                    "mapping_reason": gaps[entity]["reason"], "match": None}
        sets = [d for d in ef["dbsets"] if d["entity"] == entity]
        dbset = next((d for d in sets if d["context"] in contexts), sets[0] if sets else None)
        context = of or (dbset["context"] if dbset else (ef["contexts"][0]["name"] if ef["contexts"] else None))
        mappings = sorted((m for m in ef["mappings"] if m["entity"] == entity), key=lambda m: MAPPING_ORDER.index(m["source"]))
        if mappings:
            mp = mappings[0]
            table, sch, mprov, kind = mp["table"], mp["schema"], "declared", mp["kind"]
            msrc, mreason = mp["source"], f"{mp['source']} mapping at {mp['file']}:{mp['line']}" + (f", by {mp['by']}" if mp.get("by") else "")
        else:
            name = dbset["property"] if dbset else entity
            table, sch, mprov, msrc, kind = name, None, "inferred", "convention", None
            mreason = f"EF Core convention: the DbSet name {name}" if dbset else f"EF Core convention: the entity name {name}"
        if sch is None:
            sch = next((default_schema[f] for f in access.files(context) if f in default_schema), None)
            if sch is None and engine_default:
                sch, mprov = engine_default, "inferred"
                mreason += f"; schema {engine_default} is the engine default"
        match, found = _table_match(schema, sch, table)
        if match == "case-only":
            sch, table = found
        return {"context": context, "schema": sch, "table": table, "mapping_source": msrc, "mapping_kind": kind, "mapping_provenance": mprov,
                "mapping_reason": mreason, "match": match}

    gaps = {entity: found for entity in sorted(entity_names) if (found := gap(entity))}
    data_links = []
    for (comp, entity), link in sorted(data.items()):
        if entity in gaps:
            continue  # its table is not known: reported, not guessed
        et = entity_table(entity, link["context"])
        prov = "declared" if et["mapping_provenance"] == "declared" and et["match"] in ("exact", None) and link["access"] == "declared" else "inferred"
        data_links.append({"id": f"data:{comp}->{entity}", "component": comp, "entity": entity, "context": link["context"],
                           "schema": et["schema"], "table": et["table"], "mapping_source": et["mapping_source"], "mapping_kind": et["mapping_kind"],
                           "mapping_provenance": et["mapping_provenance"], "mapping_reason": et["mapping_reason"],
                           "match": et["match"], "provenance": prov, "access_provenance": link["access"], "access_reason": link["access_reason"],
                           "methods": link["methods"], "verbs": sorted(link["verbs"]), "file": link["file"], "line": link["line"]})

    # ---- models: exchanged through component signatures, reachable through properties, and the entities
    exchanged = {}
    for name in sorted(components):
        for m in sorted(comp_types[name]["methods"], key=lambda m: (m["file"], m["line"])):
            if not m["public"]:
                continue
            takes, returns = sig(m, comp_types[name]["namespace"])
            for x in takes:
                exchanged.setdefault(x, []).append({"method": f"{name}.{m['name']}", "direction": "takes"})
            for x in returns:
                exchanged.setdefault(x, []).append({"method": f"{name}.{m['name']}", "direction": "returns"})
    selected, todo = set(), sorted(set(exchanged) | {k for k, t in candidates.items() if t["name"] in entity_names})
    while todo:
        n = todo.pop()
        if n in selected:
            continue
        selected.add(n)
        t = candidates[n]
        for ref in refs(" ".join([p["type"] for p in t["properties"]] + t["bases"]), t["namespace"]):
            if ref not in selected:
                todo.append(ref)
    schema_tables = {(o["schema"], o["name"]): o for o in (schema or {}).get("tables", []) + (schema or {}).get("views", [])}
    model_names = sorted(selected)
    page_names = {}
    for n in model_names:
        page_names[n] = n
    models = []
    for n in model_names:
        t = candidates[n]
        role, prov, reason = classify_model(t, taxonomy, entity_names)
        props = []
        for p in t["properties"]:
            q = {k: p[k] for k in ("name", "type", "nullable", "required", "accessors", "computed", "default", "attributes", "summary")}
            q["file"], q["line"] = t["file"], p["line"]
            props.append(q)
        mod = {"name": n, "full_name": f"{t['namespace']}.{t['name']}" if t["namespace"] else t["name"], "kind": t["kind"],
               "role": role, "role_provenance": prov, "role_reason": reason, "file": t["file"], "line": t["line"],
               "summary": t.get("summary"), "bases": t["bases"], "generics": t.get("generics", []),
               "properties": props, "members": t.get("members", []),
               "contains": sorted(x for x in refs(" ".join(p["type"] for p in t["properties"]), t["namespace"]) if x != n),
               "exchanged": exchanged.get(n, []), "entity": t["name"] in entity_names}
        if t["name"] in entity_names:
            et = entity_table(t["name"])
            mod.update({"schema": et["schema"], "table": et["table"], "match": et["match"],
                        "mapping_kind": et["mapping_kind"],
                        "mapping_provenance": et["mapping_provenance"], "mapping_reason": et["mapping_reason"]})
            columns = schema_tables.get((et["schema"], et["table"]), {}).get("columns", []) if et["match"] in ("exact", "case-only") else []
            colnames = [c["name"] for c in columns]
            for q in props:
                nav = refs(q["type"], t["namespace"])
                if q["computed"] or nav and candidates[nav[0]]["kind"] != "enum":
                    continue  # navigation or computed: not a column
                attr = next((a for a in q["attributes"] if a["name"] in ("Column", "ColumnAttribute") and a["arguments"]), None)
                lit = re.match(r'\s*"([^"]*)"', attr["arguments"]) if attr else None
                if lit:
                    q["column"], q["column_provenance"] = lit.group(1), "declared"
                    q["column_reason"] = "[Column] attribute" + ("" if not colnames or lit.group(1) in colnames else "; not in schema.json")
                elif colnames:
                    hit = [c for c in colnames if _norm(c) == _norm(q["name"])]
                    if len(hit) == 1:
                        q["column"], q["column_provenance"] = hit[0], ("declared" if hit[0] == q["name"] else "inferred")
                        q["column_reason"] = "same name" if hit[0] == q["name"] else "same name ignoring case and underscores"
        models.append(mod)

    model_links, linked = [], set()
    by_name = {m["name"]: m for m in models}
    for om in facts.get("object_maps", []):
        a, b = om["source"], om["target"]
        for mdl, ent in ((a, b), (b, a)):
            if ent in entity_names and mdl in by_name and mdl not in entity_names and (mdl, ent) not in linked:
                linked.add((mdl, ent))
                model_links.append({"id": f"model:{mdl}->{ent}", "model": mdl, "entity": ent, "provenance": "declared",
                                    "reason": f"AutoMapper CreateMap at {om['file']}:{om['line']}" + (" (with ReverseMap)" if om["reverse"] else ""),
                                    "file": om["file"], "line": om["line"]})
    for mdl in models:
        if mdl["entity"] or mdl["kind"] == "enum" or any(l["model"] == mdl["name"] for l in model_links):
            continue
        base = next((mdl["name"][: -len(x)] for x in MODEL_SUFFIXES if mdl["name"].endswith(x) and len(mdl["name"]) > len(x)), None)
        ent = by_name.get(base)
        if not ent or not ent["entity"]:
            continue
        mine = {_norm(p["name"]) for p in mdl["properties"]}
        theirs = {_norm(p["name"]) for p in ent["properties"]}
        smaller = min(len(mine), len(theirs))
        overlap = len(mine & theirs)
        if smaller and overlap * 2 >= smaller:
            which = "entity" if len(theirs) <= len(mine) else "model"
            model_links.append({"id": f"model:{mdl['name']}->{base}", "model": mdl["name"], "entity": base, "provenance": "inferred",
                                "reason": f"name {mdl['name']} without its suffix; {overlap} of {smaller} {which} properties shared",
                                "file": mdl["file"], "line": mdl["line"]})
    model_links.sort(key=lambda l: l["id"])

    api_links = []
    for (comp, api), link in sorted(apis.items()):
        reg = next((c for c in clients if c["name"] == api), None)
        host = urllib.parse.urlparse(reg["base_address"]).hostname if reg and reg.get("base_address") else None
        prov = "declared" if reg else "inferred"
        api_links.append({"id": f"api:{comp}->{api}", "component": comp, "api": api, "host": host, "provenance": prov,
                          "reason": link["reason"] + ("" if host else "; base address not a literal in code"),
                          "methods": link["methods"], "file": link["file"], "line": link["line"]})

    call_list = [calls[k] for k in sorted(calls)]
    comp_list = [components[k] for k in sorted(components)]
    certified_ids = list((certified or {}).get("certified", []))
    known = {x["id"] for x in call_list + data_links + api_links + model_links} | {f"role:{c['name']}" for c in comp_list + models}
    for item in call_list + data_links + api_links + model_links:
        if item["id"] in certified_ids:
            item["provenance"] = "certified"
    for c in comp_list + models:
        if f"role:{c['name']}" in certified_ids:
            c["role_provenance"] = "certified"

    chains = {}
    out_calls = {}
    for c in call_list:
        out_calls.setdefault(c["from"], []).append(c["to"])
    method_tables = {}
    for d in data_links:
        for m in d["methods"]:
            method_tables.setdefault(f"{d['component']}.{m}", []).append(f"{d['schema']}.{d['table']}")
    method_apis = {}
    for a in api_links:
        for m in a["methods"]:
            method_apis.setdefault(f"{a['component']}.{m}", []).append(a["api"])
    for comp in comp_list:
        for op in comp["operations"]:
            start = f"{comp['name']}.{op['name']}"
            chains[start] = _chain(start, out_calls, method_tables, method_apis)
    method_chains = {}
    for comp in comp_list:
        for name in [e["name"] for e in comp["contract"]] + [op["name"] for op in comp["operations"]]:
            key = f"{comp['name']}.{name}"
            if key not in method_chains:
                method_chains[key] = chains.get(key) or _chain(key, out_calls, method_tables, method_apis)
    method_chains = dict(sorted(method_chains.items()))

    role_names = [r["name"] for r in taxonomy["roles"]]
    if any(c["role"] == UNCLASSIFIED for c in comp_list):
        role_names.append(UNCLASSIFIED)
    hidden = {r["name"] for r in taxonomy["roles"] if not r.get("visible", True)} | ({UNCLASSIFIED} if not taxonomy.get(UNCLASSIFIED, {}).get("visible", True) else set())
    store = data_store or (schema or {}).get("database")
    return {
        "format": FORMAT, "codebase": codebase, "source": facts.get("root"), "taxonomy": taxonomy["name"],
        "taxonomy_description": taxonomy.get("description", ""),
        "data_store": store, "engine": (schema or {}).get("engine"), "roles": role_names,
        "may_call": {r["name"]: r["may_call"] for r in taxonomy["roles"]},
        "role_styles": {r["name"]: {"fill": r["style"]["fill"]} for r in taxonomy["roles"] if "style" in r},
        "hidden_roles": [r for r in role_names if r in hidden],
        "counts": {"components": len(comp_list), "operations": sum(len(c["operations"]) for c in comp_list),
                   "calls": len(call_list), "data_links": len(data_links), "api_links": len(api_links),
                   "unclassified": sum(1 for c in comp_list if c["role"] == UNCLASSIFIED),
                   "disallowed_calls": sum(1 for c in call_list if c["allowed"] is False),
                   "models": len(models), "model_links": len(model_links), "contract_methods": sum(len(c["contract"]) for c in comp_list)},
        "model_roles": [r["name"] for r in taxonomy.get("model_roles", [])] + ([UNCLASSIFIED] if any(m["role"] == UNCLASSIFIED for m in models) else []),
        "components": comp_list, "models": models, "model_links": model_links, "calls": call_list, "chains": chains, "method_chains": method_chains, "data_links": data_links, "api_links": api_links,
        "unresolved": sorted(unresolved, key=lambda u: (u["from"], u["member"])),
        "mapping_gaps": list(gaps.values()),
        "config_keys": facts["config"]["keys"],
        "exclude": facts["exclude"]["patterns"], "files_left_out": facts["exclude"]["files"],
        "stale_certifications": sorted(i for i in certified_ids if i not in known),
    }


# ---------------------------------------------------------------------------------------- pages

def _yaml(text):
    return json.dumps(str(text), ensure_ascii=False)


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def _front(**fields):
    return ["---"] + [f"{k}: {_yaml(v)}" for k, v in fields.items()] + ["---", ""]


def _table_ref(model, sch, table, depth, match=None):
    """A table name, linked to its data-store page only when schema.json has that table."""
    if not table:
        return "not known"
    up = "../" * depth
    if model.get("data_store") and sch and match in ("exact", "case-only"):
        return f"[`{sch}.{table}`]({up}../../data-stores/{model['data_store']}/tables/{sch}.{table}.md)"
    return f"`{sch}.{table}`" if sch else f"`{table}`"


def _access(d):
    """Why the access itself is inferred, for a row with a data link."""
    return f"; access {_cell(d['access_reason'])}" if d.get("access_provenance") == "inferred" else ""


def _prov(p):
    return p or "—"


def attention(model):
    """What needs attention, one Markdown list item for each point; the start page counts them."""
    notes = []
    for x in model["components"]:
        if x["role"] == UNCLASSIFIED:
            notes.append(f"- Unclassified: [`{x['name']}`](components/{x['name']}.md) (`{x['file']}:{x['line']}`) — no taxonomy rule matches; "
                         "classify it in `classification.json`.")
    for k in model["calls"]:
        if k["allowed"] is False:
            notes.append(f"- Call the taxonomy does not allow: `{k['from']}` → `{k['to']}` (`{k['file']}:{k['line']}`).")
    for u in model["unresolved"]:
        notes.append(f"- Unresolved call: `{u['from']}` → `{u['type']}.{u['member']}` — {u['reason']} (`{u['file']}:{u['line']}`).")
    for m in model.get("models", []):
        if m["entity"] and m.get("match") == "unmatched":
            notes.append(f"- Entity without a table: [`{m['name']}`]({_model_href(model, m['name'], 0)}) → `{m.get('schema')}.{m.get('table')}` is not in `schema.json`.")
    for g in model.get("mapping_gaps", []):
        notes.append(f"- Table not known: `{g['entity']}` has no data link — {g['reason']} (`{g['file']}:{g['line']}`).")
    for s in model["stale_certifications"]:
        notes.append(f"- Stale certification: `{s}` is in `certified.json` but no longer in the code.")
    if model.get("configuration_values_left_out"):
        notes.append(f"- {model['configuration_values_left_out']}")
    return notes


def summary_page(model):
    c = model["counts"]
    lines = _front(type="Summary", kind="codebase", codebase=model["codebase"], taxonomy=model["taxonomy"],
                   description=f"Components layer of {model['codebase']}: components by role, operations, and the tables and APIs they reach")
    lines += [f"# Codebase `{model['codebase']}`", "",
              "[Ontology index](../../index.md) · [components.json](./components.json) · [view](./view.html)", "",
              f"Taxonomy **{model['taxonomy']}**. Data store: "
              + (f"[`{model['data_store']}`](../../data-stores/{model['data_store']}/summary.md)" if model.get("data_store") else "none joined") + ".",
              "",
              f"{c['components']} components, {c['operations']} operations, {c['calls']} calls, "
              f"{c['data_links']} data links, {c['api_links']} API links, {c.get('models', 0)} models. "
              "Provenance: `declared` read from the code; `inferred` by a rule or convention (reason given); "
              "`certified` confirmed in `certified.json`.", ""]
    if model.get("exclude"):
        n = model["files_left_out"]
        lines += [f"Left out of the scan: {n} file{'' if n == 1 else 's'}, by {', '.join(f'`{x}`' for x in model['exclude'])}.", ""]
    lines += ["## Components by role", ""]
    for role in model["roles"]:
        members = [x for x in model["components"] if x["role"] == role]
        if not members:
            continue
        lines += [f"### {role}", "", "| Component | Role by | Operations | Contract | File |", "|---|---|---:|---:|---|"]
        for x in members:
            lines.append(f"| [`{x['name']}`](components/{x['name']}.md) | {_prov(x['role_provenance'])}: {_cell(x['role_reason'])} "
                         f"| {len(x['operations'])} | {len(x.get('contract', []))} | `{x['file']}:{x['line']}` |")
        lines.append("")
    lines += ["## Operations", ""]
    ops = [(x, o) for x in model["components"] for o in x["operations"]]
    if not ops:
        lines += ["None: no component has a role that owns operations.", ""]
    else:
        lines += ["| Operation | Takes | Returns | Reaches | Tables | External APIs |", "|---|---|---|---|---|---|"]
        for x, o in ops:
            key = f"{x['name']}.{o['name']}"
            ch = model["chains"][key]
            tables = ", ".join(f"`{t}`" for t in ch["tables"]) or "—"
            lines.append(f"| [`{key}`](components/{x['name']}.md#{o['name'].lower()}) | {_model_refs(o.get('takes', []), 0)} "
                         f"| {_model_refs(o.get('returns', []), 0)} | {len(ch['reaches'])} method{'' if len(ch['reaches']) == 1 else 's'}"
                         + (" (cycle)" if ch["cycle"] else "") + f" | {tables} | {', '.join(ch['apis']) or '—'} |")
        lines.append("")
    lines += ["## Data links", ""]
    if not model["data_links"]:
        lines += ["None.", ""]
    else:
        lines += ["| Component | Entity | Table | Mapping | Match | Provenance |", "|---|---|---|---|---|---|"]
        for d in model["data_links"]:
            lines.append(f"| [`{d['component']}`](components/{d['component']}.md) | `{d['entity']}` | {_table_ref(model, d['schema'], d['table'], 0, d['match'])} "
                         f"| {d['mapping_provenance']}: {_cell(d['mapping_reason'])}{_access(d)} | {d['match'] or 'no data store'} | {d['provenance']} |")
        lines.append("")
    lines += ["## External API links", ""]
    if not model["api_links"]:
        lines += ["None.", ""]
    else:
        lines += ["| Component | API | Host | Provenance |", "|---|---|---|---|"]
        for a in model["api_links"]:
            lines.append(f"| [`{a['component']}`](components/{a['component']}.md) | `{a['api']}` | {a['host'] or '—'} | {a['provenance']}: {_cell(a['reason'])} |")
        lines.append("")
    lines += ["## Models", ""]
    if not model.get("models"):
        lines += ["None.", ""]
    else:
        lines += ["Types exchanged between components, those reachable from them through properties, and the EF Core entities.", ""]
        for role in model.get("model_roles", []):
            members = [m for m in model["models"] if m["role"] == role]
            if not members:
                continue
            lines += [f"### {role}", "", "| Model | Kind | Properties or members | Exchanged by | Entity / table | File |", "|---|---|---:|---|---|---|"]
            for m in members:
                ex = ", ".join(sorted({f"`{e['method']}`" for e in m["exchanged"]})) or "—"
                links = [l for l in model["model_links"] if l["model"] == m["name"]]
                where = (_table_ref(model, m.get("schema"), m.get("table"), 0, m.get("match")) if m["entity"]
                         else ", ".join(f"[`{l['entity']}`]({_model_href(model, l['entity'], 0)}) ({l['provenance']})" for l in links) or "—")
                count = len(m["members"]) if m["kind"] == "enum" else len(m["properties"])
                lines.append(f"| [`{m['name']}`]({_model_href(model, m['name'], 0)}) | {m['kind']} | {count} | {ex} | {where} | `{m['file']}:{m['line']}` |")
            lines.append("")
    lines += ["## Needs attention", ""]
    notes = attention(model)
    lines += (notes or ["Nothing."]) + [""]
    if model["config_keys"]:
        lines += ["## Configuration keys", "", "Key names only; values are never recorded.", "",
                  ", ".join(f"`{k}`" for k in model["config_keys"]), ""]
    return "\n".join(lines).rstrip("\n") + "\n"


def component_page(model, comp):
    name = comp["name"]
    lines = _front(type="Component", id=comp["full_name"], kind="component", role=comp["role"], codebase=model["codebase"],
                   description=f"{comp['role']} {name}: operations, calls and links")
    lines += [f"# `{name}` — {comp['role']}", "", "[Summary](../summary.md) · [view](../view.html#c=" + name + ")", "",
              f"- Type: `{comp['full_name']}` ({comp['kind']}) at `{comp['file']}:{comp['line']}`",
              f"- Role: {comp['role']} — {_prov(comp['role_provenance'])}: {comp['role_reason']} (id `role:{name}`)",
              f"- Dependencies: {', '.join(f'`{d}`' for d in comp['dependencies']) or 'none'}", ""]
    contract = comp.get("contract", [])
    lines += ["## Service contract", ""]
    if not contract:
        lines += ["None.", ""]
    else:
        if all(e["provenance"] == "inferred" for e in contract):
            lines += [f"Inferred: {contract[0]['reason']}.", ""]
        for e in contract:
            sg = e["signature"]
            used = sorted({k for x in sg["parameters"] for k in x["models"]} | set(sg["returns"]["models"]))
            lines.append(f"- `{sg['text']}` — {('`' + e['interface'] + '`') if e['interface'] else 'no interface'} · "
                         f"`{e['file']}:{e['line']}` · {e['provenance']}" + (f" · models {_model_refs(used, 1)}" if used else ""))
        lines.append("")
    if comp["operations"]:
        lines += ["## Operations", ""]
        for o in comp["operations"]:
            key = f"{name}.{o['name']}"
            ch = model["chains"][key]
            lines += [f"### {o['name']}", "", f"`{o['file']}:{o['line']}`" + (" · the chain has a cycle" if ch["cycle"] else ""), "",
                      *([f"- Signature: `{o['signature']['text']}`"] if o.get("signature") else []),
                      *([f"- Contract: `{o['contract']}`"] if o.get("contract") else []),
                      f"- Takes: {_model_refs(o.get('takes', []), 1)}", f"- Returns: {_model_refs(o.get('returns', []), 1)}",
                      f"- Reaches: {', '.join(f'`{r}`' for r in ch['reaches']) or 'nothing'}",
                      f"- Tables: {', '.join(f'`{t}`' for t in ch['tables']) or 'none'}",
                      f"- External APIs: {', '.join(f'`{a}`' for a in ch['apis']) or 'none'}", ""]
    out = [k for k in model["calls"] if k["from_component"] == name]
    inc = [k for k in model["calls"] if k["to_component"] == name]
    for title, items in (("Calls out", out), ("Calls in", inc)):
        lines += [f"## {title}", ""]
        if not items:
            lines += ["None.", ""]
            continue
        lines += ["| From | To | Provenance | Allowed | At | Id |", "|---|---|---|---|---|---|"]
        for k in items:
            allowed = {True: "yes", False: "**no**", None: "—"}[k["allowed"]]
            lines.append(f"| `{k['from']}` | `{k['to']}` | {k['provenance']}: {_cell(k['reason'])} | {allowed} | `{k['file']}:{k['line']}` | `{k['id']}` |")
        lines.append("")
    data = [d for d in model["data_links"] if d["component"] == name]
    if data:
        lines += ["## Data", "", "| Entity | Table | Methods | Provenance | At | Id |", "|---|---|---|---|---|---|"]
        for d in data:
            lines.append(f"| `{d['entity']}` | {_table_ref(model, d['schema'], d['table'], 1, d['match'])} | {', '.join(d['methods'])} "
                         f"| {d['provenance']}: {_cell(d['mapping_reason'])}; match {d['match'] or 'n/a'}{_access(d)} | `{d['file']}:{d['line']}` | `{d['id']}` |")
        lines.append("")
    api = [a for a in model["api_links"] if a["component"] == name]
    if api:
        lines += ["## External APIs", "", "| API | Host | Methods | Provenance | At | Id |", "|---|---|---|---|---|---|"]
        for a in api:
            lines.append(f"| `{a['api']}` | {a['host'] or '—'} | {', '.join(a['methods'])} | {a['provenance']}: {_cell(a['reason'])} "
                         f"| `{a['file']}:{a['line']}` | `{a['id']}` |")
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def _model_href(model, name, depth):
    return "../" * depth + f"models/{name}.md"


def _model_refs(names, depth):
    return ", ".join(f"[`{n}`]({'../' * depth}models/{n}.md)" for n in names) or "—"


def _attr_text(a):
    return f"[{a['name']}]" if a["arguments"] is None else f"[{a['name']}({a['arguments']})]"


def model_page(model, m):
    name = m["name"]
    lines = _front(type="Model", id=m["full_name"], kind="model", role=m["role"], codebase=model["codebase"],
                   description=f"{m['role']} {name}: " + (f"{len(m['members'])} members" if m["kind"] == "enum" else f"{len(m['properties'])} properties")
                   + (f"; table {m.get('schema')}.{m.get('table')}" if m["entity"] and m.get("table") else ""))
    lines += [f"# `{name}` — {m['role']}", "", "[Summary](../summary.md) · [view](../view.html#m=" + name + ")", ""]
    if m.get("summary"):
        lines += [f"> {m['summary']}", ""]
    lines += [f"- Type: `{m['full_name']}` ({m['kind']}" + (f"<{', '.join(m['generics'])}>" if m["generics"] else "") + f") at `{m['file']}:{m['line']}`",
              f"- Role: {m['role']} — {_prov(m['role_provenance'])}: {m['role_reason']} (id `role:{name}`)"]
    if m["bases"]:
        lines.append(f"- Base types: {', '.join(f'`{b}`' for b in m['bases'])}")
    if m["entity"] and not m.get("table"):
        lines.append(f"- Entity; its table is not known: {m.get('mapping_reason')}")
    elif m["entity"]:
        lines.append(f"- Entity stored in {_table_ref(model, m.get('schema'), m.get('table'), 1, m.get('match'))} — "
                     f"{m.get('mapping_provenance')}: {m.get('mapping_reason')}; match {m.get('match') or 'n/a'}")
    for l in model["model_links"]:
        if l["model"] == name:
            lines.append(f"- Maps to entity [`{l['entity']}`]({l['entity']}.md) — {l['provenance']}: {l['reason']} (id `{l['id']}`)")
        if l["entity"] == name:
            lines.append(f"- Mapped from model [`{l['model']}`]({l['model']}.md) — {l['provenance']}: {l['reason']} (id `{l['id']}`)")
    if m["contains"]:
        lines.append(f"- Contains: {', '.join(f'[`{x}`]({x}.md)' for x in m['contains'])}")
    lines.append("")
    if m["kind"] == "enum":
        lines += ["## Members", "", "| Member | Value |", "|---|---|"]
        lines += [f"| `{x['name']}` | {x['value'] if x['value'] is not None else '—'} |" for x in m["members"]]
        lines.append("")
    else:
        lines += ["## Properties", ""]
        if not m["properties"]:
            lines += ["None.", ""]
        else:
            head = "| Property | Type | Required | Access | Default | Attributes |" + (" Column |" if m["entity"] else "")
            lines += [head, "|---" * (7 if m["entity"] else 6) + "|"]
            for p in m["properties"]:
                req = "required" if p["required"] else ("nullable" if p["nullable"] else "—")
                acc = "computed" if p["computed"] else " ".join(p["accessors"])
                typ = p["type"] + ("?" if p["nullable"] else "")
                row = (f"| `{p['name']}` | `{_cell(typ)}` | {req} | {acc} | {('`' + _cell(p['default']) + '`') if p['default'] else '—'} "
                       f"| {' '.join('`' + _cell(_attr_text(a)) + '`' for a in p['attributes']) or '—'} |")
                if m["entity"]:
                    row += (f" `{p['column']}` ({p['column_provenance']}: {p['column_reason']}) |" if p.get("column") else " — |")
                lines.append(row)
            lines.append("")
            notes = [p for p in m["properties"] if p.get("summary")]
            if notes:
                lines += ["### Property notes", ""] + [f"- `{p['name']}` — {p['summary']}" for p in notes] + [""]
    lines += ["## Exchanged", ""]
    if not m["exchanged"]:
        lines += ["Not in a component signature: reached through another model's properties" + (", or an entity." if m["entity"] else "."), ""]
    else:
        lines += ["| Method | Direction |", "|---|---|"]
        lines += [f"| `{e['method']}` | {e['direction']} |" for e in m["exchanged"]]
        lines.append("")
    return "\n".join(lines).rstrip("\n") + "\n"


def pages(model):
    """{relative path: text} for summary.md, components/<Name>.md and models/<Name>.md."""
    out = {"summary.md": summary_page(model)}
    for comp in model["components"]:
        out[f"components/{comp['name']}.md"] = component_page(model, comp)
    for m in model.get("models", []):
        out[f"models/{m['name']}.md"] = model_page(model, m)
    return out


def render(model):
    return json.dumps(model, indent=2, ensure_ascii=False, sort_keys=False) + "\n"

