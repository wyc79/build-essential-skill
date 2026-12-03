import argparse
from pathlib import Path

from .parse import parse_recipe
from .render import render_recipe, render_shopping
from .scale import scale
from .shopping import shopping_list


def load(path):
    return parse_recipe(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="recipebox")
    sub = ap.add_subparsers(dest="cmd", required=True)
    show = sub.add_parser("show", help="print a recipe, optionally scaled")
    show.add_argument("file")
    show.add_argument("--serves", type=int)
    shop = sub.add_parser("shop", help="one shopping list for several recipes")
    shop.add_argument("files", nargs="+")
    args = ap.parse_args(argv)

    if args.cmd == "show":
        recipe = load(args.file)
        print(render_recipe(scale(recipe, args.serves) if args.serves else recipe))
    else:
        print(render_shopping(shopping_list([load(f) for f in args.files])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
