import unittest

from recipebox.parse import parse_item, parse_recipe


class ParseTest(unittest.TestCase):
    def test_title_servings_and_items(self):
        r = parse_recipe("Toast\nserves 2\n2 slices bread\n10 g butter\n")
        self.assertEqual(r["title"], "Toast")
        self.assertEqual(r["servings"], 2)
        self.assertEqual(r["items"][1], {"qty": 10.0, "unit": "g", "name": "butter"})

    def test_fraction_and_no_unit(self):
        self.assertEqual(parse_item("1/2 tsp salt"), {"qty": 0.5, "unit": "tsp", "name": "salt"})
        self.assertEqual(parse_item("3 eggs"), {"qty": 3.0, "unit": None, "name": "eggs"})

    def test_comments_are_skipped(self):
        r = parse_recipe("Tea\n# boil first\n250 ml water\n")
        self.assertEqual(len(r["items"]), 1)

    def test_empty_recipe_is_an_error(self):
        with self.assertRaises(ValueError):
            parse_recipe("\n# nothing\n")
