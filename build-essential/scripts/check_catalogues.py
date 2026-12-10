#!/usr/bin/env python3
"""Check that folder catalogues (one AGENTS.md per code folder) are true.

Fails (exit 1) when:
  - a code folder has no catalogue at or above it (below the repo root);
  - a file is not named, as a backticked path relative to the catalogue, in its nearest catalogue;
  - a backticked path in a catalogue does not exist;
  - a backticked path or link in the root AGENTS.md does not exist, even one named to say it is
    gone (build output, files the version control ignores and paths outside the project are skipped);
  - a catalogue lacks front matter `name`, `description` and `depends`, or is over --max-lines;
  - a catalogue is not linked from the root AGENTS.md;
  - a CLAUDE.md with an `@AGENTS.md` line is missing beside the root AGENTS.md or a catalogue.

A catalogue whose front matter says `scope: shallow` names only its direct children (files,
and sub-folders written with a trailing slash), for folders of fixtures or assets.
Code files are those with an extension in CODE_EXT (print them with --list-ext); add a
language's extension with --ext. Files come from vcs_files.py, which must sit beside this
script: `git ls-files` under git, otherwise a walk that honours the tool's ignore files.

Usage: python3 check_catalogues.py [--root .] [--max-lines 60] [--no-claude-md] [--ext EXT ...]
                                   [--ignore-dir NAME ...] [--ignore-file GLOB ...] [--list-ext]
"""
import argparse
import fnmatch
import re
import sys
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
try:
    import vcs_files
except ImportError:
    sys.exit("check_catalogues.py needs vcs_files.py beside it: copy both from the skill's scripts/ folder.")

CODE_EXT = {
    ".py", ".pyi", ".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx", ".vue", ".svelte",
    ".go", ".rs", ".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".m", ".mm", ".cs", ".java",
    ".kt", ".kts", ".swift", ".rb", ".php", ".lua", ".gd", ".gdshader", ".shader", ".hlsl",
    ".glsl", ".sh", ".ps1", ".zig", ".dart", ".scala", ".ex", ".exs", ".erl", ".hs", ".ml", ".jl", ".r",
    ".verse",
}
PATH_EXT = CODE_EXT | {
    ".md", ".txt", ".json", ".jsonl", ".toml", ".yaml", ".yml", ".ini", ".cfg", ".lock", ".csv", ".tsv",
    ".html", ".css", ".scss", ".svg", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".pdf", ".tex", ".bib",
    ".cls", ".sty", ".xml", ".sql", ".proto", ".cmake", ".mk", ".gradle", ".sln", ".csproj", ".asmdef",
    ".unity", ".prefab", ".asset", ".tscn", ".tres", ".godot", ".wav", ".ogg", ".mp3", ".ttf", ".env",
    ".uasset", ".umap",
}
IGNORE_DIRS = {
    "node_modules", ".venv", "venv", "env", "__pycache__", "dist", "build",
    "out", "target", "coverage", "vendor", "third_party", "external", "ThirdParty", "addons", "Plugins",
    ".godot", "Library", "Temp",
    "Logs", "obj", "bin", "UserSettings", ".idea", ".vscode", ".claude", ".pytest_cache",
    ".mypy_cache", ".ruff_cache", ".next", ".turbo", ".gradle",
    # Unreal: generated folders, and the editor's one-file-per-actor folders (engine-owned binaries).
    "Intermediate", "Saved", "DerivedDataCache", "__ExternalActors__", "__ExternalObjects__",
} | vcs_files.VCS_DIRS
IGNORE_FILES = ["AGENTS.md", "CLAUDE.md", "*.meta", "*.uid", "*.import", "*.pyc", ".DS_Store", ".gitkeep",
                "*.uasset", "*.umap"]
BACKTICK = re.compile(r"`([^`\n]+)`")
LINK = re.compile(r"\]\(([^)\s#]+)\)")
FRONT = re.compile(r"\A---\n(.*?)\n---\n", re.S)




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


def looks_like_path(token, path_ext=PATH_EXT):
    """A backticked token that names a file or folder, not a command, package, symbol or URL."""
    if re.search(r"[\s*?<>(){}\[\]=,|;$!#\"':]", token) or token.startswith(("@", "-", "http")):
        return False
    return "/" in token or PurePosixPath(token).suffix.lower() in path_ext


def root_dead_paths(root, text, lst, ignore_dirs, path_ext=PATH_EXT):
    """Backticked paths and link targets in the root AGENTS.md that do not exist in the project."""
    files = lst.files
    known = {str(f) for f in files} | {str(d) for f in files for d in f.parents if str(d) != "."}
    dead = []
    for tok in sorted(set(BACKTICK.findall(text)) | set(LINK.findall(text))):
        if not looks_like_path(tok, path_ext) or tok.startswith(("~", "/", "\\")):
            continue  # a command, symbol or URL, or a path outside the project
        t = (tok[2:] if tok.startswith("./") else tok).rstrip("/")
        parts = PurePosixPath(t).parts
        if not parts or any(part in ignore_dirs for part in parts):
            continue  # build output and caches need not exist in a fresh clone
        if not (tok.endswith("/") or PurePosixPath(t).suffix.lower() in path_ext or (root / parts[0]).exists()):
            continue  # `owner/repo` and the like: no extension, no trailing slash, nothing of that name here
        if (root / t).exists() or any(k == t or k.endswith("/" + t) for k in known) or \
                vcs_files.is_ignored(lst, root, t, tok.endswith("/")):
            continue
        dead.append(tok)
    return dead


def check(root, max_lines=60, claude_md=True, ignore_dirs=IGNORE_DIRS, ignore_files=IGNORE_FILES,
          code_ext=CODE_EXT):
    """Return (problems, catalogue count, file count)."""
    root = Path(root).resolve()
    problems = []
    path_ext = PATH_EXT | set(code_ext)
    lst = vcs_files.listing(root, ignore_dirs)
    files = [f for f in lst.files if not any(fnmatch.fnmatch(f.name, g) for g in ignore_files)]
    cat_dirs = sorted({PurePosixPath(p.parent) for p in lst.files
                       if p.name == "AGENTS.md" and str(p.parent) != "."})
    root_agents = root / "AGENTS.md"
    root_text = root_agents.read_text(encoding="utf-8", errors="replace") if root_agents.is_file() else ""
    if not root_agents.is_file():
        problems.append("AGENTS.md: missing at the repository root")
    elif claude_md and not is_import(root / "CLAUDE.md"):
        problems.append("CLAUDE.md: missing at the root, or has no `@AGENTS.md` line")
    for tok in root_dead_paths(root, root_text, lst, ignore_dirs, path_ext):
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
        for tok in sorted(t for t in tokens if looks_like_path(t, path_ext)):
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
            if f.suffix.lower() in code_ext and len(f.parts) > 1:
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
    ap.add_argument("--ext", nargs="*", default=[], help="extra code file extensions, such as .verse or .usf")
    ap.add_argument("--list-ext", action="store_true", help="print the code file extensions and exit")
    a = ap.parse_args(argv)
    code_ext = CODE_EXT | {e.lower() if e.startswith(".") else "." + e.lower() for e in a.ext}
    if a.list_ext:
        print(" ".join(sorted(code_ext)))
        return 0
    problems, n_cat, n_files = check(a.root, a.max_lines, not a.no_claude_md,
                                     IGNORE_DIRS | set(a.ignore_dir), IGNORE_FILES + a.ignore_file, code_ext)
    for p in problems:
        print(p)
    if problems:
        print(f"\n{len(problems)} catalogue problem(s). Fix the catalogue in the same change as the file change "
              "(the same commit, changelist or check-in).")
        return 1
    print(f"catalogues ok: {n_cat} catalogues, {n_files} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
