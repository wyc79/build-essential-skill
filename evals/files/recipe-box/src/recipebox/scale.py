"""Scale a recipe to a different number of servings."""


def scale(recipe, servings):
    if servings <= 0:
        raise ValueError("servings must be positive")
    factor = servings / recipe["servings"]
    items = [dict(item, qty=round(item["qty"] * factor, 2)) for item in recipe["items"]]
    return dict(recipe, servings=servings, items=items)
