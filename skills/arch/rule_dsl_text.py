#!/usr/bin/env python3
"""The rule DSL: from the facts of a rule to its formal text.

Standard library only. The grammar is in rule-dsl.md and the parser in rule_dsl.py, next to this file. The
domain layer and the behaviour layer load this file by path and call it next to their STE explanation.

    from_csharp(text, enums=(), rename=None)   a C# condition or value as CEL, or Gap
    from_sql(text)                             a SQL condition or value as CEL, or Gap
    text(rule, **facts)                        {"dsl": …} or {"dsl_gap": …}, never both and never neither
    merge(have, new, places)                   the same for one rule that the code holds at more than one place
    markdown(rules)                            the texts of some rules as a fenced block of a markdown page
    explanation(rule)                          the STE sentences of the five kinds that no scanner finds yet

Nothing here guesses. C# and SQL are parsed; a form that is not on the list raises Gap with a sentence that
names the form. The two layers pass what a record does not hold as keyword facts:

    conditions each definition of one check, in SQL          written   the exits that the text of the state change has
    earlier    the types that an earlier `catch` takes       source_path, changed   the path of the call that gives an
               argument, and whether the code changes the argument after it
    enums      names of the enums of the codebase            types     {"Model.Property": C# type}
    not_null   {"schema.table.column"} that cannot be empty  path      the conditions around and before a statement
    parameter  the parameter that holds the written value    enum      the enum type of the state property
    raw        the compared values as the code writes them   nested    a line in a branch that does more than the record holds
    throws     what a catch block throws ("" for `throw;`)   boolean   the column is a yes/no column
    value      the written value as the code writes it
"""

import importlib.util
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
FUNCTIONS = ("now", "isEmailAddress", "getdate", "getutcdate", "sysutcdatetime", "sysdatetime", "sysdatetimeoffset", "newid",
             "newsequentialid", "gen_random_uuid")
ACTIONS = ("keepRow", "newValue")
MAX_DEPTH = 60
OR, AND, RELATION, SUM, PRODUCT, UNARY, MEMBER = 1, 2, 3, 4, 5, 6, 7


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DSL = _load(HERE / "rule_dsl.py", "rule_dsl_for_text")


class Gap(Exception):
    """The facts have no certain text in the DSL; the message is a sentence that says why."""


def _no_form(form):
    return Gap(f"`{form}` has no certain form in the DSL.")


# ------------------------------------------------------------------------- expressions, both languages

class _E:
    """A piece of CEL: its text, its precedence, and whether the source had parentheses around it."""

    def __init__(self, text, level=MEMBER, paren=False, null=False, items=False):
        self.text, self.level, self.paren, self.null, self.items = text, level, paren, null, items
        self.equal = self.negated = None  # the parts of `a == b` or `a != b`, and the x of `!x`

    def at(self, level):
        return self.text if self.level >= level else f"({self.text})"


def _quote(value):
    out = value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    if any(ord(c) < 32 for c in out):
        raise Gap("A text with a control character has no certain form in the DSL.")
    return f'"{out}"'


def _all_of(parts):
    if len(parts) == 1:
        return parts[0]
    return _E(" && ".join(p.at(AND) for p in parts), AND)


def _any_of(parts):
    """`a || (b && c)`: the parentheses are not needed, but they help the reader."""
    if len(parts) == 1:
        return parts[0]
    return _E(" || ".join(p.text if p.level in (OR, *range(RELATION, MEMBER + 1)) else f"({p.text})" for p in parts), OR)


def _not(e):
    """The opposite of a condition. Only `!x`, `==` and `!=` are turned around: the opposite of `a > b` is not
    `a <= b` for every type."""
    if e.negated:
        return e.negated
    if e.equal:
        left, op, right = e.equal
        return _relation(left, "!=" if op == "==" else "==", right)
    return _no(e)


def _no(e):
    out = _E("!" + e.at(MEMBER), UNARY)
    out.negated = e
    return out


def _relation(left, op, right):
    e = _E(f"{left.at(SUM)} {op} {right.at(SUM)}", RELATION)
    if op in ("==", "!="):
        e.equal = (left, op, right)
    return e


def _checked(e):
    problems = DSL.cel(e.text)
    if problems:
        raise Gap(f"The DSL refuses `{e.text}`: {problems[0].rstrip('.')}.")
    return e


class _Tokens:
    def __init__(self, tokens, what):
        if not tokens:
            raise Gap(f"The {what} is empty.")
        self.tokens, self.at, self.depth = tokens, 0, 0

    def peek(self, ahead=0):
        k = self.at + ahead
        return self.tokens[k] if k < len(self.tokens) else (None, None)

    def is_(self, *words):
        return all(self.peek(i)[0] in ("operator", "name") and self.peek(i)[1] == w for i, w in enumerate(words))

    def eat(self, *words):
        if self.is_(*words):
            self.at += len(words)
            return True
        return False

    def need(self, word):
        if not self.eat(word):
            raise self.unexpected()

    def unexpected(self):
        kind, value = self.peek()
        return Gap("The condition stops too early.") if kind is None else _no_form(value if kind != "text" else _quote(value))

    def end(self):
        if self.at < len(self.tokens):
            raise self.unexpected()

    def deeper(self):
        self.depth += 1
        if self.depth > MAX_DEPTH:
            raise Gap("The condition is nested too deeply for the DSL.")


# -------------------------------------------------------------------------------------------- C#

CS_TOKEN = re.compile(r"""
    (?P<space>\s+)
  | (?P<refused>\$@?"|@\$"|\"\"\"|'(?:[^'\\]|\\.)+'|0[xXbB][0-9A-Fa-f_]+|@[A-Za-z_]\w*|//|/\*)
  | (?P<verbatim>@"(?:[^"]|"")*")
  | (?P<string>"(?:[^"\\\r\n]|\\.)*")
  | (?P<number>(?:\d[\d_]*(?:\.\d[\d_]*)?|\.\d[\d_]*)(?:[eE][-+]?\d+)?(?P<suffix>[mMdDfF]|[uU]?[lL]?[uU]?)(?![\w]))
  | (?P<name>[A-Za-z_]\w*)
  | (?P<operator>\?\?=?|\?\.|\?\[|=>|&&|\|\||==|!=|<=|>=|<<|\+\+|--|->|::|\.\.|[-+*/%<>=!?:.,()\[\]{}&|^~;])
""", re.X)
CS_ESCAPES = {"n": "\n", "r": "\r", "t": "\t", "\\": "\\", '"': '"', "'": "'"}
CS_WORDS = {"new", "await", "typeof", "sizeof", "default", "switch", "throw", "base", "stackalloc", "delegate", "with", "checked",
            "unchecked", "async", "nameof", "ref", "out", "as", "is"}
CS_TYPES = {"bool", "byte", "sbyte", "char", "decimal", "double", "float", "int", "uint", "long", "ulong", "short", "ushort", "object", "string"}
CS_CONSTANTS = {"int.MaxValue": "2147483647", "int.MinValue": "-2147483648", "long.MaxValue": "9223372036854775807", "short.MaxValue": "32767",
                "short.MinValue": "-32768", "byte.MaxValue": "255", "byte.MinValue": "0", "double.MaxValue": "1.7976931348623157E+308",
                "double.MinValue": "-1.7976931348623157E+308"}


def _cs_tokens(text):
    out, i = [], 0
    while i < len(text):
        m = CS_TOKEN.match(text, i)
        if not m:
            raise _no_form(text[i])
        i = m.end()
        kind = m.lastgroup if m.lastgroup != "suffix" else "number"
        if kind == "refused":
            raise _no_form(m[0])
        if kind in ("verbatim", "string") and "\u2028" in m[0]:
            raise Gap("A text in the code has more than one line.")
        if kind == "verbatim":
            out.append(("text", m[0][2:-1].replace('""', '"')))
        elif kind == "string":
            def escape(e):
                if e[1] not in CS_ESCAPES:
                    raise _no_form(e[0])
                return CS_ESCAPES[e[1]]
            out.append(("text", re.sub(r"\\(.)", escape, m[0][1:-1])))
        elif kind == "number":
            suffix = m["suffix"]
            digits = (m[0][:-len(suffix)] if suffix else m[0]).replace("_", "")
            digits = "0" + digits if digits.startswith(".") else digits
            if suffix in tuple("mMdDfF") and suffix and not re.search(r"[.eE]", digits):
                digits += ".0"
            out.append(("number", digits))
        elif kind != "space":
            out.append((kind, m[0]))
    return out


class _Names(set):
    """The names of the enums; `classes` has the names of the other types, `components` the names that a class
    uses for its parts: a call on one of them is not a list, and `own` the names of the members that the codebase
    declares: `Any` or `HasValue` of an own type can have another meaning than the one of .NET."""

    def __init__(self, enums=(), classes=(), components=(), own=()):
        super().__init__(enums or ())
        self.classes = set(classes or getattr(enums, "classes", ()))
        self.components = set(components or getattr(enums, "components", ()))
        self.own = set(own or getattr(enums, "own", ()))


class _CSharp(_Tokens):
    def __init__(self, tokens, enums, rename):
        super().__init__(tokens, "condition")
        self.components, self.own = getattr(enums, "components", ()), getattr(enums, "own", ())
        self.enums, self.rename = set(enums or ()) | {"EntityState"}, dict(rename or {})

    def expression(self):
        self.deeper()
        e = self.any()
        if self.is_("??"):
            raise _no_form("??")
        if self.eat("?"):
            yes = self.expression()
            self.need(":")
            no = self.expression()
            e = _E(f"{e.at(OR)} ? {yes.at(OR)} : {no.text}", 0)
        self.depth -= 1
        return e

    def any(self):
        parts = [self.all()]
        while self.eat("||"):
            parts.append(self.all())
        return _any_of(parts)

    def all(self):
        parts = [self.equality()]
        while self.eat("&&"):
            parts.append(self.equality())
        for op in ("&", "|", "^"):
            if self.is_(op):
                raise _no_form(op)
        return _all_of(parts)

    def equality(self):
        left = self.relation()
        if self.peek()[1] in ("==", "!=") and self.peek()[0] == "operator":
            op = self.peek()[1]
            self.at += 1
            right = self.relation()
            if self.is_("==") or self.is_("!=") or any(x.level == RELATION and not x.paren for x in (left, right)):
                raise Gap(f"Two comparisons with `{op}` and no parentheses have no certain form in the DSL.")
            left = _relation(left, op, right)
        return left

    def relation(self):
        left = self.sum()
        kind, op = self.peek()
        if kind == "operator" and op in ("<", "<=", ">", ">="):
            self.at += 1
            left = _relation(left, op, self.sum())
            if self.peek()[1] in ("<", "<=", ">", ">=") and self.peek()[0] == "operator":
                raise self.unexpected()
        elif self.eat("is"):
            left = self.pattern(left)
        return left

    def pattern(self, left):
        no = self.eat("not")
        parts = []
        while True:
            kind, word = self.peek()
            start = self.at
            if kind == "name" and word not in ("null", "true", "false"):
                path = [word]
                self.at += 1
                while self.is_(".") and self.peek(1)[0] == "name":
                    path.append(self.peek(1)[1])
                    self.at += 2
                if len(path) < 2 or path[-2] not in self.enums:
                    raise _no_form(f"is {'not ' if no else ''}{'.'.join(path)}")
                value = _E(".".join(path))
            elif kind in ("text", "number", "name") or self.is_("-"):
                value = self.unary()
            else:
                raise _no_form(f"is {word}")
            if self.peek()[0] == "name" and self.peek()[1] not in ("or",) or self.at == start:
                raise self.unexpected()
            parts.append(_relation(left, "!=" if no else "==", value))
            if not self.is_("or"):
                return _any_of(parts)
            if no:
                raise _no_form("is not … or")
            self.at += 1

    def sum(self):
        left = self.product()
        while self.is_("+") or self.is_("-"):
            op = self.peek()[1]
            self.at += 1
            left = _E(f"{left.at(SUM)} {op} {self.product().at(PRODUCT)}", SUM)
        if self.is_("<<"):
            raise _no_form("<<")
        return left

    def product(self):
        left = self.unary()
        while self.is_("*") or self.is_("/") or self.is_("%"):
            op = self.peek()[1]
            self.at += 1
            left = _E(f"{left.at(PRODUCT)} {op} {self.unary().at(UNARY)}", PRODUCT)
        return left

    def unary(self):
        self.deeper()
        if self.is_("!") or self.is_("-"):
            negates = self.is_("!")
            self.at += 1
            e = self.unary()
            e = _no(e) if negates else _E("-" + e.at(MEMBER), UNARY)
        else:
            e = self.member()
        self.depth -= 1
        return e

    def member(self):
        e = self.primary()
        while True:
            if self.eat("!"):
                continue  # `order!.Status`: the compiler reads it, the program does not
            if self.eat("."):
                kind, name = self.peek()
                if kind != "name":
                    raise self.unexpected()
                self.at += 1
                if self.is_("("):
                    e = self.method(e, name)
                elif name == "HasValue":
                    self.of_dotnet(name)
                    e = _relation(e, "!=", _E("null"))
                elif name == "UtcNow" and e.text in ("DateTime", "DateTimeOffset"):
                    e = _E("now()")
                else:
                    e = _E(f"{e.at(MEMBER)}.{name}")
            elif self.eat("["):
                index = self.expression()
                self.need("]")
                e = _E(f"{e.at(MEMBER)}[{index.text}]")
            elif self.is_("("):
                raise _no_form(e.text + "(…)")
            else:
                return e

    def primary(self):
        kind, word = self.peek()
        if kind == "text":
            self.at += 1
            return _E(_quote(word))
        if kind == "number":
            self.at += 1
            return _E(word)
        if kind == "name":
            if word in CS_WORDS:
                raise _no_form(word)
            self.at += 1
            return _E(self.rename.get(word, word))
        if self.is_("("):
            k = 1
            while self.peek(k)[0] == "name" or self.peek(k) == ("operator", "."):
                k += 1
            word = "".join(self.peek(i)[1] for i in range(1, k))
            k += self.peek(k) == ("operator", "?")
            after = self.peek(k + 1)
            if self.peek(k) == ("operator", ")") and word in CS_TYPES and after[0] is not None and after != ("operator", ")"):
                raise _no_form(f"({word})")
            if k > 1 and self.peek(k) == ("operator", ")") and (after[0] in ("name", "number", "text") and after[1] not in ("is", "as", "or", "and")
                                                                  or after == ("operator", "(")):
                raise _no_form(f"({word})")
            self.at += 1
            e = self.expression()
            self.need(")")
            e.paren = True
            return e
        raise self.unexpected()

    def of_dotnet(self, name):
        if name in self.own:
            raise Gap(f"The codebase has its own `{name}`, which can have another meaning.")

    # --- the method calls with a certain form
    def method(self, owner, name):
        what = f"{owner.text}.{name}(…)"
        self.need("(")
        if owner.text in ("string", "String") and name in ("IsNullOrEmpty", "IsNullOrWhiteSpace"):
            x = self.expression()
            self.need(")")
            test = _relation(x, "==", _E('""')) if name == "IsNullOrEmpty" else _no(_E(f'{x.at(MEMBER)}.matches("\\\\S")'))
            return _any_of([_relation(x, "==", _E("null")), test])
        if name in ("StartsWith", "EndsWith"):
            self.of_dotnet(name + "()")
            x = self.expression()
            if not self.eat(")"):
                raise _no_form(what)
            return _E(f"{owner.at(MEMBER)}.{name[0].lower() + name[1:]}({x.text})")
        if name in ("Any", "All", "Count") and owner.text not in self.components:
            self.of_dotnet(name + "()")
            if self.eat(")"):
                size = _E(f"{owner.at(MEMBER)}.size()")
                if name == "All":
                    raise _no_form(what)
                return size if name == "Count" else _relation(size, ">", _E("0"))
            variable = self.variable()
            if variable is None:
                raise _no_form(what)
            hidden = self.rename.pop(variable, None)
            body = self.expression()
            if hidden:
                self.rename[variable] = hidden
            self.need(")")
            macro = {"Any": "exists", "All": "all", "Count": "filter"}[name]
            e = f"{owner.at(MEMBER)}.{macro}({variable}, {body.text})"
            return _E(e + ".size()" if name == "Count" else e)
        raise _no_form(what)

    def variable(self):
        """The name before `=>`, with or without parentheses."""
        if self.peek()[0] == "name" and self.peek(1) == ("operator", "=>"):
            self.at += 2
            return self.peek(-2)[1]
        if self.is_("(") and self.peek(1)[0] == "name" and self.peek(2) == ("operator", ")") and self.peek(3) == ("operator", "=>"):
            self.at += 4
            return self.peek(-3)[1]
        return None


def _csharp(text, enums=(), rename=None):
    parser = _CSharp(_cs_tokens(str(text)), enums, rename)
    e = parser.expression()
    parser.end()
    return _checked(e)


def from_csharp(text, enums=(), rename=None):
    """A C# condition or value as CEL. Names stay as the code writes them; a form that is not on the list raises Gap."""
    return _csharp(text, enums, rename).text


# -------------------------------------------------------------------------------------------- SQL

SQL_TOKEN = re.compile(r"""
    (?P<space>\s+)
  | (?P<refused>[eEbBxX]'|--|/\*|\$)
  | (?P<string>[nN]?'(?:[^']|'')*')
  | (?P<number>(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][-+]?\d+)?(?!\w))
  | (?P<bracket>\[[^\]]+\]|"[^"]+")
  | (?P<name>[A-Za-z_]\w*)
  | (?P<operator>::|<>|!=|<=|>=|\|\||!~\*?|~\*?|[-+*/%<>=.,()\[\]&|^#@])
""", re.X)
SQL_CONSTANTS = {"current_date", "current_time", "localtime", "localtimestamp", "current_user", "session_user", "system_user", "user", "current_role",
                 "current_catalog", "current_schema"}  # functions without parentheses
SQL_WORDS = {"and", "or", "not", "is", "null", "in", "between", "any", "all", "array", "like", "ilike", "similar", "case", "when", "then", "else",
             "end", "true", "false", "distinct", "from", "exists", "select", "some", "collate"}
TEXT_TYPES = {"text", "varchar", "character varying"}
WHOLE_TYPES = {"integer", "int", "bigint", "smallint"}
NUMBER_TYPES = WHOLE_TYPES | {"numeric", "decimal", "real", "double precision", "money"}


def _sql_tokens(text):
    out, i = [], 0
    while i < len(text):
        # `ARRAY[…]` and `text[]` are the two places where a bracket is not a name
        after = out[-1] if out else (None, None)
        bracket = text[i] == "[" and (after == ("name", "array") or text[i:i + 2] == "[]")
        m = re.compile(r"(?P<operator>\[)").match(text, i) if bracket else SQL_TOKEN.match(text, i)
        if not m:
            raise _no_form(text[i])
        i = m.end()
        kind = m.lastgroup
        if kind == "refused":
            raise _no_form(m[0])
        if kind == "string":
            out.append(("text", m[0][m[0].index("'") + 1:-1].replace("''", "'")))
        elif kind == "bracket":
            out.append(("column", m[0][1:-1]))
        elif kind == "name" and m[0].lower() in SQL_CONSTANTS and out[-1:] != [("operator", ".")]:
            raise _no_form(m[0])
        elif kind == "name":
            out.append(("name", m[0].lower()) if m[0].lower() in SQL_WORDS else ("column", m[0]))
        elif kind == "number":
            number = m[0] + "0" if m[0].endswith(".") else "0" + m[0] if m[0].startswith(".") else m[0]
            out.append(("number", re.sub(r"\.(?=[eE])", ".0", number)))
        elif kind != "space":
            out.append((kind, m[0]))
    return out


class _Sql(_Tokens):
    def __init__(self, tokens):
        super().__init__(tokens, "condition")
        self.names = set()  # the columns whose missing value makes the result unknown

    def expression(self):
        self.deeper()
        parts = [self.all()]
        while self.eat("or"):
            parts.append(self.all())
        self.depth -= 1
        return self.joined(parts, _any_of)

    def all(self):
        parts = [self.no()]
        while self.eat("and"):
            parts.append(self.no())
        return self.joined(parts, _all_of)

    def joined(self, parts, join):
        if len(parts) > 1:
            for p in parts:
                self.value(p)
        return join(parts)

    def value(self, e):
        if e.null:
            raise _no_form("NULL")
        if e.items:
            raise _no_form("ARRAY")
        return e

    def no(self):
        self.deeper()
        e = _no(self.value(self.no())) if self.eat("not") else self.relation()
        self.depth -= 1
        return e

    def relation(self):
        before = set(self.names)
        left = self.sum()
        kind, op = self.peek()
        if self.eat("is"):
            no = self.eat("not")
            if not self.eat("null"):
                raise _no_form(f"IS {'NOT ' if no else ''}{str(self.peek()[1]).upper()}")
            self.value(left)
            if re.fullmatch(r"[\w.]+", left.text):
                self.names = before
            e = _relation(left, "!=" if no else "==", _E("null"))
        elif kind == "operator" and op in ("=", "<>", "!=", "<", "<=", ">", ">="):
            self.at += 1
            if self.is_("any") or self.is_("all"):
                word = self.peek()[1]
                self.at += 1
                self.need("(")
                items = self.sum()
                self.need(")")
                if not items.items or (word, op) not in (("any", "="), ("all", "<>"), ("all", "!=")):
                    raise _no_form(f"{op} {word.upper()}")
                e = self.within(left, items.text, word == "all")
            else:
                right = self.value(self.sum())
                self.value(left)
                if any(x.level == RELATION and not x.paren for x in (left, right)):
                    raise _no_form(op)
                e = _relation(left, {"=": "==", "<>": "!="}.get(op, op), right)
        else:
            no = self.eat("not")
            if self.eat("in"):
                self.need("(")
                e = self.within(left, f"[{', '.join(self.list(')'))}]", no)
            elif self.eat("between"):
                low = self.value(self.sum())
                self.need("and")
                high = self.value(self.sum())
                self.value(left)
                e = _all_of([_relation(left, ">=", low), _relation(left, "<=", high)])
                e = _no(e) if no else e
            elif no or self.is_("like") or self.is_("ilike") or self.is_("similar") or self.is_("collate"):
                raise _no_form(str(self.peek()[1]).upper())
            else:
                return left
        if self.peek()[0] == "operator" and self.peek()[1] in ("=", "<>", "!=", "<", "<=", ">", ">=") or self.is_("is"):
            raise _no_form(str(self.peek()[1]).upper())
        return e

    def within(self, left, items, no):
        e = _E(f"{self.value(left).at(SUM)} in {items}", RELATION)
        return _no(e) if no else e

    def list(self, close):
        out = [self.value(self.sum()).text]
        while self.eat(","):
            out.append(self.value(self.sum()).text)
        self.need(close)
        return out

    def sum(self):
        left = self.product()
        while self.is_("+") or self.is_("-"):
            op = self.peek()[1]
            self.at += 1
            left = _E(f"{self.value(left).at(SUM)} {op} {self.value(self.product()).at(PRODUCT)}", SUM)
        return left

    def product(self):
        left = self.unary()
        while self.is_("*") or self.is_("/") or self.is_("%"):
            op = self.peek()[1]
            self.at += 1
            left = _E(f"{self.value(left).at(PRODUCT)} {op} {self.value(self.unary()).at(UNARY)}", PRODUCT)
        return left

    def unary(self):
        self.deeper()
        e = _E("-" + self.value(self.unary()).at(MEMBER), UNARY) if self.eat("-") else self.cast(self.primary())
        self.depth -= 1
        return e

    def cast(self, e):
        while self.eat("::"):
            kind, word = self.peek()
            if kind != "column":
                raise self.unexpected()
            self.at += 1
            name = word.lower()
            while self.peek()[0] == "column" and self.peek()[1].lower() in ("varying", "precision", "with", "without", "time", "zone"):
                name += " " + self.peek()[1].lower()
                self.at += 1
            sized = self.is_("(")
            if sized:
                while not self.eat(")"):
                    if self.peek()[0] is None:
                        raise self.unexpected()
                    self.at += 1
            listed = self.eat("[", "]")
            literal = re.fullmatch(r"-?\d[\d.eE+-]*", e.text)
            if not (name in TEXT_TYPES and not sized and listed == e.items
                    or name == "bpchar" and e.text.startswith('"')
                    or name in NUMBER_TYPES and literal and not sized and not (name in WHOLE_TYPES and "." in e.text)):
                raise _no_form(f"::{name}")
        return e

    def primary(self):
        kind, word = self.peek()
        if kind == "text":
            self.at += 1
            return _E(_quote(word))
        if kind == "number":
            self.at += 1
            return _E(word)
        if kind == "name" and word in ("true", "false", "null"):
            self.at += 1
            return _E(word, null=word == "null")
        if self.eat("array"):
            self.need("[")
            return _E(f"[{', '.join(self.list(']'))}]", items=True)
        if kind == "column":
            self.at += 1
            path = [word]
            while self.is_(".") and self.peek(1)[0] in ("column", "name"):
                path.append(self.peek(1)[1])
                self.at += 2
            if self.eat("("):
                return self.function(".".join(path))
            if word.lower() == "current_timestamp" and len(path) == 1:
                return _E("now()")
            for name in path:
                if not re.fullmatch(r"[A-Za-z_]\w*", name) or not name.isascii():
                    raise Gap(f"The name `{name}` is not a name in the DSL.")
            self.names.add(path[-1])
            return _E(".".join(path))
        if self.eat("("):
            e = self.expression()
            self.need(")")
            e.paren = True
            return e
        raise _no_form(str(word).upper()) if kind == "name" else self.unexpected()

    def function(self, name):
        low = name.lower()
        if low in ("length", "char_length"):
            e = _E(self.value(self.expression()).at(MEMBER) + ".size()")
            self.need(")")
            return e
        if low not in FUNCTIONS or low == "isemailaddress" or not self.eat(")"):
            raise _no_form(f"{name}(…)")
        return _E(f"{low}()")


def _sql(text):
    parser = _Sql(_sql_tokens(str(text)))
    e = parser.expression()
    parser.end()
    if e.items:
        raise _no_form("ARRAY")
    return _checked(e), parser.names


def from_sql(text):
    """A SQL condition or value as CEL; a form that is not on the list raises Gap."""
    return _sql(text)[0].text


# --------------------------------------------------------------------------- request attributes, validators

VALUE_TYPES = {"int", "long", "short", "byte", "sbyte", "uint", "ulong", "ushort", "decimal", "double", "float", "bool", "char", "Int32", "Int64",
               "Decimal", "Double", "Boolean", "DateTime", "DateTimeOffset", "DateOnly", "TimeOnly", "TimeSpan", "Guid"}
NUMBERS = {"int", "long", "short", "byte", "sbyte", "uint", "ulong", "ushort", "decimal", "double", "float", "Int32", "Int64", "Decimal", "Double"}
WHOLE_NUMBERS = NUMBERS - {"decimal", "double", "float", "Decimal", "Double"}
IGNORED_ARGUMENTS = {"ErrorMessage", "ErrorMessageResourceName", "ErrorMessageResourceType"}
IGNORED_CHECKS = {"WithMessage", "WithErrorCode", "WithName"}
NOT_BLANK = '§.matches("\\\\S")'


def _arguments(tokens, start):
    """The token lists of the arguments after the `(` at start, and the index after the `)`."""
    out, depth, k = [[]], 0, start + 1
    while k < len(tokens):
        kind, word = tokens[k]
        if kind == "operator" and word in "([{":
            depth += 1
        elif kind == "operator" and word in ")]}":
            if depth == 0:
                return [a for a in out if a], k + 1
            depth -= 1
        elif (kind, word) == ("operator", ",") and depth == 0:
            out.append([])
            k += 1
            continue
        out[-1].append(tokens[k])
        k += 1
    raise Gap("The check has no closing parenthesis.")


def _source(tokens):
    text = " ".join(_quote(w) if k == "text" else w for k, w in tokens)
    return re.sub(r" ?([.(\[)\],]) ?", r"\1", text)


def _constant(tokens):
    """The value of an argument: a literal, a known constant, or a name such as `Limits.Name`."""
    if ("operator", "=>") in tokens:
        raise _no_form(_source(tokens))
    source = "".join(w for k, w in tokens if k != "text")
    if source in CS_CONSTANTS:
        return CS_CONSTANTS[source]
    parser = _CSharp(tokens, (), None)
    e = parser.expression()
    parser.end()
    if e.level < UNARY or e.text.startswith("!"):
        raise _no_form(_source(tokens))
    return _checked(e).text


def _takes_all(regex):
    """Whether the first match of a pattern is also the longest one: `[RegularExpression]` looks at the first only."""
    plain = re.sub(r"\\.|\[\^?\]?(?:\\.|[^\]\\])*\]", "x", regex)
    if not re.search(r"\||[*+?}]\?", plain):
        return True
    outer = plain
    while (inner := re.sub(r"\([^()]*\)", "x", outer)) != outer:
        outer = inner
    return "|" not in outer and outer.startswith("^") and outer.endswith("$")


def _pattern(tokens, whole):
    if len(tokens) != 1 or tokens[0][0] != "text":
        raise _no_form(_source(tokens))
    regex = tokens[0][1]
    if whole and not _takes_all(regex):
        raise Gap("The pattern can stop before the end of the text, and .NET then refuses the text.")
    m = re.search(r"\(\?(?!:)[=!<>#i-]*|\\[1-9kGZ]|-\[|[*+?}]\+", regex)
    if m:
        raise _no_form(m[0])
    return _quote(f"^(?:{regex})$" if whole else regex)


def _condition(name, args, ptype):
    """The condition of one check on the property `§`, and whether a missing value passes it."""
    base, optional = ptype.rstrip("?"), ptype.endswith("?") or ptype not in VALUE_TYPES
    is_text = base in ("string", "String")
    is_list = bool(re.match(r"(?:I?(?:ReadOnly)?(?:List|Collection)|IEnumerable|HashSet)<|.*\[\]$", base))

    def need(*counts):
        values = [_constant(a) for a in args]
        if len(values) not in counts:
            raise _no_form(name)
        return values
    if name in ("Required", "NotNull"):
        need(0)
        return f"§ != null && {NOT_BLANK}" if name == "Required" and is_text else "§ != null", False
    if name == "NotEmpty":
        need(0)
        if is_text:
            return f"§ != null && {NOT_BLANK}", False
        if is_list:
            return "§ != null && §.size() > 0", False
        if base in NUMBERS:
            return "§ != null" if optional else "§ != 0", False
        raise _no_form(name)
    if is_text and name in ("Range", "InclusiveBetween", "ExclusiveBetween", "GreaterThan", "GreaterThanOrEqualTo", "LessThan", "LessThanOrEqualTo"):
        raise _no_form(name)
    if name in ("Range", "InclusiveBetween", "ExclusiveBetween"):
        low, high = need(2)
        if name == "Range" and base not in WHOLE_NUMBERS and re.fullmatch(r"-?\d+", low) and re.fullmatch(r"-?\d+", high):
            raise _no_form(name)  # `Range(int, int)` rounds the value before it compares it
        return (f"§ > {low} && § < {high}" if name == "ExclusiveBetween" else f"§ >= {low} && § <= {high}"), optional
    if name in ("GreaterThan", "GreaterThanOrEqualTo", "LessThan", "LessThanOrEqualTo"):
        op = (">" if name.startswith("Greater") else "<") + ("=" if name.endswith("EqualTo") else "")
        return f"§ {op} {need(1)[0]}", optional
    if name in ("Equal", "NotEqual"):
        return f"§ {'==' if name == 'Equal' else '!='} {need(1)[0]}", False
    if name in ("MaxLength", "MaximumLength", "MinLength", "MinimumLength"):
        size = need(1)[0]
        if size.startswith("-"):  # `MaxLength(-1)`: no limit
            raise _no_form(name)
        return f"§.size() {'<=' if name.startswith('Max') else '>='} {size}", True
    if name == "Length":
        sizes = need(1, 2)
        if any(x.startswith("-") for x in sizes):
            raise _no_form(name)
        return (f"§.size() == {sizes[0]}" if len(sizes) == 1 else f"§.size() >= {sizes[0]} && §.size() <= {sizes[1]}"), True
    if name in ("RegularExpression", "Matches"):
        if len(args) != 1:
            raise _no_form(name)
        return f"§.matches({_pattern(args[0], name == 'RegularExpression')})", True
    if name == "EmailAddress":
        need(0)
        return "isEmailAddress(§)", True
    raise _no_form(name)


def _with_missing(condition, passes):
    if not passes:
        return condition
    return f"§ == null || ({condition})" if "&&" in condition else f"§ == null || {condition}"


def _put(condition, prop):
    """`§` becomes the property, outside texts; no name in C# has this character."""
    return re.sub(r'("(?:[^"\\]|\\.)*")|§', lambda m: m[1] or prop, condition)


def _attribute(rule, types):
    tokens = _cs_tokens(rule["attribute"])
    if len(tokens) < 3 or tokens[0] != ("operator", "[") or tokens[1][0] != "name":
        raise _no_form(rule["attribute"])
    name, args = tokens[1][1], []
    if tokens[2] == ("operator", "("):
        args, _ = _arguments(tokens, 2)
    named = {a[0][1]: a[2:] for a in args if len(a) > 2 and a[0][0] == "name" and a[1] == ("operator", "=")}
    args = [a for a in args if not (len(a) > 2 and a[0][0] == "name" and a[1] == ("operator", "="))]
    named = {k: v for k, v in named.items() if k not in IGNORED_ARGUMENTS}
    ptype = types.get(f"{rule['model']}.{rule['property']}") or "?"
    blank = name == "Required" and named.pop("AllowEmptyStrings", None) == [("name", "true")]
    if name == "StringLength" and len(args) == 1:
        low = named.pop("MinimumLength", None)
        condition, passes = f"§.size() <= {_constant(args[0])}", True
        if low:
            condition = f"§.size() >= {_constant(low)} && {condition}"
    else:
        condition, passes = ("§ != null", False) if blank else _condition(name, args, ptype)
    if name == "RegularExpression":
        condition = f'§ == "" || {condition}'
    if named:
        raise _no_form(next(iter(named)))
    condition = f"§ == null || {condition}" if name == "RegularExpression" else _with_missing(condition, passes)
    return [f"require {_put(condition, rule['property'])} else stop"]


def _fixed(condition):
    if re.search(r"\b(?:now|today)\(\)|\b(?:Now|Today|UtcNow|GetUtcNow|GetLocalNow)\b", re.sub(r'"(?:[^"\\]|\\.)*"', "", condition)):
        raise Gap("The validator reads the time one time, when the program makes the validator.")
    return condition


def _validator(rule, types, enums=(), nested=None):
    if nested:
        raise Gap(f"The check at line {nested} is in a block that has its own condition.")
    model, out = rule["id"].split(":", 1)[1].split("@")[0], []
    for check in rule.get("checks", []):
        tokens = _cs_tokens(check)
        if tokens[:2] != [("name", "RuleFor"), ("operator", "(")]:
            raise _no_form(check)
        args, k = _arguments(tokens, 1)
        path = args[0] if len(args) == 1 else []
        words = [w for _, w in path]
        if len(path) < 5 or path[1] != ("operator", "=>") or words[2] != words[0] or any(w != "." for w in words[3::2]) or len(path) % 2 == 0:
            raise _no_form(_source(path))
        prop, conditions = ".".join(words[4::2]), []
        ptype = types.get(f"{model}.{prop}") or "?"
        while k < len(tokens):
            if tokens[k] != ("operator", ".") or k + 2 >= len(tokens) or tokens[k + 1][0] != "name" or tokens[k + 2] != ("operator", "("):
                raise _no_form(_source(tokens[k:k + 2]))
            name = tokens[k + 1][1]
            args, k = _arguments(tokens, k + 2)
            for arg in args if name not in IGNORED_CHECKS else ():
                for i, (kind, word) in enumerate(arg):
                    first = arg[i - 1:i] != [("operator", ".")] or arg[max(i - 2, 0):i - 1] == [("name", "this")]
                    if kind == "name" and first and f"{model}.{word}" in types and not (word in enums and arg[i + 1:i + 2] == [("operator", ".")]):
                        raise Gap(f"The request has a property with the name `{word}`, and the validator uses this name for something else.")
            if name not in IGNORED_CHECKS:
                conditions.append(_with_missing(*_condition(name, args, ptype)))
        if not conditions:
            raise Gap(f"The check on `{prop}` has no condition.")
        whole = conditions[0] if len(conditions) == 1 else " && ".join(f"({c})" if "||" in c else c for c in conditions)
        out.append(f"require {_fixed(_put(whole, prop))} else stop")
    if not out:
        raise Gap("The validator has no check that the scanner can read.")
    return out


# ------------------------------------------------------------------------- the conditions around a statement

def _level(item, enums, rename=None):
    """The CEL condition of one enclosing `if` branch or `case`."""
    if item.get("gap"):
        raise Gap(item["gap"])
    if "labels" in item:
        subject = _csharp(item["switch"], enums, rename)
        return _any_of([_relation(subject, "==", _case(x, enums)) for x in item["labels"]])
    parts = []
    for negated, source in item["terms"]:
        e = _csharp(source, enums, rename)
        parts.append(_not(e) if negated else e)
    return _all_of(parts)


def _label(source, enums):
    e = _csharp(source, enums)
    if e.level < UNARY or e.text.startswith("!") or "(" in e.text:
        raise _no_form(source)
    return e


def _case(source, enums):
    """The value of a `case`. A name that can be a type is not a value: `case Order:` asks for the type."""
    name = source.strip()
    if re.fullmatch(r"[A-Za-z_][\w.]*", name) and name not in ("null", "true", "false"):
        path = name.split(".")
        if len(path) < 2 or path[-2] not in enums and path[-1] in getattr(enums, "classes", ()):
            raise _no_form(name)
    return _label(source, enums)


def _with_path(lines, path, tail, enums, first=(), at=0):
    """The lines of a rule: `when` directly after the trigger; after a `require`, a `when` has a block. `first` are
    lines that come before the item `at` of the path."""
    pad, top, path = "", True, path or []
    for i, item in enumerate(path):
        if first and i == at:
            top, lines, first = False, lines + [pad + x for x in first], ()
        if item.get("exit") == "throw":
            top = False
            lines.append(f"{pad}require {_not(_csharp(item['text'], enums)).text} else throw {item['throws']}")
            continue
        if item.get("exit"):
            condition = _not(_csharp(item["text"], enums)).text
        else:
            condition = _level(item, enums).text
        lines.append(f"{pad}when {condition}" + ("" if top else ":"))
        pad += "" if top else "  "
    return lines + [pad + x for x in [*first, *tail]]


def _indent(lines):
    return ["  " + x for x in lines]


# ------------------------------------------------------------------------------------- one form for each kind

def _state(value, prop_type):
    """A state as the DSL writes it: an enum member, true or false, or a text."""
    enum, members = prop_type or (None, ())
    if enum and value in members:
        return f"{enum}.{value}"
    return value if value in ("true", "false") and enum == "bool" else _quote(value)


def _name(text):
    return text if re.fullmatch(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*", text) and text.isascii() else _quote(text)


def _subject(rule):
    subject = rule["id"].split(":", 1)[1]
    head, _, where = subject.split("#")[0].partition("@")
    return head, where


def _lifecycle(rule, f):
    prop, _ = _subject(rule)
    states = [_state(s["value"], f.get("enum")) for s in rule.get("states", []) if "shown" not in f or s["value"] in f["shown"]]
    held = f" held in {_name(rule['held_as_data'])}" if rule.get("held_as_data") else ""
    if not states and not held:
        raise Gap("The code shows no states of this property.")
    return [f"states {prop}" + (": " + ", ".join(states) if states else "") + held]


def _transition(rule, f):
    head, writer = _subject(rule)
    prop, value = head.split("->", 1)
    if value == "unknown":
        raise Gap("The code does not show the value that it writes.")
    if f.get("changed"):
        raise Gap(f"The code also changes `{f['parameter']}` in another place.")
    if f.get("parameter"):
        text = _state(value, f.get("enum"))
        lines = [f"on {writer}", f"when {f['parameter']} == {text}"]
    else:
        source = f.get("value") or rule["enforced_at"][0]["text"].split("=", 1)[1]
        text, lines = from_csharp(source, f["enums"]), [f"on {writer}"]
    if "path" not in f and rule.get("guards"):
        raise Gap("The record does not hold every condition around the write.")
    return _with_path(lines, f.get("path"), [f"set {prop} = {text}"], f["enums"])


def _invariant(rule, f):
    entity, name = _subject(rule)
    if not name:
        method = next((g["ref"] for g in rule["governs"] if g["type"] == "method"), entity)
        if not rule.get("throws"):
            raise Gap("The condition controls a part of the method, and the record does not hold that part.")
        last = f"require {_not(_csharp(rule['condition'], f['enums'])).text} else throw {rule['throws']}"
        return _with_path([f"on {method}"], f.get("path"), [last], f["enums"])
    if f.get("off"):
        raise Gap("The database does not enforce this check.")
    if f.get("parts"):
        raise Gap("The code makes the text of this check from parts.")
    e, names = _sql(rule["condition"])
    if any(_sql(x)[0].text != e.text for x in f.get("conditions") or ()):
        raise Gap("The database and the code define this check in different ways.")
    table = next((g["ref"] for g in rule["governs"] if g["type"] == "table"), "")
    known = {x.lower() for x in f.get("not_null") or ()}
    missing = [] if all(f"{table}.{n}".lower() in known for n in names) else ["unknown: skip"]
    return [f"every {entity}:"] + _indent([f"require {e.text} else stop"] + missing)


def _ef_value(point):
    """`HasDefaultValue(false)` or `HasDefaultValueSql("now()")`: (is it SQL, the text)."""
    m = re.fullmatch(r"(\w+)\((.*)\)", point["text"], re.S)
    if not m or not m[2]:
        raise _no_form(point["text"])
    if m[1] not in ("HasDefaultValueSql", "HasComputedColumnSql"):
        return False, m[2]
    args, _ = _arguments(_cs_tokens(f"({m[2]})"), 0)
    if not args or len(args[0]) != 1 or args[0][0][0] != "text":
        raise _no_form(point["text"])
    return True, args[0][0][1]


def _side_effect(rule, f):
    prop, where = _subject(rule)
    entity, point = prop.split(".")[0], (rule["enforced_at"] or [{}])[0]
    if where in ("default", "computed"):
        if point.get("source") == "database":
            is_sql, source = True, point["text"]
        elif point["text"].startswith("ValueGenerated"):
            raise Gap("The database generates the value; the code does not show how.")
        else:
            is_sql, source = _ef_value(point)
            if not is_sql and re.search(r"\b(?:Utc)?Now\b|\bToday\b|\(", source):
                raise Gap("EF Core calculates this value one time, when it makes the model.")
        value = from_sql(source) if is_sql else from_csharp(source, f["enums"])
        if f.get("boolean"):
            value = {"0": "false", "1": "true"}.get(value, value)
        if where == "computed":
            return [f"on {entity}.save", f"set {prop} = {value}"]
        return [f"on {entity}.insert", f"when !has({prop})", f"set {prop} = {value}"]
    if where == "concurrency-token":
        name = prop.split(".", 1)[1]
        new = [f"do newValue({prop})"] if re.search(r"\[Timestamp|IsRowVersion", point.get("text", "")) else []
        return [f"on {entity}.update", f"require {prop} == stored.{name} else stop"] + new
    if "path" not in f and rule.get("when"):
        raise Gap("The record does not hold every condition around the write.")
    path = f.get("path") or []
    if f.get("late"):
        raise Gap(f["late"])
    if rule.get("effect", "").startswith("soft delete"):
        if not f.get("kept", True) or any(re.search(r"(?:!=|\bnot)\s*EntityState\.Deleted", str(i)) or
                                          any(n and "EntityState.Deleted" in t for n, t in i.get("terms", ())) for i in path):
            raise Gap("The code does not show that the row always stays in the table.")
        rest = [i for i in path if not (i.get("terms") and len(i["terms"]) == 1 and not i["terms"][0][0]
                                        and re.fullmatch(r"\w+\.State\s*==\s*EntityState\.Deleted", i["terms"][0][1]))]
        return _with_path([f"on {entity}.delete"], rest, [f"set {prop} = true", f"do keepRow({entity})"], f["enums"])
    value = from_csharp(f.get("value") or point["text"].split("=", 1)[1], f["enums"])
    return _with_path([f"on {entity}.save"], path, [f"set {prop} = {value}"], f["enums"])


def _visibility(rule, f):
    entity, where = _subject(rule)
    source = rule["enforced_at"][0]["text"]
    if where != "query-filter":
        return [f"index {_name(where)} covers {entity} where {from_sql(source)}"]
    m = re.match(r"\s*\(?\s*(\w+)\s*\)?\s*=>\s*(.*)$", source, re.S)
    if not m:
        raise _no_form(source)
    return [f"show {entity} where {from_csharp(m[2], f['enums'], {m[1]: entity})}"]


def _state_dependent(rule, f):
    prop, method = _subject(rule)
    if f.get("raw") is None and rule.get("values"):
        raise Gap("The record does not hold the values as the code writes them.")
    if f.get("more"):
        raise Gap("The method also compares the state with other values, in a form that the scanner does not read.")
    values = [_label(x, f["enums"]).text for x in f.get("raw") or []]
    return [f"on {method}", f"depends on {prop}" + (": " + ", ".join(values) if values else "")]


def _reaction(rule, f):
    head, event = _subject(rule)[0].split("=>")
    prop, value = head.split("->", 1)
    if not f.get("certain"):
        raise Gap("The code does not show that this state change is always the last one before the event.")
    method = next(g["ref"] for g in rule["governs"] if g["type"] == "method")
    around = [i for i in f.get("path") or [] if not i.get("exit") or (i["line"], i["text"]) not in f.get("written", ())]
    return _with_path([f"on {method}", f"when {prop} == {_state(value, f.get('enum'))}"], around, [f"publish {event}"], f["enums"])


def _gate(rule, f):
    head, _ = _subject(rule)
    source, target = head.split("->", 1)
    path = f.get("path")
    if path is None:
        if rule["condition"].endswith(" matches no case"):
            raise Gap("The call is in the `default` of a `switch`; the record does not hold the other cases.")
        path = [{"terms": [[True, x] for x in rule.get("earlier", [])] + [[False, rule["condition"]]]}]
        if rule.get("shared_with"):
            raise Gap("The record does not hold the condition around the call.")
    return _with_path([f"on {source}"], path, [f"call {target}"], f["enums"])


def _route(rule, f):
    operation, _ = _subject(rule)
    if f.get("nested"):
        raise Gap(f"The branch at line {f['nested']} does more than the record holds.")
    if f.get("hidden"):
        raise Gap(f"The branch at line {f['hidden']} has another call, and the code does not show which component it uses.")
    switch = any(b["when"].startswith("case ") or b["when"] == "default" for b in rule["branches"])
    lines, other = [], []
    for b, calls in zip(rule["branches"], f.get("order") or [b["calls"] for b in rule["branches"]]):
        calls = [f"call {c}" for c in calls] or ["skip"]
        last = b["when"] in ("else", "default")
        head = "other" if last else _case(b["when"][5:], f["enums"]).text if switch else from_csharp(b["when"], f["enums"])
        if not last and head in ("other", "unknown"):
            raise Gap(f"The condition `{head}` is also a word of the DSL.")
        (other if last else lines).extend([f"{head}: {calls[0]}"] if len(calls) == 1 else [f"{head}:"] + _indent(calls))
    subject = " " + from_csharp(rule["condition"], f["enums"]) if switch else ""
    return _with_path([f"on {operation}"], f.get("path"), [f"route{subject}"] + _indent(lines + other), f["enums"])


def _reject(rule, f):
    if rule.get("attribute"):
        return [f"every {rule['model']}:"] + _indent(_attribute(rule, f.get("types") or {}))
    if rule.get("validator"):
        return [f"every {_subject(rule)[0]}:"] + _indent(_validator(rule, f.get("types") or {}, f["enums"], f.get("nested")))
    if rule.get("throws"):
        outcome = f"throw {rule['throws']}"
    else:
        value = rule.get("returns") or "nothing"
        outcome = "return" if value == "nothing" else "return " + from_csharp(value, f["enums"])
    condition = _not(_csharp(rule["condition"], f["enums"])).text
    return _with_path([f"on {_subject(rule)[0]}"], f.get("path"), [f"require {condition} else {outcome}"], f["enums"])


def _handled(calls, handler, body):
    """A handler below the one call that it protects, or after all of them."""
    lines = [f"call {c}" for c in calls]
    block = [f"{handler}:"] + _indent(body)
    return lines + (_indent(block) if len(calls) == 1 else block)


def _sequence(rule, f):
    head, _ = _subject(rule)
    if rule.get("event"):
        return [f"// {rule['raised_by']} publishes {rule['event']}", f"on {rule['event']}", f"call {rule['handler']}"]
    if not rule.get("protects"):
        raise Gap("The guarded code calls no component that the record holds.")
    if f.get("nested"):
        raise Gap(f"The code at line {f['nested']} does more than the record holds.")
    if f.get("later"):
        raise Gap(f"The `try` does not wait for `{f['later']}`: its exception can come at a later time.")
    protects, undoes, always = ([*f["order"][k]] if f.get("order") else rule.get(k) for k in ("protects", "undoes", "always"))
    if rule.get("always") is not None:
        return _with_path([f"on {head}"], f.get("path"), _handled(protects, "always", [f"call {c}" for c in always]), f["enums"])
    if rule.get("filter"):
        raise Gap(f"The catch has the filter `{rule['filter']}`; a handler in the DSL has no filter.")
    if f.get("earlier"):
        raise Gap("An earlier `catch` of the same `try` takes " + ", ".join(f"`{x}`" for x in f["earlier"]) + " first.")
    if "throws" in f:
        throws = f["throws"]
    elif rule.get("rethrows"):
        raise Gap("The record does not hold what the catch block throws.")
    else:
        throws = None
    end = [] if throws is None else ["throw" if throws == "" else f"throw {throws}"]
    handler = "on exception" + (f" {rule['catches']}" if rule.get("catches") else "")
    return _with_path([f"on {head}"], f.get("path"), _handled(protects, handler, [f"call {c}" for c in undoes] + end), f["enums"])


def _derive(rule, f):
    source, target = _subject(rule)[0].split("->", 1)
    callee = target.rsplit(".", 1)[0]
    path, before = f.get("path") or [], f.get("source_path") or []
    if f.get("overloads"):
        raise Gap(f"The code has more than one `{callee}`, and their parameters are not the same.")
    if re.fullmatch(r"argument\d+", rule["parameter"]):
        raise Gap(f"The code does not show the parameter of `{callee}` that gets the value.")
    if f.get("again"):
        raise Gap(f"The method has more than one `{rule['argument']}`.")
    if f.get("changed"):
        raise Gap(f"The code also changes `{rule['argument']}` in another place.")
    if f.get("calculated"):
        raise Gap(f"The code calculates `{rule['argument']}` from the result of the call.")
    if path[:len(before)] != before:
        raise Gap("The two calls do not have the same conditions.")
    first = [f"call {rule['argument']} = {rule['source']}"] if rule.get("source") else []
    return _with_path([f"on {source}"], path, [f"call {callee}({rule['parameter']}: {from_csharp(rule['argument'], f['enums'])})"], f["enums"],
                      first, len(before))


def _failure(rule, f):
    source = _subject(rule)[0].split("->", 1)[0]
    does, on, types = rule["does"], rule["on"], rule.get("types") or []
    if does == "retry":
        step = f" step duration(\"{rule['step']}\")" if rule.get("step") else ""
        body = f"retry {rule['times']} wait duration(\"{rule['wait']}\"){step}"
    elif does == "translate":
        to = rule["to"]
        body = f"throw {to}" if on == "exception" or rule.get("throws") else "return " + (
            to if re.fullmatch(r"[A-Za-z_]\w*(?:\.\w+)*", to) else from_csharp(to, f["enums"]))
    else:
        body = "ignore" if does == "ignore" else "return fault" if on == "fault" else "throw"
    if rule.get("filter"):
        raise Gap(f"The catch has the filter `{rule['filter']}`; a handler in the DSL has no filter.")
    if rule.get("earlier"):
        raise Gap("An earlier `catch` of the same `try` takes " + ", ".join(f"`{x}`" for x in rule["earlier"]) + " first.")
    if f.get("skips"):
        raise Gap(f"The exception also skips the call of `{f['skips']}`.")
    if f.get("nested"):
        raise Gap(f"The code at line {f['nested']} does more than the record holds.")
    return _with_path([f"on {source}"], f.get("path"), _handled([rule["call"]], f"on {on}" + (" " + ", ".join(types) if types else ""), [body]), f["enums"])


def _transaction(rule, f):
    word = "atomic" if rule.get("atomic") else "not atomic"
    return [f"on {_subject(rule)[0]}", f"{word}:"] + _indent([f"call {c}" for c in rule["calls"]])


def _permission(rule, f):
    if f.get("overloads"):
        raise Gap(f"The code has more than one `{rule['operation']}`, and their attributes are not the same.")
    if rule.get("anonymous"):
        return [f"allow Anyone -> {rule['operation']}"]
    if rule.get("attribute_class"):
        raise Gap(f"The class at {rule['attribute_class']} decides what `{rule['attribute']}` needs.")
    if rule.get("attribute"):
        raise Gap(f"The source does not show what `{rule['attribute']}` needs.")
    if rule.get("operation"):
        return [f"on {rule['operation']}", f"require {from_csharp(rule['condition'], f['enums'])} else {rule['outcome']}"]
    return [f"{'allow' if rule['allowed'] else 'deny'} {rule['source']} -> {rule['target']}"]


def _checked_value(rule, f, last):
    when = [f"when {from_csharp(rule['when'], f['enums'])}"] if rule.get("when") else []
    unknown = [f"unknown: {rule['unknown']}"] if rule.get("unknown") else []
    if rule.get("operation"):
        return [f"on {rule['operation']}"] + when + [last] + unknown
    if when:
        when, last = [when[0] + ":"], "  " + last
    return [f"every {_subject(rule)[0].split('.')[0]}:"] + _indent(when + [last] + unknown)


def _limit(rule, f):
    end = f" else {rule['outcome']}" if rule.get("outcome") else ""
    return _checked_value(rule, f, f"require {from_csharp(rule['condition'], f['enums'])}{end}")


def _correction(rule, f):
    does = f"do {rule['does']}" if rule.get("does") else f"set {rule['property']} = {from_csharp(rule['value'], f['enums'])}"
    return _checked_value(rule, f, does)


FORMS = {"lifecycle": _lifecycle, "transition": _transition, "invariant": _invariant, "side-effect": _side_effect, "visibility": _visibility,
         "state-dependent": _state_dependent, "reaction": _reaction, "gate": _gate, "route": _route, "reject": _reject, "sequence": _sequence,
         "derive": _derive, "failure": _failure, "transaction": _transaction, "permission": _permission, "limit": _limit, "correction": _correction}


def text(rule, **facts):
    """The DSL text of a rule, or the sentence that says why it has none. The checker reads every text before it is used."""
    facts["enums"] = _Names(facts.get("enums"), facts.get("classes"), facts.get("components"), facts.get("own"))
    try:
        if facts.get("conditional"):
            raise Gap("The configuration has its own condition around it.")
        dsl = "\n".join(FORMS[rule["kind"]](rule, facts))
        if facts.get("object") is False:  # after the more exact reasons of the form
            raise Gap("The code does not show which entity this object is.")
    except Gap as gap:
        return {"dsl_gap": str(gap)}
    problems = DSL.check(dsl)
    return {"dsl_gap": f"The checker refuses the text: {problems[0].rstrip('.')}."} if problems else {"dsl": dsl}


def merge(have, new, places):
    """One record for a rule that the code holds at more than one place: the same text, or a gap."""
    if have == new or not new:
        return have
    if "dsl" in have and "dsl" in new:
        def split(t):
            lines = t.split("\n")
            return [x for x in lines if x.startswith("//")], [x for x in lines if not x.startswith("//")]
        (notes, body), (more, other) = split(have["dsl"]), split(new["dsl"])
        if body == other:
            return {"dsl": "\n".join(list(dict.fromkeys(notes + more)) + body)}
    elif "dsl_gap" in have and "dsl_gap" in new:
        return have
    where = f"at {places} places" if places > 1 else "more than one time on one line"
    return {"dsl_gap": f"The code has this rule {where}, and the details are not the same."}


# ------------------------------------------------------------------------------------------- markdown pages

def fenced(dsl, pad=""):
    """A DSL text as the lines of a fenced block."""
    fence = "```"
    while fence in dsl:
        fence += "`"
    return [pad + fence + "text"] + [(pad + x).rstrip() for x in dsl.split("\n")] + [pad + fence]


def markdown(rules):
    """The DSL texts of some rules for a page: one fenced block with the id above each text, then the rules without one."""
    texts = [f"// {r['id']}\n{r['dsl']}" for r in rules if r.get("dsl")]
    gaps = [f"- `{r['id']}` — {r['dsl_gap']}" for r in rules if r.get("dsl_gap")]
    out = fenced("\n\n".join(texts)) + [""] if texts else []
    return out + (["Rules with no DSL text:", ""] + gaps + [""] if gaps else [])


# ------------------------------------------------------------------------------------------- STE sentences

def _c(x):
    return f"`{x}`"


def _names(items):
    items = [_c(x) for x in items]
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def explanation(rule):
    """The STE sentences of a failure, transaction, permission, limit or correction, from its facts only."""
    kind, subject = rule["kind"], _subject(rule)[0]
    out = []
    if kind == "failure":
        source, call = subject.split("->", 1)
        types = " or ".join(_c(t) for t in rule.get("types") or [])
        event = f"returns {'the fault ' + types if types else 'a fault'}" if rule["on"] == "fault" else f"throws {types or 'an exception'}"
        does = {"return": "returns it to its caller", "ignore": "ignores it and continues", "retry": "calls it again",
                "translate": f"{'throws' if rule['on'] == 'exception' or rule.get('throws') else 'returns'} {_c(rule.get('to'))}"}[rule["does"]]
        out.append(f"When {_c(call)} {event}, {_c(source)} {does}.")
        if rule.get("filter"):
            out.append(f"This applies only when {_c(rule['filter'])} is true.")
        if rule.get("earlier"):
            out.append(f"An earlier `catch` takes {_names(rule['earlier'])} first.")
        if rule["does"] == "retry":
            out.append(f"It tries again {rule['times']} times at most. It waits {_c(rule['wait'])} before each new try.")
            if rule.get("step"):
                out.append(f"Each wait is {_c(rule['step'])} longer than the one before.")
    elif kind == "transaction":
        calls = _names(rule["calls"])
        out.append(f"{_c(subject)} does these calls together: {calls}. If one call fails, no change stays." if rule.get("atomic") else
                   f"{_c(subject)} does not do these calls together: {calls}. If one call fails, the changes of the other calls stay.")
    elif kind == "permission" and rule.get("anonymous"):
        out.append(f"Each caller can use {_c(rule['operation'])}, also without a sign-in.")
    elif kind == "permission" and rule.get("attribute_class"):
        out.append(f"{_c(rule['operation'])} has the attribute {_c(rule['attribute'])}. It inherits from `Authorize`; its class is at {rule['attribute_class']}.")
    elif kind == "permission" and rule.get("attribute"):
        out.append(f"{_c(rule['operation'])} has the attribute {_c(rule['attribute'])}. The source does not show what this attribute needs.")
    elif kind == "permission" and rule.get("operation"):
        out.append(f"{_c(rule['operation'])} runs only when {_c(rule['condition'])} is true. If not, the caller gets {_c(rule['outcome'])}.")
    elif kind == "permission":
        out.append(f"{_c(rule['source'])} {'can' if rule['allowed'] else 'cannot'} call {_c(rule['target'])}.")
    if kind == "permission" and rule.get("enters"):
        out.append(f"It leads to {_names(rule['enters'])}.")
    if kind in ("limit", "correction"):
        operation = rule.get("operation")
        if kind == "limit":
            out.append(f"{_c(subject)} must stay in the limit {_c(rule['condition'])}.")
            if operation:
                out.append(f"{_c(operation)} checks this.")
            if rule.get("when"):
                out.append(f"The limit applies only when {_c(rule['when'])} is true.")
            if rule.get("outcome"):
                out.append(f"If the value is not in the limit, the caller gets {_c(rule['outcome'])}.")
            out.append("The rule does not change the value.")
        else:
            does = f"does {_c(rule['does'])}" if rule.get("does") else f"sets {_c(rule['property'])} to {_c(rule['value'])}"
            when = f" when {_c(rule['when'])} is true" if rule.get("when") else ""
            out.append(f"{_c(operation) if operation else 'The rule'} {does}{when}. This makes the value valid.")
        missing = {"skip": "the rule does not apply", "stop": "the operation stops", "apply": "the rule applies"}
        if rule.get("unknown"):
            word = rule["unknown"]
            out.append(f"If a value is missing, {missing.get(word) or 'the rule uses ' + _c(word.removeprefix('use ').strip())}.")
    return " ".join(out)
