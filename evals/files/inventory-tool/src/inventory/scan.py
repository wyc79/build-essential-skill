import os

from .util import to_posix

SKIP_DIRS = {".git", "node_modules", ".venv", "__pycache__", ".inventory"}


def scan(root):
    """Return [(relative posix path, size in bytes)] for every file under root, sorted by path."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            full = os.path.join(dirpath, name)
            rel = os.path.relpath(full, root)
            out.append((to_posix(rel), os.path.getsize(full)))
    return sorted(out)
