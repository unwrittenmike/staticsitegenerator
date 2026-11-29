import unittest

from leafnode import LeafNode
from parentnode import ParentNode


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
        self.assertEqual(
            parent_node.to_html(), "<div><span><b>grandchild</b></span></div>"
        )

    def test_to_html_with_props(self):
        parent = ParentNode("div", [LeafNode("span", "child")], {"class": "box"})
        self.assertEqual(
            parent.to_html(), '<div class="box"><span>child</span></div>'
        )

    def test_to_html_multiple_children(self):
        parent = ParentNode(
            "p",
            [
                LeafNode("b", "Bold"),
                LeafNode(None, " normal "),
                LeafNode("i", "italic"),
            ],
        )
        self.assertEqual(parent.to_html(), "<p><b>Bold</b> normal <i>italic</i></p>")

    def test_to_html_none_children(self):
        with self.assertRaises(ValueError):
            ParentNode("div", None).to_html()

    def test_child_error_propagates(self):
        parent = ParentNode("div", [LeafNode("p", None)])
        with self.assertRaises(ValueError):
            parent.to_html()


if __name__ == "__main__":
    unittest.main()
