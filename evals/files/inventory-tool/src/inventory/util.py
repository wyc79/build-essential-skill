import os
import tempfile


def to_posix(path):
    """Return path with forward slashes and no doubled separators."""
    p = str(path).replace("\\", "/")
    while "//" in p:
        p = p.replace("//", "/")
    return p


def write_atomic(path, text):
    """Write text to path through a temp file in the same folder; never leaves a partial file."""
    folder = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=folder, prefix=".tmp-")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.remove(tmp)
        raise


def format_size(n):
    """Human-readable size: whole bytes below 1 KB, one decimal above."""
    units = ["B", "KB", "MB", "GB"]
    size = float(n)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
