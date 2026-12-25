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
           "CultureInfo", "Stopwatch", "Activity", "Log", "Interlocked", "File", "Directory", "Thread", "StringComparer", "ArgumentNullException", "ArgumentException", "ArgumentOutOfRangeException", "ObjectDisposedException"}
ON_A_RESULT = {"ConfigureAwait", "GetAwaiter", "GetResult", "AsTask", "Wait", "ToList", "ToArray", "ToString"}
MAKES_ITS_OWN = re.compile(r"=\s*(?:await\s+)?(Stopwatch|Activity|DateTime|DateTimeOffset|TimeSpan|Guid)\s*\.")  # the value of a `var`
TRANSACTION = re.compile(r"=\s*(?:await\s+)?[\w.]+\.Database\s*\.\s*BeginTransaction(?:Async)?\s*\(")
MADE = re.compile(r"=\s*new\s+([\w.]+(?:\s*<[^;(){}]*>)?)")
DELEGATE = re.compile(r"\b(?:Func|Action|Predicate|Comparison|Converter|\w*EventHandler)\b")
TOKEN = re.compile(r"\w+|=>|==|[^\w\s]")
RUNS_A_DELEGATE = {"Invoke", "InvokeAsync", "BeginInvoke", "DynamicInvoke"}  # it can be a method of the project
ROOT = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(@?[A-Za-z_]\w*)(?:\s*(?:[!?]\s*)?(?:\.\s*\w+|\((?:[^()]|\([^()]*\))*\)|\[[^\[\]]*\]))*\s*(?:[!?]\s*)?\.\s*$")
CALL = re.compile(r"(?P<name>[A-Za-z_]\w*)\s*(?:<[^<>();{}]*(?:<[^<>();{}]*>)?[^<>();{}]*>)?\s*\(")


class _Names:
    """What the names of the codebase stand for: `types` that can be or use a component (not a `DbContext`, and not a
    row), their `methods` with those of the base classes, and the `values`: properties that are not a delegate."""

    def __init__(self, base, data):
        own = {}
        for x in base["types"].values():
            own.setdefault(x["name"], []).append(x)
        bases = {name: {DOM._short(b) for x in found for b in x["bases"]} for name, found in own.items()}
        self.types = {name for name in own if name not in data and not any(b.endswith("DbContext") for b in bases[name])}
        self.methods = {}
        for name in own:
            todo, seen = [name], set()
            while todo:
                x = todo.pop()
                if x in own and x not in seen:
                    seen.add(x)
                    todo += bases[x]
            self.methods[name] = {m["name"] for x in seen for y in own[x] for m in y.get("methods", [])}
        self.all_methods = set().union(*(self.methods[x] for x in self.types)) if self.types else set()
        self.values = {p["name"] for found in own.values() for t in found for p in t.get("properties", []) if not DELEGATE.search(p.get("type") or "")} - self.all_methods


class _Given:
    """The places of a method that give code of the project to another call, or run it without its name and a bracket:
    `Select(Refund)`, `ForEach(Tools.Undo)`, `undo.Pop()()` or `steps[0]()`."""

    def __init__(self, s, span, params, receivers, owner, names):
        self.words = words = [(m[0], m.start()) for m in TOKEN.finditer(s, *span)]
        self.text = [w for w, _ in words] + [""] * 3
        self.names, self.match, stack = names, {}, []
        for i, w in enumerate(self.text):
            if w == "(":
                stack.append(i)
            elif w == ")" and stack:
                self.match[i] = stack.pop()
        self.ends = {i: k for k, i in self.match.items()}
        self.known = set(params) | set(receivers)
        code = names.methods.get(owner, set()) - {owner} | {k for k, v in {**receivers, **params}.items() if DELEGATE.search(v or "")}
        for i, w in enumerate(self.text):
            if DELEGATE.fullmatch(w):
                code.add(self._variable(i))
            elif self._word(i) and (self._local_function(i) or self._holds_a_lambda(i)):
                code.add(w)
        self.code = code - {None}
        self.places = [words[i][1] for i in range(len(words)) if self._gives(i) or self._runs(i)]

    def first(self, start, end):
        """The offset of the first of these places in a part of the method, or None."""
        return next((x for x in self.places if start <= x < end), None)

    def _word(self, i):
        return re.match(r"[^\W\d]", self.text[i]) and self.text[i] not in DOM.KEYWORDS | CS.KEYWORDS

    def _after(self, i):
        """The index of the sign after a name and its type arguments."""
        k, depth = i + 1, 0
        while self.text[k] == "<" or depth and re.fullmatch(r"\w+|[<>,.?\[\]]", self.text[k]):
            depth += {"<": 1, ">": -1}.get(self.text[k], 0)
            k += 1
            if not depth:
                return k
        return i + 1

    def _variable(self, i):
        """The variable that a delegate type declares, also in `List<Func<Task>> undo`."""
        k, depth = i + 1, 0
        while re.fullmatch(r"\w+|[<>,.?\[\]]", self.text[k]):
            if depth <= 0 and self._word(k) and self.text[k - 1] != ".":
                return self.text[k]
            depth += {"<": 1, ">": -1}.get(self.text[k], 0)
            k += 1
        return None

    def _local_function(self, i):
        k = self._after(i)
        if self.text[k] != "(" or not i or not (self._word(i - 1) or self.text[i - 1] in {">", "]", "?", "void", "int", "bool", "string", "long", "decimal", "double", "object"}):
            return False
        k = self.ends.get(k, len(self.words)) + 1
        return k < len(self.words) and self.text[k] in {"=>", "{", "where"}

    def _holds_a_lambda(self, i):
        if self.text[i + 1] != "=":
            return False
        k = i + 2 + (self.text[i + 2] == "async")
        return self.text[(self.ends.get(k, k) if self.text[k] == "(" else k) + 1] == "=>"

    def _gives(self, i):
        w, names = self.text[i], self.names
        if w not in self.code and w not in names.all_methods or self.text[self._after(i)] == "(" or self.text[i + 1] == "=" or self.text[max(i - 2, 0)] == "nameof" \
                or self.text[i + 1] == ":" and self.text[i - 1] in {"(", ",", "{", ";", "}"}:
            return False
        if self.text[i - 1] != "." or i < 2:
            return w in self.code
        if self.text[i + 1] == "." or self.text[i + 1] in "!?[" and self.text[i + 1]:
            return False
        k = i
        while k > 1 and self.text[k - 1] in {".", "!", "?"}:
            k -= 1
        root = self.text[k - 1]
        if self.text[i - 2] == "this":
            return w in self.code
        if w not in names.all_methods:
            return False
        if root in names.methods:
            return w in names.methods[root]
        return root in self.known or not root[:1].isupper()

    def _runs(self, i):
        if self.text[i] != "(" or not i:
            return False
        k = i - 1 - (self.text[i - 1] == "!")
        if self.text[k] == "]":
            return True
        before = self.match.get(k, 0) - 1  # the sign before the `(` of the brackets that end here
        return self.text[k] == ")" and before >= 0 and bool(self._word(before) or self.text[before] in {">", ")", "]"})


def _hidden(src, part, span, params, receivers, sites, names, given):
    """Three lines of a part of a method, or None: the first use of a component (`_orders` or `this._orders`) that is
    not one of the calls in `sites`, the first call with `this.` or `base.`, and the first other code that can use a
    component. A call on an object from a library, on a `DbContext` or on a row cannot."""
    s, types = src.struct, names.types
    known = {x["offset"] for x in sites}
    mine = {k for k, v in receivers.items() if DOM._short(v).rstrip("?") in types}
    use = next((m.start("name") for m in re.compile(rf"(?<![\w.])(?:this\s*\.\s*)?(?P<name>{'|'.join(map(re.escape, sorted(mine))) or '-'})\b(?!\s*[=:](?!=))(?:\s*(?:[!?]\s*)?\.\s*(?P<value>\w+)\b(?!\s*(?:[!?]\s*)?[.(<\[]))?").finditer(s, *part)
                if m.start("name") not in known and m["value"] not in names.values), None)
    own = next((m.start() for m in re.compile(r"\b(?:this|base)\s*\.\s*\w+\s*\(").finditer(s, *part)), None)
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
    if other is None:
        other = given.first(*part)
    return tuple(x if x is None else src.line(x) for x in (use, own, other))


def _of_a_library(s, span, params, receivers, types, root):
    """Whether the type of a variable is not one of the codebase, or the name is a class of .NET. Another name can
    come from a base class."""
    found = [params[root]] if root in params else []
    for t, end in DOM.declared(s, span, root):
        made = (MADE.match(s, end) or MAKES_ITS_OWN.match(s, end)) if t == "var" else None
        found.append(made[1] if made else t if t != "var" else "IDbContextTransaction" if TRANSACTION.match(s, end) else None)
    if not found:
        found = [receivers.get(root) or (root if root in LIBRARY and root not in types else None)]
    return all(t and not {DOM._short(x) for x in re.findall(r"[\w.]+", re.sub(r"\bILogger<.*>", "", t))} & types for t in found)


def _names_again(s, span, name):
    """Whether a method has more than one variable with a name, for example in two loops, or in a lambda."""
    if re.search(rf"(?<![\w.]){name}\s*=>|\((?:[^()]*,)?\s*{name}\s*(?:,[^()]*)?\)\s*=>|\bvar\s*\([^()]*\b{name}\b", s[span[0]:span[1]]):
        return True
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
    names = _Names(base, {x[k] for x in dom["dbsets"] for k in ("context", "entity")})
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
                hidden = lambda *part, given=_Given(src.struct, span, params, receivers, name, names) if tries or chains else None: _hidden(src, part, span, params, receivers, sites, names, given)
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
                    x["hidden"] = hidden(*x["try"])[0]
                    for part in [*x["catches"], *([x["finally"]] if x["finally"] else [])]:
                        part["hidden"] = min((line for line in hidden(part["start"], part["end"]) if line), default=None)
                for x in chains:
                    x["path"] = whole.path(x["at"], stated)
                    for b in x["branches"]:
                        use, this, b["other"] = hidden(b["start"], b["end"])
                        b["hidden"] = min((line for line in (use, this) if line), default=None)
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
