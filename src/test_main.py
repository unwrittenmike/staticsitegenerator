import unittest
from unittest import mock

import main


class TestMain(unittest.TestCase):
    def test_main_copies_static_then_generates_page(self):
        calls = mock.Mock()
        with (
            mock.patch.object(main, "copy_static_files", calls.copy),
            mock.patch.object(main, "generate_page", calls.generate),
        ):
            main.main()
        self.assertEqual(
            calls.mock_calls,
            [
                mock.call.copy(),
                mock.call.generate(
                    "./content/index.md", "./template.html", "./public/index.html"
                ),
            ],
        )


if __name__ == "__main__":
    unittest.main()
