"""Quantity helpers for the shopping list."""

GRAMS = {"g": 1, "kg": 1000}
MILLILITRES = {"ml": 1, "l": 1000, "tsp": 5, "tbsp": 15}


def to_grams(qty, unit):
    return qty * GRAMS[unit]


def to_millilitres(qty, unit):
    return qty * MILLILITRES[unit]


def normalise(qty, unit):
    """Convert to g or ml where possible; anything else is returned as it is."""
    if unit in GRAMS:
        return to_grams(qty, unit), "g"
    if unit in MILLILITRES:
        return to_millilitres(qty, unit), "ml"
    return qty, unit
