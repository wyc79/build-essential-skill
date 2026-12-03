import os


def journal_path(root):
    """The scan journal: one line appended per scan run."""
    return os.path.join(root, ".inventory", "scans.log")


def record_scan(root, count):
    path = journal_path(root)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{count}\n")


def scan_count(root):
    path = journal_path(root)
    if not os.path.exists(path):
        return 0
    with open(path, encoding="utf-8") as f:
        return sum(1 for _ in f)
