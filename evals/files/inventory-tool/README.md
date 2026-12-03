# inventory-tool

Scan a folder and report what is in it: the largest files, totals per top-level folder, and
CSV/JSON exports.

```sh
PYTHONPATH=src python3 -m inventory.cli scan .
PYTHONPATH=src python3 -m inventory.cli report . --top 5
PYTHONPATH=src python3 -m inventory.cli export . --format csv --out files.csv
```

Tests (standard library only):

```sh
python3 -m unittest discover -s tests -t .
```
