import os
import tempfile
import unittest

from inventory.util import format_size, to_posix, write_atomic


class UtilTest(unittest.TestCase):
    def test_to_posix(self):
        self.assertEqual(to_posix("a\\b//c"), "a/b/c")

    def test_format_size(self):
        self.assertEqual(format_size(0), "0 B")
        self.assertEqual(format_size(1536), "1.5 KB")

    def test_write_atomic(self):
        path = os.path.join(tempfile.mkdtemp(), "out.txt")
        write_atomic(path, "hello")
        with open(path, encoding="utf-8") as f:
            self.assertEqual(f.read(), "hello")
        self.assertEqual(os.listdir(os.path.dirname(path)), ["out.txt"])
