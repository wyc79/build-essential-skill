import unittest

from recipebox.shopping import shopping_list


class ShoppingTest(unittest.TestCase):
    def test_same_ingredient_is_merged_in_base_units(self):
        a = {"items": [{"qty": 1.0, "unit": "kg", "name": "flour"}]}
        b = {"items": [{"qty": 250.0, "unit": "g", "name": "flour"}, {"qty": 2.0, "unit": None, "name": "eggs"}]}
        self.assertEqual(shopping_list([a, b]), [
            {"name": "eggs", "unit": None, "qty": 2.0},
            {"name": "flour", "unit": "g", "qty": 1250.0},
        ])
