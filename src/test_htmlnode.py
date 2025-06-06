import unittest

from htmlnode import HtmlNode


class TestHtmlNode(unittest.TestCase):
    def test_eq(self):
        node = HtmlNode("This is an HTML node", "p")
        node2 = HtmlNode("This is an HTML node", "p")
        self.assertEqual(node, node2)

    def test_url_none(self):
        node = HtmlNode("This is an HTML node", "p")
        node2 = HtmlNode("This is an HTML node", "p", "https://www.boot.dev")
        self.assertNotEqual(node, node2)

    def test_repr(self):
        node = HtmlNode("This is an HTML node", "p", "https://www.boot.dev")
        expected_repr = "HtmlNode(This is an HTML node p https://www.boot.dev)"
        self.assertEqual(repr(node), expected_repr)
   
    def test_props_to_html(self):
        node = HtmlNode("This is an HTML node", "p", props={"class": "text", "id": "main"})
        expected_props_html = 'class="text" id="main"'
        self.assertEqual(node.props_to_html(), expected_props_html)

if __name__ == "__main__":
    unittest.main()