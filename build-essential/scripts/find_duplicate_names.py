#!/usr/bin/env python3
"""List function, method and class names defined in more than one place.

The cheap first pass of a de-duplication: same name, several definitions. It finds copies,
not drift: compare the bodies (--context) before merging, because the useful findings are
copies that behave differently. Same job under different names needs a reading review.

Legitimate repeats go in an allowlist file, one name per line, `# reason` allowed:
    load_config    # user config and project config are different files
Lifecycle and framework names (main, __init__, _ready, Awake, render, ...) are skipped.

--literals reports the other kind of copy, which names never reveal: the same list, set, unit
table or regex written out in several files. It lists pairs of files that share at least
--min-shared distinct string literals, and every long literal (--long characters or more, such
as a regex) found in more than one file. Literals that most files use (encodings, file modes,
anything in more than a fifth of the files) are dropped as noise. Read both sites before
calling a pair a duplicate.

Usage: python3 find_duplicate_names.py [paths ...] [--allow FILE] [--context N] [--include-tests]
                                       [--min 2] [--strict]
       python3 find_duplicate_names.py [paths ...] --literals [--min-shared 3] [--long 12] [--include-tests]
Exit 1 with --strict when an unallowed duplicate name exists (for CI); otherwise exit 0.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = {
    "py": [r"^\s*(?:async\s+)?def\s+(\w+)\s*\(", r"^\s*class\s+(\w+)\b"],
    "js": [r"^\s*(?:export\s+)?(?:default\s+)?(?:async\s+)?function\s*\*?\s*(\w+)\s*\(",
           r"^\s*(?:export\s+)?(?:const|let|var)\s+(\w+)\s*(?::[^=]+)?=\s*(?:async\s*)?(?:\([^)]*\)|\w+)\s*(?::[^=]+)?=>",
           r"^\s*(?:export\s+)?(?:default\s+)?(?:abstract\s+)?class\s+(\w+)\b"],
    "go": [r"^func\s+(?:\([^)]*\)\s*)?(\w+)\s*[\[(]"],
    "rs": [r"^\s*(?:pub(?:\([^)]*\))?\s+)?(?:async\s+)?(?:unsafe\s+)?fn\s+(\w+)"],
    "cs": [r"^\s*(?:(?:public|private|protected|internal|static|virtual|override|abstract|async|sealed|extern|unsafe|new)\s+)+"
           r"[\w<>\[\],.?]+\s+(\w+)\s*(?:<[^>]*>)?\s*\(",
           r"^\s*(?:(?:public|private|protected|internal|static|abstract|sealed|partial)\s+)*(?:class|struct|record)\s+(\w+)"],
    "java": [r"^\s*(?:(?:public|private|protected|static|final|abstract|synchronized|override|suspend|open|internal)\s+)+"
             r"(?:fun\s+)?[\w<>\[\],.?]*\s*(\w+)\s*\(",
             r"^\s*(?:fun)\s+(\w+)\s*\("],
    "gd": [r"^\s*(?:static\s+)?func\s+(\w+)\s*\(", r"^\s*class_name\s+(\w+)", r"^\s*class\s+(\w+)\s*:"],
    "lua": [r"^\s*(?:local\s+)?function\s+(?:[\w.]+[.:])?(\w+)\s*\("],
    "rb": [r"^\s*def\s+(?:self\.)?(\w+[?!]?)"],
    "swift": [r"^\s*(?:(?:public|private|internal|fileprivate|static|override|mutating|final)\s+)*func\s+(\w+)"],
}
EXT = {".py": "py", ".js": "js", ".mjs": "js", ".cjs": "js", ".jsx": "js", ".ts": "js", ".mts": "js",
       ".cts": "js", ".tsx": "js", ".go": "go", ".rs": "rs", ".cs": "cs", ".java": "java", ".kt": "java",
       ".gd": "gd", ".lua": "lua", ".rb": "rb", ".swift": "swift"}
SKIP_NAMES = {
    "main", "__init__", "__repr__", "__str__", "__eq__", "__hash__", "__call__", "__enter__", "__exit__",
    "__post_init__", "setUp", "tearDown", "setUpClass", "tearDownClass", "constructor", "toString", "toJSON",
    "render", "equals", "hashCode", "compareTo", "Dispose", "ToString", "Equals", "GetHashCode",
    "Awake", "Start", "Update", "FixedUpdate", "LateUpdate", "OnEnable", "OnDisable", "OnDestroy", "OnValidate",
    "_ready", "_process", "_physics_process", "_input", "_unhandled_input", "_init", "_enter_tree", "_exit_tree",
    "_draw", "_notification", "new", "default", "fmt", "from", "drop", "clone", "run", "get", "set",
    "if", "for", "while", "switch", "catch", "return",
}
SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "out", "target",
             "vendor", "third_party", "external", ".godot", "Library", "Temp", "obj", "bin", ".next", "coverage"}
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|specs)(/|$)|(^|/)test_[^/]*$|_test\.\w+$|\.(test|spec)\.\w+$", re.I)
COMPILED = {lang: [re.compile(p) for p in pats] for lang, pats in PATTERNS.items()}


def list_files(paths):
    out = []
    for base in paths:
        base = Path(base)
        if base.is_file():
            out.append(base)
            continue
        try:
            names = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                                   cwd=base, capture_output=True, check=True).stdout.decode("utf-8", "replace")
            found = [base / n for n in names.split("\0") if n]
        except (OSError, subprocess.CalledProcessError):
            found = []
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
                found += [Path(dirpath) / f for f in filenames]
        # Only folders inside the tree are skipped: the tree itself may sit under build/, out/ or Temp/.
        out += [p for p in found if not set(p.relative_to(base).parts) & SKIP_DIRS]
    return [p for p in out if p.suffix in EXT and p.is_file()]


def definitions(files, include_tests=False):
    """Map name -> [(path, line number)]."""
    found = {}
    for path in files:
        if not include_tests and TEST_PATH.search(path.as_posix()):
            continue
        pats = COMPILED[EXT[path.suffix]]
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            for pat in pats:
                m = pat.match(line)
                if m and m.group(1) not in SKIP_NAMES and not m.group(1).startswith("test"):
                    found.setdefault(m.group(1), []).append((path, i))
                    break
    return found


LITERAL = re.compile(r'"((?:[^"\\\n]|\\.){1,400})"|\'((?:[^\'\\\n]|\\.){1,400})\'')
IMPORT_LINE = re.compile(r"^\s*(import|from|export\s+\*|#\s*include|using|require|use|package|extends|preload)\b"
                         r"|\brequire\(|\bimport\(|\bpreload\(|\bload\(")
COMMENT_LINE = re.compile(r"^\s*(#|//|/\*|\*|--)")
STOP_LITERALS = {"utf-8", "utf8", "ascii", "latin-1", "rb", "wb", "ab", "r+", "w+", "strict", "replace", "ignore"}


def literals(files, include_tests=False):
    """Map literal text -> {path: first line number}, skipping imports, comments and noise."""
    found = {}
    for path in files:
        if not include_tests and TEST_PATH.search(path.as_posix()):
            continue
        try:
            lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for i, line in enumerate(lines, 1):
            if IMPORT_LINE.search(line) or COMMENT_LINE.match(line):
                continue
            for m in LITERAL.finditer(line):
                lit = m.group(1) if m.group(1) is not None else m.group(2)
                if len(lit) < 2 or not re.search(r"\w", re.sub(r"\\.", "", lit)) or lit.lower() in STOP_LITERALS:
                    continue
                found.setdefault(lit, {}).setdefault(path, i)
    return found


def shared_literals(files, include_tests=False, min_shared=3, long_len=12):
    """Return (pairs, longs). pairs: [((a, b), [literal, ...])]; longs: [(literal, {path: line})]."""
    found = literals(files, include_tests)
    n_files = len({p for sites in found.values() for p in sites}) or 1
    common = max(4, n_files // 5)
    pair_lits, longs = {}, []
    for lit, sites in found.items():
        if len(sites) < 2 or len(sites) > common:
            continue
        if len(lit) >= long_len:
            longs.append((lit, sites))
        paths = sorted(sites, key=lambda p: p.as_posix())
        for x in range(len(paths)):
            for y in range(x + 1, len(paths)):
                pair_lits.setdefault((paths[x], paths[y]), []).append(lit)
    pairs = sorted(((k, sorted(v)) for k, v in pair_lits.items() if len(v) >= min_shared),
                   key=lambda kv: (-len(kv[1]), kv[0][0].as_posix(), kv[0][1].as_posix()))
    longs.sort(key=lambda lv: (-len(lv[1]), lv[0]))
    return pairs, longs, found


def print_literals(a):
    files = list_files(a.paths)
    pairs, longs, found = shared_literals(files, a.include_tests, a.min_shared, a.long)
    for (x, y), lits in pairs:
        print(f"{len(lits)} shared literals: {x.as_posix()} <-> {y.as_posix()}")
        print("  " + ", ".join(repr(l) for l in lits[:12]) + (" ..." if len(lits) > 12 else ""))
        for path in (x, y):
            lines = sorted({found[l][path] for l in lits})
            print(f"  {path.as_posix()}:" + ",".join(str(n) for n in lines[:10]))
    for lit, sites in longs:
        print(f"long literal x{len(sites)}: {lit!r}")
        for path, line in sorted(sites.items(), key=lambda kv: kv[0].as_posix()):
            print(f"  {path.as_posix()}:{line}")
    print(f"\n{len(pairs)} file pair(s) sharing >= {a.min_shared} literals; {len(longs)} long literal(s) repeated")
    return 0


def read_allowlist(path):
    if not path:
        return {}
    allowed = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        name, _, reason = line.partition("#")
        if name.strip():
            allowed[name.strip()] = reason.strip()
    return allowed


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("paths", nargs="*", default=["."])
    ap.add_argument("--allow", help="allowlist file of legitimate repeats")
    ap.add_argument("--context", type=int, default=0, help="print N lines of each definition to compare bodies")
    ap.add_argument("--include-tests", action="store_true")
    ap.add_argument("--min", type=int, default=2, help="report names defined at least this many times")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any unallowed duplicate is found")
    ap.add_argument("--literals", action="store_true",
                    help="report files sharing string literals (lists, unit tables, regexes) instead of names")
    ap.add_argument("--min-shared", type=int, default=3, help="with --literals: shared literals for a file pair")
    ap.add_argument("--long", type=int, default=12, help="with --literals: length from which one shared literal counts")
    a = ap.parse_args(argv)
    if a.literals:
        return print_literals(a)
    allowed = read_allowlist(a.allow)
    defs = definitions(list_files(a.paths), a.include_tests)
    dups = sorted(((n, locs) for n, locs in defs.items() if len(locs) >= a.min and n not in allowed),
                  key=lambda x: (-len(x[1]), x[0]))
    for name, locs in dups:
        print(f"{name} x{len(locs)}")
        for path, line in locs:
            print(f"  {path.as_posix()}:{line}")
            if a.context:
                body = path.read_text(encoding="utf-8", errors="replace").splitlines()[line - 1: line - 1 + a.context]
                print("\n".join(f"    | {b}" for b in body))
    skipped = sorted(n for n, locs in defs.items() if len(locs) >= a.min and n in allowed)
    print(f"\n{len(dups)} duplicated name(s); {len(skipped)} allowed" + (f": {', '.join(skipped)}" if skipped else ""))
    return 1 if a.strict and dups else 0


if __name__ == "__main__":
    sys.exit(main())
