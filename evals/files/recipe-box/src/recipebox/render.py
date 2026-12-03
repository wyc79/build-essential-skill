"""Text output for the CLI."""


def fmt_qty(qty):
    return str(int(qty)) if qty == int(qty) else f"{qty:g}"


def _line(item):
    unit = f" {item['unit']}" if item["unit"] else ""
    return f"{fmt_qty(item['qty'])}{unit} {item['name']}"


def render_recipe(recipe):
    lines = [f"{recipe['title']} (serves {recipe['servings']})"]
    lines += [f"- {_line(item)}" for item in recipe["items"]]
    return "\n".join(lines)


def render_shopping(items):
    return "\n".join(f"[ ] {_line(item)}" for item in items)
