#!/usr/bin/env python3
"""Check that folder catalogues (one AGENTS.md per code folder) are true.

Fails (exit 1) when:
  - a code folder has no catalogue at or above it (below the repo root);
  - a file is not named, as a backticked path relative to the catalogue, in its nearest catalogue;
  - a backticked path in a catalogue does not exist;
  - a backticked path or link in the root AGENTS.md does not exist, even one named to say it is
    gone (build output, git-ignored files and paths outside the repository are skipped);
  - a catalogue lacks front matter `name`, `description` and `depends`, or is over --max-lines;
  - a catalogue is not linked from the root AGENTS.md;
  - a CLAUDE.md with an `@AGENTS.md` line is missing beside the root AGENTS.md or a catalogue.

A catalogue whose front matter says `scope: shallow` names only its direct children (files,
and sub-folders written with a trailing slash), for folders of fixtures or assets.
Files come from `git ls-files` when the root is a git repository, otherwise from a walk.

Usage: python3 check_catalogues.py [--root .] [--max-lines 60] [--no-claude-md]
                                   [--ignore-dir NAME ...] [--ignore-file GLOB ...]
"""
import argparse
import fnmatch
import os
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath

CODE_EXT = {
    ".py", ".pyi", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".vue", ".svelte",
    ".go", ".rs", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".m", ".mm", ".cs", ".java",
    ".kt", ".kts", ".swift", ".rb", ".php", ".lua", ".gd", ".gdshader", ".shader", ".hlsl",
    ".glsl", ".sh", ".ps1", ".zig", ".dart", ".scala", ".ex", ".exs", ".erl", ".hs", ".ml", ".jl", ".r",
}
PATH_EXT = CODE_EXT | {
    ".md", ".txt", ".json", ".jsonl", ".toml", ".yaml", ".yml", ".ini", ".cfg", ".lock", ".csv", ".tsv",
    ".html", ".css", ".scss", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".tex", ".bib",
    ".cls", ".sty", ".xml", ".sql", ".proto", ".cmake", ".mk", ".gradle", ".sln", ".csproj", ".asmdef",
    ".unity", ".prefab", ".asset", ".tscn", ".tres", ".godot", ".wav", ".ogg", ".mp3", ".ttf", ".env",
}
IGNORE_DIRS = {
    ".git", ".hg", ".svn", "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
    "out", "target", "coverage", "vendor", "third_party", "external", "ThirdParty", "addons", "Plugins",
    ".godot", "Library", "Temp",
    "Logs", "obj", "bin", "UserSettings", ".idea", ".vscode", ".claude", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", ".next", ".turbo", ".gradle",
}
IGNORE_FILES = ["AGENTS.md", "CLAUDE.md", "*.meta", "*.uid", "*.import", "*.pyc", ".DS_Store", ".gitkeep"]
BACKTICK = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s#]+)\)")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def list_files(root, ignore_dirs):
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True, check=True).stdout.decode("utf-8", "replace")
        files = [PurePosixPath(p) for p in out.split("\0") if p]
        files = [p for p in files if (root / p).is_file()]  # skip deleted-but-staged and submodules
    except (OSError, subprocess.CalledProcessError):
        files = []
        for dirpath, dirnames, filenames in os.walk(root):
            dirnames[:] = [d for d in dirnames if d not in ignore_dirs]
            rel = Path(dirpath).relative_to(root)
            files += [PurePosixPath(rel.as_posix()) / f for f in filenames]
    return sorted(p for p in files if not any(part in ignore_dirs for part in p.parts[:-1]))


def front_matter(text):
    m = FRONT.match(text.replace("\r\n", "\n"))
    if not m:
        return None
    fields = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t")):
            k, v = line.split(":", 1)
            fields[k.strip()] = v.strip()
    return fields


def is_import(path):
    """A CLAUDE.md with an `@AGENTS.md` line: Claude Code then loads the AGENTS.md beside it."""
    if not path.is_file():
        return False
    lines = [l.strip() for l in path.read_text(encoding="utf-8", errors="replace").splitlines()]
    return "@AGENTS.md" in lines or "@./AGENTS.md" in lines


def looks_like_path(token):
    """A backticked token that names a file or folder, not a command, package, symbol or URL."""
    if re.search(r"[\s*?<>(){}\[\]=,|;$!#\"':]", token) or token.startswith(("@", "-", "http")):
        return False
    return "/" in token or PurePosixPath(token).suffix.lower() in PATH_EXT


def git_ignored(root, rel):
    try:
        return subprocess.run(["git", "check-ignore", "-q", "--no-index", rel], cwd=root,
                              capture_output=True, check=False).returncode == 0
    except OSError:
        return False


def root_dead_paths(root, text, files, ignore_dirs):
    """Backticked paths and link targets in the root AGENTS.md that do not exist in the repository."""
    known = {str(f) for f in files} | {str(d) for f in files for d in f.parents if str(d) != "."}
    dead = []
    for tok in sorted(set(BACKTICK.findall(text)) | set(LINK.findall(text))):
        if not looks_like_path(tok) or tok.startswith(("~", "/", "\\")):
            continue  # a command, symbol or URL, or a path outside the repository
        t = (tok[2:] if tok.startswith("./") else tok).rstrip("/")
        parts = PurePosixPath(t).parts
        if not parts or any(part in ignore_dirs for part in parts):
            continue  # build output and caches need not exist in a fresh clone
        if not (tok.endswith("/") or PurePosixPath(t).suffix.lower() in PATH_EXT or (root / parts[0]).exists()):
            continue  # `owner/repo` and the like: no extension, no trailing slash, nothing of that name here
        if (root / t).exists() or any(k == t or k.endswith("/" + t) for k in known) or git_ignored(root, t):
            continue
        dead.append(tok)
    return dead


def check(root, max_lines=60, claude_md=True, ignore_dirs=IGNORE_DIRS, ignore_files=IGNORE_FILES):
    """Return (problems, catalogue count, file count)."""
    root = Path(root).resolve()
    problems = []
    files = [f for f in list_files(root, ignore_dirs)
             if not any(fnmatch.fnmatch(f.name, g) for g in ignore_files)]
    cat_dirs = sorted({PurePosixPath(p.parent) for p in list_files(root, ignore_dirs)
                       if p.name == "AGENTS.md" and str(p.parent) != "."})
    root_agents = root / "AGENTS.md"
    root_text = root_agents.read_text(encoding="utf-8", errors="replace") if root_agents.is_file() else ""
    if not root_agents.is_file():
        problems.append("AGENTS.md: missing at the repository root")
    elif claude_md and not is_import(root / "CLAUDE.md"):
        problems.append("CLAUDE.md: missing at the root, or has no `@AGENTS.md` line")
    for tok in root_dead_paths(root, root_text, list_files(root, ignore_dirs), ignore_dirs):
        problems.append(f"AGENTS.md: names `{tok}`, which does not exist")

    shallow = set()
    for d in cat_dirs:
        rel = f"{d}/AGENTS.md"
        text = (root / rel).read_text(encoding="utf-8", errors="replace")
        fm = front_matter(text)
        if fm is None:
            problems.append(f"{rel}: no front matter (--- name / description / depends ---)")
        else:
            for key in ("name", "description", "depends"):
                if not fm.get(key):
                    problems.append(f"{rel}: front matter has no `{key}`")
            if fm.get("scope") == "shallow":
                shallow.add(d)
        n = len(text.rstrip().splitlines())
        if n > max_lines:
            problems.append(f"{rel}: {n} lines, over {max_lines}; split it into sub-folder catalogues")
        if f"({rel})" not in root_text and f"({d}/)" not in root_text and f"`{rel}`" not in root_text:
            problems.append(f"{rel}: not linked from the root AGENTS.md index")
        if claude_md and not is_import(root / d / "CLAUDE.md"):
            problems.append(f"{d}/CLAUDE.md: missing, or has no `@AGENTS.md` line")
        tokens = set(BACKTICK.findall(text))
        all_under = [str(f) for f in files if str(f).startswith(f"{d}/")] + \
                    [str(p) for p in {f.parent for f in files if str(f).startswith(f"{d}/")}]
        for tok in sorted(t for t in tokens if looks_like_path(t)):
            t = tok.rstrip("/")
            if not ((root / d / t).exists() or (root / t).exists() or any(u.endswith("/" + t) for u in all_under)):
                problems.append(f"{rel}: names `{tok}`, which does not exist")

    def owner(f):
        for d in sorted(cat_dirs, key=lambda c: -len(c.parts)):
            if f.parts[:len(d.parts)] == d.parts:
                return d
        return None

    named_cache, uncatalogued = {}, {}
    for f in files:
        d = owner(f)
        if d is None:
            if f.suffix in CODE_EXT and len(f.parts) > 1:
                uncatalogued.setdefault(str(f.parent), []).append(f.name)
            continue
        if d not in named_cache:
            named_cache[d] = set(BACKTICK.findall((root / d / "AGENTS.md").read_text(encoding="utf-8", errors="replace")))
        rel = PurePosixPath(*f.parts[len(d.parts):])
        if d in shallow:
            want = [str(rel)] if len(rel.parts) == 1 else [rel.parts[0] + "/", rel.parts[0]]
        else:
            want = [str(rel)]
        if not any(w in named_cache[d] for w in want):
            problems.append(f"{f}: not named in {d}/AGENTS.md (expected `{want[0]}`)")
    for folder, names in sorted(uncatalogued.items()):
        problems.append(f"{folder}/: {len(names)} code file(s) and no catalogue at or above it "
                        f"(add {folder}/AGENTS.md, or one in a parent folder)")
    seen = set()
    problems = [p for p in problems if not (p in seen or seen.add(p))]
    return problems, len(cat_dirs), len(files)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default=".")
    ap.add_argument("--max-lines", type=int, default=60)
    ap.add_argument("--no-claude-md", action="store_true", help="do not require CLAUDE.md beside each AGENTS.md")
    ap.add_argument("--ignore-dir", nargs="*", default=[], help="extra folder names to skip")
    ap.add_argument("--ignore-file", nargs="*", default=[], help="extra file globs to skip")
    a = ap.parse_args(argv)
    problems, n_cat, n_files = check(a.root, a.max_lines, not a.no_claude_md,
                                     IGNORE_DIRS | set(a.ignore_dir), IGNORE_FILES + a.ignore_file)
    for p in problems:
        print(p)
    if problems:
        print(f"\n{len(problems)} catalogue problem(s). Fix the catalogue in the same commit as the file change.")
        return 1
    print(f"catalogues ok: {n_cat} catalogues, {n_files} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
