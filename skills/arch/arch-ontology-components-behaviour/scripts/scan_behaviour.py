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
                chains   if / else if / else chains and switch statements, with each branch's condition;
                         `falls_through` on a case label that runs the code of the next label
                exits    guard clauses `if (…) throw new X(…);` and `if (…) return …;`
                tries    try statements with their catch clauses (type, filter, rethrow) and finally block
                a site, an exit, a try and a chain have a `path`: the conditions around and before
                         them (../../csharp_path.py), without the exits above, which have their own rule;
                         `more` on a try is the line of a `throw` or a `try` in its try block, and on a catch
                         or finally block the line of a `try` in it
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
TRY = re.compile(r"\btry\s*\{")
RETURN = re.compile(r"\s*\{?\s*return\b")
VALIDATOR = re.compile(r"\bAbstractValidator\s*<\s*(?P<model>[\w.]+)\s*>")
RULE_FOR = re.compile(r"\bRuleFor\s*\(")
CONFIGURE_AWAIT = re.compile(r"\.\s*ConfigureAwait\s*\(\s*(?:true|false)\s*\)$")
LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?[mMdDfFlL]?|true|false|null')


def _load_domain():
    spec = importlib.util.spec_from_file_location("scan_domain_for_behaviour", SCAN_DOMAIN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DOM = _load_domain()
CS = DOM.CS
_skip_ws, _word_at, _chains, _squash = DOM._skip_ws, DOM._word_at, DOM._chains, DOM._squash


def _exits(src, span):
    """Guard clauses that leave the method: `if (…) throw new X(…);` and `if (…) return …;`."""
    s, code, out = src.struct, src.code, []
    for m in DOM.GUARD.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        t = DOM.THROW.match(s, close + 1)
        if t:
            out.append({"kind": "throw", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "leaves": s.index("throw", close), "throws": DOM._short(t.group("type")), "returns": None})
            continue
        r = RETURN.match(s, close + 1)
        if r:
            stop = s.find(";", r.end())
            value = _squash(code[r.end():stop]) if 0 <= stop < span[1] else ""
            out.append({"kind": "return", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "leaves": s.index("return", close), "throws": None, "returns": value or "nothing"})
    return out


def _is_call(s, start, stop, site):
    """Whether a value is exactly one call; `await`, parentheses, `!` and `ConfigureAwait` do not change its result."""
    while True:
        while start < stop and s[start].isspace():
            start += 1
        while stop > start and s[stop - 1].isspace():
            stop -= 1
        wait = CONFIGURE_AWAIT.search(s[start:stop])
        if _word_at(s, start, "await"):
            start += 5
        elif wait:
            stop = start + wait.start()
        elif s[start:start + 1] == "(" and CS.match_paren(s, start) == stop - 1:
            start, stop = start + 1, stop - 1
        elif s[stop - 1:stop] == "!":
            stop -= 1
        else:
            return start == site["offset"] and stop == site["close"] + 1


def _waits(s, span, site, stop):
    """Whether the method waits for the result of a call before the offset `stop`."""
    start = DOM._header(s, site["offset"], span[0])
    before = s[start:site["offset"]]
    if re.search(r"\bawait\b", before) or re.match(r"\s*\.\s*(?:Wait|Result|GetAwaiter)\b", s[site["close"] + 1:stop]):
        return True
    m = re.search(r"([A-Za-z_]\w*)\s*=\s*$", before)
    return bool(m and re.search(rf"\bawait\b[^;]*\b{m[1]}\b|\b{m[1]}\s*\.\s*(?:Wait|Result|GetAwaiter)\b|\bWaitAll\s*\([^;]*\b{m[1]}\b", s[site["close"]:stop]))


def _own_variable(s, span, params, name, wanted):
    """Whether a name is a variable of the method that can be another object than the component of the class."""
    types = [params[name]] if name in params else []
    types += [t for t, _ in DOM.declared(s, span, name)]
    return any(t is None or DOM._short(t.rstrip("?")) != DOM._short(wanted) for t in types)


LIBRARY = {"string", "int", "long", "decimal", "double", "bool", "char", "object", "String", "Math", "Console", "Convert", "Guid", "DateTime", "DateTimeOffset",
           "DateOnly", "TimeOnly", "TimeSpan", "Enum", "Array", "Enumerable", "Task", "Regex", "JsonSerializer", "Path", "Environment", "Debug", "Trace", "Encoding",
           "CultureInfo", "ArgumentNullException", "ArgumentException", "ArgumentOutOfRangeException", "ObjectDisposedException"}
ON_A_RESULT = {"ConfigureAwait", "GetAwaiter", "GetResult", "AsTask", "Wait", "ToList", "ToArray", "ToString"}
RUNS_A_DELEGATE = {"Invoke", "InvokeAsync", "BeginInvoke", "DynamicInvoke"}  # it can be a method of the project
ROOT = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(@?[A-Za-z_]\w*)(?:\s*(?:[!?]\s*)?(?:\.\s*\w+|\((?:[^()]|\([^()]*\))*\)|\[[^\[\]]*\]))*\s*(?:[!?]\s*)?\.\s*$")
CALL = re.compile(r"(?P<name>[A-Za-z_]\w*)\s*(?:<[^<>();{}]*(?:<[^<>();{}]*>)?[^<>();{}]*>)?\s*\(")


def _hidden(src, part, span, params, receivers, sites, types):
    """The line of the first use of a component (`_orders` or `this._orders`) in a part of a method that is not one of
    the calls in `sites`, or None; and the line of the first call that can use a component. A call on an object from a library cannot."""
    s = src.struct
    known = {x["offset"] for x in sites}
    mine = {k for k, v in receivers.items() if DOM._short(v).rstrip("?") in types}
    use = next((m.start("name") for m in re.compile(rf"(?<![\w.])(?:this\s*\.\s*)?(?P<name>{'|'.join(map(re.escape, sorted(mine))) or '-'})\b(?!\s*[=:](?!=))").finditer(s, *part)
                if m.start("name") not in known), None)
    own = next((m.start() for m in re.compile(r"\b(?:this|base)\s*\.\s*\w+\s*\(").finditer(s, *part)), None)
    first = min((x for x in (use, own) if x is not None), default=None)
    other = None
    for m in CALL.finditer(s, *part):
        if m["name"] in DOM.KEYWORDS | CS.KEYWORDS | {"nameof", "typeof", "sizeof", "default", "when", "not", "and", "or"}:
            continue
        before = s[part[0]:m.start()]
        if re.search(r"\bnew\s+(?:[\w]+\s*\.\s*)*$", before) or m.start() in known:
            continue
        tail = DOM.PATH.window(s, part[0], m.start(), 400).split(";")[-1]
        chain = ROOT.search(tail)
        if chain and m.start() - len(tail) + chain.start(1) in known and (chain[1] in mine or m["name"] not in RUNS_A_DELEGATE) and (
                re.fullmatch(r"@?\w+\s*\.\s*", chain[0]) or m["name"] in ON_A_RESULT):
            continue  # the call of the site itself, or a call of .NET on its result
        if not re.search(r"\.\s*$", before):
            other = m.start()  # a method of the class or of a base class
        elif not chain or m["name"] in RUNS_A_DELEGATE or not _of_a_library(s, span, params, receivers, types, chain[1]):
            text = before.rstrip()[:-1].rstrip()
            other = None if text.endswith('"') else m.start()
        if other is not None:
            break
    return tuple(x if x is None else src.line(x) for x in (first, other))


def _of_a_library(s, span, params, receivers, types, root):
    """Whether the type of a variable is not one of the codebase, or the name is a class of .NET. Another name can
    come from a base class."""
    found = [params[root]] if root in params else []
    for t, end in DOM.declared(s, span, root):
        made = re.match(r"=\s*new\s+([\w.]+)", s[end:]) if t == "var" else None
        found.append(made[1] if made else None if t == "var" else t)
    if not found:
        found = [receivers.get(root) or (root if root in LIBRARY and root not in types else None)]
    return all(t and not {DOM._short(x) for x in re.findall(r"[\w.]+", re.sub(r"\bILogger<.*>", "", t))} & types for t in found)


def _names_again(s, span, name):
    """Whether a method has more than one variable with a name, for example in two loops."""
    found = re.findall(rf"(?<![\w.])([\w>\]?]+)\s+{name}\s*(?=[=;,)]|in\b|:)", s[span[0]:span[1]])
    return sum(x.rstrip("?") not in DOM.KEYWORDS - {"var"} | {"not", "and", "or", "when", "select", "from", "by", "on", "equals"} for x in found) > 1


def _inner(s, start, end, words):
    """The offset of the first of some statements in a block, or None."""
    m = re.compile(words).search(s, start + 1, end)
    return m and m.start()


def _tries(src, span, whole):
    """try statements: the try block, each catch clause (header, type, rethrow) and the finally block."""
    s, out = src.struct, []
    for m in TRY.finditer(s, span[0], span[1]):
        brace = m.end() - 1
        end = CS.match_brace(s, brace)
        inner = _inner(s, brace, end, r"\btry\s*\{|\bthrow\b")
        entry = {"line": src.line(m.start()), "try": [brace, end + 1], "catches": [], "finally": None, "more": inner and src.line(inner)}
        k = whole.after(end + 1)
        while _word_at(s, k, "catch"):
            line = src.line(k)
            j = whole.after(k + 5)
            ctype = None
            if s[j] == "(":
                close = CS.match_paren(s, j)
                words = s[j + 1:close].split()
                ctype = DOM._short(words[0]) if words else None
                j = whole.after(close + 1)
            condition = None
            if _word_at(s, j, "when"):
                open_paren = s.index("(", j)
                close = CS.match_paren(s, open_paren)
                condition = _squash(src.code[open_paren + 1:close])
                j = whole.after(close + 1)
            block_end = CS.match_brace(s, j)
            entry["catches"].append({"header": f"catch ({ctype})" if ctype else "catch", "type": ctype, "line": line,
                                     "start": j, "end": block_end + 1, "rethrows": bool(re.search(r"\bthrow\b", s[j + 1:block_end])),
                                     "more": (inner := _inner(s, j, block_end, r"\btry\s*\{")) and src.line(inner), **whole.ending(j)})
            if condition is not None:
                entry["catches"][-1]["filter"] = condition
            k = whole.after(block_end + 1)
        if _word_at(s, k, "finally"):
            j = whole.after(k + 7)
            block_end = CS.match_brace(s, j)
            inner = _inner(s, j, block_end, r"\btry\s*\{")
            entry["finally"] = {"line": src.line(k), "start": j, "end": block_end + 1, "more": inner and src.line(inner)}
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


def _argument(s, text, params, inits, sites):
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
            return {"text": t, "kind": "local-from-call", "source": source["index"], "value": [start, stop],
                    "calculated": not _is_call(s, start, stop, source)}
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


def _block_start(tries, block):
    if block is None:
        return None
    t = tries[block["try"]]
    return {"try": t["try"][0], "catch": t["catches"][block["catch"] or 0]["start"] if t["catches"] else None,
            "finally": (t["finally"] or {}).get("start")}[block["part"]]


def _conditional(src, brace, close, name, offset):
    """Whether a `RuleFor` is anything else than a statement that the constructor always runs."""
    s = src.struct
    around = DOM._enclosing(s, (brace, close), offset)
    alone = s[DOM._header(s, offset, around[-1]):offset].strip()
    if len(around) == 1:
        return not re.fullmatch(rf"[\w\s]*\b{name}\s*\([^()]*\)\s*=>", alone)
    if len(around) != 2 or alone or not re.search(rf"\b{name}\s*\(", s[DOM._header(s, around[1], brace):around[1]]):
        return True
    return bool(DOM.Body(src, (around[1], CS.match_brace(s, around[1]))).path(offset))


def _sites(src, span, receivers, own):
    s, code, out = src.struct, src.code, []
    for m in DOM.INVOKE.finditer(s, span[0], span[1]):
        recv = m.group("recv")
        if recv not in receivers:
            continue
        close = CS.match_paren(s, m.end() - 1)
        args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
        out.append({"receiver": recv, "receiver_type": DOM._short(receivers[recv]), "member": m.group("member"),
                    "line": src.line(m.start("member")), "offset": m.start(), "close": close, "args": args})
    for m in CS.LOCAL_CALL.finditer(s, span[0], span[1]):
        name = m.group("member")
        before = s[max(span[0], m.start() - 1):m.start()]
        if name in own and name not in CS.KEYWORDS and before != "." and not re.search(r"\b(?:new|void|Task)\s+$", s[span[0]:m.start()]):
            close = CS.match_paren(s, m.end() - 1)
            args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
            out.append({"receiver": None, "receiver_type": None, "member": name, "line": src.line(m.start("member")),
                        "offset": m.start(), "close": close, "args": args})
    out.sort(key=lambda x: x["offset"])
    for i, x in enumerate(out):
        x["index"] = i
    return out


def scan(root):
    """Every behaviour fact of the *.cs files under root."""
    root = pathlib.Path(root)
    base = CS.scan(root)
    dom = DOM.scan(root)
    facts = {"root": root.name, "types": {}, "methods": [], "validators": [], "events": dom["events"], "config": base["config"], "own_members": DOM.own_members(base)}
    receivers_of, work = {}, DOM.takes_work(base)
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
                    stmts.append({"text": _squash(src.code[r.start():stop]), "line": src.line(r.start()),
                                  "conditional": _conditional(src, m.end() - 1, close, name, r.start())})
                facts["validators"].append({"name": name, "model": DOM._short(v.group("model")), "file": src.rel,
                                            "line": src.line(m.start("name")), "rules": stmts})
            methods, _, _ = CS._members(src, m.end() - 1, close, name, m.group("kind"))
            own = {x["name"] for x in methods}
            receivers = receivers_of.get(name, {})
            types = set(facts["types"])
            for meth in methods:
                span = meth.get("span")
                if not span:
                    continue
                params = {p["name"]: p.get("type") or "" for p in meth["params"]}
                whole = DOM.Body(src, span, work)
                chains = _chains(src, span, whole)
                exits = _exits(src, span)
                tries = _tries(src, span, whole)
                stated = set()  # the exits that a `reject` rule with a certain path states
                for x in exits:
                    x["path"] = whole.path(x["offset"], stated, exit=x["kind"])
                    if not any(i.get("gap") for i in x["path"]):
                        stated.add(x["leaves"])
                sites = _sites(src, span, receivers, own - {meth["name"]})
                inits = _initializers(src, span)
                for x in sites:
                    x["args"] = [_argument(src.struct, a, params, inits, [y for y in sites if y["offset"] < x["offset"]]) for a in x["args"]]
                    for a in x["args"]:
                        if a.get("value"):  # `p` also gets another value than the one of the call
                            start, stop = a.pop("value")
                            a["changed"] = bool(re.search(DOM.gets_another_value(a["text"]), src.struct[stop:span[1]]))
                            a["again"] = _names_again(src.struct, span, a["text"])
                    x["branch"] = _innermost(chains, x["offset"])
                    x["block"] = _block(tries, x["offset"])
                    x["path"] = whole.path(x["offset"], stated)
                    x["shadow"] = bool(x["receiver"]) and _own_variable(src.struct, span, params, x["receiver"], receivers[x["receiver"]])
                    if x["block"] and x["block"]["part"] == "try":
                        x["waits"] = _waits(src.struct, span, x, tries[x["block"]["try"]]["try"][1])
                    # a call with its own condition inside the branch, or inside the try, catch or finally block, that holds it
                    x["deeper"] = {part: bool(start is not None and whole.path(x["offset"], stated, start)) for part, start in (
                        ("branch", chains[x["branch"][0]]["branches"][x["branch"][1]]["start"] if x["branch"] else None),
                        ("block", _block_start(tries, x["block"])))}
                for x in tries:
                    x["path"] = whole.path(x["try"][0], stated)
                    x["hidden"] = _hidden(src, x["try"], span, params, receivers, sites, types)[0]
                    for part in [*x["catches"], *([x["finally"]] if x["finally"] else [])]:
                        first, other = _hidden(src, (part["start"], part["end"]), span, params, receivers, sites, types)
                        part["hidden"] = first or other
                for x in chains:
                    x["path"] = whole.path(x["at"], stated)
                    for b in x["branches"]:
                        b["hidden"], b["other"] = _hidden(src, (b["start"], b["end"]), span, params, receivers, sites, types)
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
