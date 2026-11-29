import unittest
from textwrap import dedent

from markdown_utils import (
    extract_markdown_images,
    extract_markdown_links,
    extract_title,
    markdown_to_blocks,
    split_nodes_delimiter,
    split_nodes_image,
    split_nodes_link,
    text_to_textnodes,
    block_to_block_type,
)
from blocktype_utils import BlockType
from textnode import TextNode, TextType


class TestMarkdownUtils(unittest.TestCase):
    def test_extract_title(self):
        markdown = dedent("""
            # title

            This is **bolded** paragraph

            This is another paragraph with _italic_ text and `code` here
            This is the same paragraph on a new line

            - This is a list
            - with items

            """)
        self.assertEqual(extract_title(markdown), "title")

    def test_extract_title_strips_whitespace(self):
        self.assertEqual(extract_title("#   Hello World   "), "Hello World")

    def test_extract_title_ignores_h2(self):
        self.assertEqual(extract_title("## Not this\n\n# This one"), "This one")

    def test_extract_title_raises_without_h1(self):
        with self.assertRaises(ValueError):
            extract_title("## Only an h2\n\nSome paragraph")

    def test_splits_bold_correctly(self):
        node = TextNode("This is a **bold** text node with 2 **bolds**", TextType.TEXT)
        split = [
            TextNode("This is a ", TextType.TEXT),
            TextNode("bold", TextType.BOLD),
            TextNode(" text node with 2 ", TextType.TEXT),
            TextNode("bolds", TextType.BOLD),
        ]
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(split, nodes)

    def test_handles_unmatched_dlimiter(self):
        node = TextNode(
            "**This is a **bold** text node with 2 **bolds**", TextType.TEXT
        )
        with self.assertRaises(ValueError):
            split_nodes_delimiter([node], "**", TextType.BOLD)

    def test_handles_delimiter_at_the_beginning(self):
        node = TextNode("**This** is a bold text node with 2 bolds", TextType.TEXT)
        split = [
            TextNode("This", TextType.BOLD),
            TextNode(" is a bold text node with 2 bolds", TextType.TEXT),
        ]
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(split, nodes)

    def test_handles_delimiter_at_the_end(self):
        node = TextNode("This is a bold text node with 2 **bolds**", TextType.TEXT)
        split = [
            TextNode("This is a bold text node with 2 ", TextType.TEXT),
            TextNode("bolds", TextType.BOLD),
        ]
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(split, nodes)

    def test_handles__bold_delimiter(self):
        node = TextNode("This is a bold text node with 2 **bolds**", TextType.TEXT)
        split = [
            TextNode("This is a bold text node with 2 ", TextType.TEXT),
            TextNode("bolds", TextType.BOLD),
        ]
        nodes = split_nodes_delimiter([node], "**", TextType.BOLD)
        self.assertEqual(split, nodes)

    def test_handles__backtick_delimiter(self):
        node = TextNode("This is a bold text node with 2 `bolds`", TextType.TEXT)
        split = [
            TextNode("This is a bold text node with 2 ", TextType.TEXT),
            TextNode("bolds", TextType.CODE),
        ]
        nodes = split_nodes_delimiter([node], "`", TextType.CODE)
        self.assertEqual(split, nodes)

    def test_extract_markdown_images(self):
        matches = extract_markdown_images(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png)"
        )
        self.assertListEqual([("image", "https://i.imgur.com/zjjcJKZ.png")], matches)

    def test_extract_markdown_links(self):
        matches = extract_markdown_links(
            "This is text with a [link](https://www.boot.dev)"
        )
        self.assertListEqual([("link", "https://www.boot.dev")], matches)

    def test_split_images(self):
        node = TextNode(
            "This is text with an ![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("This is text with an ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_one_at_the_beginning(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png) and another ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(" and another ", TextType.TEXT),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_one_at_the_end(self):
        node = TextNode(
            "Some text then ![image](https://i.imgur.com/zjjcJKZ.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("Some text then ", TextType.TEXT),
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
            ],
            new_nodes,
        )

    def test_split_images_two_images(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png)![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.TEXT,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode("image", TextType.IMAGE, "https://i.imgur.com/zjjcJKZ.png"),
                TextNode(
                    "second image", TextType.IMAGE, "https://i.imgur.com/3elNhQu.png"
                ),
            ],
            new_nodes,
        )

    def test_split_images_plain_text(self):
        node = TextNode("Plain text", TextType.TEXT)
        new_nodes = split_nodes_image([node])
        self.assertListEqual([TextNode("Plain text", TextType.TEXT)], new_nodes)

    def test_split_images_texttype_bold(self):
        node = TextNode(
            "![image](https://i.imgur.com/zjjcJKZ.png) some text ![second image](https://i.imgur.com/3elNhQu.png)",
            TextType.BOLD,
        )
        new_nodes = split_nodes_image([node])
        self.assertListEqual(
            [
                TextNode(
                    "![image](https://i.imgur.com/zjjcJKZ.png) some text ![second image](https://i.imgur.com/3elNhQu.png)",
                    TextType.BOLD,
                )
            ],
            new_nodes,
        )

    def test_text_to_textnodes(self):
        text = "This is **text** with an _italic_ word and a `code block` and an ![obi wan image](https://i.imgur.com/fJRm4Vk.jpeg) and a [link](https://boot.dev)"
        new_nodes = [
            TextNode("This is ", TextType.TEXT),
            TextNode("text", TextType.BOLD),
            TextNode(" with an ", TextType.TEXT),
            TextNode("italic", TextType.ITALIC),
            TextNode(" word and a ", TextType.TEXT),
            TextNode("code block", TextType.CODE),
            TextNode(" and an ", TextType.TEXT),
            TextNode(
                "obi wan image", TextType.IMAGE, "https://i.imgur.com/fJRm4Vk.jpeg"
            ),
            TextNode(" and a ", TextType.TEXT),
            TextNode("link", TextType.LINK, "https://boot.dev"),
        ]
        self.assertListEqual(text_to_textnodes(text), new_nodes)

    def test_markdown_to_blocks(self):
        md = """
        This is **bolded** paragraph

        This is another paragraph with _italic_ text and `code` here
        This is the same paragraph on a new line

        - This is a list
        - with items
        """

        blocks = markdown_to_blocks(dedent(md))
        self.assertEqual(
            blocks,
            [
                "This is **bolded** paragraph",
                "This is another paragraph with _italic_ text and `code` here\nThis is the same paragraph on a new line",
                "- This is a list\n- with items",
            ],
        )

    def test_split_delimiter_italic(self):
        node = TextNode("an _italic_ word", TextType.TEXT)
        self.assertListEqual(
            split_nodes_delimiter([node], "_", TextType.ITALIC),
            [
                TextNode("an ", TextType.TEXT),
                TextNode("italic", TextType.ITALIC),
                TextNode(" word", TextType.TEXT),
            ],
        )

    def test_split_delimiter_passes_through_non_text_nodes(self):
        nodes = [
            TextNode("already **bold**", TextType.BOLD),
            TextNode("plain **bold**", TextType.TEXT),
        ]
        self.assertListEqual(
            split_nodes_delimiter(nodes, "**", TextType.BOLD),
            [
                TextNode("already **bold**", TextType.BOLD),
                TextNode("plain ", TextType.TEXT),
                TextNode("bold", TextType.BOLD),
            ],
        )

    def test_split_delimiter_no_delimiter(self):
        node = TextNode("nothing here", TextType.TEXT)
        self.assertListEqual(
            split_nodes_delimiter([node], "**", TextType.BOLD), [node]
        )

    def test_extract_markdown_images_multiple(self):
        self.assertListEqual(
            extract_markdown_images("![a](1.png) text ![b](2.png)"),
            [("a", "1.png"), ("b", "2.png")],
        )

    def test_extract_markdown_images_ignores_links(self):
        self.assertListEqual(extract_markdown_images("[link](https://x.com)"), [])

    def test_extract_markdown_links_ignores_images(self):
        self.assertListEqual(
            extract_markdown_links("![image](1.png) and [link](https://x.com)"),
            [("link", "https://x.com")],
        )

    def test_extract_markdown_links_none(self):
        self.assertListEqual(extract_markdown_links("no links here"), [])

    def test_split_links(self):
        node = TextNode(
            "This is text with a link [to boot dev](https://www.boot.dev) and [to youtube](https://www.youtube.com/@bootdotdev)",
            TextType.TEXT,
        )
        self.assertListEqual(
            split_nodes_link([node]),
            [
                TextNode("This is text with a link ", TextType.TEXT),
                TextNode("to boot dev", TextType.LINK, "https://www.boot.dev"),
                TextNode(" and ", TextType.TEXT),
                TextNode(
                    "to youtube", TextType.LINK, "https://www.youtube.com/@bootdotdev"
                ),
            ],
        )

    def test_split_links_at_boundaries(self):
        node = TextNode("[a](1)[b](2)", TextType.TEXT)
        self.assertListEqual(
            split_nodes_link([node]),
            [TextNode("a", TextType.LINK, "1"), TextNode("b", TextType.LINK, "2")],
        )

    def test_split_links_leaves_images_alone(self):
        node = TextNode("![img](x.png) then [link](y)", TextType.TEXT)
        self.assertListEqual(
            split_nodes_link([node]),
            [
                TextNode("![img](x.png) then ", TextType.TEXT),
                TextNode("link", TextType.LINK, "y"),
            ],
        )

    def test_split_links_passes_through_non_text_nodes(self):
        node = TextNode("[link](y)", TextType.BOLD)
        self.assertListEqual(split_nodes_link([node]), [node])

    def test_split_links_plain_text(self):
        node = TextNode("Plain text", TextType.TEXT)
        self.assertListEqual(split_nodes_link([node]), [node])

    def test_text_to_textnodes_plain(self):
        self.assertListEqual(
            text_to_textnodes("just text"), [TextNode("just text", TextType.TEXT)]
        )

    def test_text_to_textnodes_unmatched_raises(self):
        with self.assertRaises(ValueError):
            text_to_textnodes("an **unclosed bold")

    def test_markdown_to_blocks_collapses_extra_blank_lines(self):
        md = "first\n\n\n\n   \nsecond\n\n"
        self.assertEqual(markdown_to_blocks(md), ["first", "second"])

    def test_markdown_to_blocks_empty(self):
        self.assertEqual(markdown_to_blocks("   \n\n  "), [])

    def test_block_to_block_type_heading(self):
        self.assertEqual(block_to_block_type("### Heading"), BlockType.HEADING)

    def test_block_to_block_type_code(self):
        self.assertEqual(block_to_block_type("```\ncode\n```"), BlockType.CODE)

    def test_block_to_block_type_quote(self):
        self.assertEqual(block_to_block_type("> a\n> b"), BlockType.QUOTE)

    def test_block_to_block_type_unordered_list(self):
        self.assertEqual(
            block_to_block_type("- a\n- b"), BlockType.UNORDERED_LIST
        )

    def test_block_to_block_type_ordered_list(self):
        self.assertEqual(block_to_block_type("1. a\n2. b"), BlockType.ORDERED_LIST)

    def test_block_to_block_type_paragraph(self):
        self.assertEqual(block_to_block_type("just some text"), BlockType.PARAGRAPH)

    def test_block_to_block_type_bad_ordered_list_is_paragraph(self):
        self.assertEqual(block_to_block_type("1. a\n3. b"), BlockType.PARAGRAPH)


if __name__ == "__main__":
    unittest.main()
