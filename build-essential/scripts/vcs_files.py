#!/usr/bin/env python3
"""Find the version control a folder is under, and list the folder's files the way that tool would.

Detection looks for each tool's marker in the folder and in every folder above it, up to the
filesystem root (or --stop, or a folder named in GIT_CEILING_DIRECTORIES, which is honoured for
every tool so a test can fence the search). Nearest first. Markers, checked 2026-12-06 against
each tool's docs (references/version-control.md has the sources):
  git `.git` (a folder, or a file in linked worktrees and submodules); Mercurial `.hg`;
  Subversion `.svn`; Unity Version Control `.plastic`; Lore `.lore`; Diversion `.diversion`
  (except the one in the user's home folder, which holds settings); Jujutsu `.jj`; Sapling `.sl`
  or `.git/sl`; Fossil `.fslckout` or `_FOSSIL_` (files); Bazaar `.bzr`; Darcs `_darcs`;
  Pijul `.pijul`; Perforce: the file named by P4CONFIG, which has no default name.

Listing: `git ls-files --cached --others --exclude-standard` under git. Otherwise, or when git is
missing or lists nothing (a folder that an outer repository ignores), a walk that skips every
tool's metadata folder and honours the ignore files that follow gitignore's rules: `.gitignore`
(git, Jujutsu, Sapling, and folders under no version control), `.gitignore` then `.dvignore`
(Diversion), P4IGNORE or `.p4ignore` / `p4ignore.txt` (Perforce), and the root `.loreignore`
only, case-insensitively (Lore). Ignore files in other syntaxes (`.hgignore`, Plastic's
`ignore.conf`, Fossil's ignore-glob, `.bzrignore`, Darcs' boring file) are not read; the
listing says so.

Usage: python3 vcs_files.py [path] [--stop DIR] [--list]
Imported by check_catalogues.py and find_duplicate_names.py.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
from collections import namedtuple
from pathlib import Path, PurePosixPath

# (marker, tool, kind): kind is "dir", "file" or "any".
MARKERS = [
    (".git", "git", "any"),
    (".hg", "Mercurial", "dir"),
    (".svn", "Subversion", "dir"),
    (".plastic", "Unity Version Control", "dir"),
    (".lore", "Lore", "dir"),
    (".diversion", "Diversion", "dir"),
    (".jj", "Jujutsu", "dir"),
    (".sl", "Sapling", "dir"),
    (".fslckout", "Fossil", "file"),
    ("_FOSSIL_", "Fossil", "file"),
    (".bzr", "Bazaar", "dir"),
    ("_darcs", "Darcs", "dir"),
    (".pijul", "Pijul", "dir"),
]
# Metadata folders, skipped at any depth. `.urc` is Lore's former name, which Lore itself ignores.
VCS_DIRS = {m for m, _, kind in MARKERS if kind != "file"} | {".urc"}
VCS_FILES = {m for m, _, kind in MARKERS if kind == "file"}
# Ignore files whose rules are gitignore's, per tool, in the order they are read at one level.
GITIGNORE_LIKE = {
    "git": [".gitignore"],
    "Jujutsu": [".gitignore"],
    "Sapling": [".gitignore"],
    "Diversion": [".gitignore", ".dvignore"],
    "Perforce": [".p4ignore", "p4ignore.txt"],
    "Lore": [".loreignore"],
}
OTHER_SYNTAX = {"Mercurial": ".hgignore", "Unity Version Control": "ignore.conf",
                "Fossil": ".fossil-settings/ignore-glob", "Bazaar": ".bzrignore", "Darcs": "_darcs/prefs/boring",
                "Pijul": ".ignore", "Subversion": "the svn:ignore properties"}
CLIS = {"git": ["git"], "Mercurial": ["hg"], "Subversion": ["svn"], "Unity Version Control": ["cm"],
        "Lore": ["lore"], "Diversion": ["dv"], "Jujutsu": ["jj"], "Sapling": ["sl"], "Fossil": ["fossil"],
        "Bazaar": ["brz", "bzr"], "Darcs": ["darcs"], "Pijul": ["pijul"], "Perforce": ["p4"]}
# Install folders the tools' docs name, for CLIs that are often not on PATH.
KNOWN_DIRS = {
    "Lore": [r"C:\Program Files\Epic Games\Fortnite\FortniteGame\Binaries\Win64"],
    "Perforce": [r"C:\Program Files\Perforce"],
    "Unity Version Control": [r"C:\Program Files\PlasticSCM5\client"],
    "Diversion": [str(Path.home() / ".diversion" / "bin")],
}

Found = namedtuple("Found", "tool root marker")
Listing = namedtuple("Listing", "files how found rules")  # rules: None under git ls-files


def home_dirs():
    return {Path.home().resolve()}


def ceilings():
    return {Path(p).resolve() for p in os.environ.get("GIT_CEILING_DIRECTORIES", "").split(os.pathsep) if p}


def markers_in(d):
    found = []
    for name, tool, kind in MARKERS:
        p = d / name
        if (kind == "dir" and p.is_dir()) or (kind == "file" and p.is_file()) or (kind == "any" and p.exists()):
            if tool == "Diversion" and d in home_dirs():
                continue  # ~/.diversion holds the user's settings, not a workspace
            if tool == "git" and (p / "sl").is_dir():
                tool, name = "Sapling", ".git/sl"
            found.append(Found(tool, d, name))
    p4config = os.environ.get("P4CONFIG")
    if p4config and (d / p4config).is_file():
        found.append(Found("Perforce", d, p4config))
    return found


def find_vcs(start, stop=None):
    """Every tool whose marker is in `start` or a folder above it, nearest first."""
    d = Path(start).resolve()
    stop = Path(stop).resolve() if stop else None
    fence = ceilings()
    found = []
    while True:
        found += markers_in(d)
        if d == stop or d.parent == d or d.parent in fence:
            return found
        d = d.parent


class IgnoreRules:
    """gitignore's pattern rules (git-scm.com/docs/gitignore, checked 2026-12-06).

    `prefix` is the walked folder's path below the folder the rules are relative to, for ignore
    files that sit above the walk (Lore's root .loreignore, Perforce's in parent folders)."""

    def __init__(self, ignore_case=False, prefix=()):
        self.rules = []  # (base parts, order, negate, dir_only, regex)
        self.flags = re.I if ignore_case else 0
        self.prefix = tuple(prefix)

    def add_file(self, path, base):
        try:
            lines = Path(path).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return
        for line in lines:
            rule = self.compile(line)
            if rule:
                self.rules.append((tuple(base), len(self.rules), *rule))
        self.rules.sort(key=lambda r: (len(r[0]), r[1]))  # deeper files override, then the last match wins

    def compile(self, line):
        while line.endswith(" ") and not line.endswith(r"\ "):  # trailing spaces go unless escaped
            line = line[:-1]
        if not line or line.startswith("#"):
            return None
        negate = line.startswith("!")
        if negate:
            line = line[1:]
        dir_only = line.endswith("/")
        line = line.rstrip("/")
        if not line:
            return None
        anchored = "/" in line
        body = translate(line.lstrip("/"))
        return negate, dir_only, re.compile(body if anchored else "(?:.*/)?" + body, self.flags)

    def match(self, parts, is_dir):
        result = False
        for base, _, negate, dir_only, rx in self.rules:
            if len(parts) > len(base) and parts[:len(base)] == base and (is_dir or not dir_only):
                if rx.fullmatch("/".join(parts[len(base):])):
                    result = not negate
        return result

    def ignored(self, parts, is_dir):
        """True if the path (relative to the walked folder) or a folder between it and the walked
        folder matches: a file in an excluded folder cannot be re-included."""
        full = self.prefix + tuple(parts)
        return (any(self.match(full[:k], True) for k in range(len(self.prefix) + 1, len(full)))
                or self.match(full, is_dir))


def translate(pat):
    out, i, n = [], 0, len(pat)
    while i < n:
        if i == 0 and pat.startswith("**/"):
            out.append("(?:.*/)?")
            i += 3
        elif pat.startswith("/**/", i):
            out.append("/(?:.*/)?")
            i += 4
        elif pat.startswith("/**", i) and i + 3 == n:
            out.append("/.*")
            i += 3
        elif pat[i] == "*":
            while i < n and pat[i] == "*":
                i += 1
            out.append("[^/]*")
        elif pat[i] == "?":
            out.append("[^/]")
            i += 1
        elif pat[i] == "\\" and i + 1 < n:
            out.append(re.escape(pat[i + 1]))
            i += 2
        elif pat[i] == "[":
            j = i + 1
            if j < n and pat[j] in "!^":
                j += 1
            if j < n and pat[j] == "]":
                j += 1
            while j < n and pat[j] != "]":
                j += 1
            if j >= n:
                out.append(r"\[")
                i += 1
                continue
            body = pat[i + 1:j]
            neg = body[:1] in ("!", "^")
            body = (body[1:] if neg else body).replace("\\", "\\\\").replace("[", r"\[")
            out.append(f"[^/{body}]" if neg else f"[{body}]")
            i = j + 1
        else:
            out.append(re.escape(pat[i]))
            i += 1
    return "".join(out)


def listing_by_git(root):
    """Files git lists from `root`, or None when git is missing or fails."""
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                             cwd=root, capture_output=True, check=True).stdout.decode("utf-8", "replace")
    except (OSError, subprocess.CalledProcessError):
        return None
    files = [PurePosixPath(p) for p in out.split("\0") if p]
    return [p for p in files if (root / p).is_file()]  # skip deleted-but-staged files and submodules


def ignore_names(tool):
    if tool == "Perforce" and os.environ.get("P4IGNORE"):
        return [os.environ["P4IGNORE"]]
    return GITIGNORE_LIKE.get(tool, [])


def walk(root, skip_dirs, rules, names):
    """Walk `root`, reading the ignore files `names` in each folder it enters."""
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        rel = Path(dirpath).relative_to(root)
        parts = () if str(rel) == "." else tuple(rel.as_posix().split("/"))
        for name in names:
            if name in filenames:
                rules.add_file(Path(dirpath) / name, rules.prefix + parts)
        dirnames[:] = sorted(d for d in dirnames if d not in VCS_DIRS and d not in skip_dirs
                             and not rules.ignored(parts + (d,), True))
        files += [PurePosixPath(*parts, f) for f in filenames
                  if f not in VCS_FILES and not rules.ignored(parts + (f,), False)]
    return files


def listing(root=".", skip_dirs=(), stop=None):
    """Listing(files relative to root, how they were listed, what find_vcs found)."""
    root = Path(root).resolve()
    skip_dirs = set(skip_dirs)
    found = find_vcs(root, stop)
    nearest = [f for f in found if f.root == found[0].root] if found else []
    tools = [f.tool for f in nearest]
    files = listing_by_git(root) if "git" in tools else None
    rules = None
    if files:
        how = "git ls-files"
    elif "git" in tools or not tools:
        # git is missing or failed, or lists nothing because an outer repository ignores this folder.
        rules, names = IgnoreRules(), [".gitignore"]
        how = ("walk (git listed nothing here, or is missing" if tools else "walk (no version control found") +               "; .gitignore files in this folder honoured)"
    elif not any(t in GITIGNORE_LIKE for t in tools):
        rules, names = IgnoreRules(), []
        how = f"walk ({tools[0]}: {OTHER_SYNTAX.get(tools[0], 'its ignore rules')} not read, another syntax)"
    else:
        tool = next(t for t in tools if t in GITIGNORE_LIKE)
        vcs_root = nearest[0].root
        prefix = root.relative_to(vcs_root).parts
        rules, names = IgnoreRules(ignore_case=(tool == "Lore"), prefix=prefix), ignore_names(tool)
        if tool == "Lore":
            rules.add_file(vcs_root / ".loreignore", ())
            names = []  # only the root .loreignore counts
            how = f"walk, honouring {vcs_root / '.loreignore'} only (Lore reads no other)"
        else:
            for k in range(len(prefix)):  # ignore files in the folders between the tool's root and this one
                for name in names:
                    rules.add_file(vcs_root.joinpath(*prefix[:k]) / name, prefix[:k])
            how = f"walk, honouring {' then '.join(names)} ({tool})"
    if not files:
        files = walk(root, skip_dirs, rules, names)
    keep = [p for p in files if not set(p.parts[:-1]) & (skip_dirs | VCS_DIRS)]
    return Listing(sorted(keep), how, found, rules)


def is_ignored(lst, root, rel, is_dir=False):
    """Whether the tool behind `lst` ignores `rel`, a path relative to `root` that need not exist."""
    if lst.rules is None:
        try:
            return subprocess.run(["git", "check-ignore", "-q", "--no-index", rel], cwd=root,
                                  capture_output=True, check=False).returncode == 0
        except OSError:
            return False
    return lst.rules.ignored(PurePosixPath(rel).parts, is_dir)


def list_files(root=".", skip_dirs=(), stop=None):
    return listing(root, skip_dirs, stop).files


def cli_status(tool):
    """Where the tool's command is, and a line to say when it is not on PATH."""
    for exe in CLIS.get(tool, []):
        path = shutil.which(exe)
        if path:
            return f"`{exe}` on PATH: {path}"
    exe = CLIS.get(tool, ["?"])[0]
    there = [d for d in KNOWN_DIRS.get(tool, []) if any(Path(d, exe + ext).is_file() for ext in ("", ".exe"))]
    named = KNOWN_DIRS.get(tool, [])
    where = (f"; found in {there[0]}" if there else
             f"; not in {', '.join(named)} either" if named else "")
    return f"`{exe}` not on PATH{where}"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("path", nargs="?", default=".")
    ap.add_argument("--stop", help="search no higher than this folder")
    ap.add_argument("--list", action="store_true", help="print the files, as the catalogue check lists them")
    a = ap.parse_args(argv)
    start = Path(a.path).resolve()
    found = find_vcs(start, a.stop)
    if not found:
        print(f"{start}: no version control found here or above (searched up to {a.stop or 'the filesystem root'}).")
        print("Ask the owner before choosing one; never create a repository unasked.")
    for f in found:
        print(f"{f.tool} at {f.root} (marker {f.marker}); {cli_status(f.tool)}")
        if f.tool == "git" and (f.root / ".gitattributes").is_file():
            text = (f.root / ".gitattributes").read_text(encoding="utf-8", errors="replace")
            lfs = [l.split()[0] for l in text.splitlines() if "filter=lfs" in l and l.split()]
            if lfs:
                print(f"  git LFS patterns in .gitattributes: {', '.join(lfs)}")
    if found:
        print("A command missing from PATH proves nothing: look in the tool's install folder, then ask the owner.")
        if len({(f.tool, f.root) for f in found}) > 1:
            print("More than one tool found: ask the owner which one governs this folder.")
    if a.list:
        lst = listing(start, stop=a.stop)
        print(f"\nfiles ({lst.how}):")
        for p in lst.files:
            print(f"  {p}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
