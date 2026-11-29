import unittest

from blocktype_utils import (
    is_code,
    is_heading,
    is_ordered_list,
    is_quote,
    is_unordered_list,
)


class TestBlocktypeUtils(unittest.TestCase):
    def test_is_heading_one(self):
        text = "# heading"
        self.assertTrue(is_heading(text))

    def test_is_heading_two(self):
        text = "## heading"
        self.assertTrue(is_heading(text))

    def test_is_heading_three(self):
        text = "### heading"
        self.assertTrue(is_heading(text))

    def test_is_heading_four(self):
        text = "#### heading"
        self.assertTrue(is_heading(text))

    def test_is_heading_five(self):
        text = "##### heading"
        self.assertTrue(is_heading(text))

    def test_is_heading_six(self):
        text = "###### heading"
        self.assertTrue(is_heading(text))

    def test_is_code(self):
        text = "```\ncode\n```"
        self.assertTrue(is_code(text))

    def test_is_quote(self):
        text = "> this is\n>a qoute"
        self.assertTrue(is_quote(text))

    def test_is_unordered_list(self):
        text = "- One\n- Two\n- Three"
        self.assertTrue(is_unordered_list(text))

    def test_is_ordered_list(self):
        text = "1. One\n2. Two\n3. Three"
        self.assertTrue(is_ordered_list(text))


class TestBlocktypeUtilsNegative(unittest.TestCase):
    def test_heading_requires_space(self):
        self.assertFalse(is_heading("#heading"))

    def test_heading_max_six_levels(self):
        self.assertFalse(is_heading("####### heading"))

    def test_plain_text_is_not_heading(self):
        self.assertFalse(is_heading("heading #"))

    def test_code_requires_closing_backtick(self):
        self.assertFalse(is_code("```\ncode"))

    def test_single_backticks_are_not_code_block(self):
        self.assertFalse(is_code("`code`"))

    def test_inline_code_at_both_ends_is_not_code_block(self):
        self.assertFalse(is_code("`foo` and `bar`"))

    def test_lone_triple_backticks_are_not_code_block(self):
        self.assertFalse(is_code("```"))

    def test_code_multiline(self):
        self.assertTrue(is_code("```\nprint('hi')\n```"))

    def test_quote_with_unquoted_line(self):
        self.assertFalse(is_quote("> quoted\nnot quoted"))

    def test_unordered_list_requires_space(self):
        self.assertFalse(is_unordered_list("-One\n-Two"))

    def test_unordered_list_with_non_item_line(self):
        self.assertFalse(is_unordered_list("- One\nTwo"))

    def test_ordered_list_must_start_at_one(self):
        self.assertFalse(is_ordered_list("2. Two\n3. Three"))

    def test_ordered_list_must_increment(self):
        self.assertFalse(is_ordered_list("1. One\n3. Three"))

    def test_ordered_list_requires_space(self):
        self.assertFalse(is_ordered_list("1.One"))

    def test_ordered_list_single_item(self):
        self.assertTrue(is_ordered_list("1. Only"))

    def test_ordered_list_double_digits(self):
        text = "\n".join(f"{i}. item" for i in range(1, 12))
        self.assertTrue(is_ordered_list(text))


if __name__ == "__main__":
    unittest.main()
