#!/usr/bin/env python3
"""Call-site facts of a C# codebase for the behaviour layer, read as text — without building it.

    python scan_behaviour.py <source-folder>      print the facts as JSON (configuration values left out)

Standard library only. It loads the domain skill's scanner (scan_domain.py) by path, and through it the
components skill's scanner (scan_csharp.py), and uses their text helpers (match_brace, match_paren,
_members, Source, TYPE_DECL, _locals, _parts, …), so every layer reads C# the same way; neither file is
changed. A fact is reported only where a pattern states it with certainty, at its file:line. Facts:

  types       per type: kind, file, line, bases, receivers (field and constructor-dependency names →
              type), methods (name, line, public, parameters); `fault` is the member that shows a fault in a
              result; `access` has the authorization attributes of the type, and `access` of a method its own
  methods     per method with a body:
                sites    every `<receiver>.<Member>(…)` on a field or dependency, and every call of an
                         own method, with its arguments (literal, parameter, local-from-call,
                         expression, other), the innermost if / else / switch branch around it, and
                         the try / catch / finally part it sits in; `use` says what the method does with
                         the result: ignored, returned, translated or other
                chains   if / else if / else chains and switch statements, with each branch's condition;
                         `falls_through` on a case label that runs the code of the next label
                exits    guard clauses `if (…) throw new X(…);` and `if (…) return …;`
                tries    try statements with their catch clauses (type, filter, rethrow) and finally block;
                         `does` on a catch says how a block with only log calls ends
                a site, an exit, a try and a chain have a `path`: the conditions around and before
                         them (../../csharp_path.py), without the exits above, which have their own rule;
                         `more` on a try is the line of a `throw` or a `try` in its try block, and on a catch
                         or finally block the line of a `try` in it
                flow     the steps of the method for a sequence diagram (scan_flow.py), with `arity`: how many
                         arguments the method takes, at least and at most
  validators  classes based on FluentValidation's AbstractValidator<T>, with their RuleFor statements
  events      event types, handlers and raises, as scan_domain.py reads them
"""

import http
import importlib.util
import json
import pathlib
import re
import sys
import types

HERE = pathlib.Path(__file__).resolve().parent
SCAN_DOMAIN = HERE.parent.parent / "arch-ontology-components-domain" / "scripts" / "scan_domain.py"
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
TRY = re.compile(r"\btry\s*\{")
RETURN = re.compile(r"\s*\{?\s*return\b")
VALIDATOR = re.compile(r"\bAbstractValidator\s*<\s*(?P<model>[\w.]+)\s*>")
RULE_FOR = re.compile(r"\bRuleFor\s*\(")
CONFIGURE_AWAIT = re.compile(r"\.\s*ConfigureAwait\s*\(\s*(?:true|false)\s*\)$")
SHOWS_A_FAULT = "IsFault|IsFaulted|HasFault|IsFailure|IsFailed|IsError|HasError"
SHOWS_SUCCESS = "IsSuccess|IsOk|Succeeded"
A_FAULT = "Fault|Faults|Error|Errors"  # the property that holds the fault itself
FAULT_TEST = re.compile(rf"(?P<not>!\s*)?(?P<name>\w+)\s*\.\s*(?:(?P<bad>{SHOWS_A_FAULT})|(?P<good>{SHOWS_SUCCESS})|(?:{A_FAULT})\s*(?:!=|is\s+not)\s*null)"
                        r"(?:\s*(?:==|is)\s*(?P<value>true|false))?")
ACCESS = {"Authorize", "AllowAnonymous"}
CONTROLLER = re.compile(r"\w*Controller(?:Base)?")
ANSWERS = {"Forbid": 403, "ForbidResult": 403, "Unauthorized": 401, "UnauthorizedResult": 401, "HttpUnauthorizedResult": 401, "Challenge": 401,
           "ChallengeResult": 401, "NotFound": 404, "HttpNotFound": 404, "NotFoundResult": 404, "HttpNotFoundResult": 404, "BadRequest": 400,
           "BadRequestResult": 400, "Conflict": 409}
WITH_STATUS = {"StatusCode", "StatusCodeResult", "HttpStatusCodeResult", "HttpException", "HttpResponseException", "HttpResponseMessage", "Problem"}
STATUS_NAMES = {s.name.replace("_", "").lower(): s.value for s in http.HTTPStatus}
ANSWER = re.compile(r"(?:new\s+)?(?:\w+\s*\.\s*)*(?P<name>\w+)\s*\(")
STATUS = re.compile(r"(?:\(\s*int\s*\)\s*)?(?:statusCode\s*:\s*)?(?:(?P<number>[1-5]\d\d)|(?:\w+\s*\.\s*)*(?:HttpStatusCode\s*\.\s*(?P<word>\w+)|StatusCodes\s*\.\s*Status(?P<core>[1-5]\d\d)\w*))\s*$")
LOG_CALL = re.compile(r"(?:await\s+)?(?:(?:this\s*\.\s*)?\w*(?:log|logger)\s*\.\s*\w+|(?:Console(?:\s*\.\s*(?:Error|Out))?|Debug|Trace)\s*\.\s*Write\w*)\s*\(", re.I)
CONTROL = re.compile(r"\b(?:return|throw|break|continue|goto|yield)\b")
LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"|-?\d+(?:\.\d+)?[mMdDfFlL]?|true|false|null')


def _load_domain():
    spec = importlib.util.spec_from_file_location("scan_domain_for_behaviour", SCAN_DOMAIN)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _load_flow():
    spec = importlib.util.spec_from_file_location("scan_flow_for_behaviour", HERE / "scan_flow.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DOM = _load_domain()
FLOW = _load_flow()
CS = DOM.CS
INVOKE = re.compile(DOM.INVOKE.pattern.replace("(?P<recv>", r"(?:this\s*\.\s*)?(?P<recv>", 1))  # also `this._orders.Save(…)`
# the calls that INVOKE does not have: `_orders?.Save(…)`, `_orders.Value.Save(…)` on a `Lazy<T>`, and both
INVOKE_WIDE = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(?P<recv>[A-Za-z_]\w*)(?P<q1>\s*[?!])?(?P<value>\s*\.\s*Value\b(?P<q2>\s*[?!])?)?\s*\.\s*(?P<member>[A-Za-z_]\w*)\s*(?:<[^>()]*>)?\s*\(")
_skip_ws, _word_at, _chains, _squash = DOM._skip_ws, DOM._word_at, DOM._chains, DOM._squash


def _awaited(s, brace, floor):
    """Whether the statement that has the lambda with this `{` waits before it, such as `await Run(async () => {`."""
    k, depth = brace - 1, 0
    while k > floor and (depth or s[k] not in ";{}"):
        depth = depth + 1 if s[k] == ")" else max(depth - 1, 0) if s[k] == "(" else depth
        k -= 1
    return bool(re.search(r"\bawait\b", s[k + 1:brace]))


def http_answer(text):
    """The HTTP status that a returned value or a thrown exception gives, or None when the text does not show it."""
    m = ANSWER.match(text)
    if not m:
        return None
    if m["name"] not in WITH_STATUS:
        return ANSWERS.get(m["name"])
    close = CS.match_paren(text, m.end() - 1)
    for argument in CS.split_top(text[m.end():close]):
        s = STATUS.match(argument.strip())
        if s:
            return int(s["number"] or s["core"]) if s["number"] or s["core"] else STATUS_NAMES.get(s["word"].lower())
    return None


def _exits(src, span, whole):
    """Guard clauses that leave the method: `if (…) throw new X(…);` and `if (…) return …;`. One in a lambda or in a
    local function has `inner`: it stops only the later calls in that code."""
    s, code, out = src.struct, src.code, []
    for m in DOM.GUARD.finditer(s, span[0], span[1]):
        inner = whole.inner(m.start())
        close = CS.match_paren(s, m.end() - 1)
        t = DOM.THROW.match(s, close + 1)
        if t:
            # an exception in a lambda that the method waits for also leaves the method
            while inner and inner[0] == "lambda" and _awaited(s, inner[2], span[0]):
                inner = whole.inner(inner[2] - 1)
            out.append({"kind": "throw", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "leaves": s.index("throw", close), "throws": DOM._short(t.group("type")), "returns": None, "inner": inner,
                        "answer": http_answer(code[s.index("new", s.index("throw", close)):s.find(";", t.end())])})
            continue
        r = RETURN.match(s, close + 1)
        if r:
            stop = s.find(";", r.end())
            value = _squash(code[r.end():stop]) if 0 <= stop < span[1] else ""
            out.append({"kind": "return", "condition": _squash(code[m.end():close]), "line": src.line(m.start()),
                        "offset": m.start(), "leaves": s.index("return", close), "throws": None, "returns": value or "nothing", "inner": inner,
                        "answer": http_answer(value)})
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
            return start == site["start"] and stop == site["close"] + 1


def _waits(s, span, site, stop):
    """Whether the method waits for the result of a call before the offset `stop`."""
    start = DOM._header(s, site["start"], span[0])
    before = s[start:site["start"]]
    if re.search(r"\bawait\b", before) or re.match(r"\s*\.\s*(?:Wait|Result|GetAwaiter)\b", s[site["close"] + 1:stop]):
        return True
    m = re.search(r"([A-Za-z_]\w*)\s*=\s*$", before)
    return bool(m and re.search(rf"\bawait\b[^;]*\b{m[1]}\b|\b{m[1]}\s*\.\s*(?:Wait|Result|GetAwaiter)\b|\bWaitAll\s*\([^;]*\b{m[1]}\b", s[site["close"]:stop]))


LIBRARY = {"string", "int", "long", "decimal", "double", "bool", "char", "object", "String", "Math", "Console", "Convert", "Guid", "DateTime", "DateTimeOffset",
           "DateOnly", "TimeOnly", "TimeSpan", "Enum", "Array", "Enumerable", "Task", "Regex", "JsonSerializer", "Path", "Environment", "Debug", "Trace", "Encoding",
           "CultureInfo", "Stopwatch", "Activity", "Log", "Interlocked", "File", "Directory", "Thread", "StringComparer", "ArgumentNullException", "ArgumentException", "ArgumentOutOfRangeException", "ObjectDisposedException"}
ON_A_RESULT = {"ConfigureAwait", "GetAwaiter", "GetResult", "AsTask", "Wait", "ToList", "ToArray", "ToString"}
ONE_VALUE = r"(?=(?:[^;?{]|\?[.\[])*;)"  # the value has no choice, such as `a ? b : c`, `a ?? b` or `a switch { … }`
MAKES_ITS_OWN = re.compile(r"=\s*(?:await\s+)?(Stopwatch|Activity|DateTime|DateTimeOffset|TimeSpan|Guid)\s*\." + ONE_VALUE)  # the value of a `var`
TRANSACTION = re.compile(r"=\s*(?:await\s+)?[\w.]+\.Database\s*\.\s*BeginTransaction(?:Async)?\s*\(" + ONE_VALUE)
MADE = re.compile(r"=\s*new\s+([\w.]+)\s*")
READS_A_LIST = {"Count", "Length", "Add", "Push", "Enqueue", "Clear"}  # of delegates: it runs none of them
RUNS_LATER = {"Task", "Lazy", "Thread", "Timer"}  # the object keeps a lambda and can run it
DELEGATES = r"Func|Action|Predicate|Comparison|Converter|\w*EventHandler"
A_DELEGATE = re.compile(r"\bdelegate\s+(?:[\w.<>,?\[\]]+\s+)+?(\w+)\s*(?:<[^<>()]*>\s*)?\(")  # a type of the project
ACCESSORS = re.compile(r"\b(\w+)\s*\{\s*(?:get|set|init)\b")
PLAIN = LIBRARY - {"object", "Task", "Lazy", "Thread", "Activity", "Log"} | {"byte", "sbyte", "short", "ushort", "uint", "ulong", "float", "nint", "Int32", "Int64", "Decimal", "Boolean", "Uri", "Version", "List", "IList", "IReadOnlyList",
           "ICollection", "IReadOnlyCollection", "IEnumerable", "HashSet", "ISet", "Dictionary", "IDictionary", "IReadOnlyDictionary", "ImmutableArray", "ImmutableList", "Nullable", "System", "Collections", "Generic"}  # types of a plain value
IMPORTED = re.compile(r"\busing\s+static\s+([\w.]+)\s*;")
LAMBDA = re.compile(r"(?:(?<![\w>)\]\s])|(?<![\w>)\]\s])\s+|\b(?:async|static|return)\s*)(\((?:[^()]|\([^()]*\))*\))\s*=>")
TOKEN = re.compile(r"\w+|=>|==|[^\w\s]")
RUNS_A_DELEGATE = {"Invoke", "InvokeAsync", "BeginInvoke", "DynamicInvoke"}  # it can be a method of the project
ROOT = re.compile(r"(?<![\w.])(?:this\s*\.\s*)?(@?[A-Za-z_]\w*)(?:\s*(?:[!?]\s*)?(?:\.\s*\w+|\((?:[^()]|\([^()]*\))*\)|\[[^\[\]]*\]))*\s*(?:[!?]\s*)?\.\s*$")
CALL = re.compile(r"(?P<name>[A-Za-z_]\w*)\s*(?:<[^<>();{}]*(?:<[^<>();{}]*>)?[^<>();{}]*>)?\s*\(")


class _Names:
    """What the names of the codebase stand for: `types` that can be or use a component (not a `DbContext`, and not a
    row), their `methods` and the types of their `properties`, both with those of the base classes, the `delegates` that
    a class holds or gives, and the `values`: properties that are certainly no delegate and no component."""

    def __init__(self, base, dbsets, sources):
        own = {}
        for x in base["types"].values():
            own.setdefault(x["name"], []).append(x)
        kin = {name: self._kin(name, own) for name in own}
        rows, contexts = {x["entity"] for x in dbsets}, {x["context"] for x in dbsets}
        self.kin = {name: seen & set(own) for name, seen in kin.items()}
        self.types = {name for name in own if name not in rows and not any(b.endswith("DbContext") for b in kin[name] - ({name} - contexts))
                      and not (name in contexts and any(b.endswith("Context") for b in kin[name]))}
        self.plain = PLAIN - set(own) | {name for name in own if name in rows or any(x["kind"] == "enum" for x in own[name])}
        self.methods = {name: {m["name"] for x in seen for y in own[x] for m in y.get("methods", [])} for name, seen in self.kin.items()}
        self.components = {name for name in self.types if self.methods[name] and any(x["kind"] == "interface" for x in own[name])}
        self.all_methods = set().union(*(self.methods[x] for x in self.types)) if self.types else set()
        self.delegate = re.compile(rf"\b(?:{'|'.join([DELEGATES, *sorted({m[1] for s in sources for m in A_DELEGATE.finditer(s.struct)})])})\b")
        self.delegates, self.makers, held = {}, {}, {}
        field = re.compile(rf"(?:\b(?:public|internal|private|protected|static|readonly|virtual|override|abstract|required|new)\s+)+(?:{self.delegate.pattern}|\w+\s*<[^;(){{}}=]*{self.delegate.pattern})(?:\s*<[^;{{}}=]*>)?[\s?>\[\]]*?\s(\w+)\s*([;={{(])")
        for src in sources:
            for m in CS.TYPE_DECL.finditer(src.struct):
                if m.group("open") != "{":
                    continue
                body, name = (m.end(), CS.match_brace(src.struct, m.end() - 1)), m.group("name")
                for x in field.finditer(src.struct, *body):
                    (self.makers if x[2] == "(" else self.delegates).setdefault(name, set()).add(x[1])
                for x in CS.PROPERTY.finditer(src.struct, *body):
                    held.setdefault(name, []).append((x.group("name"), x.group("type")))
                for x in ACCESSORS.finditer(src.struct, *body) if m.group("kind") == "interface" else ():
                    held.setdefault(name, []).append((x[1], re.split(r"[;{}]", DOM.PATH.window(src.struct, body[0], x.start(), 200))[-1].strip()))
        self.properties, plain, other = {}, set(), set()
        for name, seen in self.kin.items():
            found = self.properties[name] = {}
            for prop, text in [(p["name"], p.get("type")) for x in seen for y in own[x] for p in y.get("properties", [])] + [p for x in seen for p in held.get(x, [])]:
                found.setdefault(prop, text or "")
                (plain if text and set(re.findall(r"\w+", text)) - {"required"} <= self.plain else other).add(prop)
        self.values = plain - other
        self.held = plain | other  # each property
        self.holders = {prop for found in self.properties.values() for prop, text in found.items() if self._components_in(text)}
        shown = "|".join(sorted(LIBRARY))
        self.hides = {}  # a member with the name of a class of .NET
        for src in sources:
            for m in CS.TYPE_DECL.finditer(src.struct):
                if m.group("open") == "{":
                    for x in re.compile(rf"[\w>\]?]\s+({shown})\s*(?:[;={{]|=>)").finditer(src.struct, m.end(), CS.match_brace(src.struct, m.end() - 1)):
                        self.hides.setdefault(m.group("name"), set()).add(x[1])

    @staticmethod
    def _kin(name, own):
        """The type and all its base types."""
        todo, seen = [name], set()
        while todo:
            x = todo.pop()
            if x not in seen:
                seen.add(x)
                todo += [DOM._short(b) for y in own.get(x, []) for b in y["bases"]]
        return seen

    def _components_in(self, text):
        return self.components & {DOM._short(x) for x in re.findall(r"[\w.]+", text)}

    def of(self, found, owner):
        """The names that a class has in `methods`, `delegates` or `makers`, also from its base classes."""
        return set().union(*(found.get(x, set()) for x in self.kin.get(owner, {owner})))


class _Given:
    """The places of a method that give code of the project to another call, or run it without its name and a bracket:
    `Select(Refund)`, `ForEach(Tools.Undo)`, `undo.Pop()()` or `steps[0]()`."""

    def __init__(self, s, span, params, receivers, owner, names, imported):
        self.words = words = [(m[0], m.start()) for m in TOKEN.finditer(s, *span)]
        self.text = [w for w, _ in words] + [""] * 3
        self.names, self.match, stack = names, {}, []
        for i, w in enumerate(self.text):
            if w == "(":
                stack.append(i)
            elif w == ")" and stack:
                self.match[i] = stack.pop()
        self.ends = {i: k for k, i in self.match.items()}
        self.s, self.span, self.params, self.makers = s, span, params, names.of(names.makers, owner)
        self.members, self.kinds = {**names.properties.get(owner, {}), **receivers}, {}
        self.hidden = names.of(names.hides, owner)
        self.delegates = names.of(names.delegates, owner) | {k for k, v in {**self.members, **params}.items() if names.delegate.search(v or "")}
        for i, w in enumerate(self.text):
            if names.delegate.fullmatch(w):
                self.delegates.add(self._variable(i))
            elif self._word(i) and self._holds_a_lambda(i):
                self.delegates.add(w)
        self.delegates.discard(None)
        self.code = names.methods.get(owner, set()) - {owner} | self.delegates | set().union(*(names.methods.get(x, set()) for x in imported))
        self.code |= {w for i, w in enumerate(self.text) if self._word(i) and self._local_function(i)}
        self.components = {k for k, v in {**self.members, **params}.items() if self._short(v) in names.components}
        for i, w in enumerate(self.text):  # in the order of the method: a variable can take the value of an earlier one
            if self._word(i) and i and self.text[i + 1] in {"=", "in"} and (self.text[i - 1] == "var" or self._short(self.text[i - 1]) in names.components):
                gives, holds = self._value(i + 2)
                if gives:
                    self.delegates.add(w)
                    self.code.add(w)
                if holds or self.text[i - 1] != "var":
                    self.components.add(w)
        self.places = [words[i][1] for i in range(len(words)) if self._gives(i) or self._runs(i)]

    @staticmethod
    def _short(text):
        return DOM._short((text or "").rstrip("?"))

    def _value(self, i):
        """Whether the value from a sign on can be a delegate, and whether it can be a component."""
        gives = holds = False
        while self.text[i] not in {"", ";", ")", "{", "=>"}:
            w, after = self.text[i], self.text[self._after(i)]
            if self._word(i):
                bare = self.text[i - 1] != "." or self.text[i - 2] == "this"
                gives = gives or bool(self.text[i - 1] != "." and self.names.delegate.fullmatch(w)) or self._gives(i) or bare and w in self.makers
                holds = holds or bare and w in self.components and after not in {".", "?", "!"} or self.text[i - 1] == "." and after != "(" and self._holds(i, w)
            i = self.ends.get(i, i) + 1 if w == "(" and self._word(i - 1) else i + 1  # not the arguments of a call
        return gives, holds

    def _holds(self, i, name):
        """Whether a property at this place can be a component."""
        root = self.text[i - 2]
        kind = self._type(root)
        found = self.names.properties.get(kind, {}).get(name)
        if kind in self.names.types and root in self.members:
            return name in self.names.held and not self.is_a_value(root, name)
        return bool(self.names._components_in(found)) if found else name in self.names.holders and kind in {"var", None}

    def _type(self, root):
        """The type of a variable, a parameter or a member; `var` when the code does not show it, None when there is none."""
        if root not in self.kinds:
            self.kinds[root] = self._find_type(root)
        return self.kinds[root]

    def _find_type(self, root):
        if root in self.params:
            return self._short(self.params[root])
        found = {self._short(t) if t else "var" for t, _ in DOM.declared(self.s, self.span, root)} if re.fullmatch(r"\w+", root) else set()
        if found:
            return found.pop() if len(found) == 1 else "var"
        return self._short(self.members[root]) if self.members.get(root) else None

    def first(self, start, end):
        """The offset of the first of these places in a part of the method, or None."""
        return next((x for x in self.places if start <= x < end), None)

    def is_a_value(self, root, name):
        """Whether a property of a component is no delegate, no component and no method."""
        return name in self.names.values and (name not in self.names.all_methods or self._type(root) in self.names.methods and name not in self.names.methods[self._type(root)])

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
        k = i + 2
        while self.text[k] in {"async", "static"}:
            k += 1
        return self.text[k] == "delegate" or self.text[k] == "new" and self.text[k + 1] in RUNS_LATER or self.text[(self.ends.get(k, k) if self.text[k] == "(" else k) + 1] == "=>"

    def _gives(self, i):
        w, names = self.text[i], self.names
        if w not in self.code and w not in names.all_methods or self.text[self._after(i)] == "(" or self.text[i + 1] == "=" or self._is_named(i) \
                or self.text[i + 1] == ":" and self.text[i - 1] in {"(", ",", "{", ";", "}"}:
            return False
        if self.text[i - 1] == "=" and self.text[i - 2] in {"+", "-"} and self.text[i + 1] == ";" and w not in self.components:
            return False  # an event keeps the method
        if self.text[i - 1] != "." or i < 2:
            return w in self.code and not (self.text[i + 1] == "." and self.text[i + 2] in READS_A_LIST)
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
        kind = "var" if root in {")", "]"} else self._type(root) if k < 3 or self.text[k - 2] != "." or self.text[k - 3] == "this" else "var"
        if kind is None and root in names.methods:
            kind = root
        if kind == "var":
            return root in self.components or w not in names.held | {"Count", "Length"}
        return kind in names.types and w in names.methods[kind] if kind else not root[:1].isupper()

    def _is_named(self, i):
        while i > 1 and self.text[i - 1] == ".":
            i -= 2
        return self.text[max(i - 2, 0)] == "nameof"

    def _runs(self, i):
        if self.text[i] != "(" or not i:
            return False
        k = i - 1 - (self.text[i - 1] == "!")
        if self.text[k] == "]":
            return True
        start = self.match.get(k, 0)  # the `(` of the brackets that end here
        if self.text[k] != ")" or not start or self.text[start - 1] in {"if", "while", "for", "foreach", "switch", "lock", "using", "fixed", "catch", "when"}:
            return False
        if self._word(start - 1) or self.text[start - 1] in {")", "]"} or self.text[start - 1] == ">" and self._type_arguments(start - 1):
            return True
        inside = self.text[start + 1:k]
        return any(w in self.code for w in inside) or not all(re.fullmatch(r"\w+|[<>,.?\[\]]", w) for w in inside)  # else a cast

    def _type_arguments(self, i):
        """Whether a `>` ends the type arguments of a name, and is not a comparison."""
        depth = 0
        while i > 0 and re.fullmatch(r"\w+|[<>,.?\[\]]", self.text[i]):
            depth += {">": 1, "<": -1}.get(self.text[i], 0)
            i -= 1
            if not depth:
                return bool(self._word(i))
        return False


def _hidden(src, part, span, params, receivers, sites, names, given):
    """Three lines of a part of a method, or None: the first use of a component (`_orders` or `this._orders`) that is
    not one of the calls in `sites`, the first call with `this.` or `base.`, and the first other code that can use a
    component. A call on an object from a library, on a `DbContext` or on a row cannot."""
    s, types = src.struct, names.types
    values = [v for v in CS.lazy_values(s, span, receivers, params) if DOM._short(v["type"]).rstrip("?") in types]
    known = {x["offset"] for x in sites} | {v["at"] for v in values}
    mine = {k for k, v in receivers.items() if DOM._short(CS.dependency_type(v)).rstrip("?") in types} | given.components | {v["name"] for v in values}
    use = next((m.start("name") for m in re.compile(rf"(?<![\w.])(?:this\s*\.\s*)?(?P<name>{'|'.join(map(re.escape, sorted(mine))) or '-'})\b(?!\s*[=:](?!=))(?:\s*(?:[!?]\s*)?\.\s*(?P<value>\w+)\b(?!\s*(?:[!?]\s*)?[.(<\[]))?").finditer(s, *part)
                if m.start("name") not in known and not (m["value"] and given.is_a_value(m["name"], m["value"]))), None)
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
                re.fullmatch(r"(?:this\s*\.\s*)?@?\w+\s*(?:[?!]\s*)?\.\s*(?:Value\s*(?:[?!]\s*)?\.\s*)?", chain[0]) or m["name"] in ON_A_RESULT):
            continue  # the call of the site itself, or a call of .NET on its result
        if not re.search(r"\.\s*$", before):
            other = m.start()  # a method of the class or of a base class
        elif not chain or m["name"] in RUNS_A_DELEGATE or given.names.holders & set(re.findall(r"\.\s*(\w+)", chain[0])) or not _of_a_library(s, span, params, receivers, types, chain[1], given.hidden):
            text = before.rstrip()[:-1].rstrip()
            other = None if text.endswith('"') else m.start()
        if other is not None:
            break
    if other is None:
        other = given.first(*part)
    return tuple(x if x is None else src.line(x) for x in (use, own, other))


def _of_a_library(s, span, params, receivers, types, root, hidden):
    """Whether the type of a variable is not one of the codebase, or the name is a class of .NET. Another name can
    come from a base class."""
    found = [params[root]] if root in params else []
    for t, end in DOM.declared(s, span, root):
        made = (_made(s, end) or (MAKES_ITS_OWN.match(s, end) or [None, None])[1]) if t == "var" else None
        found.append(None if made in RUNS_LATER else made if made else t if t != "var" else "IDbContextTransaction" if TRANSACTION.match(s, end) else None)
    if not found:
        found = [receivers.get(root) or (root if root in LIBRARY and root not in types | hidden else None)]
    return all(t and not {DOM._short(x) for x in re.findall(r"[\w.]+", re.sub(r"\bILogger<.*>", "", t))} & types for t in found)


def _made(s, end):
    """The type of `= new Type<…>` with its type arguments, or None."""
    m = MADE.match(s, end)
    if not m:
        return None
    stop, depth = m.end(), 0
    while s[stop:stop + 1] == "<" or depth and s[stop:stop + 1] not in {"", ";", "{"}:
        depth += {"<": 1, ">": -1}.get(s[stop], 0)
        stop += 1
        if not depth:
            break
    return m[1] + s[m.end():stop]


def _names_again(s, span, name):
    """Whether a method has more than one variable with a name, for example in two loops, or in a lambda."""
    body = s[span[0]:span[1]]
    if re.search(rf"(?<![\w.]){name}\s*=>|\bvar\s*\((?:[^()]|\([^()]*\))*\b{name}\b|\b(?:from|join|let|into)\s+(?:[\w.]+\s+)?{name}\b|\bis\s*(?:[\w.]+\s*)?\{{[^{{}}]*\}}\s*{name}\b", body):
        return True
    if any(re.search(rf"\b{name}\s*[,)]", m[1]) for m in LAMBDA.finditer(body)):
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
            caught = words[1] if ctype and len(words) > 1 else None
            again = r"\bthrow\s*" + (rf"(?:{re.escape(caught)}\s*)?" if caught else "") + ";"
            entry["catches"].append({"header": f"catch ({ctype})" if ctype else "catch", "type": ctype, "line": line,
                                     "start": j, "end": block_end + 1, "rethrows": bool(re.search(again, s[j + 1:block_end])),
                                     "silent": not re.search(r"\bthrow\b", s[j + 1:block_end]),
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


def _next(s, k):
    return _skip_ws(s, k, len(s))


def _statements(s, start):
    """The statements of a block, or the one statement, from an offset on: (start, end) of each, without the `;`. None
    when one has a block of its own."""
    k = _next(s, start)
    if s[k:k + 1] != "{":
        end = DOM._statement_end(s, k, len(s))
        return None if "{" in s[k:end] or s[end:end + 1] != ";" else [(k, end)]
    out, stop = [], CS.match_brace(s, k)
    k = _next(s, k + 1)
    while k < stop:
        end = DOM._statement_end(s, k, stop)
        if s[end:end + 1] != ";" or re.match(r"(?:if|for|foreach|while|do|switch|try|using|lock|else|fixed|unsafe|checked)\b|\{", s[k:end]):
            return None
        out.append((k, end))
        k = _next(s, end + 1)
    return out


def _only_logs(s, statements, sites):
    """Whether each of some statements only writes to a log."""
    for a, b in statements:
        m = LOG_CALL.match(s, a, b)
        if not m or CS.match_paren(s, m.end() - 1) != b - 1 or any(a <= x["offset"] < b and not re.match(r"\w*Log(?:ger)?\b", x["receiver_type"] or "") for x in sites):
            return False
    return True


def _caught(src, start, end, sites):
    """How a catch block with only log calls ends: {"does": ignore, return or translate, "to"}, or None when it does more."""
    s = src.struct
    found = _statements(s, start)
    if found is None:
        return None
    last = s[slice(*found[-1])] if found else ""
    thrown = re.fullmatch(r"throw(?:\s+(?P<new>new\s+)?(?P<what>[\w.]+)\s*(?P<args>\(.*)?)?\s*", last, re.S)
    if not _only_logs(s, found[:-1] if thrown else found, sites):
        return None
    if not thrown:
        return {"does": "ignore"}
    if not thrown["new"]:
        caught = re.search(r"\bcatch\s*\(\s*[\w.<>]+\s+(\w+)\s*\)\s*(?:when\s*\(.*\)\s*)?$", s[max(0, start - 400):start], re.S)
        return {"does": "return"} if not thrown["what"] or caught and caught[1] == thrown["what"] and not thrown["args"] else None
    return {"does": "translate", "to": DOM._short(thrown["what"])}


def _use(src, span, site, whole, returns, sites):
    """What the method does with the result of a call: {"does": ignore, return, translate or other}, with `to`, `throws`,
    `line` and `more` where they apply. `tests` is the member that the code reads to find a fault. Only certain forms get
    another word than `other`."""
    s, a, b = src.struct, site["start"], site["close"] + 1
    while True:  # the full expression: `await`, brackets, `!` and `ConfigureAwait` do not change the result
        before, after = s[:a].rstrip(), re.compile(r"\s*(?:\.\s*ConfigureAwait\s*\(\s*(?:true|false)\s*\)|\.\s*GetAwaiter\s*\(\s*\)\s*\.\s*GetResult\s*\(\s*\)|\.\s*Result\b|!(?!=))").match(s, b, span[1])
        if after:
            b = after.end()
        elif re.search(r"(?<![\w.])await$", before):
            a = len(before) - 5
        elif before.endswith("(") and s.startswith(")", _next(s, b)) and not re.search(r"(?<!\breturn)(?<!\bawait)(?<=[\w>\])])\s*\($", before):
            a, b = len(before) - 1, _next(s, b) + 1
        else:
            break
    floor, stop = span[0], _next(s, b)
    head, other = s[floor:a].rstrip(), {"does": "other"}
    direct = re.compile(rf"\s*\??\.\s*({SHOWS_A_FAULT}|{SHOWS_SUCCESS})\b").match(s, b)
    if direct:
        return dict(other, tests=direct[1])
    result = CS.short(re.sub(r"^\s*(?:\w+\.)*(?:Value)?Task\s*<(.*)>\s*$", r"\1", returns or "", flags=re.S).strip()) if returns else ""
    none = result in ("", "void", "Task", "ValueTask")  # the caller gets no result
    if s[stop:stop + 1] != ";":
        return other
    if head == "=>":  # the method is this one expression
        return {"does": "ignore" if none else "return"}
    if re.search(r"(?:^|[;{}]|\belse|\bdo)$", head) or re.search(r"\bcase\b[^;{}?]*:$|\bdefault\s*:$", head):
        return {"does": "ignore"}
    if head.endswith(")"):  # `if (…) await Save();`
        k, depth = len(head) - 1, 0
        while k >= 0:
            depth += {")": 1, "(": -1}.get(head[k], 0)
            if not depth:
                break
            k -= 1
        return {"does": "ignore"} if re.search(r"\b(?:if|for|foreach|while|using|lock)\s*$", head[:max(k, 0)]) else other
    if re.search(r"(?:^|[;{})]|\belse)\s*_\s*=$", head):
        return {"does": "ignore"}
    if re.search(r"(?<![\w.@])return$", head):
        return other if whole.inner(site["offset"]) else {"does": "ignore" if none else "return"}
    m = re.search(r"(?:^|[;{}])\s*(?:(?:var|[\w.]+(?:\s*<[^;{}=]*>)?\??)\s+)?(\w+)\s*=$", head)
    if not m or not DOM.declared(s, span, m[1]):
        return other
    name = m[1]
    read = re.compile(rf"(?<![\w.]){name}\s*[?!]?\.\s*({SHOWS_A_FAULT}|{SHOWS_SUCCESS})\b").search(s, stop, span[1])
    other = dict(other, tests=read[1]) if read else other
    following = re.compile(rf"(?<![\w.@]){name}\b").search(s, stop, span[1])
    if not following or _names_again(s, span, name):
        return other
    test = next((x for x in re.compile(r"\bif\s*\(").finditer(s, stop, following.start())
                 if x.end() <= following.start() < CS.match_paren(s, x.end() - 1)), None)
    if not test or DOM._enclosing(s, span, test.start()) != DOM._enclosing(s, span, a) or CONTROL.search(s, stop, test.start()) \
            or s[:test.start()].rstrip()[-1] not in ";}" or whole.inner(test.start()) != whole.inner(site["offset"]):
        return other
    close = CS.match_paren(s, test.end() - 1)
    condition = FAULT_TEST.fullmatch(s[test.end():close].strip())
    if not condition or condition["name"] != name:
        return other
    turned = bool(condition["not"]) != (condition["value"] == "false")
    if turned != bool(condition["good"]):
        return other  # the block is for a result without a fault
    found = _statements(s, close + 1)
    if not found or CONTROL.search(s, found[0][0], found[-1][0]):
        return other
    a, b = found[-1]
    leaves = re.fullmatch(r"(return|throw)\s+(.+)", s[a:b], re.S)
    if not leaves or whole.inner(test.start()):
        return other
    more = {} if _only_logs(s, found[:-1], sites) else {"more": src.line(found[0][0])}
    more.update(tests=other.get("tests"), line=src.line(test.start()))
    value = _squash(src.code[a + len(leaves[1]):b])
    if leaves[1] == "throw":
        made = re.match(r"new\s+([\w.]+)", value)
        return dict(more, does="translate", to=DOM._short(made[1]), throws=True) if made else other
    if re.fullmatch(rf"{name}(?:\s*[!?]?\.\s*(?:{A_FAULT}))?!?", value):
        return dict(more, does="return")
    return dict(more, does="translate", to=value)


def _own_access(types):
    """The attributes of the codebase that inherit from `Authorize`: name → the type that declares it."""
    def inherits(name, seen=()):
        return name.removesuffix("Attribute") == "Authorize" or name in types and name not in seen and any(
            inherits(b, (*seen, name)) for b in types[name]["bases"])
    return {n.removesuffix("Attribute"): t for n, t in types.items() if n.removesuffix("Attribute") not in ACCESS and inherits(n)}


def is_controller(types, name, seen=()):
    """Whether a class has a base class of ASP.NET MVC, Web API or ASP.NET Core for controllers. The base can be outside the source."""
    return name in types and name not in seen and types[name]["kind"] != "interface" and any(
        is_controller(types, b, (*seen, name)) if b in types else bool(CONTROLLER.fullmatch(b)) for b in types[name]["bases"])


def _access(src, offset, floor, own=()):
    """The authorization attributes in front of a declaration whose name is at an offset; `own` has those of the codebase."""
    s, k, depth = src.struct, offset - 1, 0
    while k > floor:
        c = s[k]
        if c in ")]":
            depth += 1
        elif c in "([":
            depth -= 1
        elif c in ";{}" and depth <= 0:
            break
        k -= 1
    out = []
    for m in CS.ATTRIBUTE_BLOCK.finditer(s, k + 1, offset):
        for a in CS.attributes(src.code[m.start():m.end()]):
            name = DOM._short(a["name"]).removesuffix("Attribute")
            if name in ACCESS:
                out.append({"name": name, "arguments": a["arguments"], "line": src.line(m.start())})
            elif name in own:
                out.append({"name": name, "arguments": a["arguments"], "line": src.line(m.start()), "class": f"{own[name]['file']}:{own[name]['line']}"})
    return out


def _shows_a_fault(t):
    """The member of a type that shows a fault, or None."""
    members = {**{p["name"]: p.get("type") or "" for p in t.get("properties", [])}, **t.get("fields", {})}
    return next((n for n in sorted(members) if re.fullmatch(f"{SHOWS_A_FAULT}|{SHOWS_SUCCESS}", n)), None) or \
        next((n for n, x in sorted(members.items()) if DOM._short(x.rstrip("?")).endswith("Fault")), None)


def _sites(src, span, receivers, own, params, wide=False):
    """The calls on a member and of the class itself. `wide`: also those through `Lazy<T>.Value`, on a variable that holds
    this value, and with `?.` (then `maybe` is the text that can be null)."""
    s, code, out = src.struct, src.code, []
    values = CS.lazy_values(s, span, receivers, params) if wide else []
    hidden = {k: CS.another_object(s, span, params, k, v) for k, v in receivers.items()}
    for m in (INVOKE_WIDE if wide else INVOKE).finditer(s, span[0], span[1]):
        recv, mine = m.group("recv"), m.start() < m.start("recv")  # `this.` gives the member, also when a variable has its name
        value, more = None if mine else CS.lazy_value_at(values, recv, m.start()), {}
        if not value and (recv not in receivers or not mine and any(a <= m.start() < b for a, b in hidden[recv])):
            continue
        if wide:
            if bool(m["value"]) != bool(not value and CS.lazy_type(receivers[recv])):
                continue
            nulls = recv if "?" in (m["q1"] or "") else recv + ".Value" if "?" in (m["q2"] or "") else None
            more = {"maybe": nulls} if nulls else {}
            recv = value["member"] if value else recv
        close = CS.match_paren(s, m.end() - 1)
        args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
        out.append({"receiver": recv, "receiver_type": DOM._short(CS.dependency_type(receivers[recv])), "member": m.group("member"), **more,
                    "line": src.line(m.start("member")), "offset": m.start("recv"), "start": m.start(), "close": close, "args": args})
    for c in src.chained:  # the next calls of a fluent chain: scan_csharp.py followed the return types
        if span[0] <= c["at"] < span[1]:
            args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, s.index("(", c["at"]) + 1, c["close"])]
            out.append({"receiver": c["receiver"], "receiver_type": DOM._short(c["type"]), "member": c["member"], "line": c["line"], "offset": c["at"],
                        "start": c["chain"], "close": c["close"], "args": args})
    for m in sorted([*CS.LOCAL_CALL.finditer(s, span[0], span[1]), *(x for p in (CS.THIS_CALL, CS.BASE_CALL) for x in (p.finditer(s, *span) if wide else ()))], key=lambda m: m.start()):
        name = m.group("member")
        before = s[max(span[0], m.start() - 1):m.start()]
        if name in own and name not in CS.KEYWORDS and before != "." and not re.search(r"\b(?:new|void|Task)\s+$", s[span[0]:m.start()]):
            close = CS.match_paren(s, m.end() - 1)
            args = [_squash(code[b:b + len(p)]) for b, p in DOM._parts(s, m.end(), close)]
            out.append({"receiver": None, "receiver_type": None, "member": name, "line": src.line(m.start("member")),
                        "offset": m.start(), "start": m.start(), "close": close, "args": args, **({"base": True} if m.re is CS.BASE_CALL else {})})
    out.sort(key=lambda x: x["offset"])
    for i, x in enumerate(out):
        x["index"] = i
    return out


TOOLS = types.SimpleNamespace(CS=CS, DOM=DOM, sites=_sites, squash=_squash, arity=CS.arity)


def _inherited(receivers_of, types):
    """The fields and dependencies that a method of a class can use: also those of its base classes. The nearest one wins."""
    def seen_by(name, below=()):
        out = {}
        for base in reversed(types.get(name, {}).get("bases", [])):
            if types.get(base, {}).get("kind") not in (None, "interface") and base not in (name, *below):
                out.update(seen_by(base, (name, *below)))
        return {**out, **receivers_of.get(name, {})}
    return seen_by


def _above(name, types):
    """The base classes of a class in the source."""
    out, todo = [], [name]
    while todo:
        for b in types.get(todo.pop(), {}).get("bases", []):
            if types.get(b, {}).get("kind") not in (None, "interface") and b not in (name, *out):
                out.append(b)
                todo.append(b)
    return out


def _overrides(src, meth):
    """Whether the declaration of a method has the word `override`."""
    name = re.compile(rf"\b{re.escape(meth['name'])}\s*(?:<[^>()]*>)?\s*\(").search(src.struct, src.lines[meth["line"] - 1])
    before = src.struct[:name.start()] if name else ""
    return bool(re.search(r"\boverride\b", before[max(before.rfind(c) for c in ";{}") + 1:]))


def scan(root, exclude=(), say=lambda text: None):
    """Every behaviour fact of the *.cs files under root. `say` gets a line at the start of each part."""
    root, sources = pathlib.Path(root), []
    say("read the source")
    base = CS.scan(root, exclude, sources)
    say("find the domain facts")
    dom = DOM.scan(root, exclude, base, sources)
    say("find the calls and their conditions")
    facts = {"root": root.name, "types": {}, "methods": [], "validators": [], "events": dom["events"], "config": base["config"], "own_members": DOM.own_members(base), "own_names": base["own_names"], "contexts": dom["contexts"]}
    receivers_of, work = {}, DOM.takes_work(base)
    for full, t in sorted(base["types"].items()):
        receivers = {k: v for k, v in t.get("receivers", {}).items() if v}
        receivers_of.setdefault(t["name"], receivers)
        facts["types"][t["name"]] = {
            "name": t["name"], "kind": t["kind"], "file": t["file"], "line": t["line"], "bases": [DOM._short(b) for b in t["bases"]],
            "fault": _shows_a_fault(t), "access": [], "private_in": DOM._short(t["inside"][-1]) if t["private"] else None, "inside": [DOM._short(x) for x in t["inside"]],
            "receivers": {k: DOM._short(CS.dependency_type(v)) for k, v in sorted(receivers.items())},
            "methods": [{"name": m["name"], "line": m["line"], "public": m["public"],
                         "params": [{"name": p["name"], "type": p.get("type")} for p in m.get("params", [])]}
                        for m in t.get("methods", [])]}
    names = _Names(base, dom["dbsets"], sources)
    chained = {}
    for t in base["types"].values():
        for m in t["methods"]:
            chained.setdefault(m["file"], []).extend(c for c in m["calls"] if c.get("follows") and not c.get("gap"))
    for src in sources:
        src.chained = sorted(chained.get(src.rel, []), key=lambda c: c["at"])
    seen_by = _inherited(receivers_of, facts["types"])
    own_access = _own_access(facts["types"])
    for n, t in facts["types"].items():
        t["controller"] = is_controller(facts["types"], n)
    raises = {}
    for x in dom["events"]["raises"]:
        raises.setdefault((x["type"], x["method"], x["file"]), []).append(x)
    for src in sources:
        imported = [DOM._short(m[1]) for m in IMPORTED.finditer(src.struct)]
        for m in CS.TYPE_DECL.finditer(src.struct):
            if m.group("name") in facts["types"] and "abstract" in m.group("mods").split():
                facts["types"][m.group("name")]["abstract"] = True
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
            known = facts["types"].get(name, {})
            if known and (src.rel == known["file"] or "partial" in m.group("mods").split()):  # not another class with the same name
                known["access"] += _access(src, m.start("name"), 0, own_access)
                for meth in methods:
                    at = re.compile(rf"\b{meth['name']}\s*(?:<[^>()]*>)?\s*\(").search(src.struct, src.lines[meth["line"] - 1])
                    for x in known["methods"]:
                        if (x["name"], x["line"]) == (meth["name"], meth["line"]) and "access" not in x:
                            x["access"] = _access(src, at.start(), m.end() - 1, own_access)
                if m.group("kind") == "interface" and not known["fault"]:
                    shown = [x[1] for x in ACCESSORS.finditer(src.struct, m.end(), close) if re.fullmatch(f"{SHOWS_A_FAULT}|{SHOWS_SUCCESS}", x[1])]
                    known["fault"] = min(shown, default=None)
            own = {x["name"] for x in methods}
            overloaded = {x["name"] for x in methods if sum(y["name"] == x["name"] for y in methods) > 1}
            above = {x["name"] for b in _above(name, facts["types"]) for x in facts["types"][b]["methods"]}
            receivers = receivers_of.get(name, {})
            for meth in methods:
                span = meth.get("span")
                if not span:
                    continue
                params = {p["name"]: p.get("type") or "" for p in meth["params"]}
                whole = DOM.Body(src, span, work)
                chains = _chains(src, span, whole)
                exits = _exits(src, span, whole)
                tries = _tries(src, span, whole)
                stated = set()  # the exits that a `reject` rule with a certain path states
                for x in exits:
                    x["path"] = whole.path(x["offset"], stated, exit=x["kind"])
                    if not any(i.get("gap") for i in x["path"]):
                        stated.add(x["leaves"])
                sites = _sites(src, span, receivers, (own | above) - ({meth["name"]} - overloaded - above), params, wide=True)
                inits = _initializers(src, span)
                hidden = lambda *part, given=_Given(src.struct, span, params, receivers, name, names, imported) if tries or chains else None: _hidden(src, part, span, params, receivers, sites, names, given)
                same = {}  # the calls of a fluent chain have the same conditions, unless a `?` is between them

                def conditions(x, *start):
                    key = (x["start"], start) if "?" not in src.struct[x["start"]:x["offset"]] else (x["offset"], start)
                    if key not in same:
                        same[key] = whole.path(x["offset"], stated, *start)
                    return list(same[key])
                for x in sites:
                    x["args"] = [_argument(src.struct, a, params, inits, [y for y in sites if y["offset"] < x["offset"]]) for a in x["args"]]
                    for a in x["args"]:
                        if a.get("value"):  # `p` also gets another value than the one of the call
                            start, stop = a.pop("value")
                            a["changed"] = bool(re.search(DOM.gets_another_value(a["text"]), src.struct[stop:span[1]]))
                            a["again"] = _names_again(src.struct, span, a["text"])
                    x["branch"] = _innermost(chains, x["offset"])
                    x["block"] = _block(tries, x["offset"])
                    x["path"] = conditions(x)
                    if x.get("maybe") and not any(i.get("gap") for i in x["path"]):
                        x["path"].append({"line": x["line"], "terms": [[False, f"{x['maybe']} != null"]]})
                    if x["block"] and x["block"]["part"] == "try":
                        x["waits"] = _waits(src.struct, span, x, tries[x["block"]["try"]]["try"][1])
                    # a call with its own condition inside the branch, or inside the try, catch or finally block, that holds it
                    x["deeper"] = {part: bool(start is not None and (x.get("maybe") or conditions(x, start))) for part, start in (
                        ("branch", chains[x["branch"][0]]["branches"][x["branch"][1]]["start"] if x["branch"] else None),
                        ("block", _block_start(tries, x["block"])))}
                    if x["receiver"]:
                        x["use"] = _use(src, span, x, whole, meth.get("returns"), sites)
                for x in tries:
                    for c in x["catches"]:
                        c["does"] = _caught(src, c["start"], c["end"], sites)
                    x["path"] = whole.path(x["try"][0], stated)
                    x["hidden"] = hidden(*x["try"])[0]
                    for part in [*x["catches"], *([x["finally"]] if x["finally"] else [])]:
                        part["hidden"] = min((line for line in hidden(part["start"], part["end"]) if line), default=None)
                for x in chains:
                    x["path"] = whole.path(x["at"], stated)
                    for b in x["branches"]:
                        use, this, b["other"] = hidden(b["start"], b["end"])
                        b["hidden"] = min((line for line in (use, this) if line), default=None)
                last = src.line(span[1])
                flow = FLOW.Flow(src, meth, name, seen_by(name), own, facts["types"], work, TOOLS).steps(
                    exits, chains, tries, [x for x in raises.get((name, meth["name"], src.rel), []) if meth["line"] <= x["line"] <= last])
                facts["methods"].append({"type": name, "method": meth["name"], "flow": flow, "arity": meth["arity"], "overrides": _overrides(src, meth),
                                         "takes": [DOM._short((CS.dependency_type(p.get("type")) or "").rstrip("?")) for p in meth["params"] if p.get("modifier") != "this"], "file": src.rel, "line": meth["line"],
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
