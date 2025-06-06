import unittest

from parentnode import ParentNode
from leafnode import LeafNode
from htmlnode import HtmlNode 

class TestParentNode(unittest.TestCase):

    def test_parent_to_html_no_children(self):
        parent = ParentNode("div", children=[])
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_parent_to_html_no_tag(self):
        parent = ParentNode("", children=[ParentNode("p", "Child")])
        with self.assertRaises(ValueError):
            parent.to_html()

    def test_to_html_with_children(self):
        child_node = LeafNode("span", "child")
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(), "<div><span>child</span></div>")

    def test_to_html_with_grandchildren(self):
        grandchild_node = LeafNode("b", "grandchild")
        child_node = ParentNode("span", [grandchild_node])
        parent_node = ParentNode("div", [child_node])
        self.assertEqual(parent_node.to_html(),"<div><span><b>grandchild</b></span></div>")

if __name__ == "__main__":
    unittest.main()

