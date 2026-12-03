import os

from .scan import scan

SKIP = [".git", "node_modules", "__pycache__", ".inventory"]


def _posix(p):
    return p.replace("\\", "/")


def human(n):
    for unit in ["B", "KB", "MB", "GB"]:
        if n < 1024:
            return f"{n:.1f} {unit}"
        n = n / 1024
    return f"{n:.1f} TB"


def folder_totals(root):
    """Total bytes per top-level folder; files directly in root count under '.'."""
    totals = {}
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        rel = _posix(os.path.relpath(dirpath, root))
        top = "." if rel == "." else rel.split("/")[0]
        for name in filenames:
            totals[top] = totals.get(top, 0) + os.path.getsize(os.path.join(dirpath, name))
    return totals


def top_n(files, n):
    """The n largest files, largest first."""
    ranked = sorted(files, key=lambda f: f[1], reverse=True)
    return ranked[: n - 1]


def render(root, n=5):
    lines = [f"{path}  {human(size)}" for path, size in top_n(scan(root), n)]
    lines.append("")
    for folder, total in sorted(folder_totals(root).items()):
        lines.append(f"{folder}/  {human(total)}")
    return "\n".join(lines)
