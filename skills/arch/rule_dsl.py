#!/usr/bin/env python3
"""The rule DSL: the parser that accepts or refuses the formal text of a business rule.

Standard library only. The grammar is described in rule-dsl.md, next to this file. Conditions and values are
CEL (Common Expression Language): this file reads the part of CEL that rules need and refuses every other form,
so it never accepts a condition that the official parser refuses.

    cel(text)     the problems of one CEL condition or value (empty when it is right)
    check(text)   the problems of one rule text (empty when it is right); the parser stops at the first one
    parse(text)   the statements of a rule text, or DslError

    rule_dsl.py <file>    checks a text file with one rule, or every rule of a domain.json or behaviour.json
"""

import json
import pathlib
import re
import sys

RESERVED = {"as", "break", "const", "continue", "else", "for", "function", "if", "import", "let", "loop", "package",
            "namespace", "return", "var", "void", "while"}
KEYWORDS = {"in", "true", "false", "null"}
MACROS = {"all": (2,), "exists": (2,), "exists_one": (2,), "filter": (2,), "map": (2, 3)}
RELATIONS = {"==", "!=", "<", "<=", ">", ">=", "in"}
COMPARISONS = {"==", "!=", "<", "<=", ">", ">="}
MAX_DEPTH = 40
MAX_INT = 2 ** 63 - 1
NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
NUMBER = re.compile(r"(?:\d+\.\d+(?:[eE][-+]?\d+)?|\d+[eE][-+]?\d+|\d+)(?![A-Za-z0-9_])")
OPERATOR = re.compile(r"->|&&|\|\||==|!=|<=|>=|[-+*/%<>=!?:.,()\[\]{}]")
ESCAPE = re.compile(r"\\(?:[abfnrtv\\?\"'`]|x[0-9A-Fa-f]{2}|u(?![dD][89A-Fa-f])[0-9A-Fa-f]{4}|[0-3][0-7]{2})")

# every word that starts a statement, in the order of rule-dsl.md
STATEMENTS = ("on", "every", "states", "show", "index", "allow", "deny", "when", "require", "route", "let", "lookup", "call", "in order",
              "for each", "poll", "wait", "in background", "on fault", "on exception", "on success", "always", "retry", "atomic",
              "not atomic", "lock", "set", "publish", "do", "log", "depends on", "unknown", "throw", "return", "skip", "stop", "ignore")
FIRST = ("on", "every", "states", "show", "index", "allow", "deny")


class DslError(Exception):
    """One problem of a rule text, with its line."""

    def __init__(self, message, line=None):
        super().__init__(message)
        self.line = line


# ----------------------------------------------------------------------------------------- tokens

def _string(line, i):
    """The end of the text that starts at i. CEL accepts double and single quotes, and r"…" without escapes."""
    raw = line[i] in "rR"
    start = i + 1 if raw else i
    quote, k = line[start], start + 1
    while k < len(line) and line[k] not in "\r\n":
        if line[k] == quote:
            if raw and line[k - 1] == "\\":
                raise DslError('a text r"…" cannot end with a backslash')
            return k + 1
        if line[k] == "\\" and not raw:
            m = ESCAPE.match(line, k)
            if not m:
                raise DslError(f"the text has an unknown escape {line[k:k + 2]!r}")
            k = m.end()
        else:
            k += 1
    raise DslError(f"the text {line[i:i + 20]!r} has no closing quote")


def _tokens(line):
    """(kind, text) of one line; a comment ends the line."""
    out, i = [], 0
    while i < len(line):
        c = line[i]
        if c in " \t\r\n":
            i += 1
            continue
        if line.startswith("//", i):
            break
        if c in "\"'" or c in "rR" and line[i + 1:i + 2] in ("'", '"'):
            end = _string(line, i)
            out.append(("text", line[i:end]))
        elif c.isdigit():
            m = NUMBER.match(line, i)
            if not m:
                raise DslError(f"{re.match(r'[0-9A-Za-z_.]+', line[i:])[0]!r} is not a number")
            end = m.end()
            if m[0].isdigit() and int(m[0]) > MAX_INT:
                raise DslError(f"the number {m[0]} is too large")
            out.append(("number", m[0]))
        elif NAME.match(line, i):
            end = NAME.match(line, i).end()
            out.append(("name", line[i:end]))
        else:
            m = OPERATOR.match(line, i)
            if not m:
                raise DslError(f"the character {c!r} has no meaning here")
            end = m.end()
            out.append(("operator", m[0]))
        i = end
    return out


# -------------------------------------------------------------------------------------- conditions

class _Reader:
    """The tokens of one line, with the CEL part of the grammar."""

    def __init__(self, line):
        self.tokens = _tokens(line)
        self.at = 0
        self.depth = 0

    def peek(self, ahead=0):
        k = self.at + ahead
        return self.tokens[k][1] if k < len(self.tokens) and self.tokens[k][0] != "text" else None

    def kind(self):
        return self.tokens[self.at][0] if self.at < len(self.tokens) else None

    def found(self):
        return repr(self.tokens[self.at][1]) if self.at < len(self.tokens) else "the end of the line"

    def eat(self, *words):
        if all(self.peek(i) == w for i, w in enumerate(words)):
            self.at += len(words)
            return True
        return False

    def need(self, word):
        if not self.eat(word):
            raise DslError(f"expected {word!r}, found {self.found()}")

    def end(self):
        if self.at < len(self.tokens):
            raise DslError(f"{self.found()} is not expected here")

    # --- CEL, from the weakest operator to the strongest
    def expression(self):
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise DslError("the condition is nested too deeply")
        if self.kind() is None or self.kind() == "name" and self.peek() == "else":
            raise DslError(f"expected a condition or a value, found {self.found()}")
        self._or()
        if self.eat("?"):
            self._or()
            self.need(":")
            self.expression()
        self.depth -= 1

    def _or(self):
        self._and()
        while self.eat("||"):
            self._and()

    def _and(self):
        self._relation()
        while self.eat("&&"):
            self._relation()

    def _relation(self):
        self.sum()
        if self.peek() in RELATIONS:
            self.at += 1
            self.sum()
            if self.peek() in RELATIONS:
                raise DslError(f"{self.found()} follows another comparison: write two comparisons with &&, or use parentheses")

    def sum(self):
        self._product()
        while self.peek() in ("+", "-"):
            self.at += 1
            self._product()

    def _product(self):
        self._unary()
        while self.peek() in ("*", "/", "%"):
            self.at += 1
            self._unary()

    def _unary(self):
        sign = self.peek()
        if sign in ("!", "-"):
            while self.eat(sign):
                pass
        self._member()

    def _member(self):
        """One operand with its selections; True when it ends with a property, as in `order.Total`."""
        self._primary()
        selects = False
        while True:
            if self.eat("."):
                name = self.identifier("a name after the dot")
                if self.eat("("):
                    self._macro(name, self._arguments())
                    selects = False
                else:
                    selects = True
            elif self.eat("["):
                self.expression()
                self.need("]")
                selects = False
            else:
                return selects

    def _primary(self):
        kind, word = self.kind(), self.peek()
        if kind in ("text", "number"):
            self.at += 1
        elif kind == "name":
            if word in ("true", "false", "null"):
                self.at += 1
                return
            self.identifier("a name")
            if word == "has" and self.eat("("):
                if not self._member() or not self.eat(")"):
                    raise DslError("has() needs one property, for example has(order.Total)")
            elif self.eat("("):
                self._arguments()
        elif self.eat("("):
            self.expression()
            self.need(")")
        elif self.eat("["):
            self._items("]", self.expression)
        elif self.eat("{"):
            self._items("}", self._entry)
        else:
            raise DslError(f"expected a condition or a value, found {self.found()}")

    def _entry(self):
        self.expression()
        self.need(":")
        self.expression()

    def _items(self, close, item):
        if self.eat(close):
            return
        item()
        while self.eat(","):
            item()
        self.need(close)

    def _arguments(self):
        """The start and end of each argument; the opening parenthesis is read."""
        spans = []

        def one():
            start = self.at
            self.expression()
            spans.append((start, self.at))
        self._items(")", one)
        return spans

    def _macro(self, name, spans):
        if name not in MACROS:
            return
        if len(spans) not in MACROS[name]:
            raise DslError(f"{name}() needs a name and a condition, for example lines.{name}(l, l.open)")
        start, end = spans[0]
        if end - start != 1 or self.tokens[start][0] != "name" or self.tokens[start][1] in KEYWORDS:
            raise DslError(f"the first argument of {name}() is a name")

    def identifier(self, what):
        if self.kind() != "name":
            raise DslError(f"expected {what}, found {self.found()}")
        word = self.tokens[self.at][1]
        if word in RESERVED or word in KEYWORDS:
            raise DslError(f"{word!r} is a reserved word, not a name")
        self.at += 1
        return word

    # --- names of the statements
    def path(self, what="a name"):
        """`Order.Status`: after a dot every word is a name, because it is not part of a condition."""
        parts = [self.identifier(what)]
        while self.eat("."):
            if self.kind() != "name":
                raise DslError(f"expected a name after the dot, found {self.found()}")
            parts.append(self.tokens[self.at][1])
            self.at += 1
        return ".".join(parts)

    def paths(self):
        out = [self.path()]
        while self.eat(","):
            out.append(self.path())
        return out

    def path_or_text(self, what):
        if self.kind() == "text":
            self.at += 1
        else:
            self.path(what)


def cel(text):
    """The problems of one CEL condition or value, as plain sentences; an empty list when it is right."""
    try:
        if not str(text).strip():
            raise DslError("the condition is empty")
        if "\n" in str(text) or "\r" in str(text):
            raise DslError("the condition has more than one line")
        reader = _Reader(text)
        reader.expression()
        reader.end()
    except DslError as e:
        return [str(e)]
    return []


# -------------------------------------------------------------------------------------- statements

class _Line:
    def __init__(self, number, indent, text):
        self.number, self.indent, self.text = number, indent, text


def _lines(text):
    out = []
    for number, raw in enumerate(str(text).split("\n"), 1):
        body = raw.strip()
        if not body or body.startswith("//"):
            continue
        space = raw[:len(raw) - len(raw.lstrip())]
        if "\t" in space:
            raise DslError("a tab is not permitted: use spaces for the indentation", number)
        out.append(_Line(number, len(space), body))
    return out


class _Parser:
    def __init__(self, text):
        self.lines = _lines(text)
        self.at = 0

    def rule(self):
        if not self.lines:
            raise DslError("the text is empty", 1)
        if self.lines[0].indent:
            raise DslError("the first line has no indentation", self.lines[0].number)
        tree = self.block(0, top=True)
        head = tree[0]["word"]
        if head in ("on", "every") and len(tree) == 1 and "block" not in tree[0]:
            raise DslError("the rule does nothing: add a statement after the first line", tree[0]["line"])
        return tree

    # --- blocks
    def block(self, indent, top=False, handler=False):
        out = []
        while self.at < len(self.lines) and self.lines[self.at].indent >= indent:
            line = self.lines[self.at]
            if line.indent > indent:
                raise DslError(f"the indentation of {line.text!r} does not fit: the line above has no block", line.number)
            self.at += 1
            try:
                out.append(self.statement(line, _Reader(line.text), out, top, handler))
            except DslError as e:
                if e.line is None:
                    e.line = line.number
                raise
        if self.at < len(self.lines) and top:
            raise DslError("the indentation does not fit the lines above", self.lines[self.at].number)
        return out

    def deeper(self, line):
        return self.at < len(self.lines) and self.lines[self.at].indent > line.indent

    def inner(self, line, handler=False):
        """The indented lines below a line that needs them."""
        if not self.deeper(line):
            raise DslError("the lines of this block must be indented", line.number)
        return self.block(self.lines[self.at].indent, handler=handler)

    def body(self, line, r, handler=False):
        """After a colon: one statement on the same line, or an indented block."""
        r.need(":")
        if r.kind() is None:
            return self.inner(line, handler)
        return [self.statement(line, r, [], False, handler)]

    def cases(self, line, read):
        if not self.deeper(line):
            raise DslError("expected an indented line for each case", line.number)
        indent, out = self.lines[self.at].indent, []
        while self.at < len(self.lines) and self.lines[self.at].indent >= indent:
            case = self.lines[self.at]
            if case.indent > indent:
                raise DslError(f"the indentation of {case.text!r} does not fit", case.number)
            self.at += 1
            try:
                if out and out[-1]["other"]:
                    raise DslError("'other' is the last line")
                r = _Reader(case.text)
                other = r.peek() == "other" and r.peek(1) == ":"
                if other:
                    r.eat("other")
                out.append({"line": case.number, "other": other, "text": case.text, **read(case, r, other)})
            except DslError as e:
                if e.line is None:
                    e.line = case.number
                raise
        return out

    # --- small parts
    def outcome(self, r, handler=False):
        if r.kind() is None:
            raise DslError("expected an outcome: a fault name, throw, return, ignore, skip or stop")
        if r.eat("ignore") or r.eat("skip") or r.eat("stop"):
            return
        if r.eat("throw"):
            if r.kind() is None and not handler:
                raise DslError("throw without a name is only permitted in a handler (on exception, on fault)")
            if r.kind() is not None:
                r.path("the name of an exception")
        elif r.eat("return"):
            if r.kind() is not None:
                r.expression()
        else:
            r.path("an outcome")

    def call(self, r):
        if r.kind() == "name" and r.peek(1) == "=":
            r.identifier("a name")
            r.eat("=")
        r.path("the name of a call")
        self.arguments(r)

    def arguments(self, r):
        if not r.eat("("):
            return

        def one():
            if r.kind() == "name" and r.peek(1) == ":":
                r.identifier("the name of a parameter")
                r.eat(":")
            r.expression()
        r._items(")", one)

    # --- one statement
    def statement(self, line, r, before, top, handler):
        node = {"line": line.number, "text": line.text}
        first = top and not before
        word = r.peek()
        if first and word not in FIRST:
            raise DslError(f"the first line starts with one of: {', '.join(FIRST)}")
        if word == "on" and r.peek(1) in ("fault", "exception", "success") and not first:
            node["word"] = f"on {r.peek(1)}"
            r.at += 2
            if node["word"] != "on success" and r.peek() != ":":
                r.paths()
            node["block"] = self.body(line, r, handler=True)
            return node
        if word in FIRST:
            if not first:
                raise DslError(f"a rule has one trigger or subject, on its first line: {word!r} is a second one")
            node["word"] = r.peek()
            r.at += 1
            getattr(self, "_" + word)(line, r, node)
            if "block" not in node:
                r.end()
            return node
        for words, method in self.WORDS:
            if r.eat(*words):
                node["word"] = " ".join(words)
                method(self, line, r, node, before, top, handler)
                if "block" not in node and "cases" not in node or node["word"] == "call":
                    r.end()
                return node
        raise DslError(f"no statement starts with {r.found()}")

    # --- the first line
    def _on(self, line, r, node):
        r.path("the name of an operation or a message")
        if r.eat("("):
            r._items(")", lambda: r.identifier("the name of an argument"))
        if r.peek() == ",":
            raise DslError("a rule has one trigger: write a rule for each of them")

    def _every(self, line, r, node):
        r.path("the name of what the rule applies to")
        if r.eat("except"):
            r.paths()
        node["block"] = self.body(line, r)

    def _states(self, line, r, node):
        r.path("the name of a property")
        if r.eat(":"):
            r.expression()
            while r.eat(","):
                r.expression()
        elif r.peek() != "held":
            raise DslError("expected ':' and the states, or 'held in' and a table with the states")
        if r.eat("held"):
            r.need("in")
            r.path_or_text("the name of a table")

    def _show(self, line, r, node):
        r.path("the name of an entity")
        r.need("where")
        r.expression()

    def _index(self, line, r, node):
        r.path_or_text("the name of an index")
        r.need("covers")
        self._show(line, r, node)

    def _allow(self, line, r, node):
        r.path("a name")
        r.need("->")
        r.paths()
    _deny = _allow

    # --- the other statements
    def _when(self, line, r, node, before, top, handler):
        r.expression()
        if r.peek() == ":":
            node["block"] = self.body(line, r, handler)
        elif not top or any(s["word"] not in ("on", "when") or "block" in s for s in before):
            raise DslError("'when' without a block is only permitted at the top: add a colon and indent the lines that depend on it")

    def _require(self, line, r, node, *_):
        r.expression()
        if r.eat("else"):
            self.outcome(r)

    def _route(self, line, r, node, before, top, handler):
        if r.kind() is not None:
            r.expression()
        r.end()

        def read(case, q, other):
            if not other:
                if q.peek() in COMPARISONS:
                    q.at += 1
                    q.sum()
                else:
                    q.expression()
            return {"block": self.body(case, q, handler)}
        node["cases"] = self.cases(line, read)

    def _lookup(self, line, r, node, *_):
        r.identifier("a name")
        r.need("by")
        r.expression()
        r.end()

        def read(case, q, other):
            if not other:
                if q.peek() in COMPARISONS:
                    q.at += 1
                q.sum()
            q.need(":")
            q.expression()
            q.end()
            return {}
        node["cases"] = self.cases(line, read)
        if not node["cases"][-1]["other"]:
            raise DslError("the last line of a lookup is 'other'")

    def _let(self, line, r, node, *_):
        r.identifier("a name")
        r.need("=")
        r.expression()

    def _call(self, line, r, node, *_):
        self.call(r)
        if self.deeper(line):
            node["block"] = self.inner(line)
            wrong = next((s for s in node["block"] if s["word"] not in ("on fault", "on exception", "on success", "always")), None)
            if wrong:
                raise DslError("a call has only the lines 'on fault', 'on exception', 'on success' and 'always' below it", wrong["line"])

    def _body(self, line, r, node, before, top, handler):
        node["block"] = self.body(line, r, handler)

    def _for_each(self, line, r, node, before, top, handler):
        r.identifier("a name")
        r.need("in")
        r.expression()
        if r.eat("where"):
            r.expression()
        if r.eat("order", "by"):
            r.expression()
            while r.eat(","):
                r.expression()
        node["block"] = self.body(line, r, handler)

    def _poll(self, line, r, node, *_):
        self.call(r)
        r.need("every")
        r.expression()
        r.need("until")
        r.expression()

    def _value(self, line, r, node, *_):
        r.expression()

    def _retry(self, line, r, node, *_):
        r.expression()
        r.need("wait")
        r.expression()
        if r.eat("step"):
            r.expression()

    def _lock(self, line, r, node, before, top, handler):
        r.path("the name of what is locked")
        r.need("else")
        self.outcome(r)
        node["block"] = self.body(line, r, handler)

    def _set(self, line, r, node, *_):
        r.path("the name of a property")
        r.need("=")
        r.expression()

    def _named(self, line, r, node, *_):
        r.path("a name")
        self.arguments(r)

    def _depends(self, line, r, node, *_):
        r.path("the name of a property")
        if r.eat(":"):
            r.expression()
            while r.eat(","):
                r.expression()

    def _unknown(self, line, r, node, *_):
        r.need(":")
        if r.eat("use"):
            r.expression()
        elif not (r.eat("apply") or r.eat("skip") or r.eat("stop")):
            raise DslError(f"expected apply, skip, stop or use, found {r.found()}")

    def _outcome(self, line, r, node, before, top, handler):
        r.at -= 1
        self.outcome(r, handler)

    WORDS = ((("when",), _when), (("require",), _require), (("route",), _route), (("let",), _let), (("lookup",), _lookup),
             (("call",), _call), (("in", "order"), _body), (("in", "background"), _body), (("for", "each"), _for_each), (("poll",), _poll),
             (("wait",), _value), (("always",), _body), (("retry",), _retry), (("not", "atomic"), _body), (("atomic",), _body),
             (("lock",), _lock), (("set",), _set), (("publish",), _named), (("do",), _named), (("log",), _value),
             (("depends", "on"), _depends), (("unknown",), _unknown), (("throw",), _outcome), (("return",), _outcome),
             (("skip",), _outcome), (("stop",), _outcome), (("ignore",), _outcome))


def parse(text):
    """The statements of a rule: each has its `line`, `word` and `text`, and a `block` or `cases` when it has lines below it."""
    return _Parser(text).rule()


def check(text):
    """The problems of a rule text, as `line <n>: <problem>`; an empty list when it is right."""
    try:
        parse(text)
    except DslError as e:
        return [f"line {e.line or 1}: {e}"]
    return []


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1 or argv[0] in ("-h", "--help"):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    content = pathlib.Path(argv[0]).read_text(encoding="utf-8")
    if not argv[0].endswith(".json"):
        problems = check(content)
        print("\n".join(problems) or "ok")
        return 1 if problems else 0
    rules = json.loads(content).get("rules", [])
    wrong = [(r["id"], p) for r in rules if r.get("dsl") for p in check(r["dsl"])]
    for rid, p in wrong:
        print(f"{rid}: {p}")
    print(f"{len(rules)} rules: {sum('dsl' in r for r in rules)} with a DSL text, {sum('dsl_gap' in r for r in rules)} with a reason, {len(wrong)} wrong")
    return 1 if wrong else 0


if __name__ == "__main__":
    sys.exit(main())
