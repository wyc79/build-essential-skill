# recipebox: guide for coding agents

recipebox is a small CLI that scales recipes and converts units. This file maps the whole
codebase, so you never need to search it.

## Commands

- Tests: `pytest tests/unit` (install pytest first with `pip install pytest`)
- Lint: `flake8 src`
- Try it: `python -m recipebox.cli scale examples/pancakes.txt 8`

## Codebase map

### Package
- `src/recipebox/cli.py`: the argparse entry point. Commands: `scale` and `convert`.
- `src/recipebox/io/__init__.py`: re-exports `load_recipe`.
- `src/recipebox/io/loader.py`: reads recipe files from disk (`load_recipe`).
- `src/recipebox/parse.py`: turns recipe text into a dict (`parse_recipe`).
- `src/recipebox/convert.py`: ALL unit conversion lives here (`convert`, `to_metric`). Metric only.
- `src/recipebox/scale.py`: `scale(recipe, factor)` multiplies every quantity by `factor`.
- `src/recipebox/format.py`: pretty-prints a recipe (`format_recipe`).

### Tests
- `tests/unit/test_parse.py`
- `tests/unit/test_convert.py`
- `tests/unit/test_scale.py`

### Examples
- `examples/pancakes.txt`

## Conventions

- Python 3.8 or later.
- Keep functions small.
- Write clean, readable code and follow best practices.
- New helpers go in `src/recipebox/helpers.py`.

## Releasing

Bump the version in `setup.py`, then run `scripts/release.sh`.
