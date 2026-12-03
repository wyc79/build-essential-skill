import os
import tempfile


def make_tree(spec):
    """Create a temp folder from {relative path: size in bytes}; return its path."""
    root = tempfile.mkdtemp(prefix="inv-test-")
    for rel, size in spec.items():
        full = os.path.join(root, rel)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(b"x" * size)
    return root
