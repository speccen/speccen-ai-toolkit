"""Tests for the reader of Markdown pages (skills/arch/markdown_page.py): the copies of the start page use it.

Run: python -I -m unittest discover -s tests/arch-ontology
"""

import importlib.util
import pathlib
import time
import unittest

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("markdown_page_t", HERE.parents[1] / "skills" / "arch" / "markdown_page.py")
MD = importlib.util.module_from_spec(spec)
spec.loader.exec_module(MD)


def body(text, link=lambda url: url):
    return MD.render(text, link)[1].replace("\n", "")


class MarkdownTests(unittest.TestCase):
    def check(self, *cases):
        for text, want in cases:
            with self.subTest(text):
                self.assertEqual(body(text), want)

    def test_front_matter_and_title(self):
        title, out = MD.render('---\ntype: "Summary"\n---\n\n# The `Shop` & more\n\nText\n', lambda u: u)
        self.assertEqual(title, "The Shop & more")
        self.assertEqual(out.replace("\n", ""), '<h1 id="the-shop--more">The <code>Shop</code> &amp; more</h1><p>Text</p>')
        self.assertEqual(MD.render("---\nnot closed", lambda u: u)[1].strip(), "<hr>\n<p>not closed</p>")

    def test_headings_have_the_anchor_of_a_git_website(self):
        self.check(("## Needs attention\n## Needs attention", '<h2 id="needs-attention">Needs attention</h2><h2 id="needs-attention-1">Needs attention</h2>'),
                   ("### A_b: c-d (e) ###", '<h3 id="a_b-c-d-e">A_b: c-d (e)</h3>'), ("#no heading", "<p>#no heading</p>"),
                   ('#### <a id="d=X-1"></a>X-1 — One', '<h4 id="x-1--one"><a id="d=X-1"></a>X-1 — One</h4>'))

    def test_text_that_looks_like_html_is_text(self):
        self.check(("a <b>x</b> <script>alert(1)</script>", "<p>a &lt;b&gt;x&lt;/b&gt; &lt;script&gt;alert(1)&lt;/script&gt;</p>"),
                   ('<a id="x" onclick="y"></a>', "<p>&lt;a id=&quot;x&quot; onclick=&quot;y&quot;&gt;&lt;/a&gt;</p>"),
                   ("List&lt;int&gt; and `List&lt;int>`", "<p>List&lt;int&gt; and <code>List&amp;lt;int&gt;</code></p>"),
                   ("one\n<!-- a note\nof the writer -->\n\ntwo", "<p>one</p><p>two</p>"))

    def test_inline(self):
        self.check(("**bold *and* italic** _i_ snake_case_name 2 * 3 * 4", "<p><strong>bold <em>and</em> italic</strong> <em>i</em> snake_case_name 2 * 3 * 4</p>"),
                   ("`a **b** <c>` ``x ` y``", "<p><code>a **b** &lt;c&gt;</code> <code>x ` y</code></p>"), (r"\*no\* \[x\](y)", "<p>*no* [x](y)</p>"),
                   ("**not closed", "<p>**not closed</p>"))

    def test_links(self):
        self.check(("[a `b`](x.md#c)", '<p><a href="x.md#c">a <code>b</code></a></p>'), ("[a](x_(y).md \"title\")", '<p><a href="x_(y).md">a</a></p>'),
                   ("[a](<b c.md>)", '<p><a href="b c.md">a</a></p>'))
        self.assertEqual(body("[**a**](javascript:alert(1)) b", lambda u: None), "<p><strong>a</strong> b</p>")
        self.assertEqual(body('[a](x"y)'), '<p><a href="x&quot;y">a</a></p>')

    def test_lists(self):
        self.check(("- a\n  more\n- b\n  - c\n    1. d\n- e", "<ul><li>a more</li><li>b<ul><li>c<ol><li>d</li></ol></li></ul></li><li>e</li></ul>"),
                   ("3. a\n4. b", '<ol start="3"><li>a</li><li>b</li></ol>'), ("text\n- a\n\n- b\n\nafter", "<p>text</p><ul><li>a</li><li>b</li></ul><p>after</p>"),
                   ("- a\n\n  ```\n  - x\n  ```\n- b", "<ul><li>a<pre><code>- x</code></pre></li><li>b</li></ul>"), ("- a\n\n  second", "<ul><li>a<p>second</p></li></ul>"))

    def test_tables(self):
        self.check(("| A | B |\n|---|--:|\n| `x \\| y` | 1 |\n| z |\n\nafter",
                    '<div class="scroll"><table><thead><tr><th>A</th><th class="r">B</th></tr></thead><tbody><tr><td><code>x | y</code></td><td class="r">1</td></tr>'
                    '<tr><td>z</td><td class="r"></td></tr></tbody></table></div><p>after</p>'), ("a | b\nc", "<p>a | b c</p>"))

    def test_fenced_blocks(self):
        self.assertEqual(MD.render("```cs\nif (a < b)\n\n  # x\n```\nafter", lambda u: u)[1], "<pre><code>if (a &lt; b)\n\n  # x</code></pre>\n<p>after</p>\n")
        self.check(("````\n```\n````", "<pre><code>```</code></pre>"), ("~~~\nnot closed", "<pre><code>not closed</code></pre>"))

    def test_a_rule_and_line_ends(self):
        self.check(("a\r\n\r\n---\r\n\r\nb", "<p>a</p><hr><p>b</p>"))

    def test_a_strange_page_is_not_slow(self):
        # a team can have any page: a pattern with backtracking would stop the build for minutes
        start = time.time()
        for text in ("[" * 20000, "*a " * 20000, "`" * 20001 + "a", "**" * 20000, "<!--" * 20000, "- " * 400 + "x", "|" * 20000, "[a](" * 10000, "_a" * 20000):
            MD.render(text, lambda u: u)
        self.assertLess(time.time() - start, 20)


if __name__ == "__main__":
    unittest.main()
