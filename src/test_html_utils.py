import os
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from unittest import mock

from html_utils import block_to_html_node, generate_page, markdown_to_html_node


class TestHtmlUtils(unittest.TestCase):
    def test_paragraphs(self):
        md = """
        This is **bolded** paragraph
        text in a p
        tag here

        This is another paragraph with _italic_ text and `code` here

        """

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><p>This is <b>bolded</b> paragraph text in a p tag here</p><p>This is another paragraph with <i>italic</i> text and <code>code</code> here</p></div>",
        )

    def test_headings(self):
        md = "# Title with **bold**\n\n### Third level"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><h1>Title with <b>bold</b></h1><h3>Third level</h3></div>",
        )

    def test_blockquote(self):
        md = '> "I am in fact a Hobbit"\n>\n> -- _J.R.R._ Tolkien'
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            '<div><blockquote>"I am in fact a Hobbit" -- <i>J.R.R.</i> Tolkien</blockquote></div>',
        )

    def test_lists(self):
        md = "- one\n- **two**\n\n1. first\n2. second"
        html = markdown_to_html_node(md).to_html()
        self.assertEqual(
            html,
            "<div><ul><li>one</li><li><b>two</b></li></ul><ol><li>first</li><li>second</li></ol></div>",
        )

    def test_codeblock(self):
        md = """
```
This is text that _should_ remain
the **same** even with inline stuff
```
"""

        node = markdown_to_html_node(md)
        html = node.to_html()
        self.assertEqual(
            html,
            "<div><pre><code>This is text that _should_ remain\nthe **same** even with inline stuff\n</code></pre></div>",
        )
    def test_all_heading_levels(self):
        for level in range(1, 7):
            block = "#" * level + " Title"
            self.assertEqual(
                block_to_html_node(block).to_html(), f"<h{level}>Title</h{level}>"
            )

    def test_paragraph_with_link_and_image(self):
        md = "See [docs](https://x.com) and ![logo](/logo.png)"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            '<div><p>See <a href="https://x.com">docs</a> and '
            '<img src="/logo.png" alt="logo"></img></p></div>',
        )

    def test_ordered_list_item_containing_period_space(self):
        md = "1. first. with a sentence\n2. second"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><ol><li>first. with a sentence</li><li>second</li></ol></div>",
        )

    def test_quote_inline_formatting(self):
        self.assertEqual(
            block_to_html_node("> **bold** quote").to_html(),
            "<blockquote><b>bold</b> quote</blockquote>",
        )

    def test_paragraph_starting_and_ending_with_inline_code(self):
        self.assertEqual(
            markdown_to_html_node("`foo` and `bar`").to_html(),
            "<div><p><code>foo</code> and <code>bar</code></p></div>",
        )

    def test_mixed_document(self):
        md = "# Title\n\nIntro paragraph\n\n> quoted\n\n- a\n- b\n\n```\nx = 1\n```"
        self.assertEqual(
            markdown_to_html_node(md).to_html(),
            "<div><h1>Title</h1><p>Intro paragraph</p>"
            "<blockquote>quoted</blockquote><ul><li>a</li><li>b</li></ul>"
            "<pre><code>x = 1\n</code></pre></div>",
        )


class TestGeneratePage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.content = os.path.join(self.tmp.name, "index.md")
        self.template = os.path.join(self.tmp.name, "template.html")
        self.dest = os.path.join(self.tmp.name, "index.html")
        with open(self.template, "w") as f:
            f.write("<title>{{ Title }}</title><body>{{ Content }}</body>")

    def generate(self):
        with redirect_stdout(StringIO()):
            generate_page(self.content, self.template, self.dest)

    def test_generates_page_with_title_and_content(self):
        with open(self.content, "w") as f:
            f.write("# My Page\n\nHello **world**")
        self.generate()
        with open(self.dest) as f:
            html = f.read()
        self.assertEqual(
            html,
            "<title>My Page</title><body><div><h1>My Page</h1>"
            "<p>Hello <b>world</b></p></div></body>",
        )

    def test_closes_all_files(self):
        with open(self.content, "w") as f:
            f.write("# Title")
        opened = []
        real_open = open

        def tracking_open(*args, **kwargs):
            handle = real_open(*args, **kwargs)
            opened.append(handle)
            return handle

        with mock.patch("builtins.open", tracking_open):
            self.generate()
        self.assertEqual(len(opened), 3)
        self.assertTrue(all(handle.closed for handle in opened))

    def test_raises_without_title(self):
        with open(self.content, "w") as f:
            f.write("No heading here")
        with self.assertRaises(ValueError):
            self.generate()
        self.assertFalse(os.path.exists(self.dest))


if __name__ == "__main__":
    unittest.main()
