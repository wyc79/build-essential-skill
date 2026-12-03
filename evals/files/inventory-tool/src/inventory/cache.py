import json
import os

from .util import write_atomic


def journal_path(root):
    """The size cache: replaced on every scan."""
    return os.path.join(root, ".inventory", "cache.json")


def save_cache(root, files):
    path = journal_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    write_atomic(path, json.dumps(dict(files), sort_keys=True))


def load_cache(root):
    path = journal_path(root)
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)
