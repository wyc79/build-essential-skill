import unittest

from inventory.report import folder_totals, render

from .helpers import make_tree


class ReportTest(unittest.TestCase):
    def test_folder_totals(self):
        root = make_tree({"src/a.py": 3, "src/b.py": 4, "README.md": 2})
        self.assertEqual(folder_totals(root), {".": 2, "src": 7})

    def test_render_lists_files_and_folders(self):
        root = make_tree({"data/big.bin": 1536, "small.txt": 10})
        text = render(root, n=5)
        self.assertIn("data/big.bin  1.5 KB", text)
        self.assertIn("small.txt  10.0 B", text)
        self.assertIn("data/  1.5 KB", text)
