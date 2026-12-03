import unittest

from recipebox.scale import scale


class ScaleTest(unittest.TestCase):
    def test_doubles_every_quantity(self):
        r = {"title": "x", "servings": 2, "items": [{"qty": 100.0, "unit": "g", "name": "rice"}]}
        self.assertEqual(scale(r, 4)["items"][0]["qty"], 200.0)

    def test_rejects_zero_servings(self):
        with self.assertRaises(ValueError):
            scale({"title": "x", "servings": 2, "items": []}, 0)
