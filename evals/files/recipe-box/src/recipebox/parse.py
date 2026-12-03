"""Read a recipe file: a title line, a "serves N" line, then one ingredient per line."""
import re

from .units import is_unit

SERVES = re.compile(r"^\s*serves\s+(\d+)\s*$", re.I)


def parse_quantity(text):
    if "/" in text:
        num, den = text.split("/", 1)
        return int(num) / int(den)
    return float(text)


def parse_item(line):
    """'200 g flour' -> {'qty': 200.0, 'unit': 'g', 'name': 'flour'}; '2 eggs' has no unit."""
    words = line.split()
    if len(words) < 2:
        raise ValueError(f"cannot read ingredient: {line!r}")
    qty = parse_quantity(words[0])
    if len(words) > 2 and is_unit(words[1]):
        return {"qty": qty, "unit": words[1].lower(), "name": " ".join(words[2:])}
    return {"qty": qty, "unit": None, "name": " ".join(words[1:])}


def parse_recipe(text):
    lines = [line.strip() for line in text.splitlines()]
    lines = [line for line in lines if line and not line.startswith("#")]
    if not lines:
        raise ValueError("empty recipe")
    title, rest = lines[0], lines[1:]
    servings = 1
    if rest and SERVES.match(rest[0]):
        servings = int(SERVES.match(rest[0]).group(1))
        rest = rest[1:]
    return {"title": title, "servings": servings, "items": [parse_item(line) for line in rest]}
