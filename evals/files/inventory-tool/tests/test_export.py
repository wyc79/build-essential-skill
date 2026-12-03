import json
import os
import tempfile
import unittest

from inventory.export import export_csv, export_json

FILES = [("data/big.bin", 1536), ("small.txt", 10)]


class ExportTest(unittest.TestCase):
    def test_csv(self):
        out = os.path.join(tempfile.mkdtemp(), "f.csv")
        export_csv(FILES, out)
        with open(out, encoding="utf-8") as f:
            self.assertEqual(f.read(), "path,bytes,size\ndata/big.bin,1536,1.5 KB\nsmall.txt,10,10 B\n")

    def test_json(self):
        out = os.path.join(tempfile.mkdtemp(), "f.json")
        export_json(FILES, out)
        with open(out, encoding="utf-8") as f:
            rows = json.load(f)
        self.assertEqual(rows[1], {"path": "small.txt", "bytes": 10, "size": "10 B"})
