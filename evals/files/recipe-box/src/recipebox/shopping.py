"""Merge the ingredients of several recipes into one shopping list."""
from .quantity import normalise


def shopping_list(recipes):
    totals = {}
    for recipe in recipes:
        for item in recipe["items"]:
            qty, unit = normalise(item["qty"], item["unit"]) if item["unit"] else (item["qty"], None)
            key = (item["name"], unit)
            totals[key] = totals.get(key, 0) + qty
    ordered = sorted(totals.items(), key=lambda kv: (kv[0][0], kv[0][1] or ""))
    return [{"name": name, "unit": unit, "qty": round(qty, 2)} for (name, unit), qty in ordered]
