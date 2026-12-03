import json
import os


def _to_posix(path):
    return path.replace("\\", "/")


def _write(path, text):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, path)


def fmt_bytes(n):
    units = ["B", "KB", "MB", "GB"]
    size = float(n)
    for unit in units:
        if size < 1024 or unit == units[-1]:
            return f"{int(size)} {unit}" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024


def export_json(files, path):
    rows = [{"path": _to_posix(p), "bytes": b, "size": fmt_bytes(b)} for p, b in files]
    _write(path, json.dumps(rows, indent=2) + "\n")


def export_csv(files, path):
    lines = ["path,bytes,size"] + [f"{_to_posix(p)},{b},{fmt_bytes(b)}" for p, b in files]
    _write(path, "\n".join(lines) + "\n")
