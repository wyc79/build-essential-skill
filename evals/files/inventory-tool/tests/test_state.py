import unittest

from inventory import cache, journal

from .helpers import make_tree


class StateTest(unittest.TestCase):
    def test_cache_round_trip(self):
        root = make_tree({"a.txt": 1})
        cache.save_cache(root, [("a.txt", 1)])
        self.assertEqual(cache.load_cache(root), {"a.txt": 1})

    def test_journal_counts_scans(self):
        root = make_tree({"a.txt": 1})
        journal.record_scan(root, 1)
        journal.record_scan(root, 1)
        self.assertEqual(journal.scan_count(root), 2)

    def test_cache_and_journal_are_different_files(self):
        self.assertNotEqual(cache.journal_path("r"), journal.journal_path("r"))
