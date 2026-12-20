#!/usr/bin/env python3
"""Call-site facts of a C# codebase for the behaviour layer, read as text — without building it.

    python scan_behaviour.py <source-folder>      print the facts as JSON (configuration values left out)

Standard library only. It loads the domain skill's scanner (scan_domain.py) by path, and through it the
components skill's scanner (scan_csharp.py), and uses their text helpers (match_brace, match_paren,
_members, Source, TYPE_DECL, _locals, _parts, …), so every layer reads C# the same way; neither file is
changed. A fact is reported only where a pattern states it with certainty, at its file:line. Facts:

  types       per type: kind, file, line, bases, receivers (field and constructor-dependency names →
              type), methods (name, line, public, parameters)
  methods     per method with a body:
                sites    every `<receiver>.<Member>(…)` on a field or dependency, and every call of an
                         own method, with its arguments (literal, parameter, local-from-call,
                         expression, other), the innermost if / else / switch branch around it, and
                         the try / catch / finally part it sits in
                chains   if / else if / else chains and switch statements, with each branch's condition
                exits    guard clauses `if (…) throw new X(…);` and `if (…) return …;`
                tries    try statements with their catch clauses (type, rethrow) and finally block
  validators  classes based on FluentValidation's AbstractValidator<T>, with their RuleFor statements
  events      event types, handlers and raises, as scan_domain.py reads them
"""

import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCAN_DOMAIN = HERE.parent.parent / "arch-ontology-components-domain" / "scripts" / "scan_domain.py"
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
SWITCH = re.compile(r"\bswitch\s*\(")
CASE_LABEL = re.compile(r"\b(?:case\s+(?P<val>[^:]+?)|(?P<default>default))\s*:")
TRY = re.compile(r"\btry\s*\{")
RETURN = re.compile(r"\s*\{?\s*return\b")
VALIDATOR = re.compile(r"\bAbstractValidator\s*<\s*(?P<model>[\w.]+)\s*>")
RULE_FOR = re.compile(r"\bRuleFor\s*\(")
LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?[mMdDfFlL]?|true|false|null')


def _load_domain():
    spec = importlib.util.spec_from_file_location("scan_domain_for_behaviour", SCAN_DOMAIN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DOM = _load_domain()
CS = DOM.CS


def _squash(text):
    return " ".join(text.split())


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
    return DOM._statement_end(s, start, limit) + 1


def _if_end(s, at, limit):
    open_paren = s.index("(", at)
    k = _skip_ws(s, CS.match_paren(s, open_paren) + 1, limit)
    k = _body_end(s, k, limit)
    j = _skip_ws(s, k, limit)
    if _word_at(s, j, "else"):
        return _body_end(s, _skip_ws(s, j + 4, limit), limit)
    return k


def _chains(src, span):
    """if / else if / else chains and switch statements in a method body, each branch with its span."""
    s, code, out = src.struct, src.code, []
    for m in DOM.GUARD.finditer(s, span[0], span[1]):
        if re.search(r"\belse\s*$", s[span[0]:m.start()]):
            continue
        branches, k = [], m.start()
        while True:
            open_paren = s.index("(", k)
            close = CS.match_paren(s, open_paren)
            body = _skip_ws(s, close + 1, span[1])
            end = _body_end(s, body, span[1])
            branches.append({"when": _squash(code[open_paren + 1:close]), "line": src.line(k), "start": body, "end": end})
            j = _skip_ws(s, end, span[1])
            if not _word_at(s, j, "else"):
                break
            j = _skip_ws(s, j + 4, span[1])
            if _word_at(s, j, "if"):
                k = j
                continue
            branches.append({"when": "else", "line": src.line(j), "start": j, "end": _body_end(s, j, span[1])})
            break
        out.append({"kind": "if", "line": src.line(m.start()), "expr": branches[0]["when"], "branches": branches})
    for m in SWITCH.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        brace = s.find("{", close)
        if brace < 0 or brace >= span[1]:
            continue
        end = CS.match_brace(s, brace)
        labels = [c for c in CASE_LABEL.finditer(s, brace + 1, end) if not DOM._enclosing(s, (brace + 1, c.start()), c.start())]
        branches = []
        for i, c in enumerate(labels):
            stop = labels[i + 1].start() if i + 1 < len(labels) else end
            when = "default" if c.group("default") else "case " + _squash(code[c.start("val"):c.end("val")])
            branches.append({"when": when, "line": src.line(c.start()), "start": c.end(), "end": stop})
        out.append({"kind": "switch", "line": src.line(m.start()), "expr": _squash(code[m.end():close]), "branches": branches})
    return out


def _exits(src, span):
    """Guard clauses that leave the method: `if (…) throw new X(…);` and `if (…) return …;`."""
    s, code, out = src.struct, src.code, []
    for m in DOM.GUARD.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        t = DOM.THROW.match(s, close + 1)
        if t:
            out.append({"kind": "throw", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "throws": DOM._short(t.group("type")), "returns": None})
            continue
        r = RETURN.match(s, close + 1)
        if r:
            stop = s.find(";", r.end())
            value = _squash(code[r.end():stop]) if 0 <= stop < span[1] else ""
            out.append({"kind": "return", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "throws": None, "returns": value or "nothing"})
    return out


def _tries(src, span):
    """try statements: the try block, each catch clause (header, type, rethrow) and the finally block."""
    s, out = src.struct, []
    for m in TRY.finditer(s, span[0], span[1]):
        brace = m.end() - 1
        end = CS.match_brace(s, brace)
        entry = {"line": src.line(m.start()), "try": [brace, end + 1], "catches": [], "finally": None}
        k = _skip_ws(s, end + 1, span[1])
        while _word_at(s, k, "catch"):
            line = src.line(k)
            j = _skip_ws(s, k + 5, span[1])
            ctype = None
            if s[j] == "(":
                close = CS.match_paren(s, j)
                words = s[j + 1:close].split()
                ctype = DOM._short(words[0]) if words else None
                j = _skip_ws(s, close + 1, span[1])
            if _word_at(s, j, "when"):
                j = _skip_ws(s, CS.match_paren(s, s.index("(", j)) + 1, span[1])
            block_end = CS.match_brace(s, j)
            body = s[j + 1:block_end]
            entry["catches"].append({"header": f"catch ({ctype})" if ctype else "catch", "type": ctype, "line": line,
                                     "start": j, "end": block_end + 1, "rethrows": bool(re.search(r"\bthrow\b", body))})
            k = _skip_ws(s, block_end + 1, span[1])
        if _word_at(s, k, "finally"):
            j = _skip_ws(s, k + 7, span[1])
            block_end = CS.match_brace(s, j)
            entry["finally"] = {"line": src.line(k), "start": j, "end": block_end + 1}
        out.append(entry)
    return out


def _initializers(src, span):
    """Local name → (initializer text, its start offset) for `var x = …;` and `T x = …;` in a method."""
    s, code, out = src.struct, src.code, {}
    for m in DOM.LOCAL_DECL.finditer(s, span[0], span[1]):
        if m.group("type") in DOM.KEYWORDS and m.group("type") != "var":
            continue
        stop = DOM._statement_end(s, m.end(), span[1])
        out.setdefault(m.group("name"), (_squash(code[m.end():stop]), m.end(), stop))
    return out


def _argument(text, params, inits, sites):
    """The kind of one argument: literal, parameter (a parameter or its member), local-from-call (a local
    assigned from an earlier site), expression (operators or a call on no component), or other."""
    t = text.strip()
    if LITERAL.fullmatch(t):
        return {"text": t, "kind": "literal", "source": None}
    head = re.match(IDENT, t)
    if head and re.fullmatch(IDENT + r"(?:\s*\.\s*" + IDENT + r")*", t) and head.group(0) in params:
        return {"text": t, "kind": "parameter", "source": None}
    if re.fullmatch(IDENT, t) and t in inits:
        _, start, stop = inits[t]
        source = next((x for x in sites if start <= x["offset"] < stop), None)
        if source is not None:
            return {"text": t, "kind": "local-from-call", "source": source["index"]}
    if re.search(r"[-+*/%?:<>!&|]|\(", t) and not re.fullmatch(IDENT + r"(?:\s*\.\s*" + IDENT + r")*", t):
        return {"text": t, "kind": "expression", "source": None}
    return {"text": t, "kind": "other", "source": None}


def _innermost(chains, offset):
    best = None
    for ci, c in enumerate(chains):
        for bi, b in enumerate(c["branches"]):
            if b["start"] <= offset < b["end"] and (best is None or b["end"] - b["start"] < best[2]):
                best = (ci, bi, b["end"] - b["start"])
    return [best[0], best[1]] if best else None


def _block(tries, offset):
    best = None
    for ti, t in enumerate(tries):
        parts = [("try", None, t["try"][0], t["try"][1])]
        parts += [("catch", i, c["start"], c["end"]) for i, c in enumerate(t["catches"])]
        if t["finally"]:
            parts.append(("finally", None, t["finally"]["start"], t["finally"]["end"]))
        for part, i, a, b in parts:
            if a <= offset < b and (best is None or b - a < best[3]):
                best = (ti, part, i, b - a)
    return {"try": best[0], "part": best[1], "catch": best[2]} if best else None


def _sites(src, span, receivers, own):
    s, code, out = src.struct, src.code, []
    for m in DOM.INVOKE.finditer(s, span[0], span[1]):
        recv = m.group("recv")
        if recv not in receivers:
            continue
        close = CS.match_paren(s, m.end() - 1)
        args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
        out.append({"receiver": recv, "receiver_type": DOM._short(receivers[recv]), "member": m.group("member"),
                    "line": src.line(m.start("member")), "offset": m.start(), "args": args})
    for m in CS.LOCAL_CALL.finditer(s, span[0], span[1]):
        name = m.group("member")
        before = s[max(span[0], m.start() - 1):m.start()]
        if name in own and name not in CS.KEYWORDS and before != "." and not re.search(r"\b(?:new|void|Task)\s+$", s[span[0]:m.start()]):
            close = CS.match_paren(s, m.end() - 1)
            args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
            out.append({"receiver": None, "receiver_type": None, "member": name, "line": src.line(m.start("member")),
                        "offset": m.start(), "args": args})
    out.sort(key=lambda x: x["offset"])
    for i, x in enumerate(out):
        x["index"] = i
    return out


def scan(root):
    """Every behaviour fact of the *.cs files under root."""
    root = pathlib.Path(root)
    base = CS.scan(root)
    dom = DOM.scan(root)
    facts = {"root": root.name, "types": {}, "methods": [], "validators": [], "events": dom["events"], "config": base["config"]}
    receivers_of = {}
    for full, t in sorted(base["types"].items()):
        receivers = {k: v for k, v in t.get("receivers", {}).items() if v}
        receivers_of.setdefault(t["name"], receivers)
        facts["types"][t["name"]] = {
            "name": t["name"], "kind": t["kind"], "file": t["file"], "line": t["line"], "bases": [DOM._short(b) for b in t["bases"]],
            "receivers": {k: DOM._short(v) for k, v in sorted(receivers.items())},
            "methods": [{"name": m["name"], "line": m["line"], "public": m["public"],
                         "params": [{"name": p["name"], "type": p.get("type")} for p in m.get("params", [])]}
                        for m in t.get("methods", [])]}
    sources = [CS.Source(root, p) for p in sorted(root.rglob("*.cs")) if not CS.SKIP & set(p.relative_to(root).parts)]
    for src in sources:
        for m in CS.TYPE_DECL.finditer(src.struct):
            if m.group("open") != "{":
                continue
            name = m.group("name")
            close = CS.match_brace(src.struct, m.end() - 1)
            v = VALIDATOR.search(m.group("bases") or "")
            if v:
                stmts = []
                for r in RULE_FOR.finditer(src.struct, m.end(), close):
                    stop = src.struct.find(";", r.start())
                    stmts.append({"text": _squash(src.code[r.start():stop]), "line": src.line(r.start())})
                facts["validators"].append({"name": name, "model": DOM._short(v.group("model")), "file": src.rel,
                                            "line": src.line(m.start("name")), "rules": stmts})
            methods, _, _ = CS._members(src, m.end() - 1, close, name, m.group("kind"))
            own = {x["name"] for x in methods}
            receivers = receivers_of.get(name, {})
            for meth in methods:
                span = meth.get("span")
                if not span:
                    continue
                params = {p["name"] for p in meth["params"]}
                chains = _chains(src, span)
                exits = _exits(src, span)
                tries = _tries(src, span)
                sites = _sites(src, span, receivers, own - {meth["name"]})
                inits = _initializers(src, span)
                for x in sites:
                    x["args"] = [_argument(a, params, inits, [y for y in sites if y["offset"] < x["offset"]]) for a in x["args"]]
                    x["branch"] = _innermost(chains, x["offset"])
                    x["block"] = _block(tries, x["offset"])
                facts["methods"].append({"type": name, "method": meth["name"], "file": src.rel, "line": meth["line"],
                                         "public": meth.get("public", False), "params": [p["name"] for p in meth["params"]],
                                         "locals": DOM._locals(src, span, meth["params"]),
                                         "sites": sites, "chains": chains, "exits": exits, "tries": tries})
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
