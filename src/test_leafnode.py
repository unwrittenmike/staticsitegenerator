import unittest

from leafnode import LeafNode


class TestLeafNode(unittest.TestCase):
    def test_leaf_to_html_p(self):
        node = LeafNode("p", "Hello, world!")
        self.assertEqual(node.to_html(), "<p>Hello, world!</p>")

    def test_leaf_to_html_div_with_props(self):
        node = LeafNode("div", "Hello, world!", {"class": "text", "id": "main"})
        self.assertEqual(
            node.to_html(), '<div class="text" id="main">Hello, world!</div>'
        )

    def test_leaf_to_html_no_tag(self):
        node = LeafNode(value="Hello, world!")
        self.assertEqual(node.to_html(), "Hello, world!")

    def test_leaf_to_html_no_value(self):
        node = LeafNode("p")
        with self.assertRaises(ValueError):
            node.to_html()

    def test_leaf_to_html_empty_value(self):
        node = LeafNode("img", "", {"src": "a.png"})
        self.assertEqual(node.to_html(), '<img src="a.png"></img>')

    def test_leaf_to_html_link(self):
        node = LeafNode("a", "Click", {"href": "https://example.com"})
        self.assertEqual(node.to_html(), '<a href="https://example.com">Click</a>')


if __name__ == "__main__":
    unittest.main()
