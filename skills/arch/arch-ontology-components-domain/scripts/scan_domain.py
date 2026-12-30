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
              has every condition that must hold, or says why the code does not show it
              (../../csharp_path.py); a condition that throws has its own `path`; `object` has the type or the
              DbSet of the receiver, only when the method shows it with certainty; `changed` when the method
              gives the parameter another value; `holds` has the names of the types that the receiver can have
  conditions  `switch (<receiver>.<Property>)` and `if (… <receiver>.<Property> ==|!= <value> …)`; `more` when
              the method also compares the property in a form that this scanner does not read
  ef          HasQueryFilter, HasCheckConstraint, HasConversion, HasDefaultValue(Sql),
              HasComputedColumnSql, IsConcurrencyToken, IsRowVersion, ValueGeneratedOn…; `conditional` when
              a condition is around it, `other` when it configures a part of the entity that is another type,
              `whole` when one text has the whole check
  save_hooks  SaveChanges / SaveChangesAsync overrides on a DbContext, and save interceptors, with
              the writes in them and the entity types they name; `late` says why a write is not before the save;
              `after_save` when no save follows it
  events      event types (INotification), handlers (INotificationHandler<T>), and raises
              (`.Publish|Send|AddDomainEvent|Raise(new <Event>(…))`); `after` has the writes that always
              run before the raise: [offset of the write, offset where a later write has no effect on it];
              `before` has each write that can run before it
"""

import bisect
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
SCAN_CSHARP = HERE.parent.parent / "arch-ontology-components" / "scripts" / "scan_csharp.py"
CSHARP_PATH = HERE.parent.parent / "csharp_path.py"
IDENT = r"[A-Za-z_][A-Za-z0-9_]*"
ASSIGN = re.compile(r"(?<![\w.])(?P<recv>" + IDENT + r"(?:\s*!)?(?:\s*\.\s*" + IDENT + r"(?:\s*!)?)*)\s*\.\s*(?P<prop>" + IDENT + r")\s*=(?![=>])")
INIT = re.compile(r"\bnew\s+(?P<type>" + IDENT + r")\s*(?:\(\s*\))?\s*\{")
LEAVES = re.compile(r"\s*\{?\s*(?:return|continue|break)\b")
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
SAME_ROWS = re.compile(r"Include|ThenInclude|Where|OrderBy(?:Descending)?|ThenBy(?:Descending)?|Skip|Take|Distinct|Reverse|As(?:NoTracking\w*|Tracking|SplitQuery|"
                       r"SingleQuery|Queryable|Enumerable|AsyncEnumerable)|IgnoreQueryFilters|TagWith\w*|FromSql\w*|ConfigureAwait|"
                       r"(?:First|Single|Last|ElementAt)(?:OrDefault)?(?:Async)?|Find(?:Async)?|To(?:List|Array|HashSet)(?:Async)?")
STATE_AGAIN = re.compile(r"\.\s*State\s*[|&^]?=(?!=)(?!\s*(?:\w+\s*\.\s*)*EntityState\s*\.\s*Modified\s*;)|\([^;{}]*\.\s*State\b[^;{}]*\)\s*=(?![=>])"
                         r"|\bRemove(?:Range)?\s*(?:<[^;(){}]*>)?\s*\((?![\w.!\s]*\.\s*Entity\s*!?\s*\.\s*\w+\s*\))|\b(?:\w*Delete(?!d)\w*|ExecuteSql\w*|Reload)(?:Async)?\s*(?:<[^;(){}]*>)?\s*\(")
EVERY_ROW = re.compile(r"(?:ToList|ToArray|AsEnumerable|Reverse|Order(?:By)?(?:Descending)?|ThenBy(?:Descending)?)\(\)")
LIST_TYPE = re.compile(r"(?:[\w.]+\.)?(?:I?(?:ReadOnly)?(?:List|Collection|Set)|I(?:Async)?Enumerable|IQueryable|HashSet|DbSet)<\s*([\w.]+)\??\s*>\??|([\w.]+)\??\[\]\??")
ALIAS = re.compile(r"(?m)^\s*(global\s+)?using\s+(\w+)\s*=\s*([^;(]+);")
SAVES = re.compile(r"\bbase\s*\.\s*SaveChanges(?:Async)?\s*\(")
OF_ANOTHER_TYPE = re.compile(r"OwnsOne|OwnsMany|Complex\w+|UsingEntity|WithOwner|SplitTo\w+")
KEYWORDS = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "return", "new", "await", "throw", "var",
            "case", "else", "do", "try", "finally", "yield", "in", "out", "ref", "is", "as", "default", "public", "private",
            "protected", "internal", "static", "readonly", "const"}


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CS = _load(SCAN_CSHARP, "scan_csharp_for_domain")
PATH = _load(CSHARP_PATH, "csharp_path_for_domain")
Body, _squash, declared = PATH.Body, PATH.squash, PATH.declared


def _type_names(text):
    """The short names of all types in a type text."""
    return sorted({_short(x) for x in re.findall(r"[A-Za-z_][\w.]*", text)})


def _short(type_text):
    return CS.short(type_text) if type_text else type_text


def _statement_end(s, start, limit):
    """Offset of the `;` that ends the expression starting at start, skipping nested brackets."""
    depth, k = 0, start
    while k < limit:
        c = s[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            if depth == 0:
                return k
            depth -= 1
        elif c in ";," and depth == 0:
            return k
        k = c == "<" and depth == 0 and PATH.after_types(s, k, limit) or k + 1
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
    return {"text": _squash(src.code[m.end():close]), "line": src.line(m.start()), "at": m.start(), "end": close}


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


def _chains(src, span, body):
    """if / else if / else chains and switch statements in a method body, each branch with its span; `leaves` when
    the branch has a `return` or a `throw`. The Body of the method knows where a statement ends; a search in the text
    is only for a statement that it cannot read, and then a rule has no DSL text."""
    s, code, out, chained = src.struct, src.code, [], set()
    for m in GUARD.finditer(s, span[0], span[1]):
        if m.start() in chained or re.search(r"\belse\s*$", s[span[0]:m.start()]):
            continue
        branches, k = [], m.start()
        while True:
            open_paren = s.index("(", k)
            close = CS.match_paren(s, open_paren)
            start = body.after(close + 1)
            end = body.end(start) or _body_end(s, start, span[1])
            branches.append({"when": _squash(code[open_paren + 1:close]), "line": src.line(k), "at": k, "start": start, "end": end})
            j = body.after(end)
            if not _word_at(s, j, "else"):
                break
            j = body.after(j + 4)
            if _word_at(s, j, "if"):
                k = j
                chained.add(k)
                continue
            branches.append({"when": "else", "line": src.line(j), "at": j, "start": j, "end": body.end(j) or _body_end(s, j, span[1])})
            break
        out.append({"kind": "if", "at": m.start(), "line": src.line(m.start()), "expr": branches[0]["when"], "branches": branches})
    for m in ANY_SWITCH.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, m.end() - 1)
        brace = s.find("{", close)
        if brace < 0 or brace >= span[1]:
            continue
        end = CS.match_brace(s, brace)
        labels = body.labels(m.start())
        if labels is None:
            labels = [(c.start(), c.end(), None if c.group("default") else _squash(code[c.start("val"):c.end("val")]))
                      for c in CASE_LABEL.finditer(s, brace + 1, end) if not _enclosing(s, (brace + 1, c.start()), c.start())]
        branches = []
        for i, (at, start, value) in enumerate(labels):
            stop = labels[i + 1][0] if i + 1 < len(labels) else end
            branches.append({"when": "default" if value is None else "case " + value, "line": src.line(at), "at": at, "start": start, "end": stop})
        # a label with nothing after it runs the code of the next label
        for b, following in zip(branches, branches[1:]):
            if not s[b["start"]:b["end"]].strip():
                b["falls_through"] = following["when"]
        out.append({"kind": "switch", "at": m.start(), "line": src.line(m.start()), "expr": _squash(code[m.end():close]), "branches": branches})
    for b in (b for c in out for b in c["branches"]):
        if re.search(r"\b(?:return|throw)\b", s[b["start"]:b["end"]]):
            b["leaves"] = True
    return out


def _guards(src, span, offset, path):
    """The conditions that guard a statement: enclosing if / else if / else / case, a braceless if or else directly
    before it, guard clauses `if (…) throw new X(…);` earlier in the same method, and as `exit` each other condition
    before it that leaves (`return`, `continue`, …). The path has them all; when it has a gap, only the exits that the
    text shows directly are here."""
    s = src.struct
    out = []
    for brace in _enclosing(s, span, offset):
        head = _header(s, brace, span[0])
        text = s[head:brace]
        if re.match(r"\s*(?:else\s+)?if\s*\(", text):
            c = _condition(src, head, brace)
            if c:
                out.append({"kind": "if", "text": c["text"], "line": c["line"], "at": c["at"], "throws": None})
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
        out.append({"kind": "if", "text": c["text"], "line": c["line"], "at": c["at"], "throws": None})
        if re.match(r"\s*else\b", s[stmt:offset]):
            out[-1]["chained"] = True
    elif re.match(r"\s*else\b", s[stmt:offset]):
        out.append({"kind": "else", "text": "else", "line": src.line(stmt + len(s[stmt:offset]) - len(s[stmt:offset].lstrip())), "throws": None})
    # guard clauses before the statement, in the same block or in one around it
    here, gap = _enclosing(s, span, offset), any(i.get("gap") for i in path)
    for m in GUARD.finditer(s, span[0], offset):
        close = CS.match_paren(s, m.end() - 1)
        if close >= offset:
            continue
        t, leaves = THROW.match(s, close + 1), gap and LEAVES.match(s, close + 1)
        around = _enclosing(s, span, m.start()) if t or leaves else None
        if around is None or here[:len(around)] != around or any(_enclosing(s, span, c.start()) == around for c in CASE_LABEL.finditer(s, close, offset)):
            continue
        out.append({"kind": "guard" if t else "exit", "text": _squash(src.code[m.end():close]), "line": src.line(m.start()), "at": m.start(),
                    "throws": _short(t.group("type")) if t else None})
    known = {(g["line"], g["text"]) for g in out}
    for i in () if gap else path:
        if i.get("exit") and (i["line"], i["text"]) not in known:
            out.append({"kind": "exit", "text": i["text"], "line": i["line"], "throws": i["throws"]})
        elif len(i.get("terms", ())) == 1 and not i["terms"][0][0] and (i["line"], i["terms"][0][1]) not in known:
            out.append({"kind": "if", "text": i["terms"][0][1], "line": i["line"], "throws": None})
    return out


def _never_before(chains, write, raise_):
    """Whether a write never runs before an event in one run of the method: it is after it, in another branch, or in a
    branch that leaves the method. Each is (offset, path)."""
    (at, before), (then, after) = write, raise_
    branch = lambda chain, k: next((n for n, b in enumerate(chain["branches"]) if b["start"] <= k < b["end"]), None)
    if at > then or any(None not in (a := branch(c, at), b := branch(c, then)) and a != b for c in chains):
        return True
    for i in before:
        for other in after:
            if i["line"] == other["line"]:
                terms, opposite = i.get("terms", ()), other.get("terms", ())
                if other.get("exit") and [False, other["text"]] in terms or any([not no, text] in opposite for no, text in terms):
                    return True
    return False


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


def own_members(base):
    """The names of the properties and, with `()`, of the methods that the codebase declares."""
    return sorted({p["name"] for t in base["types"].values() for p in t.get("properties", [])}
                  | {m["name"] + "()" for t in base["types"].values() for m in t.get("methods", [])})


def takes_work(base):
    """The names of the own methods with a parameter: a lambda in a call with that name is maybe not run."""
    return {m["name"] for t in base["types"].values() for m in t.get("methods", []) if m.get("params")}


class _Objects:
    """What the variables of one method hold, only where the method shows it with certainty: {"type"} or {"dbset"},
    with `entry` when the object is a row that the save hook saves, and `new` when the method makes it."""

    def __init__(self, src, span, params, owner, contexts, receivers, returns, aliases):
        self.src, self.s, self.span, self.owner = src, src.struct, span, owner
        self.params = {p["name"]: p["type"] or "" for p in params}
        self.contexts, self.receivers, self.returns, self.aliases = contexts, receivers, returns, aliases

    def receiver(self, text):
        if text.startswith("new "):
            return {"type": text[4:], "new": True}
        if text == "this":
            return {"type": self.owner}
        root, _, rest = text.partition(".")
        found = self.variable(root)
        if rest == "Entity":
            return {"type": found["entry_of"], "entry": True} if found and "entry_of" in found else None
        return found if found and not rest and "entry_of" not in found else None

    def type_of(self, text):
        """What the code shows about the type of a receiver, also of a field, or None: {"names", "item"}. An `item` comes
        from another variable or a method, such as an item of a list, so it can have each type that the text names."""
        found = self.receiver(text)
        if not found and text in self.receivers and text not in self.params and not declared(self.s, self.span, text):
            found = self._of_type(self.receivers[text])
        if not found or not found.get("type"):
            return None
        names = found.get("names") if found.get("item") else None
        of = [(n, self.aliases.get(n)) for n in names or [found["type"]]]
        return {"names": sorted({x for n, to in of for x in (_type_names(to) if to else [n])}), "item": bool(found.get("item")) or any(to and "<" in to for _, to in of)}

    def variable(self, name, depth=0):
        all_of = [self._of_type(self.params[name])] if name in self.params else []
        all_of += [self._declaration(t, end, depth) for t, end in declared(self.s, self.span, name)]
        same = lambda x: {k: v for k, v in x.items() if k != "item"} if x else x
        return max(all_of, key=lambda x: "item" in (x or ())) if all_of and depth < 5 and all(same(x) == same(all_of[0]) for x in all_of) else None

    @staticmethod
    def _of_type(text):
        items = LIST_TYPE.fullmatch(text.strip())
        return {"type": _short((items[1] or items[2]) if items else text.strip().rstrip("?")), **({"names": _type_names(text)} if not items and "<" in text else {})}

    def _declaration(self, type_text, end, depth):
        s = self.s
        if type_text is None:
            return None
        inside = re.compile(r"in\b").match(s, end)
        if type_text != "var":
            before = self._tested(type_text, end)
            return dict(self._of_type(type_text), **({"entry": True} if before and re.search(r"\.\s*Entity!?$", before) else {}))
        if inside:
            depth_, stop = 0, inside.end()
            while stop < self.span[1] and (depth_ or s[stop] != ")"):
                depth_ += (s[stop] in "([{") - (s[stop] in ")]}")
                stop += 1
            return self._value(inside.end(), stop, depth)
        if s[end:end + 1] != "=":
            return None
        return self._value(end + 1, _statement_end(s, end + 1, self.span[1]), depth)

    def _value(self, start, stop, depth):
        """What an expression holds: one object, or a list of them."""
        text = " ".join(self.s[start:stop].split())
        text = re.sub(r"\s*\?\?\s*throw\b.*$", "", text)
        text = re.sub(r"\s*([.()<>,!])\s*", r"\1", re.sub(r"^await\s+", "", text)).replace("!", "")
        text = re.sub(r"\.Select\((\w+)\s*=>\s*\1\.Entity\)", ".Entity", text)
        plain = _without_arguments(text)
        m = re.fullmatch(r"new ([\w.]+)(?:\(\))?\s?(?:\{.*\})?", plain)
        if m:
            return {"type": _short(m[1]), "new": True}
        m = re.fullmatch(r"([\w.()]+?) as ([\w.]+)", text) or re.fullmatch(r"\(([\w.]+)\)([\w.]+)", text)
        if m:
            of, name = (m[1], m[2]) if " as " in text else (m[2], m[1])
            return {"type": _short(name), **({"entry": True} if of.endswith(".Entity") else {})}
        steps = plain.split(".")
        for i, step in enumerate(steps):
            m = re.fullmatch(r"Entries<([\w.]+)>\(\)", step)
            if m:
                return self._rows({"entry_of": _short(m[1])}, steps[i + 1:])
        if len(steps) > 1 and re.fullmatch(IDENT, steps[0]) and self._is_context(steps[0]):
            m = re.fullmatch(r"Set<([\w.]+)>\(\)", steps[1])
            if m or re.fullmatch(IDENT, steps[1]):
                return self._rows({"type": _short(m[1])} if m else {"dbset": steps[1]}, steps[2:])
        m = re.fullmatch(rf"({IDENT})\(\)", steps[0])
        if m and len(self.returns.get(m[1], ())) == 1:
            returned = re.sub(r"^(?:[\w.]+\.)?(?:Value)?Task<(.*)>$", r"\1", (self.returns[m[1]][0] or "").replace(" ", ""))
            return self._rows(dict(self._of_type(returned), item=True), steps[1:]) if returned else None
        found = self.variable(steps[0], depth + 1) if re.fullmatch(IDENT, steps[0]) and depth < 5 else None
        return self._rows(dict(found, item=True), steps[1:]) if found else None

    @staticmethod
    def _rows(found, steps):
        for step in steps:
            if step == "Entity" and "entry_of" in found:
                found = {"type": found["entry_of"], "entry": True}
            elif not (step.endswith("()") and SAME_ROWS.fullmatch(step[:-2])):
                return None
        return found

    def every_row(self, receiver):
        """Whether an object of a save hook is, one after the other, each row of its type that the save changes."""
        return self._each(re.sub(r"^this\.", "", receiver).split(".")[0])

    def _each(self, name, depth=0):
        places = declared(self.s, self.span, name)
        return bool(places) and depth < 5 and all(self._is_each(name, t, end, depth) for t, end in places)

    def _is_each(self, name, type_text, end, depth):
        s = self.s
        if type_text is None:
            return False
        inside = re.compile(r"in\b").match(s, end)
        if inside:
            return self._rows_of_save(s[inside.end():_statement_end(s, inside.end(), self.span[1])], depth)
        before = self._tested(type_text, end)
        value = before if before else s[end + 1:_statement_end(s, end + 1, self.span[1])] if s[end:end + 1] == "=" else ""
        m = re.fullmatch(rf"\s*(?:\([\w.]+\)\s*)?({IDENT})!?(?:\.Entity!?)?(?:\s+as\s+[\w.]+)?\s*", value)
        return bool(m and m[1] != name and self._each(m[1], depth + 1))

    def _rows_of_save(self, text, depth):
        text = re.sub(r"\s*([.()<>,!])\s*", r"\1", " ".join(text.split())).replace("!", "").replace("?.", ".")
        steps = _without_arguments(re.sub(r"\.Select\((\w+)\s*=>\s*\1\.Entity\)", "", text)).split(".")
        at = next((i for i, x in enumerate(steps) if re.fullmatch(r"Entries(?:<[\w.]+>)?\(\)", x)), None)
        if at is None and re.fullmatch(IDENT, steps[0]) and depth < 5:
            places = declared(self.s, self.span, steps[0])
            at = 0 if places and all(t is not None and self.s[end:end + 1] == "=" and self._rows_of_save(self.s[end + 1:_statement_end(self.s, end + 1, self.span[1])], depth + 1)
                                     for t, end in places) else None
            return bool(at == 0 and all(EVERY_ROW.fullmatch(x) for x in steps[1:]))
        return at is not None and self._own_context(steps[:at], depth) and all(EVERY_ROW.fullmatch(x) for x in steps[at + 1:])

    def _own_context(self, steps, depth=0):
        """Whether an expression is the change tracker, or the context, of the save that calls the hook."""
        steps = [x for x in steps if x not in ("this", "base")]
        if steps[-1:] == ["ChangeTracker"] and not (len(steps) == 1 and declared(self.s, self.span, steps[0])):
            steps = steps[:-1]
        if len(steps) == 2 and steps[1] == "Context":
            return self.params.get(steps[0], "").rstrip("?").endswith("EventData") and not re.compile(gets_another_value(steps[0])).search(self.s, *self.span)
        if len(steps) == 1:
            places = declared(self.s, self.span, steps[0])
            values = [self._given(t, end) for t, end in places]
            return depth < 5 and not re.compile(gets_another_value(steps[0])).search(self.s, max((end + 1 for _, end in places), default=self.span[0]), self.span[1]) and (all(self._own_context(x, depth + 1) for x in values) if values else self.params.get(steps[0], "").rstrip("?").endswith(("Context", "ChangeTracker")))
        return not steps

    def _tested(self, type_text, end):
        """The object that a pattern such as `entry.Entity is Order order` tests, or None."""
        m = re.search(r"([\w.!?]+)\s+is\s+(?:not\s+)?$", PATH.window(self.s, self.span[0], self.s.rfind(type_text, self.span[0], end), 200))
        return m and m[1]

    def row(self, receiver, at, depth=0):
        """The row of the save that an object is: the same value for `e`, `e.Entity` and a variable with one of them."""
        name, _, rest = re.sub(r"\s|[!?]", "", receiver).removeprefix("this.").partition(".")
        if rest not in ("", "Entity"):
            return receiver
        places = [x for x in declared(self.s, self.span, name) if x[1] <= at]
        if re.compile(gets_another_value(name)).search(self.s, places[-1][1] + 1 if places else self.span[0], at):
            return receiver, at
        if places and depth < 5:
            value = ".".join(self._given(*places[-1]))
            m = re.fullmatch(rf"(?:[\w.]+\.)?Entry\(({IDENT}(?:\.Entity)?)\)|({IDENT}(?:\.Entity)?)", value)
            if m and value not in KEYWORDS:
                return self.row(m[1] or m[2], places[-1][1] - 1, depth + 1)
        return name, places[-1][1] if places else 0

    def given_away(self, row, at):
        """Whether the method uses a row after an offset in a way that can give it another state: as an argument, as a
        value, or with a method of its own."""
        for name in {m[0] for m in re.compile(rf"(?<![\w.]){IDENT}").finditer(self.s, at, self.span[1])} - KEYWORDS:
            for m in re.compile(rf"(?<![\w.]){name}\s*!?\s*(?:\.\s*Entity\s*!?\s*)?(?=[,;)\]}}])|(?<![\w.]){name}\s*[!?]?\s*\.\s*(?!(?:Property|Reference|Collection)\b)\w+\s*\(").finditer(self.s, at, self.span[1]):
                if self.row(name, m.start()) == row:
                    return True
        return False

    def _given(self, type_text, end):
        """The steps of the value that a declaration gives to a variable, also with a cast or in a pattern."""
        s = self.s
        before = type_text and self._tested(type_text, end)
        value = before if before else s[end + 1:_statement_end(s, end + 1, self.span[1])] if type_text and s[end:end + 1] == "=" else "_._._"
        return re.sub(r"\s|[!?]", "", re.sub(r"^\s*\([\w.]+\)\s*(?=\w)|\s+as\s+[\w.]+\s*$", "", value)).split(".")

    def _is_context(self, name):
        if name in self.params:
            return _short(self.params[name].rstrip("?")) in self.contexts
        places = declared(self.s, self.span, name)
        if places:
            return all(_short(t.rstrip("?")) in self.contexts if t and t != "var" else
                       bool(t and re.match(r"=\s*(?:await\s+)?(?:[\w.]+\.CreateDbContext(?:Async)?\s*\(|new\s+(?:" + "|".join(map(re.escape, self.contexts or ["-"])) + r")\b)", self.s[end:]))
                       for t, end in places)
        return _short((self.receivers.get(name) or "").rstrip("?")) in self.contexts


def _without_arguments(text):
    """A text with nothing between its round brackets."""
    out, depth = [], 0
    for c in text:
        depth -= c == ")"
        if not depth:
            out.append(c)
        depth += c == "("
    return "".join(out)


def gets_another_value(name):
    """A pattern for each form that changes a variable, except its declaration."""
    name = re.escape(name)
    return (rf"(?<![\w.]){name}\s*(?:(?:[-+*/%&|^]|\?\?|<<|>>)?=(?![=>])|\+\+|--)|(?:\+\+|--|\b(?:ref|out)\s+){name}\b"
            rf"|\([^()]*\b{name}\b[^()]*\)\s*=(?![=>])")


def _writes(src, span, params, owner, method, body, objects):
    s = src.struct
    out, paths = [], {}
    changed = {p["name"] for p in params if re.search(gets_another_value(p["name"]), s[span[0]:span[1]])}
    names = {p["name"] for p in params}

    def around(offset, path):
        found = _guards(src, span, offset, path)
        for g in found:
            if g["throws"] and g["kind"] == "guard":
                if g["at"] not in paths:
                    paths[g["at"]] = body.path(g["at"], exit="throw")
                g["path"] = paths[g["at"]]
        return found
    for m in ASSIGN.finditer(s, span[0], span[1]):
        recv = re.sub(r"\s|!", "", m.group("recv"))
        end = _statement_end(s, m.end(), span[1])
        text, kind, value = _value(src, m.end(), end, names)
        path = body.path(m.start())
        out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(m.start("prop")),
                    "receiver": recv, "property": m.group("prop"), "text": _squash(src.code[m.start():end]),
                    "value_text": text, "value_kind": kind, "value": value, "guards": around(m.start(), path),
                    "at": m.start(), "path": path, "params": [p["name"] for p in params],
                    "object": objects.receiver(recv), "holds": objects.type_of(recv), "changed": kind == "parameter" and value in changed})
    for m in INIT.finditer(s, span[0], span[1]):
        close = CS.match_brace(s, m.end() - 1)
        for part_start, part in _parts(s, m.end(), close):
            pm = re.match(r"\s*(" + IDENT + r")\s*=(?![=>])", part)
            if not pm:
                continue
            vstart = part_start + pm.end()
            vend = part_start + len(part)
            text, kind, value = _value(src, vstart, vend, names)
            path = body.path(m.start())
            out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(part_start + pm.start(1)),
                        "receiver": f"new {m.group('type')}", "initializer_of": m.group("type"), "property": pm.group(1),
                        "text": _squash(src.code[part_start:vend]), "value_text": text, "value_kind": kind, "value": value,
                        "guards": around(m.start(), path), "at": m.start(), "path": path, "params": [p["name"] for p in params],
                        "object": objects.receiver(f"new {m.group('type')}"), "holds": objects.type_of(f"new {m.group('type')}"), "changed": kind == "parameter" and value in changed})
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
    parts, depth, begin, k = [], 0, start, start
    while k < end:
        c = s[k]
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth -= 1
        elif c == "," and depth == 0:
            parts.append((begin, s[begin:k]))
            begin = k + 1
        k = c == "<" and depth == 0 and PATH.after_types(s, k, end) or k + 1
    parts.append((begin, s[begin:end]))
    return [(b, p) for b, p in parts if p.strip()]


def _hidden_change(prop):
    """A pattern for a change of a property that `_writes` does not read."""
    name = rf"\.\s*{prop}\b"
    return (rf"{name}\s*(?:\+\+|--|(?:[-+*/%&|^]|\?\?|<<|>>)=)|(?:\+\+|--|\b(?:ref|out)\s+)[\w.!\s]*{name}|\([^()]*{name}[^()]*\)\s*=(?![=>])"
            r"|\bReload(?:Async)?\s*\(|\bCurrentValues?\b|\bSetValues\s*\(")


def _conditions(src, span, owner, method, objects):
    s = src.struct
    out, read = [], []
    for m in SWITCH.finditer(s, span[0], span[1]):
        brace = s.find("{", m.end())
        close = CS.match_brace(s, brace) if brace >= 0 else m.end()
        values, raw, more = [], [], False
        for c in CASE.finditer(s, brace, close):
            v = c.group("val").strip('"')
            if v not in values:
                values.append(v)
        for c in CASE_LABEL.finditer(s, brace + 1, close):
            if c.group("default") or _enclosing(s, (brace + 1, close), c.start()):
                continue  # no value, or a label of a `switch` in this one
            if CASE.match(s, c.start()):
                raw.append(_squash(src.code[c.start("val"):c.end("val")]))
            else:
                more = True
        read.append(m.start("recv"))
        out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(m.start()), "form": "switch",
                    "receiver": m.group("recv"), "property": m.group("prop"), "values": values, "raw": raw, "more": more,
                    "text": _squash(src.code[m.start():CS.match_paren(s, s.index("(", m.start()))+1])})
    for g in GUARD.finditer(s, span[0], span[1]):
        close = CS.match_paren(s, g.end() - 1)
        cond_code = src.code[g.end():close]
        for c in COMPARE.finditer(s, g.end(), close):
            raw = src.code[c.start("val"):c.end("val")]
            val = re.sub(r"\s", "", raw).split(".")[-1].strip('"')
            whole = not re.match(r"\s*[.(\[?+*/%-]", s[c.end():close])
            if whole:
                read.append(c.start("recv"))
            out.append({"type": owner, "method": method, "file": src.rel, "line": src.line(g.start()), "form": "if",
                        "receiver": c.group("recv"), "property": c.group("prop"), "values": [val], "raw": [raw],
                        "text": _squash(cond_code)})
    for c in out:
        c["object"], c["holds"] = objects.receiver(c["receiver"]), objects.type_of(c["receiver"])
    heads = [(g.end(), CS.match_paren(s, g.end() - 1)) for g in GUARD.finditer(s, span[0], span[1])]
    stops = [span[0] - 1, *(m.start() for m in re.compile(r"[;{}]").finditer(s, span[0], span[1])), span[1]]
    places = {}  # the parts between two of `;{}` that have a name: a comparison is in one part
    for m in re.compile(IDENT).finditer(s, span[0], span[1]):
        k = bisect.bisect_right(stops, m.start())
        places.setdefault(m[0], {})[(stops[k - 1] + 1, stops[k])] = True
    for prop in {c["property"] for c in out}:
        parts = places.get(prop, {})
        name = rf"(?<![\w.]){IDENT}(?:\s*(?:[!?]\s*)?\.\s*{IDENT})*?\s*(?:[!?]\s*)?\.\s*{prop}\b(?!\s*\()"
        other = any(m.start() not in read for a, b in heads if prop in s[a:b] for m in re.compile(name).finditer(s, a, b))
        other = other or any(s[a - 1:a] == "{" and re.search(rf"^[^()]*(?<![\w.]){prop}\s*:(?!:)", s[a:b])
                             or re.search(rf"\b{IDENT}\s+{IDENT}\s*=\s*{name}\s*[;,]", s[a:b + 1]) for a, b in parts)
        compared = re.compile(rf"{name}(?=\s*(?:==|!=|[<>]|is\b|switch\b|\.\s*(?:Equals|CompareTo|HasFlag)\b|\.\s*ToString\s*\([^()]*\)\s*(?:==|!=|\.)))"
                              rf"|(?:==|!=|(?<!=)[<>]=?|\.\s*(?:Contains|Equals|IsDefined)\s*\()\s*{name}|\bswitch\s*\([^()]*{name}")
        if other or any(re.search(name, m[0]) and m.start() + re.search(name, m[0]).start() not in read for a, b in parts for m in compared.finditer(s, a, b)):
            for c in out:
                if c["property"] == prop:
                    c["more"] = True
    return out


def _ef(src, bodies):
    """EF Core fluent rules per entity: in `Entity<T>()…;` statements and in IEntityTypeConfiguration<T> bodies."""
    s, out = src.struct, []

    def conditional(offset):
        body = min((b for b in bodies if b.span[0] <= offset < b.span[1]), key=lambda b: b.span[1] - b.span[0], default=None)
        return body is None or bool(body.path(offset))

    def around(at, start):
        """The names of the calls that have an offset in their arguments."""
        out, depth = [], 0
        for k in range(at - 1, start - 1, -1):
            depth += (s[k] in ")]}") - (s[k] in "([{")
            if depth < 0:
                depth = 0
                m = re.search(r"([A-Za-z_]\w*)\s*(?:<[^<>()]*>)?\s*$", PATH.window(s, 0, k, 200)) if s[k] == "(" else None
                out += [m[1]] if m else []
        return out

    def scan_statement(entity, start, end, other=False):
        prop, first, own, before = None, len(out), conditional(start - 1), other
        for m in re.finditer(r"\.\s*(?P<call>" + IDENT + r")\s*(?:<[^>()]*>)?\s*\(", s[start:end]):
            call = m.group("call")
            at = start + m.start()
            open_paren = start + m.end() - 1
            close = CS.match_paren(s, open_paren)
            args = src.code[open_paren + 1:close]
            line = src.line(at)
            calls = around(at, start)
            other = before or any(c != "ToTable" for c in calls)
            before = before or not calls and bool(OF_ANOTHER_TYPE.fullmatch(call))
            count = len(out)
            if call == "Property":
                pm = PROPERTY_CALL.match(s, at)
                prop = pm.group("prop") if pm else None
            elif call == "HasQueryFilter":
                out.append({"rule": "query-filter", "entity": entity, "property": None, "text": _squash(args), "file": src.rel, "line": line})
            elif call == "HasCheckConstraint":
                lits = re.findall(r'"((?:[^"\\]|\\.)*)"', args)
                if len(lits) >= 2:
                    second = [src.code[b:b + len(p)].strip() for b, p in _parts(s, open_paren + 1, close)][1:2]
                    out.append({"rule": "check", "entity": entity, "property": None, "name": lits[0], "text": lits[1],
                                "file": src.rel, "line": line, "whole": second == [f'"{lits[1]}"']})
            elif call in ("HasConversion", "HasDefaultValue", "HasDefaultValueSql", "HasComputedColumnSql",
                          "IsConcurrencyToken", "IsRowVersion") or call.startswith("ValueGeneratedOn"):
                generic = re.match(r"\.\s*" + call + r"\s*<([^>()]*)>", s[at:close])
                text = _squash(args) or (generic.group(1).strip() if generic else "")
                out.append({"rule": call, "entity": entity, "property": prop, "text": text, "file": src.rel, "line": line})
            if other:
                for x in out[count:]:
                    x["other"] = True
        if own:
            for x in out[first:]:
                x["conditional"] = True

    for m in ENTITY_CALL.finditer(s):
        end = s.find(";", m.end())
        scan_statement(_short(m.group("entity")), m.end(), end if end > 0 else len(s))
    for m in CS.TYPE_DECL.finditer(s):
        cfg = re.search(r"\bIEntityTypeConfiguration\s*<\s*([\w.]+)\s*>", m.group("bases") or "")
        if cfg and m.group("open") == "{":
            close = CS.match_brace(s, m.end() - 1)
            builders = set(re.findall(r"\bEntityTypeBuilder\s*<[^<>]*>\s+(\w+)", s[m.end():close]))
            for st in re.finditer(r"\b" + IDENT + r"\s*(?=\.\s*(?:Property|HasQueryFilter|ToTable|ToView|HasCheckConstraint)\b)", s[m.end():close]):
                begin = m.end() + st.end()
                end = s.find(";", begin)
                calls = around(m.end() + st.start(), m.end())
                scan_statement(_short(cfg.group(1)), begin, end if end > 0 else close,
                               any(c != "ToTable" for c in calls) if calls else st[0].strip() not in builders)
    return out


def scan(root, exclude=(), base=None, sources=None):
    """Every domain fact of the *.cs files under root, without those that a pattern of `exclude` matches. `base` and `sources` are the result of
    CS.scan for the same files, when there is one."""
    root = pathlib.Path(root)
    if base is None:
        sources = []
        base = CS.scan(root, exclude, sources)
    facts = {"root": root.name, "types": {}, "writes": [], "conditions": [], "ef": [], "save_hooks": [],
             "events": {"types": [], "handlers": [], "raises": []}, "invocations": [],
             "own_names": base["own_names"], "dbsets": base["ef"]["dbsets"], "config": base["config"],
             "contexts": sorted({c["name"] for c in base["ef"]["contexts"]})}
    for full, t in sorted(base["types"].items()):
        facts["types"][t["name"]] = {"name": t["name"], "kind": t["kind"], "bases": [_short(b) for b in t["bases"]],
                                     "file": t["file"], "line": t["line"], "members": t.get("members", []),
                                     "methods": [{"name": m["name"], "params": [{"name": x["name"], "type": x.get("type")} for x in m.get("params", [])]}
                                                 for m in t.get("methods", [])],
                                     "properties": [{"name": p["name"], "type": p.get("type"), "attributes": p.get("attributes", []),
                                                     "line": p.get("line")} for p in t.get("properties", [])]}
    contexts = {n for n, t in facts["types"].items() if any(b.endswith("DbContext") for b in t["bases"])
                or any(re.match(r"(?:[\w.]+\.)?DbSet\s*<", p["type"] or "") for p in t["properties"])} | set(facts["contexts"])
    names = [t["name"] for t in base["types"].values()]
    facts["own_members"], work = own_members(base), takes_work(base)
    facts["same_name"] = sorted({n for n in names if names.count(n) > 1})
    receivers, returns = {}, {}
    for t in base["types"].values():
        receivers.setdefault(t["name"], {}).update({k: v for k, v in (t.get("receivers") or {}).items() if v})
        for m in t.get("methods", []):
            returns.setdefault(t["name"], {}).setdefault(m["name"], []).append(m.get("returns"))
    facts["calls_on"] = {n: sorted(k for k, v in r.items() if _short(CS.dependency_type(v)).rstrip("?") in facts["types"]) for n, r in receivers.items()}
    shared = {name: of for src in sources for everywhere, name, of in ALIAS.findall(src.struct) if everywhere}
    for src in sources:
        aliases = dict(shared, **{name: of for _, name, of in ALIAS.findall(src.struct)})
        bodies = []
        for m in CS.TYPE_DECL.finditer(src.struct):
            if m.group("open") != "{":
                continue
            name = m.group("name")
            bases = [_short(b) for b in CS.split_bases(m.group("bases"))]
            close = CS.match_brace(src.struct, m.end() - 1)
            methods, _, _ = CS._members(src, m.end() - 1, close, name, m.group("kind"))
            is_context = name in facts["contexts"] or any(b == "DbContext" or b.endswith("DbContext") for b in bases)
            is_interceptor = any(b in ("SaveChangesInterceptor", "ISaveChangesInterceptor") for b in bases)
            for meth in methods:
                span = meth.get("span")
                if not span:
                    continue
                params = meth["params"]
                body = Body(src, span, work)
                bodies.append(body)
                locals_ = _locals(src, span, params)
                objects = _Objects(src, span, params, name, contexts, receivers.get(name, {}), returns.get(name, {}), aliases)
                writes = _writes(src, span, params, name, meth["name"], body, objects)
                for w in writes:
                    w["locals"] = locals_
                hook = (is_context and meth["name"] in ("SaveChanges", "SaveChangesAsync")) or is_interceptor
                if hook:
                    code = src.struct[span[0]:span[1]]
                    saves = [span[0] + x.start() for x in SAVES.finditer(code)]
                    for w in writes:
                        w["held"] = body.held.get(w["at"], set())  # the loops and the `try` blocks around it
                        w["row"] = objects.row(w["receiver"], w["at"])
                        w["gone"] = bool(w["property"] == "State" and (STATE_AGAIN.search(src.struct, w["at"], span[1]) or objects.given_away(w["row"], w["at"])))
                        if meth["name"] not in ("SaveChanges", "SaveChangesAsync", "SavingChanges", "SavingChangesAsync"):
                            w["late"] = "The code does not show that this write is always before the save." if not re.match(r"Save", meth["name"]) else \
                                "The write is after the save."
                        elif saves and saves[0] < w["at"]:
                            w["late"] = "The write is after the save."
                        elif (w["object"] or {}).get("entry") and not any(i.get("gap") for i in w["path"]) and (body.stops(w["at"]) or not objects.every_row(w["receiver"])):
                            w["late"] = "The code does not show that it takes every row that the save changes."
                        if w.get("late") == "The write is after the save." and not any(x > w["at"] for x in saves):
                            w["after_save"] = True
                    facts["save_hooks"].append({"type": name, "method": meth["name"], "file": src.rel, "line": meth["line"],
                                                "kind": "interceptor" if is_interceptor else "override",
                                                "entities": sorted({e.group("type") for e in ENTRIES.finditer(code)} |
                                                                   set(re.findall(r"\b(?:is|as)\s+(" + IDENT + r")\b", code))),
                                                "writes": writes})
                else:
                    facts["writes"] += writes
                facts["conditions"] += _conditions(src, span, name, meth["name"], objects)
                facts["invocations"] += _invocations(src, span, name, meth["name"])
                raises = list(RAISE.finditer(src.struct, span[0], span[1]))
                hidden = {prop: [m.start() for m in re.compile(_hidden_change(prop)).finditer(src.struct, span[0], span[1])]
                          for prop in {w["property"] for w in writes if raises}}
                chains = _chains(src, span, body) if raises and writes else ()
                for r in raises:
                    path = body.path(r.start())
                    facts["events"]["raises"].append({"type": name, "method": meth["name"], "event": r.group("event"),
                                                      "verb": r.group("verb"), "file": src.rel, "line": src.line(r.start()),
                                                      "path": path,
                                                      "before": [w["at"] for w in writes if not _never_before(chains, (w["at"], w["path"]), (r.start(), path))],
                                                      "after": [[w["at"], end] for w in writes if (end := body.settled(w["at"], r.start()))
                                                                and not any(w["at"] <= at < r.start() for at in hidden[w["property"]])]})
            if any(b == "INotification" for b in bases):
                facts["events"]["types"].append({"name": name, "file": src.rel, "line": src.line(m.start("name"))})
            for b in CS.split_bases(m.group("bases")):
                h = re.match(r"\s*INotificationHandler\s*<\s*([\w.]+)\s*>", b)
                if h:
                    facts["events"]["handlers"].append({"name": name, "event": _short(h.group(1)), "file": src.rel,
                                                        "line": src.line(m.start("name"))})
        facts["ef"] += _ef(src, bodies)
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
