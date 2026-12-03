import unittest

from recipebox.units import same_dimension, to_base


class UnitsTest(unittest.TestCase):
    def test_to_base(self):
        self.assertEqual(to_base(2, "kg"), (2000.0, "g"))
        self.assertEqual(to_base(1, "CUP"), (240.0, "ml"))

    def test_same_dimension(self):
        self.assertTrue(same_dimension("tsp", "l"))
        self.assertFalse(same_dimension("g", "ml"))
