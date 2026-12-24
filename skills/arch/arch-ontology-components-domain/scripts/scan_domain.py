#!/usr/bin/env python3
"""Statement facts of a C# codebase for the domain layer, read as text — without building it.

    python scan_domain.py <source-folder>      print the facts as JSON (configuration values left out)

Standard library only. It loads the components skill's scanner (scan_csharp.py) by path and uses its
text helpers (mask, match_brace, match_paren, _members, Source, TYPE_DECL, …), so both skills read C#
the same way; scan_csharp.py itself is not changed. A fact is reported only where a pattern states it
with certainty, at its file:line. Facts:

  base        scan_csharp.scan(root): types with properties and attributes, DbSets, registrations,
              configuration keys (values only in memory, for the leak check)
  methods     per type and method: parameters, local variable types (declared, or `var x = …<DbSet>…`)
  writes      `<receiver>.<Property> = <value>;` and `new <Type> { <Property> = <value> }` in method
              bodies, with the value's kind (literal, member, parameter, other), the conditions of the
              enclosing if / else if / case, and the guard clauses `if (…) throw new X(…)` before it; `path`
              has every condition that must hold, or says why the code does not show it (_path)
  conditions  `switch (<receiver>.<Property>)` and `if (… <receiver>.<Property> ==|!= <value> …)`
  ef          HasQueryFilter, HasCheckConstraint, HasConversion, HasDefaultValue(Sql),
              HasComputedColumnSql, IsConcurrencyToken, IsRowVersion, ValueGeneratedOn…
  save_hooks  SaveChanges / SaveChangesAsync overrides on a DbContext, and save interceptors, with
              the writes in them and the entity types they name
  events      event types (INotification), handlers (INotificationHandler<T>), and raises
              (`.Publish|Send|AddDomainEvent|Raise(new <Event>(…))`)
"""

import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCAN_CSHARP = HERE.parent.parent / "arch-ontology-components" / "scripts" / "scan_csharp.py"
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
ASSIGN = re.compile(r"(?<![\w.])(?P<recv>" + IDENT + r"(?:\s*!)?(?:\s*\.\s*" + IDENT + r"(?:\s*!)?)*)\s*\.\s*(?P<prop>" + IDENT + r")\s*=(?![=>])")
INIT = re.compile(r"\bnew\s+(?P<type>" + IDENT + r")\s*(?:\(\s*\))?\s*\{")
GUARD = re.compile(r"\bif\s*\(")
THROW = re.compile(r"\s*\{?\s*throw\s+new\s+(?P<type>[\w.]+)")
SWITCH = re.compile(r"\bswitch\s*\(\s*(?P<recv>" + IDENT + r")\s*!?\s*\.\s*(?P<prop>" + IDENT + r")\s*\)")
CASE = re.compile(r"\bcase\s+(?:" + IDENT + r"\s*\.\s*)?(?P<val>" + IDENT + r"|\"[^\"]*\")\s*:")
COMPARE = re.compile(r"(?<![\w.])(?P<recv>" + IDENT + r")\s*!?\s*\.\s*(?P<prop>" + IDENT + r")\s*(?P<op>==|!=)\s*(?P<val>(?:" + IDENT + r"\s*\.\s*)?" + IDENT + r"|\"[^\"]*\")")
LOCAL_DECL = re.compile(r"(?<![\w.<])(?P<type>" + IDENT + r")\??\s+(?P<name>" + IDENT + r")\s*=(?![=>])")
LOCAL_VAR_DBSET = re.compile(r"\bvar\s+(?P<name>" + IDENT + r")\s*=\s*(?:await\s+)?" + IDENT + r"\s*\.\s*(?P<set>" + IDENT + r")\s*\.")
FOREACH = re.compile(r"\bforeach\s*\(\s*var\s+(?P<name>" + IDENT + r")\s+in\s+(?P<src>[^)]*)\)")
ENTRIES = re.compile(r"\bEntries\s*<\s*(?P<type>" + IDENT + r")\s*>")
RAISE = re.compile(r"\.\s*(?P<verb>Publish|Send|AddDomainEvent|Raise)\s*\(\s*new\s+(?P<event>" + IDENT + r")\s*\(")
ENTITY_CALL = re.compile(r"\.\s*Entity\s*<\s*(?P<entity>[\w.]+)\s*>\s*\(\s*\)")
PROPERTY_CALL = re.compile(r"\.\s*Property\s*\(\s*" + IDENT + r"\s*=>\s*" + IDENT + r"\s*\.\s*(?P<prop>" + IDENT + r")\s*\)")
HEAD = re.compile(r"(?:foreach|for|while|using|lock|switch)\s*\(")
ANY_SWITCH = re.compile(r"\bswitch\s*\(")
CASE_LABEL = re.compile(r"\b(?:case\s+(?P<val>[^:]+?)|(?P<default>default))\s*:")
LEAVE = re.compile(r"\b(?P<word>return|throw|goto|continue)\b")
LAST = re.compile(r"(?:^|[;{}])\s*(?P<word>return|throw|goto|continue|break)\b[^;{}]*(?:\{[^{}]*\}[^;{}]*)*;\s*$")
KEYWORDS = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "return", "new", "await", "throw", "var",
            "case", "else", "do", "try", "finally", "yield", "in", "out", "ref", "is", "as", "default", "public", "private",
            "protected", "internal", "static", "readonly", "const"}


def _load_csharp():
    spec = importlib.util.spec_from_file_location("scan_csharp_for_domain", SCAN_CSHARP)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CS = _load_csharp()


def _short(type_text):
    return CS.short(type_text) if type_text else type_text


def _squash(text):
    return " ".join(text.split())


def _statement_end(s, start, limit):
    """Offset of the `;` that ends the expression starting at start, skipping nested brackets."""
    depth = 0
    for k in range(start, limit):
        c = s[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                return k
            depth -= 1
        elif c in ";," and depth == 0:
            return k
    return limit


def _value(src, start, end, params):
    """The value text of an assignment and its kind: literal, member (X.Y), parameter or other."""
    text = _squash(src.code[start:end]).rstrip(";").strip()
    m = re.fullmatch(r'"([^"\\]*)"', text)
    if m:
        return text, "literal", m.group(1)
    if re.fullmatch(r"-?\d+(?:\.\d+)?[mMdDfFlL]?|true|false", text):
        return text, "literal", text
    m = re.fullmatch(r"(" + IDENT + r")\s*\.\s*(" + IDENT + r")", text)
    if m:
        return text, "member", {"type": m.group(1), "member": m.group(2)}
    if text in params:
        return text, "parameter", text
    return text, "other", None


def _enclosing(s, span, offset):
    """Brace offsets that enclose offset inside the method span, outermost first."""
    stack = []
    for k in range(span[0], offset):
        if s[k] == "{":
            stack.append(k)
        elif s[k] == "}" and stack:
            stack.pop()
    return stack


def _header(s, brace, floor):
    """The text before a block's opening brace, back to the previous statement boundary."""
    k = brace - 1
    depth = 0
    while k > floor:
        c = s[k]
        if c == ")":
            depth += 1
        elif c == "(":
            depth -= 1
        elif c in ";{}" and depth == 0:
            break
        k -= 1
    return k + 1


def _condition(src, start, limit):
    """The condition text of `if (…)` found at or after start (before limit), and its line."""
    m = GUARD.search(src.struct, start, limit)
    if not m:
        return None
    close = CS.match_paren(src.struct, m.end() - 1)
    return {"text": _squash(src.code[m.end():close]), "line": src.line(m.start()), "end": close}


def _skip_ws(s, k, limit):
    while k < limit and s[k].isspace():
        k += 1
    return k


def _word_at(s, k, word):
    return s.startswith(word, k) and (k + len(word) >= len(s) or not (s[k + len(word)].isalnum() or s[k + len(word)] == "_"))


def _body_end(s, start, limit):
    """End offset (exclusive) of the statement or block that starts at start."""
    if start < limit and s[start] == "{":
        return CS.match_brace(s, start) + 1
    if _word_at(s, start, "if"):
        return _if_end(s, start, limit)
    m = HEAD.match(s, start, limit)
    if m:
        return _body_end(s, _skip_ws(s, CS.match_paren(s, m.end() - 1) + 1, limit), limit)
    return _statement_end(s, start, limit) + 1


def _if_end(s, at, limit):
    open_paren = s.index("(", at)
    k = _skip_ws(s, CS.match_paren(s, open_paren) + 1, limit)
    k = _body_end(s, k, limit)
    j = _skip_ws(s, k, limit)
    if _word_at(s, j, "else"):
        return _body_end(s, _skip_ws(s, j + 4, limit), limit)
    return k


def _chains(src, span):
    """if / else if / else chains and switch statements in a method body, each branch with its span; `leaves` when
    the branch has a `return` or a `throw`."""
    s, code, out = src.struct, src.code, []
    for m in GUARD.finditer(s, span[0], span[1]):
        if re.search(r"\belse\s*$", s[span[0]:m.start()]):
            continue
        branches, k = [], m.start()
        while True:
            open_paren = s.index("(", k)
            close = CS.match_paren(s, open_paren)
            body = _skip_ws(s, close + 1, span[1])
            end = _body_end(s, body, span[1])
            branches.append({"when": _squash(code[open_paren + 1:close]), "line": src.line(k), "at": k, "start": body, "end": end})
            j = _skip_ws(s, end, span[1])
            if not _word_at(s, j, "else"):
                break
            j = _skip_ws(s, j + 4, span[1])
            if _word_at(s, j, "if"):
                k = j
                continue
            branches.append({"when": "else", "line": src.line(j), "at": j, "start": j, "end": _body_end(s, j, span[1])})
            break
        out.append({"kind": "if", "line": src.line(m.start()), "expr": branches[0]["when"], "branches": branches})
    for m in ANY_SWITCH.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        brace = s.find("{", close)
        if brace < 0 or brace >= span[1]:
            continue
        end = CS.match_brace(s, brace)
        labels = [c for c in CASE_LABEL.finditer(s, brace + 1, end) if not _enclosing(s, (brace + 1, c.start()), c.start())]
        branches = []
        for i, c in enumerate(labels):
            stop = labels[i + 1].start() if i + 1 < len(labels) else end
            when = "default" if c.group("default") else "case " + _squash(code[c.start("val"):c.end("val")])
            branches.append({"when": when, "line": src.line(c.start()), "at": c.start(), "start": c.end(), "end": stop})
        # a label with nothing after it runs the code of the next label
        for b, following in zip(branches, branches[1:]):
            if not s[b["start"]:b["end"]].strip():
                b["falls_through"] = following["when"]
        out.append({"kind": "switch", "line": src.line(m.start()), "expr": _squash(code[m.end():close]), "branches": branches})
    for b in (b for c in out for b in c["branches"]):
        if re.search(r"\b(?:return|throw)\b", s[b["start"]:b["end"]]):
            b["leaves"] = True
    return out


def _around(chains, offset):
    """The conditions of the `if` branches and the `case` sections that hold an offset, the outer one first.
    An `if` branch: {line, terms: [[negated, condition], …]}. A section: {line, switch, labels}. A place whose
    condition the code does not show in one of these forms: {line, gap}."""
    out = []
    for c in sorted(chains, key=lambda c: c["branches"][0]["at"] if c["branches"] else 0):
        for i, b in enumerate(c["branches"]):
            if not b["start"] <= offset < b["end"]:
                continue
            if c["kind"] == "if":
                terms = [[True, x["when"]] for x in c["branches"][:i]] + ([] if b["when"] == "else" else [[False, b["when"]]])
                out.append({"line": b["line"], "terms": terms})
                continue
            first = i
            while first and c["branches"][first - 1].get("falls_through"):
                first -= 1
            labels = [x["when"] for x in c["branches"][first:i + 1]]
            if "default" in labels:
                out.append({"line": b["line"], "gap": f"The code is in the `default` of `switch ({c['expr']})`."})
            else:
                out.append({"line": b["line"], "switch": c["expr"], "labels": [x[len("case "):] for x in labels]})
    return out


def _path(src, span, offset, chains=None):
    """Every condition that must hold when the statement at offset runs: the enclosing `if` branches and `case`
    sections, and the `if` statements before it that leave the method, in the order of the code. An `if` that
    leaves: {line, exit: "throw" or "leave", text, throws}. Where the code can leave in another way, or the
    statement is in a loop with its own condition or in a catch block, the list has one {line, gap}."""
    s = src.struct
    chains = _chains(src, span) if chains is None else chains
    line, inside = src.line(offset), _enclosing(s, span, offset)
    for brace in inside:
        head = s[_header(s, brace, span[0]):brace]
        if re.match(r"\s*catch\b", head):
            return [{"line": line, "gap": "The code is in a `catch` block."}]
    heads = [s[_header(s, b, span[0]):b] for b in inside] + [s[_header(s, offset, span[0]):offset]]
    if any(re.match(r"\s*while\s*\(", h) or re.match(r"\s*foreach\s*\(.*\.\s*Where\s*\(", h, re.S) for h in heads):
        return [{"line": line, "gap": "The code is in a loop that has its own condition."}]
    found = [(x["line"], x) for x in _around(chains, offset)]
    known = []  # the parts of the text before the statement where a way out is already in the list
    for c in chains:
        if not c["branches"]:
            continue
        holds = any(b["start"] <= offset < b["end"] for b in c["branches"])
        if holds:
            known += [(b["start"], b["end"]) for b in c["branches"] if not b["start"] <= offset < b["end"]]
            continue
        first = c["branches"][0]
        if c["kind"] != "if" or len(c["branches"]) != 1 or first["end"] > offset:
            continue
        if any(b not in inside for b in _enclosing(s, span, first["at"])):
            continue
        body = s[first["start"]:first["end"]].strip()
        last = LAST.search(body[1:-1] if body.startswith("{") else body)
        if not last:
            continue
        item = {"line": first["line"], "exit": "leave", "text": first["when"], "throws": None}
        if last["word"] == "throw":
            t = re.search(r"\bthrow\s+new\s+([\w.]+)", last[0])
            if t:
                item.update(exit="throw", throws=_short(t.group(1)))
        known.append((first["start"], first["end"]))
        found.append((first["line"], item))
    for m in LEAVE.finditer(s, span[0], offset):
        at = m.start("word")
        if any(a <= at < b for a, b in known) or re.search(r"\byield\s*$|\?\?\s*$|=>\s*$", s[span[0]:at]):
            continue
        blocks = [b for b in _enclosing(s, span, at) if b not in inside]
        if m["word"] == "throw" and any(re.match(r"\s*catch\b", s[_header(s, b, span[0]):b]) for b in blocks):
            continue
        return [{"line": line, "gap": f"The code at line {src.line(at)} can leave the method before this statement."}]
    return [x for _, x in sorted(found, key=lambda x: x[0])]


def _guards(src, span, offset):
    """The conditions that guard a statement: enclosing if / else if / case, a braceless if directly
    before it, and guard clauses `if (…) throw new X(…);` earlier in the same method."""
    s = src.struct
    out = []
    for brace in _enclosing(s, span, offset):
        head = _header(s, brace, span[0])
        text = s[head:brace]
        if re.match(r"\s*(?:else\s+)?if\s*\(", text):
            c = _condition(src, head, brace)
            if c:
                out.append({"kind": "if", "text": c["text"], "line": c["line"], "throws": None})
                if re.match(r"\s*else\b", text):
                    out[-1]["chained"] = True
        elif re.match(r"\s*else\s*$", text):
            out.append({"kind": "else", "text": "else", "line": src.line(brace), "throws": None})
        cases = [m for m in CASE.finditer(s, brace, offset) if not _enclosing(s, (brace + 1, offset), m.start())]
        if cases and re.match(r"\s*switch\s*\(", s[_header(s, brace, span[0]):brace]):
            last = cases[-1]
            out.append({"kind": "case", "text": _squash(src.code[last.start():last.end()]), "line": src.line(last.start()), "throws": None})
    # a braceless if directly before the statement
    stmt = _header(s, offset, span[0])
    c = _condition(src, stmt, offset)
    if c and not s[c["end"] + 1:offset].strip().startswith("throw"):
        out.append({"kind": "if", "text": c["text"], "line": c["line"], "throws": None})
        if re.match(r"\s*else\b", s[stmt:offset]):
            out[-1]["chained"] = True
    # guard clauses before the statement, at the same or an outer block
    depth_here = len(_enclosing(s, span, offset))
    for m in GUARD.finditer(s, span[0], offset):
        close = CS.match_paren(s, m.end() - 1)
        if close >= offset:
            continue
        t = THROW.match(s, close + 1)
        if not t or len(_enclosing(s, span, m.start())) > depth_here:
            continue
        out.append({"kind": "guard", "text": _squash(src.code[m.end():close]), "line": src.line(m.start()),
                    "throws": _short(t.group("type"))})
    return out


def _locals(src, span, params):
    """Local variable types in a method: parameters, `T x = …`, `var x = …<DbSet>.…`, and
    `foreach (var e in X.Entries<T>())`."""
    s = src.struct
    out = {p["name"]: {"type": _short(p["type"])} for p in params}
    for m in LOCAL_DECL.finditer(s, span[0], span[1]):
        if m.group("type") not in KEYWORDS and m.group("name") not in out:
            out[m.group("name")] = {"type": m.group("type")}
    for m in LOCAL_VAR_DBSET.finditer(s, span[0], span[1]):
        out[m.group("name")] = {"dbset": m.group("set")}
    for m in FOREACH.finditer(s, span[0], span[1]):
        e = ENTRIES.search(m.group("src"))
        if e:
            out[m.group("name")] = {"entry_of": e.group("type")}
    return out


def _writes(src, span, params, owner, method):
    s = src.struct
    out = []
    names = {p["name"] for p in params}
    chains = _chains(src, span)
    for m in ASSIGN.finditer(s, span[0], span[1]):
        recv = re.sub(r"\s|!", "", m.group("recv"))
        end = _statement_end(s, m.end(), span[1])
        text, kind, value = _value(src, m.end(), end, names)
        out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(m.start("prop")),
                    "receiver": recv, "property": m.group("prop"), "text": _squash(src.code[m.start():end]),
                    "value_text": text, "value_kind": kind, "value": value, "guards": _guards(src, span, m.start()),
                    "path": _path(src, span, m.start(), chains), "params": [p["name"] for p in params]})
    for m in INIT.finditer(s, span[0], span[1]):
        close = CS.match_brace(s, m.end() - 1)
        for part_start, part in _parts(s, m.end(), close):
            pm = re.match(r"\s*(" + IDENT + r")\s*=(?![=>])", part)
            if not pm:
                continue
            vstart = part_start + pm.end()
            vend = part_start + len(part)
            text, kind, value = _value(src, vstart, vend, names)
            out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(part_start + pm.start(1)),
                        "receiver": f"new {m.group('type')}", "initializer_of": m.group("type"), "property": pm.group(1),
                        "text": _squash(src.code[part_start:vend]), "value_text": text, "value_kind": kind, "value": value,
                        "guards": _guards(src, span, m.start()), "path": _path(src, span, m.start(), chains), "params": [p["name"] for p in params]})
    return out


INVOKE = re.compile(r"(?<![\w.])(?P<recv>" + IDENT + r")\s*\.\s*(?P<member>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(")


def _invocations(src, span, owner, method):
    """Every `<receiver>.<Member>(<arguments>)` in a method body, with each argument's text."""
    s, out = src.struct, []
    for m in INVOKE.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        args = [_squash(src.code[b:b + len(p)]) for b, p in _parts(s, m.end(), close)]
        out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(m.start("member")),
                    "receiver": m.group("recv"), "member": m.group("member"), "args": args})
    return out


def _parts(s, start, end):
    """Top-level comma-separated parts of s[start:end], each with its start offset."""
    parts, depth, begin = [], 0, start
    for k in range(start, end):
        c = s[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append((begin, s[begin:k]))
            begin = k + 1
    parts.append((begin, s[begin:end]))
    return [(b, p) for b, p in parts if p.strip()]


def _conditions(src, span, owner, method):
    s = src.struct
    out = []
    for m in SWITCH.finditer(s, span[0], span[1]):
        brace = s.find("{", m.end())
        close = CS.match_brace(s, brace) if brace >= 0 else m.end()
        values, raw = [], []
        for c in CASE.finditer(s, brace, close):
            v = c.group("val").strip('"')
            if v not in values:
                values.append(v)
                raw.append(re.sub(r"^case\s+|\s*:$", "", src.code[c.start():c.end()]))
        out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(m.start()), "form": "switch",
                    "receiver": m.group("recv"), "property": m.group("prop"), "values": values, "raw": raw,
                    "text": _squash(src.code[m.start():CS.match_paren(s, s.index("(", m.start()))+1])})
    for g in GUARD.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, g.end() - 1)
        cond_code = src.code[g.end():close]
        for c in COMPARE.finditer(s, g.end(), close):
            raw = src.code[c.start("val"):c.end("val")]
            val = re.sub(r"\s", "", raw).split(".")[-1].strip('"')
            out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(g.start()), "form": "if",
                        "receiver": c.group("recv"), "property": c.group("prop"), "values": [val], "raw": [raw],
                        "text": _squash(cond_code)})
    return out


def _ef(src, bases_of):
    """EF Core fluent rules per entity: in `Entity<T>()…;` statements and in IEntityTypeConfiguration<T> bodies."""
    s, out = src.struct, []

    def scan_statement(entity, start, end):
        prop = None
        for m in re.finditer(r"\.\s*(?P<call>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(", s[start:end]):
            call = m.group("call")
            at = start + m.start()
            open_paren = start + m.end() - 1
            close = CS.match_paren(s, open_paren)
            args = src.code[open_paren + 1:close]
            line = src.line(at)
            if call == "Property":
                pm = PROPERTY_CALL.match(s, at)
                prop = pm.group("prop") if pm else None
            elif call == "HasQueryFilter":
                out.append({"rule": "query-filter", "entity": entity, "property": None, "text": _squash(args), "file": src.rel, "line": line})
            elif call == "HasCheckConstraint":
                lits = re.findall(r'"((?:[^"\\]|\\.)*)"', args)
                if len(lits) >= 2:
                    out.append({"rule": "check", "entity": entity, "property": None, "name": lits[0], "text": lits[1],
                                "file": src.rel, "line": line})
            elif call in ("HasConversion", "HasDefaultValue", "HasDefaultValueSql", "HasComputedColumnSql",
                          "IsConcurrencyToken", "IsRowVersion") or call.startswith("ValueGeneratedOn"):
                generic = re.match(r"\.\s*" + call + r"\s*<([^>()]*)>", s[at:close])
                text = _squash(args) or (generic.group(1).strip() if generic else "")
                out.append({"rule": call, "entity": entity, "property": prop, "text": text, "file": src.rel, "line": line})

    for m in ENTITY_CALL.finditer(s):
        end = s.find(";", m.end())
        scan_statement(_short(m.group("entity")), m.end(), end if end > 0 else len(s))
    for m in CS.TYPE_DECL.finditer(s):
        cfg = re.search(r"\bIEntityTypeConfiguration\s*<\s*([\w.]+)\s*>", m.group("bases") or "")
        if cfg and m.group("open") == "{":
            close = CS.match_brace(s, m.end() - 1)
            for st in re.finditer(r"\b" + IDENT + r"\s*(?=\.\s*(?:Property|HasQueryFilter|ToTable|HasCheckConstraint)\b)", s[m.end():close]):
                begin = m.end() + st.end()
                end = s.find(";", begin)
                scan_statement(_short(cfg.group(1)), begin, end if end > 0 else close)
    return out


def scan(root):
    """Every domain fact of the *.cs files under root."""
    root = pathlib.Path(root)
    base = CS.scan(root)
    facts = {"root": root.name, "types": {}, "writes": [], "conditions": [], "ef": [], "save_hooks": [],
             "events": {"types": [], "handlers": [], "raises": []}, "invocations": [],
             "dbsets": base["ef"]["dbsets"], "config": base["config"]}
    for full, t in sorted(base["types"].items()):
        facts["types"][t["name"]] = {"name": t["name"], "kind": t["kind"], "bases": [_short(b) for b in t["bases"]],
                                     "file": t["file"], "line": t["line"], "members": t.get("members", []),
                                     "methods": [{"name": m["name"], "params": [{"name": x["name"], "type": x.get("type")} for x in m.get("params", [])]}
                                                 for m in t.get("methods", [])],
                                     "properties": [{"name": p["name"], "type": p.get("type"), "attributes": p.get("attributes", []),
                                                     "line": p.get("line")} for p in t.get("properties", [])]}
    sources = [CS.Source(root, p) for p in sorted(root.rglob("*.cs")) if not CS.SKIP & set(p.relative_to(root).parts)]
    for src in sources:
        for m in CS.TYPE_DECL.finditer(src.struct):
            if m.group("open") != "{":
                continue
            name = m.group("name")
            bases = [_short(b) for b in CS.split_bases(m.group("bases"))]
            close = CS.match_brace(src.struct, m.end() - 1)
            methods, _, _ = CS._members(src, m.end() - 1, close, name, m.group("kind"))
            is_context = any(b == "DbContext" or b.endswith("DbContext") for b in bases)
            is_interceptor = any(b in ("SaveChangesInterceptor", "ISaveChangesInterceptor") for b in bases)
            for meth in methods:
                span = meth.get("span")
                if not span:
                    continue
                params = meth["params"]
                locals_ = _locals(src, span, params)
                writes = _writes(src, span, params, name, meth["name"])
                for w in writes:
                    w["locals"] = locals_
                hook = (is_context and meth["name"] in ("SaveChanges", "SaveChangesAsync")) or is_interceptor
                if hook:
                    body = src.struct[span[0]:span[1]]
                    facts["save_hooks"].append({"type": name, "method": meth["name"], "file": src.rel, "line": meth["line"],
                                                "kind": "interceptor" if is_interceptor else "override",
                                                "entities": sorted({e.group("type") for e in ENTRIES.finditer(body)} |
                                                                   set(re.findall(r"\b(?:is|as)\s+(" + IDENT + r")\b", body))),
                                                "writes": writes})
                else:
                    facts["writes"] += writes
                facts["conditions"] += _conditions(src, span, name, meth["name"])
                facts["invocations"] += _invocations(src, span, name, meth["name"])
                for r in RAISE.finditer(src.struct, span[0], span[1]):
                    facts["events"]["raises"].append({"type": name, "method": meth["name"], "event": r.group("event"),
                                                      "verb": r.group("verb"), "file": src.rel, "line": src.line(r.start()),
                                                      "path": _around(_chains(src, span), r.start())})
            if any(b == "INotification" for b in bases):
                facts["events"]["types"].append({"name": name, "file": src.rel, "line": src.line(m.start("name"))})
            for b in CS.split_bases(m.group("bases")):
                h = re.match(r"\s*INotificationHandler\s*<\s*([\w.]+)\s*>", b)
                if h:
                    facts["events"]["handlers"].append({"name": name, "event": _short(h.group(1)), "file": src.rel,
                                                        "line": src.line(m.start("name"))})
        facts["ef"] += _ef(src, None)
    # record-style events declared with a primary constructor and `;`
    for m_src in sources:
        for m in CS.TYPE_DECL.finditer(m_src.struct):
            if m.group("open") == ";" and "INotification" in [_short(b) for b in CS.split_bases(m.group("bases"))]:
                facts["events"]["types"].append({"name": m.group("name"), "file": m_src.rel, "line": m_src.line(m.start("name"))})
    facts["events"]["types"] = sorted({e["name"]: e for e in facts["events"]["types"]}.values(), key=lambda e: e["name"])
    return facts


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print(__doc__.strip().split("\n\n")[1].strip(), file=sys.stderr)
        return 2
    facts = scan(argv[0])
    facts["config"].pop("values", None)
    print(json.dumps(facts, indent=2, ensure_ascii=False, default=str))
    return 0


if __name__ == "__main__":
    sys.exit(main())
