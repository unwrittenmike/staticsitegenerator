import os
import tempfile
import unittest
from unittest import mock

import recursive_copy
from recursive_copy import copy_src_to_public, copy_static_files


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(text)


def read(path):
    with open(path) as f:
        return f.read()


class TestRecursiveCopy(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        self.static = os.path.join(self.root, "static")
        self.public = os.path.join(self.root, "public")
        write(os.path.join(self.static, "index.css"), "body {}")
        write(os.path.join(self.static, "images", "a.png"), "png")
        write(os.path.join(self.static, "images", "nested", "b.png"), "png2")

    def test_copy_src_to_public_copies_nested_tree(self):
        os.mkdir(self.public)
        copy_src_to_public(self.static, self.public)
        self.assertEqual(read(os.path.join(self.public, "index.css")), "body {}")
        self.assertEqual(read(os.path.join(self.public, "images", "a.png")), "png")
        self.assertEqual(
            read(os.path.join(self.public, "images", "nested", "b.png")), "png2"
        )

    def test_copy_src_to_public_empty_dir(self):
        empty = os.path.join(self.root, "empty")
        os.mkdir(empty)
        os.mkdir(self.public)
        copy_src_to_public(empty, self.public)
        self.assertEqual(os.listdir(self.public), [])

    def patch_paths(self):
        return mock.patch.multiple(
            recursive_copy, public_path=self.public, static_path=self.static
        )

    def test_copy_static_files_creates_public(self):
        with self.patch_paths():
            copy_static_files()
        self.assertTrue(os.path.isfile(os.path.join(self.public, "index.css")))
        self.assertTrue(
            os.path.isfile(os.path.join(self.public, "images", "nested", "b.png"))
        )

    def test_copy_static_files_clears_existing_public(self):
        write(os.path.join(self.public, "stale.html"), "old")
        with self.patch_paths():
            copy_static_files()
        self.assertFalse(os.path.exists(os.path.join(self.public, "stale.html")))
        self.assertTrue(os.path.isfile(os.path.join(self.public, "index.css")))


if __name__ == "__main__":
    unittest.main()
