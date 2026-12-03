"""Every unit recipebox knows, and how to convert it to its base unit (g or ml)."""

# unit -> (dimension, factor to the base unit)
UNITS = {
    "g": ("mass", 1.0),
    "kg": ("mass", 1000.0),
    "ml": ("volume", 1.0),
    "l": ("volume", 1000.0),
    "tsp": ("volume", 5.0),
    "tbsp": ("volume", 15.0),
    "cup": ("volume", 240.0),
}
BASE = {"mass": "g", "volume": "ml"}


def is_unit(word):
    return word.lower() in UNITS


def to_base(qty, unit):
    """(quantity, base unit) for a known unit, case-insensitive."""
    dimension, factor = UNITS[unit.lower()]
    return qty * factor, BASE[dimension]


def same_dimension(a, b):
    return UNITS[a.lower()][0] == UNITS[b.lower()][0]
