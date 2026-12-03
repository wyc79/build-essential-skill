# recipebox

Scale plain-text recipes and merge several of them into one shopping list.

```sh
PYTHONPATH=src python3 -m recipebox show examples/pancakes.txt --serves 8
PYTHONPATH=src python3 -m recipebox shop examples/pancakes.txt examples/tomato-soup.txt
```

Tests (standard library only):

```sh
python3 -m unittest discover -s tests -t .
```
