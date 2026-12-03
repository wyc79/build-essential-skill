import unittest

from inventory.scan import scan

from .helpers import make_tree


class ScanTest(unittest.TestCase):
    def test_skips_tool_folders(self):
        root = make_tree({"src/a.py": 3, "README.md": 2, ".venv/lib.py": 9, "node_modules/x.js": 9})
        self.assertEqual(scan(root), [("README.md", 2), ("src/a.py", 3)])
