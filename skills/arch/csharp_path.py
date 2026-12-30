#!/usr/bin/env python3
"""The path to a statement of a C# method: which conditions must hold when it runs.

Standard library only. It reads the statements of one method body from the masked text of scan_csharp.Source (no
comments, no contents of texts). Nothing here guesses: each step from the start of the body to the statement has a
known form, or the path is one item that says why the code does not show it.

    body = Body(src, span)
    body.path(offset, covered=(), start=None, exit=None)
    body.settled(first, then)     whether one statement always runs before another one
    body.leaves(offset)           the `return` or `throw` at the end of the statement at an offset
    body.repeats(offset)          the heads of the loops around an offset

`covered` has the offsets of exits that another rule states; the path leaves them out. `start` leaves out all that
is before that offset. `exit` is for an exit, "throw" or "return": in a lambda it does not leave the method, and a
`catch` around it can take what it throws. The items, in the order of the code:

    {line, terms: [[negated, condition], …]}    the statement is in a branch of an `if`, or after one that leaves
    {line, switch, labels}                      the statement is in a section of a `switch`
    {line, exit, text, throws}                  an `if` before the statement leaves when `text` is true
    {line, gap}                                 the path has no certain form; it is then the only item
"""

import bisect
import functools
import re

WORD = re.compile(r"@?[A-Za-z_]\w*")
BEFORE_BLOCK = {"checked", "unchecked", "unsafe"}
WITH_HEAD = {"using", "lock", "fixed"}
LEAVES = {"return", "throw", "goto", "break", "continue"}
STATEMENT_WORD = re.compile(r"\b(?:if|else|for|foreach|while|do|try|catch|finally|return|break|continue|lock|goto)\b")
LOCAL_FUNCTION = re.compile(r"(?:(?:static|async|unsafe|extern)\s+)*(?!(?:return|await|new|throw|yield|in|is|as|out|ref|var|case)\b)"
                            r"[\w.]+\s*(?:<[^;(){}=]*>)?\s*(?:\[[\s,]*\])*\s*\??\s+[A-Za-z_]\w*\s*(?:<[^;(){}=]*>)?\s*$")
NULLABLE_LOCAL = re.compile(r"^[^=?]*\?\s+[A-Za-z_]\w*\s*=(?![=>])")
NULLABLE_TYPE = re.compile(r"\?(?=\s*[>)\],])")
DEPENDS = re.compile(r"\?\?|\?\.|\?\[|&&|\|\||\?|\bwhere\b")
_T = r"[\w\s.,?\[\]]*"
TYPES = rf"(?:\s*<{_T}(?:<{_T}(?:<{_T}>{_T})*>{_T})*>)?"  # three levels; the `>` that closes the first `<` is the end
ONE_VALUE = (r"\s*(?:(?:\(\s*\)|await\b)\s*)*(?!delegate\b)(?:(?:new\s+)?@?[A-Za-z_][\w.]*" + TYPES + r"|\(\s*\))"  # brackets are empty here
             r"(?:\s*(?:!|\?(?=\s*[.\[])|\.\s*@?\w+" + TYPES + r"|\(\s*\)|\[\s*\]|\{\s*\}))*(?:\s+as\s+[\w.]+" + TYPES + r")?\s*")
OR_THROW = re.compile(r"(?:[\w.<>\[\],?\s]*?[\s>\]?])?(?P<name>[A-Za-z_][\w.]*)\s*=(?![=>])(?P<value>" + ONE_VALUE + r")\?\?\s*throw\s+new\s+(?P<type>[\w.]+)\s*\(\s*\)\s*$")
FILTER = re.compile(r"\b(?:[wW]here\w*|join)\b|(?<!CollectionsMarshal\.)\bAs(?:Span|Memory)\s*(?:<[^;(){}]*>)?\s*\((?!\s*\))|\b(?:ReadOnly)?(?:Span|Memory)\s*<[^;(){}]*>\s*\(|\b(?:FindAll|Find|FindLast|Take\w*|Skip\w*|OfType|Except(?:By)?|Intersect(?:By)?|DistinctBy|Join|LeftJoin|RightJoin|GroupJoin|Zip|"
                    r"GetRange|Slice|ArraySegment|ToLookup|FromSql\w*|SqlQuery\w*|(?:First|Last|Single|ElementAt)(?:OrDefault)?(?:Async)?|M(?:in|ax)By)\s*(?:<[^;(){}]*>)?\s*\(")
ONE_ITEM = re.compile(r"\b(?:Find|FindLast|(?:First|Last|Single|ElementAt)(?:OrDefault)?|M(?:in|ax)By)(?:Async)?\s*(?:<[^;(){}]*>)?\s*\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\)\s*!?\s*(?:\.\s*ConfigureAwait\s*\([^()]*\)\s*)?$")
KEEPS_ITEMS = re.compile(r"\.\s*(?:Select|SelectMany|Order(?:By)?(?:Descending)?|ThenBy(?:Descending)?|Include|ThenInclude|GroupBy)\s*(?:<[^;(){}]*>)?\s*\(")
OR_EMPTY = re.compile(r"\?\?=?\s*(?:throw\b.*|new\b[^?]*|\[\s*\]|[\w.]*\bEmpty\s*(?:<[^;(){}]*>)?\s*\(\s*\))\s*$", re.S)
OF_A_LIST = {"Count", "Length", "Keys", "Values", "Value", "Result"}
CHANGES = (r"(?:Add\w*|TryAdd|Insert\w*|Remove\w*|Clear|Enqueue\w*|Dequeue|Push\w*|Pop|Try(?:Take|Pop|Dequeue)|(?:Union|Except|Intersect|SymmetricExcept)With)"
           r"\s*(?:<[^;(){}]*>)?\s*\(")
CHANGE_AFTER = re.compile(r"\s*(?:[!?]\s*)?\.\s*" + CHANGES)
COUNT_AFTER = re.compile(r"\s*(?:\+\+|--|[-+*/%]=)")
VALUE_AFTER = re.compile(r"\s*(?:\?\?)?=(?![=>])")
PAIR_AFTER = re.compile(r"\s*(?:,[^()]*)?\)\s*=(?![=>])")
DECLARED_AFTER = re.compile(r"\s*(?:=(?![=>])|[;,)]|in\b)")
WORD = re.compile(r"@?[A-Za-z_]\w*")
NAME = re.compile(r"(?<![\w@])(@?[A-Za-z_]\w*)((?:\s*(?:[!?]\s*)?\.\s*\w+\b(?!\s*[<(]))*)")
NOT_A_TYPE = {"return", "await", "new", "throw", "yield", "in", "is", "not", "and", "or", "as", "out", "ref", "case", "else", "from", "select", "by", "when", "into"}
LOOPED = "The code is in a loop over a list that has its own condition."
LISTED = "The code runs for the items of a list that has its own condition."
RUNS_LAMBDA = {"Select", "SelectMany", "ForEach", "ForEachAsync", "Where", "Any", "All", "First", "FirstOrDefault", "Single", "SingleOrDefault", "Count",
               "Sum", "Min", "Max", "Average", "OrderBy", "OrderByDescending", "GroupBy", "ToDictionary",
               "Run", "StartNew", "Invoke", "Execute", "ExecuteAsync", "ExecuteInTransaction", "ExecuteInTransactionAsync"}
THROWS = re.compile(r"\bthrow\b|\.\s*Throw\s*\(")
QUERY = re.compile(r"\bfrom\b[^;]*?\bin\b")
ANGLE = re.compile(r"=>|->|<=|>=|<|>")
PIECE = re.compile(r'''"""+[\s\S]*?"""+|@\$*"(?:[^"]|"")*"|"(?:[^"\\\n]|\\.)*"|'(?:[^'\\\n]|\\.)+'|\s+''')
LINE_BREAK = "\u2028"  # in a text of the code: white space for an id, and no new line for a table or a page
CONSTANT = re.compile(r"-?\d[\w.]*|\"(?:[^\"\\]|\\.)*\"|'(?:[^'\\]|\\.)+'|(?:[A-Za-z_]\w*\s*\.\s*)*(?P<name>[A-Za-z_]\w*)")
COUNTS = re.compile(r"\s*(?P<name>[A-Za-z_]\w*)\s*(?:<=?|>=?|!=)\s*[^&|?=]*$")
DIRECTIVE = re.compile(r"(?m)^[ \t]*#\s*(?:if|elif|else|endif)\b")


class Unreadable(Exception):
    """The text has a form that this reader does not know."""


class _Node:
    def __init__(self, kind, at, end=None, **parts):
        self.kind, self.at, self.end = kind, at, end
        self.head = self.parts = None
        self.__dict__.update(parts)


def squash(code):
    """Code on one line: each white space outside quotes is one space, and a line break between quotes is LINE_BREAK."""
    return PIECE.sub(lambda m: " " if m[0].isspace() else re.sub(r"\s*\n\s*", LINE_BREAK, m[0]), code).strip()


def window(s, start, at, size):
    """The text before an offset, long enough for `size` characters of code: a comment is white space here."""
    n = size
    while at - n > start and len("".join(s[at - n:at].split())) < size // 2:
        n *= 2
    return s[max(start, at - n):at]


# --- the variables of a method

TYPE_BEFORE = re.compile(r"(?<![\w.])([\w.]+(?:<[^;(){}=]*?>)?(?:\[\])?\??)\s+$")
AFTER_NAME = re.compile(r"\s*(?=[=;,)&|?}:]|in\b|when\b)(?!==)")
LAMBDA_AFTER = re.compile(r"\s*=>|\s*\)\s*=>|\s*,[^()]*\)\s*=>")
NO_TYPE = {"if", "for", "foreach", "while", "switch", "catch", "using", "lock", "return", "new", "await", "throw", "case", "else", "do", "try", "finally",
           "yield", "in", "out", "ref", "is", "as", "default", "public", "private", "protected", "internal", "static", "readonly", "const",
           "not", "and", "or", "when", "select", "from", "by", "on", "equals", "orderby", "let", "join", "into", "with"}


@functools.lru_cache(maxsize=16)
def _words(s):
    """{word: its offsets} for each word of a text without a `.` before it."""
    out = {}
    for m in re.finditer(r"(?<![\w.])\w+", s):
        out.setdefault(m[0], []).append(m.start())
    return out


def places_of(s, start, end, name):
    """[(offset, end)] of a name between two offsets. The index of the text is made once: a pattern for each name of each method was the
    slowest part of a build."""
    if not re.fullmatch(r"\w+", name) or re.fullmatch(r"\w\w", s[max(end - 1, 0):end + 1]):  # not one word, or the end is inside a word
        return [m.span() for m in re.compile(rf"(?<![\w.]){re.escape(name)}\b").finditer(s, start, end)]
    found = _words(s).get(name, ())
    return [(at, at + len(name)) for at in found[bisect.bisect_left(found, start):bisect.bisect_right(found, end - len(name))]]


@functools.lru_cache(maxsize=4096)
def _declared(s, start, end, name):
    out = []
    for at, stop in places_of(s, start, end, name):
        if LAMBDA_AFTER.match(s, stop, end):
            out.append((None, stop))
        after = AFTER_NAME.match(s, stop, end)
        before = after and TYPE_BEFORE.search(window(s, start, at, 200))
        if before and "\n" in before[0] and re.search(r"(?:^|\n)[ \t]*#[^\n]*$", s[start:at - len(before[0])]):
            continue  # the last word of a line such as `#region the mail`
        if before and before[1].rstrip("?") not in NO_TYPE:
            out.append((before[1], after.end()))
    return tuple(out)


def declared(s, span, name):
    """The variables with a name in a method: (type text, offset after the name) for each declaration; the type of a
    lambda parameter is None."""
    return _declared(s, span[0], span[1], name)


def lambda_end(s, k, limit):
    """The end of a lambda whose parameter is before the offset k: the first `,`, `;` or closing bracket outside its own
    brackets, after its `=>`."""
    k, depth = s.find("=>", k, limit) + 2, 0
    while 2 <= k < limit:
        if s[k] in "([{":
            depth += 1
        elif depth == 0 and s[k] in ",;)]}":
            return k
        elif s[k] in ")]}":
            depth -= 1
        k += 1
    return limit


def _angle_open(text):
    """Whether a `<` before the end of the text has no `>` yet: a comma after it can be in type arguments."""
    depth = 0
    for m in ANGLE.findall(text):
        depth = depth + 1 if m == "<" else max(depth - 1, 0) if m == ">" else depth
    return depth > 0


def after_types(s, k, end):
    """The offset after the type arguments that open with the `<` at k, or None when it is a comparison. The language
    has the same rule: the character after the `>` decides."""
    if not re.search(r"\w\s*$", window(s, 0, k, 80)):
        return None
    depth = 0
    for j in range(k, end):
        if s[j] == "<":
            depth += 1
        elif s[j] == ">":
            depth -= 1
            if depth == 0:
                follows = s[j + 1:end].lstrip()[:1]
                return j + 1 if s[j + 1:j + 2] != "=" and follows in tuple("()[]{}:;,.?=!|&^") + ("",) else None
        elif not (s[j].isalnum() or s[j].isspace() or s[j] in "_.,?[]()"):
            return None
    return None


class Body:
    def __init__(self, src, span, own=()):
        self.src, self.s, self.span, self.why, self.own = src, src.struct, span, None, own
        self.match = self._brackets()
        self.cache, self.blocks, self.lists, self.places, self.loops, self.held, self.words = {}, {}, {}, {}, {}, {}, None
        try:
            if DIRECTIVE.search(self.s, span[0], span[1]):
                raise Unreadable("The method has a part that only some builds have (`#if`).")
            if re.search(r"\bgoto\b", self.s[span[0]:span[1]]):
                raise Unreadable("The method has a `goto`.")
            at = self._skip(span[0])
            if self.s[at] == "{" and self._in_lambda(span[0]):
                raise Unreadable("The code is in a lambda, and the method does not show when it runs.")
            if self.s[at] == "{":
                self.root = self._statement(at)
            else:
                self.root = _Node("simple", at + 2 * self.s.startswith("=>", at), span[1])
        except (Unreadable, IndexError, RecursionError) as e:
            self.why = str(e) if isinstance(e, Unreadable) and str(e) else "The scanner cannot read all the statements of the method."

    # ---------------------------------------------------------------------------------- reading the statements

    def _in_lambda(self, start):
        """Whether the first block after a signature is the block of a lambda: it is in an argument
        (`: base(delegate { … })`), or after the `=>` of the member (`where T : class => Run(() => { … })`)."""
        at = start
        while at >= 0:  # back to the end of the member before this one; the name of a `#region` is not code
            at = max(self.s.rfind(c, 0, at) for c in ";{}")
            line = self.s.rfind("\n", 0, max(at, 0)) + 1
            if not self.s[line:at + 1].lstrip().startswith("#"):
                break
            at = line
        head = re.sub(r"(?m)^[ \t]*#.*$", "", self.s[at + 1:start])
        level = 0
        for m in re.finditer(r"=>|[()\[\]]", head):
            if m[0] == "=>" and level == 0:
                return True
            level = max(0, level + {"(": 1, "[": 1, ")": -1, "]": -1}.get(m[0], 0))
        return level > 0

    def _brackets(self):
        """The offset of the bracket that closes each bracket of the body."""
        pairs, stack = {}, []
        for k in range(self.span[0], min(self.span[1] + 1, len(self.s))):
            c = self.s[k]
            if c in "([{":
                stack.append(k)
            elif c in ")]}" and stack:
                pairs[stack.pop()] = k
        return pairs

    def _close(self, at):
        if at not in self.match:
            raise Unreadable()
        return self.match[at]

    def _skip(self, k):
        while True:
            while self.s[k].isspace():
                k += 1
            if self.s[k] != "#":
                return k
            while self.s[k] != "\n":
                k += 1

    def _head(self, k):
        """The offsets of the `(` at or after k and of its `)`."""
        k = self._skip(k)
        if self.s[k] != "(":
            raise Unreadable()
        return k, self._close(k)

    def _block(self, brace):
        out, k, end = [], brace + 1, self._close(brace)
        while (k := self._skip(k)) < end:
            out.append(self._statement(k))
            k = out[-1].end
        return out

    def _statement(self, k):
        s = self.s
        if s[k] == "{":
            return _Node("block", k, self._close(k) + 1, parts=self._block(k))
        if s[k] == ";":
            return _Node("simple", k, k + 1)
        m = WORD.match(s, k)
        word = m[0] if m else ""
        after = self._skip(m.end()) if m else k
        if word == "await":
            inner = WORD.match(s, after)
            if inner and inner[0] in ("foreach", "using") and s[self._skip(inner.end())] == "(":
                node = self._statement(after)
                node.at = k
                return node
        if word == "if":
            return self._if(k)
        if word in ("while", "for", "foreach") or word in WITH_HEAD and s[after] == "(":
            head = self._head(after)
            body = self._statement(self._skip(head[1] + 1))
            return _Node(word if word not in WITH_HEAD else "with", k, body.end, head=head, parts=[body])
        if word == "do":
            body = self._statement(after)
            at = self._skip(body.end)
            if not re.match(r"while\b", s[at:at + 6]):
                raise Unreadable()
            head = self._head(at + 5)
            return _Node("do", k, self._skip(head[1] + 1) + 1, head=head, parts=[body])
        if word == "switch" and s[after] == "(":
            return self._switch(k, after)
        if word == "try":
            return self._try(k, after)
        if word in BEFORE_BLOCK and s[after] == "{":
            body = self._statement(after)
            return _Node("with", k, body.end, parts=[body])
        if word in LEAVES or word == "yield" and re.match(r"break\b", s[after:after + 6]):
            return _Node("leave", k, self._simple_end(k), word="return" if word == "yield" else word)
        if word == "yield" and re.match(r"return\b", s[after:after + 7]):
            return _Node("simple", k, self._simple_end(k))
        if word and s[after] == ":" and s[after + 1] != ":":
            return self._statement(self._skip(after + 1))
        return self._local_function(k) or self._simple(k)

    def _simple_end(self, k):
        """The offset after the `;` of a statement."""
        while self.s[k] != ";":
            if self.s[k] in ")]}":
                raise Unreadable()
            k = self._close(k) + 1 if self.s[k] in "([{" else k + 1
        return k + 1

    def _simple(self, k):
        node = _Node("simple", k, self._simple_end(k))
        if STATEMENT_WORD.search(self.s, k, node.end) and STATEMENT_WORD.search(self._outer(k, node.end)):
            raise Unreadable()
        return node

    def _local_function(self, k):
        s, at = self.s, k
        while s[at] not in "(;={}":
            at += 1
        if s[at] != "(" or not LOCAL_FUNCTION.fullmatch(" ".join(s[k:at].split())):
            return None
        after = self._skip(self._close(at) + 1)
        while re.match(r"where\b", s[after:after + 6]):
            while s[after] not in "{=;":
                after += 1
        if s[after] == "{":
            return _Node("local function", k, self._close(after) + 1)
        return _Node("local function", k, self._simple_end(after)) if s.startswith("=>", after) else None

    def _if(self, k):
        branches, at = [], k
        while True:
            head = self._head(at + 2)
            body = self._statement(self._skip(head[1] + 1))
            branches.append((at, head, body))
            after = self._skip(body.end)
            if not re.match(r"else\b", self.s[after:after + 5]):
                return _Node("if", k, body.end, parts=branches)
            at = self._skip(after + 4)
            if not re.match(r"if\b", self.s[at:at + 3]):
                body = self._statement(at)
                return _Node("if", k, body.end, parts=branches + [(at, None, body)])

    def _switch(self, k, after):
        head = self._head(after)
        brace = self._skip(head[1] + 1)
        if self.s[brace] != "{":
            raise Unreadable()
        end, at, sections = self._close(brace), self._skip(brace + 1), []
        while at < end:
            labels, marks, first = [], [], at
            while m := re.compile(r"(?:case\b|default\b)").match(self.s, at):
                stop = m.end()
                while self.s[stop] != ":" or self.s[stop + 1] == ":" or self.s[stop - 1] == ":":
                    stop = self._close(stop) + 1 if self.s[stop] in "([{" else stop + 1
                    if stop >= end:
                        raise Unreadable()
                labels.append(None if m[0] == "default" else squash(self.src.code[m.end():stop]))
                marks.append((at, stop + 1))
                at = self._skip(stop + 1)
            if not labels:
                raise Unreadable()
            items = []
            while at < end and not re.match(r"(?:case|default)\b", self.s[at:at + 8]):
                items.append(self._statement(at))
                at = self._skip(items[-1].end)
            sections.append(_Node("section", first, at, labels=labels, marks=marks, parts=items))
        return _Node("switch", k, end + 1, head=head, parts=sections)

    def _try(self, k, after):
        body, catches, last = self._statement(after), [], None
        at = self._skip(body.end)
        while re.match(r"catch\b", self.s[at:at + 6]):
            start = at
            at = self._skip(at + 5)
            while self.s[at] != "{":
                at = self._skip(self._close(at) + 1 if self.s[at] == "(" else at + 1)
            catches.append((start, self._statement(at)))
            at = self._skip(catches[-1][1].end)
        if re.match(r"finally\b", self.s[at:at + 8]):
            last = self._statement(self._skip(at + 7))
        end = (last or (catches[-1][1] if catches else body)).end
        return _Node("try", k, end, body=body, catches=catches, last=last)

    def after(self, at):
        """The first offset from `at` that is not white space and not a line such as `#region`."""
        try:
            return min(self._skip(at), self.span[1])
        except IndexError:
            return self.span[1]

    def end(self, at):
        """The offset after the statement at an offset, or None when it has no known form."""
        try:
            return self._statement(at).end
        except (Unreadable, IndexError, RecursionError):
            return None

    def labels(self, at):
        """Each label of the `switch` at an offset: (offset, offset after its `:`, value or None for `default`), or None."""
        try:
            node = self._statement(at)
        except (Unreadable, IndexError, RecursionError):
            return None
        return [(*mark, x) for part in node.parts for mark, x in zip(part.marks, part.labels)] if node.kind == "switch" else None

    # ---------------------------------------------------------------------------------------- can it leave?

    def _outer(self, start, end):
        """The text of a statement without the bodies of its lambdas; in a `switch` expression `=>` becomes `->`."""
        out, k, switches = [], start, []
        while k < end:
            c = self.s[k]
            if c == "{" and k in self.match:
                before = "".join(out).rstrip()
                if before.endswith("=>") or re.search(r"\bdelegate\s*(?:\([^()]*\))?$", before):
                    out.append("{}")
                    k = self.match[k] + 1
                    continue
                if re.search(r"\bswitch$", before):
                    switches.append((k, self.match[k]))
            if c == "=" and self.s.startswith("=>", k) and switches and any(a < k < b for a, b in switches) and not self._deeper(switches[-1][0], k):
                out.append("->")
                k += 2
                continue
            out.append(c)
            k += 1
        return "".join(out)

    def _deeper(self, brace, k):
        """Whether k is in brackets below the ones that open at brace."""
        at = brace + 1
        while at < k:
            if self.s[at] in "([{" and at in self.match:
                if self.match[at] > k:
                    return True
                at = self.match[at]
            at += 1
        return False

    def _thrown(self, node):
        """How many `throw` expressions, or calls of a `Throw`, a simple statement has. One in a lambda counts: the
        method that gets the lambda can run it."""
        return self._throws(node.at, node.end)

    def _throws(self, start, end):
        return len(THROWS.findall(self.s, start, end))

    def _in_head(self, node):
        """The offset of the first head of a statement that can leave, or None."""
        heads = [head for _, head, _ in node.parts if head] if node.kind == "if" else [node.head] if node.head else []
        return next((head[0] + 1 for head in heads if self._throws(head[0] + 1, head[1])), None)

    def _exits(self, node, loop, section, covered):
        """The offsets where a statement can leave the list that it is in. `loop` and `section`: a `continue` or a
        `break` in it belongs to a loop or a `switch` around that list."""
        key = (node.at, node.kind, loop, section)
        if key not in self.cache:
            self.cache[key] = list(self._find_exits(node, loop, section))
        return [x for x in self.cache[key] if x not in covered]

    def _find_exits(self, node, loop, section):
        inside = lambda x, lo=loop, se=section: self._exits(x, lo, se, ())
        kind = node.kind
        if (head := self._in_head(node)) is not None:
            yield head
        if kind == "leave":
            if not (node.word == "continue" and not loop or node.word == "break" and not section):
                yield node.at
        elif kind == "simple":
            if self._thrown(node):
                yield node.at
        elif kind == "if":
            for _, _, body in node.parts:
                yield from inside(body)
        elif kind == "switch":
            for x in node.parts:
                for y in x.parts:
                    yield from inside(y, loop, False)
        elif kind == "try":
            yield from inside(node.body)
            for _, body in node.catches:
                # a `throw` in a catch block follows an exception that another call throws
                yield from (at for at in inside(body) if not re.match(r"throw\b", self.s[at:at + 6]))
            if node.last:
                yield from inside(node.last)
        elif kind in ("for", "foreach", "while", "do"):
            yield from inside(node.parts[0], False, False)
        elif kind in ("block", "with"):
            for x in node.parts:
                yield from inside(x)

    def _last(self, node):
        """The `return`, `throw`, … that always ends a statement when nothing before it can leave, or None."""
        if node.kind == "leave":
            return node
        if node.kind in ("block", "with") and node.parts:
            if not any(self._exits(x, True, True, ()) for x in node.parts[:-1]):
                return self._last(node.parts[-1])
        return None

    def _type(self, leave):
        m = re.compile(r"throw\s+new\s+([\w.]+)\s*(?:<[^;(){}]*>)?\s*[({]").match(self.s, leave.at)
        return m[1].split(".")[-1] if m else None

    # --------------------------------------------------------------------------------------------- the path

    def _condition(self, head):
        return squash(self.src.code[head[0] + 1:head[1]])

    def _gap(self, at, why):
        return at, {"line": self.src.line(at), "gap": why}

    def _before(self, node, covered):
        """The conditions that hold after a statement that is before the wanted one: (offset, item)."""
        exits = self._exits(node, True, True, covered)
        if not exits:
            return []
        gap = [self._gap(node.at, f"The code at line {self.src.line(exits[0])} can leave before this statement.")]
        if node.kind == "simple":
            m = OR_THROW.fullmatch(self._blank(node.at, node.end - 1))
            if not m or self._thrown(node) > 1:
                return gap
            code = self.src.code
            name, value = m["name"], squash(code[node.at + m.start("value"):node.at + m.end("value")])
            return [(node.at, {"line": self.src.line(node.at), "exit": "throw", "text": f"{value if name == '_' else name} == null",
                               "throws": m["type"].split(".")[-1]})]
        if node.kind != "if" or self._in_head(node) is not None:
            return gap
        out, branches = [], list(node.parts)
        while branches and self._exits(branches[0][2], True, True, covered):
            at, head, body = branches.pop(0)
            last = self._last(body)
            if last is None or head is None:
                return gap
            thrown = self._type(last) if last.word == "throw" else None
            out.append((at, {"line": self.src.line(at), "exit": "throw" if thrown else "leave", "text": self._condition(head), "throws": thrown}))
        rest = [b for b in branches if self._exits(b[2], True, True, covered)]
        if not rest:
            return out
        if len(node.parts) == 2 and rest == [node.parts[1]] and rest[0][1] is None and self._last(rest[0][2]):
            at, head, _ = node.parts[0]
            return [(at, {"line": self.src.line(at), "terms": [[False, self._condition(head)]]})]
        return gap

    def _blank(self, start, end):
        """The text without the contents of its brackets, with the same length except for those contents at the end."""
        out, k = [], start
        while k < end:
            if self.s[k] in "([{" and self.match.get(k, end) < end:
                stop = self.match[k]
                out.append(self.s[k] + " " * (stop - k - 1) + self.s[stop])
                k = stop + 1
            else:
                out.append(self.s[k])
                k += 1
        return "".join(out)

    def _kept(self, bracket, statement):
        """Whether a lambda is not an argument of a method that is known to run it: then the code does not show when,
        or if, it runs."""
        if bracket is None or self.s[bracket] != "(":
            return True
        before = " ".join(self.s[statement:bracket].split())
        m = re.search(r"([A-Za-z_]\w*) ?(?:<[^;(){}]*>)?$", before)
        return not m or m[1] not in RUNS_LAMBDA or m[1] in self.own or bool(re.search(r"\bnew (?:\w+ ?\. ?)*$", before[:m.start()]))

    def _expression(self, start, offset, statement, limit):
        """The conditions inside an expression before the offset, and the lambda body that holds the offset."""
        out, texts, opened, k, lambda_at = [], [[]], [], start, None
        while k < offset:
            c = self.s[k]
            if c in "([{":
                stop = self.match.get(k)
                if stop is not None and stop < offset:
                    inside = self.s[k:stop + 1]
                    texts[-1].append("(=>)" if "=>" in inside or FILTER.search("".join(texts[-1]) + c) else c + self.s[stop])
                    k = stop + 1
                    continue
                before = "".join(texts[-1]).rstrip()
                if c == "{" and (before.endswith("=>") or re.search(r"\bdelegate\s*(?:\(\))?$", before)):
                    lambda_at = k
                    break
                if c == "{" and re.search(r"\bswitch$", before):
                    out.append(self._gap(statement, "The code depends on a `switch` expression."))
                opened.append(k)
                texts.append([])
            elif c == ";" or c == "," and opened and not _angle_open(text := "".join(texts[-1])) and not QUERY.search(text):
                texts[-1] = []  # an argument before this one; any other comma can be inside the same expression
            else:
                texts[-1].append(c)
            k += 1
        for i, part in enumerate(texts):
            text = NULLABLE_TYPE.sub("", "".join(part))
            if i == 0:
                text = NULLABLE_LOCAL.sub("", text)
            m = DEPENDS.search(text)
            if m:
                out.append(self._gap(statement, f"The code depends on a condition with `{m[0]}` inside an expression."))
            if "(=>)" in text and (lambda_at is not None or "=>" in text.split("(=>)")[-1] or i < len(texts) - 1):
                out.append(self._gap(statement, LISTED))
        arrows = [i for i, p in enumerate(texts) if "=>" in "".join(p).replace("(=>)", "")]
        if lambda_at is not None and len(texts) - 1 not in arrows:  # `delegate { … }`
            arrows.append(len(texts) - 1)
        if any(self._kept(opened[i - 1] if i else None, statement) for i in arrows):
            out.append(self._gap(statement, "The code is in a lambda, and the method does not show when it runs."))
        starts = [start, *(k + 1 for k in opened)]
        for i in arrows:
            if i and (self._chosen(self._last_part(starts[i - 1], opened[i - 1]) + "(", limit) or
                      self._chosen(self.s[starts[i]:self.match.get(opened[i - 1], self.span[1])].partition("=>")[0], limit)):
                out.append(self._gap(statement, LISTED))
        if any(QUERY.search("".join(p)) and self._chosen(self.s[a:offset], limit) for a, p in zip(starts, texts)):
            out.append(self._gap(statement, LISTED))
        return out, lambda_at, bool(arrows)

    # ------------------------------------------------------------------------------------- the list of a loop

    def _last_part(self, start, end):
        """The last expression between two offsets: what is after a comma, a `=` or a `=>` at the same level."""
        k = at = start
        while k < end:
            if self.s[k] in "([{" and self.match.get(k, end) < end:
                k = self.match[k]
            elif self.s[k] in ",;" or self.s[k] == "=" and self.s[k - 1] not in "=!<>" and self.s[k + 1] != "=":
                at = k + 1 + (self.s[k + 1] == ">")
            k += 1
        return self.s[at:end]

    def _chosen(self, text, limit, depth=0):
        """Whether an expression gives a list that the method itself filtered, filled, emptied or selected before an
        offset. A list that another method, a parameter or a property gives is not one."""
        text = OR_EMPTY.sub("", text)
        if depth > 5 or FILTER.search(text):
            return True
        plain, k = "", 0
        for m in KEEPS_ITEMS.finditer(text):
            if m.start() >= k:
                plain, k, open_ = plain + text[k:m.end()], m.end(), 1
                while k < len(text) and open_:
                    open_ += (text[k] in "([{") - (text[k] in ")]}")
                    k += 1
                k -= 1
                if "SelectMany" in m[0] and re.search(r"\?(?!\s*\.)|\{", text[m.end():k]):  # it can give no item
                    return True
        plain = NULLABLE_TYPE.sub("", re.sub(r"\bnew\b[\w\s.<>,]*\[[^\]]*\]", "new", plain + text[k:]))
        if "=>" in plain or re.search(r"\?(?!\s*\.)|[\w)\]>]\s*\[|\.\.", plain):
            return True
        for m in NAME.finditer(text):
            before, after = text[:m.start()].rstrip(), text[m.end():].lstrip()[:1]
            if before.endswith(".") and not re.search(r"\bthis\s*\.$", before) or not m[2] and after == "(" or m[1] in NOT_A_TYPE:
                continue
            names = [m[1], *re.findall(r"\w+", m[2])]
            names = names[1:] if names[0] == "this" else names
            if names and self._made_here(names, limit, depth + 1):
                return True
        return False

    def _made_here(self, names, limit, depth):
        while len(names) > 1 and names[-1] in OF_A_LIST:
            names = names[:-1]
        key = (*names, limit)
        if key not in self.lists:
            self.lists[key] = True  # a list that its own value names
            self.lists[key] = self._find_made(names, limit, depth)
        return self.lists[key]

    def _find_made(self, names, limit, depth):
        changed, local, taken, values = self._places(tuple(names))
        values = [(at, text) for at, text in values if at < limit]
        if changed < limit or taken < limit or len(values) > 1 or values and local >= limit and not self._first_level(values[0][0]):
            return True
        if any(self._chosen(text, limit, depth) for _, text in values):
            return True
        # a property of an object: which object it is, is no condition of the list
        return len(names) > 1 and any(FILTER.search(text) and (re.match(r"\s*(?:new\b|\()", text) or not ONE_ITEM.search(OR_EMPTY.sub("", text)))
                                      for at, text in self._places((names[0],))[3] if at < limit)

    def _places(self, names, alias=True):
        """Where a method, for a variable or a property, for the first time: changes its items or its count, declares it,
        and takes it from a list with a filter in a pattern; and (offset, text) of each value that it gives to it."""
        key = (names, alias)
        if key in self.places:
            return self.places[key]
        if self.words is None:
            self.words = {}
            for m in WORD.finditer(self.s, *self.span):
                self.words.setdefault(m[0], []).append(m.start())
        s, never = self.s, self.span[1] + 1
        rest = re.compile(r"\s*(?:[!?]\s*)?\.\s*".join(map(re.escape, names)) + r"\b")
        changed, local, taken, values = [never], [never], [never], []
        for at in self.words.get(names[0], ()):
            m, before = rest.match(s, at), window(s, self.span[0], at, 60)
            own = re.search(r"\bthis\s*\.\s*$", before)
            if not m or not own and re.search(r"\.\s*$", before):
                continue
            before, end = before[:own.start()] if own else before, m.end()
            if CHANGE_AFTER.match(s, end) or re.search(r"\bref\s+$", before):
                changed.append(at)
            if (COUNT_AFTER.match(s, end) or re.search(r"(?:\+\+|--)\s*$", before)) and not self._first_level(at):
                changed.append(at)
            other = alias and re.match(r"\s*;", s[end:end + 20]) and re.search(r"([A-Za-z_]\w*)\s*=\s*$", before)
            if other and other[1] != names[-1]:
                changed.append(max(at, self._places((other[1],), False)[0]))
            if len(names) == 1:
                word = DECLARED_AFTER.match(s, end) and re.search(r"([\w>\]?]+\s|,)\s*$", before)
                if word and word[1].strip() not in NOT_A_TYPE:
                    local.append(at)
                start = max(s.rfind(";", self.span[0], at), self.span[0])
                if re.search(r"\bis\b[^;()=]*[\s}]$", before) and FILTER.search(s, start, at):
                    taken.append(at)
            value = VALUE_AFTER.match(s, end) or PAIR_AFTER.match(s, end)
            if value and (value.re is VALUE_AFTER or re.search(r"\((?:[^()]*[\s,])?$", s[max(s.rfind(";", self.span[0], at), self.span[0]):at])):
                k = value.end()
                while k < self.span[1] and s[k] not in ";,)]}":
                    k = self.match.get(k, k) + 1 if s[k] in "([{" else s[k] == "<" and after_types(s, k, self.span[1]) or k + 1
                text = s[value.end():k]
                if "??" not in value[0] or not OR_EMPTY.fullmatch("??" + text):
                    values.append((at, text))
        self.places[key] = min(changed), min(local), min(taken), values
        return self.places[key]

    def _first_level(self, at):
        """Whether a statement is directly in the block of the method."""
        return self.s[self.span[0]:at].rstrip()[-1:] in ("{", "}", ";") and sum(self.s[a] == "{" and a < at < b for a, b in self.match.items()) == 1

    def _all_items(self, head, parts):
        """Whether a `for` that counts to the size of a list takes each item."""
        if not re.search(r"\b(?:Count|Length)\b", head):
            return True
        first, test, step = (" ".join(x.split()) for x in parts)
        size = r"[\w.!?]+ ?\. ?(?:Count|Length) ?(?:\( ?\))?"
        i = re.escape(COUNTS.match(parts[1])["name"])
        up = re.search(rf"\b{i} = 0(?: ?,.*)?$", first) and re.fullmatch(rf"{i} ?(?:<|!=) ?{size}|{i} ?<= ?{size} ?- ?1|{i} ?< ?\w+", test) and re.fullmatch(rf"{i} ?\+\+|\+\+ ?{i}", step)
        down = re.search(rf"\b{i} = {size} ?- ?1$", first) and re.fullmatch(rf"{i} ?>= ?0|{i} ?> ?-1", test) and re.fullmatch(rf"{i} ?--|-- ?{i}", step)
        return bool(up or down)

    def _loop(self, node, limit):
        """Why a loop has a condition that the text cannot state, or None."""
        head = self.s[node.head[0] + 1:node.head[1]]
        if node.kind == "while":
            free = head.strip() == "true"
        elif node.kind == "for":
            parts = self._blank(node.head[0] + 1, node.head[1]).split(";")
            m = COUNTS.match(parts[1]) if len(parts) == 3 else None
            free = len(parts) == 3 and (not parts[1].strip() or bool(m and re.search(rf"\b{m['name']}\s*=(?![=>])", parts[0])))
            if free and m and ("?" in parts[2] or not self._all_items(head, parts) or any(self._chosen(self._last_part(node.head[0] + 1 + a, node.head[0] + 1 + b), limit)
                                                                       for a, b in ((0, len(parts[0])), (len(parts[0]) + 1 + m.end("name"), len(parts[0]) + 1 + len(parts[1]))))):
                return LOOPED
        else:
            if self._chosen(re.sub(r"^.*?\bin\b", "", head, count=1, flags=re.S), limit):
                return LOOPED
            free = True
        return None if free else "The code is in a loop that has its own condition."

    def _walk(self, node, offset, covered, out, state):
        """Goes down from a statement to the offset and collects the conditions on the way."""
        kind = node.kind
        inside = lambda x: x is not None and x.at <= offset < x.end
        head = self._in_head(node)
        if head is not None and head <= offset:
            out.append(self._gap(node.at, f"The code at line {self.src.line(head)} can leave before this statement."))
        if kind == "block":
            return self._list(node.parts, offset, covered, out, state)
        if kind == "local function":
            out.append(self._gap(node.at, "The code is in a local function."))
            return
        if node.head and node.head[0] < offset < node.head[1]:
            again = kind == "do" or kind == "for" and self._blank(node.head[0] + 1, offset).count(";") == 2
            exits = self._exits(node.parts[0], False, True, covered) if again else []
            if exits:
                out.append(self._gap(node.at, f"The code at line {self.src.line(exits[0])} can leave before this statement."))
            if again and kind == "for" and (why := self._loop(node, max(offset, state.get("limit", 0)))):
                out.append(self._gap(node.at, why))
            return self._in_expression(node.head[0] + 1, offset, node.at, covered, out, state)
        if kind == "with":
            if inside(node.parts[0]):
                self._walk(node.parts[0], offset, covered, out, state)
        elif kind in ("for", "foreach", "while", "do"):
            state["limit"] = max(node.end, state.get("limit", 0))  # what a loop changes holds the next time
            why = self._loop(node, max(offset, state["limit"]) if state["limit"] > node.end else node.at) if kind != "do" else None
            if why and inside(node.parts[0]):
                out.append(self._gap(node.at, why))
            if inside(node.parts[0]):
                state["loops"].append(node)
                state["held"].add(node.at)
                self._walk(node.parts[0], offset, covered, out, state)
        elif kind == "if":
            terms = []
            for at, head, body in node.parts:
                line = {"line": self.src.line(at)}
                if head and at <= offset <= head[1]:
                    if terms:
                        out.append((at - 1, dict(line, terms=terms)))
                    if offset > head[0]:
                        self._in_expression(head[0] + 1, offset, at, covered, out, state)
                    return
                if inside(body):
                    out.append((at - 1 if head is None else at, dict(line, terms=terms + ([[False, self._condition(head)]] if head else []))))
                    return self._walk(body, offset, covered, out, state)
                if head:
                    terms.append([True, self._condition(head)])
        elif kind == "switch":
            earlier = []
            for x in node.parts:
                if inside(x):
                    head = self._condition(node.head)
                    first = next((at for label, at in earlier if self._can_take(label, x.labels)), None)
                    if first is not None:
                        out.append(self._gap(x.at, f"The earlier `case` at line {self.src.line(first)} can take the same value."))
                    if None in x.labels:
                        out.append(self._gap(x.at, f"The code is in the `default` of `switch ({head})`."))
                    else:
                        out.append((x.at, {"line": self.src.line(x.at), "switch": head, "labels": x.labels}))
                    return self._list(x.parts, offset, covered, out, state)
                earlier += [(label, x.at) for label in x.labels if label is not None]
        elif kind == "try":
            if inside(node.body):
                first = len(out)
                state["held"].update([node.at] if node.catches else [])
                self._walk(node.body, offset, covered, out, state)
                if any(self._ends(body).get("throws") != "" for _, body in node.catches):
                    # what the block throws can stay in the method
                    for i in range(first, len(out)):
                        if out[i][1].get("exit") == "throw":
                            out[i] = (out[i][0], dict(out[i][1], exit="leave", throws=None))
                    if state.get("exit") == "throw":
                        out.append(self._gap(node.at, "A `catch` of the method can take this exception."))
                return
            for at, body in node.catches:
                if at <= offset < body.end:
                    out.append(self._gap(at, "The code is in a `catch` block."))
                    return self._walk(body, offset, covered, out, state) if inside(body) else None
            if inside(node.last):
                self._walk(node.last, offset, covered, out, state)
        else:
            self._in_expression(node.at, offset, node.at, covered, out, state)

    @staticmethod
    def _can_take(label, labels):
        """Whether an earlier label of a `switch` can take a value of the labels. Only one with a `when` can: without
        it, the compiler refuses the later label."""
        value, _, condition = label.partition(" when ")
        if not condition:
            return False
        have, wanted = CONSTANT.fullmatch(value), [CONSTANT.fullmatch(x) for x in labels if x is not None]
        return not (have and all(x and bool(x["name"]) == bool(have["name"]) and (x["name"] or x[0]) != (have["name"] or have[0]) for x in wanted))

    def _in_expression(self, start, offset, statement, covered, out, state):
        found, brace, arrow = self._expression(start, offset, statement, state.get("limit", offset))
        out.extend(found)
        if arrow or brace is not None:
            state["lambda"] = statement
        if brace is not None:
            if brace not in self.blocks:
                self.blocks[brace] = self._block(brace)
            self._list(self.blocks[brace], offset, covered, out, state)

    def _list(self, items, offset, covered, out, state):
        for x in items:
            if x.end <= offset:
                out.extend(self._before(x, covered))
            elif x.at <= offset:
                return self._walk(x, offset, covered, out, state)

    def _inner(self, node, offset):
        """The lists of statements directly in a statement."""
        if node.kind in ("block", "with", "for", "foreach", "while", "do"):
            return [node.parts]
        if node.kind == "if":
            return [[body] for _, _, body in node.parts]
        if node.kind == "switch":
            return [x.parts for x in node.parts]
        if node.kind == "try":
            return [[x] for x in [node.body, *(body for _, body in node.catches), node.last] if x]
        if node.kind == "local function":
            return []
        brace = self._expression(node.at, offset, node.at, offset)[1]
        if brace is not None and brace not in self.blocks:
            self.blocks[brace] = self._block(brace)
        return [] if brace is None else [self.blocks[brace]]

    def _always(self, node, offset):
        """Whether the code at the offset runs each time that its statement runs to its end."""
        if node.kind in ("block", "with"):
            return any(x.at <= offset < x.end and self._always(x, offset) for x in node.parts)
        if node.kind != "simple":
            return False
        found, brace, arrow = self._expression(node.at, offset, node.at, offset)
        return not found and brace is None and not arrow

    def settled(self, first, then):
        """When the code at `first` always runs before the code at `then`: the end of the statement that holds
        `then`, in the list that holds both. Otherwise None."""
        if self.why:
            return None
        items = [self.root]
        try:
            while items:
                a, b = (next((x for x in items if x.at <= at < x.end), None) for at in (first, then))
                if a is None or b is None:
                    return None
                if a is not b:
                    return b.end if a.at < b.at and self._always(a, first) else None
                items = next((x for x in self._inner(a, then) if x and x[0].at <= min(first, then) and max(first, then) < x[-1].end), None)
        except (Unreadable, IndexError):
            pass
        return None

    def path(self, offset, covered=(), start=None, exit=None):
        if self.why:
            return [{"line": self.src.line(offset), "gap": self.why}]
        out, state = [], {"exit": exit, "loops": [], "held": set()}
        self.loops[offset], self.held[offset] = state["loops"], state["held"]
        try:
            self._walk(self.root, offset, covered, out, state)
        except (Unreadable, IndexError):
            return [{"line": self.src.line(offset), "gap": "The scanner cannot read all the statements of the method."}]
        if exit and "lambda" in state:
            out.append(self._gap(state["lambda"], "The code leaves a lambda, and not the method."))
        items = [x for at, x in out if start is None or at >= start]
        return next(([x] for x in items if x.get("gap")), items)

    def stops(self, offset):
        """Whether a loop around an offset, whose path was read, can end before its last item while the method goes on."""
        caught = re.compile(r"\bcatch\b").search(self.s, *self.span)
        return any(caught or not re.compile(r"throw\b").match(self.s, x) for node in self.loops.get(offset, ()) for x in self._exits(node.parts[0], False, True, ()))

    def inner(self, offset):
        """The lambda or the local function around an offset: (its name in a sentence, its end, its `{`), or None. A `return` there
        leaves only that code."""
        for brace in sorted((k for k, end in self.match.items() if self.s[k] == "{" and self.span[0] < k <= offset < end), reverse=True):
            before = self.s[max(self.s.rfind(c, 0, brace) for c in ";{}") + 1:brace].rstrip()
            if before.endswith("=>") or re.search(r"\bdelegate\s*(?:\([^()]*\))?$", before):
                return "lambda", self.match[brace], brace
            head = " ".join(before.split("(", 1)[0].split())
            if "(" in before and head.split(" ")[0] not in NO_TYPE - {"static"} and LOCAL_FUNCTION.fullmatch(head):
                return "local function", self.match[brace], brace
        return None

    def ending(self, brace):
        """How the block at a brace ends: {"throws": None} when it does not leave, "" for `throw;`, the type of
        `throw new X(…);`; and `unclear` when it can leave in another way."""
        if self.why:
            return {"throws": None, "unclear": True}
        try:
            return self._ends(self._statement(brace))
        except (Unreadable, IndexError):
            return {"throws": None, "unclear": True}

    def leaves(self, at):
        """The `return` or `throw` at the end of the statement at an offset, as (word, offset, offset after its `;`), or
        None when the method can go on after the statement."""
        try:
            node = self._statement(at)
        except (Unreadable, IndexError, RecursionError):
            return None
        while node.kind in ("block", "with") and node.parts:
            node = node.parts[-1]
        return (node.word, node.at, node.end) if node.kind == "leave" and node.word in ("return", "throw") else None

    def repeats(self, offset):
        """The heads of the loops around an offset, the outer one first."""
        if self.why:
            return []
        if offset not in self.loops:
            self.path(offset)
        out = []
        for x in self.loops[offset]:
            head = squash(self.src.code[x.head[0]:x.head[1] + 1])
            out.append(f"do … while {head}" if x.kind == "do" else f"{x.kind} {head}")
        return out

    def _ends(self, block):
        if not self._exits(block, True, True, ()):
            return {"throws": None}
        last = self._last(block)
        thrown = self._type(last) if last is not None and last.word == "throw" else None
        if thrown is None and not (last is not None and re.compile(r"throw\s*;").match(self.s, last.at)):
            return {"throws": None, "unclear": True}
        return {"throws": thrown or ""}
