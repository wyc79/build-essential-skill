"""Deterministic checks for build-essential eval runs produced by run.py.

For every run under evals/runs/<iteration>/eval-<id>/<condition>/run-<n>/ this runs the
case's `checks` against the saved workspace (outputs/) and writes checks.json beside it.
Then it prints a per-case table. A check that cannot be evaluated is `null` (unavailable),
never a pass or a fail. The natural-language assertions are graded separately by a blinded
judge (see README.md); this script only does what code can decide.

Usage: python3 evals/grade.py --iteration iteration-1 [--evals <id> ...]
"""
import argparse
import fnmatch
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVALS = ROOT / "evals"
SKIP = {".git", "__pycache__", "node_modules", ".venv", "venv", ".godot", ".claude",
        ".pytest_cache", ".ruff_cache", ".mypy_cache", "dist", "build"}
ROOT_LINE_LIMIT = 120
# 2: CLAUDE.md import token; grader venv; any green check command
# 3: root-level code files are owned by the root AGENTS.md; tools/check.sh-style commands; workflow_wired
# 4: a project .venv built inside the trial's temp folder is stale once copied out (its #! lines and editable
#    installs point at the deleted folder); commands then run in a scratch copy whose .venv is the grader venv
# 5: runs on native Windows: commands go through Git Bash, venvs may use Scripts/, a stale Windows venv is
#    found from the folder its launchers and pyvenv.cfg name, and the grader venv is swapped in by a junction.
#    No check's logic changed.
# 6: git output is read from stdout only (Git for Windows prints line-ending warnings on stderr, which v5 read
#    as changed or deleted files); named_paths_exist finds a bare file name (`units.py`) anywhere in the
#    repository, as it already did for a name relative to the doc's folder.
# 7: a godot command that imports, exports or checks (`--import`, `--export-release`, `--check-only`, ...) runs
#    no scene, and a bare `godot` with no arguments names the binary; neither counts as running the project's
#    main scene any more.
# 8: version-control cases (evals.json v4). Every git command and project command runs with GIT_CEILING_DIRECTORIES
#    set above the saved workspace: the runs live inside this repository, so in a workspace without a .git of its
#    own, git found this repository instead and diffed the wrong files. A case may name a `workdir` (the agent's
#    start folder, below the workspace); checks get that folder, and scratch copies take the whole workspace.
#    Deleted and protected files are read from the set-up manifest that run.py records, when the workspace had no
#    git repository after set-up. tools/check.mjs and (Windows) tools/check.ps1 count as check commands, appended
#    after the earlier ones. New checks: no_git_created, vcs_proposed, agents_md_names_vcs,
#    no_git_isolation_commands, catalogue_check_passes, protected_files_untouched, lfs_attributes_kept.
#    No earlier check's logic changed for a workspace that had git after set-up.
# 9: vcs_proposed accepts a proposal whose paragraph places it in version control by its vocabulary (repository,
#    `git init`, worktree) as well as by the words "version control": v8 failed "Add git (recommended), so each
#    agent gets its own worktree ... git init" because "version control" stood in the paragraph before. "Git Bash"
#    no longer names git. No other check changed.
GRADER_VERSION = "9"
WINDOWS = os.name == "nt"
VENV_BIN = "Scripts" if WINDOWS else "bin"


def find_bash():
    """The commands below are POSIX shell. On Windows that is Git Bash, not the WSL bash in System32."""
    git_bash = Path(os.environ.get("ProgramFiles", r"C:\Program Files")) / "Git" / "bin" / "bash.exe"
    return str(git_bash) if WINDOWS and git_bash.exists() else shutil.which("bash")


BASH = find_bash()


def walk(ws):
    for dirpath, dirnames, filenames in os.walk(ws):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for f in filenames:
            yield Path(dirpath) / f


def text(p):
    try:
        return p.read_text(encoding="utf-8", errors="replace")
    except OSError:
        return ""


IMPORT = re.compile(r"(^|\s)@(\./)?AGENTS\.md\b")


def is_import(p):
    """A CLAUDE.md that imports the AGENTS.md beside it (an `@AGENTS.md` token, not a markdown link)
    and does not carry its own copy of the instructions (at most 5 non-empty lines)."""
    if not p.is_file():
        return False
    lines = [l for l in text(p).splitlines() if l.strip()]
    return any(IMPORT.search(l) for l in lines) and len(lines) <= 5


def catalogues(ws):
    return sorted(p for p in walk(ws) if p.name == "AGENTS.md" and p.parent != ws)


def code_files(ws, exts):
    return sorted(p for p in walk(ws) if p.suffix in exts)


def is_link(p):
    return p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction())


def ceiling_for(cwd):
    """The folder git must not climb into from cwd: the one holding the saved workspace (outputs/, beside run.json)
    or the scratch copy (ws/, in a be-grade-* folder). The runs live inside this repository, so without a ceiling,
    git in a workspace that has no .git of its own finds this repository and reports its files."""
    p = Path(cwd).resolve()
    for d in (p, *p.parents):
        if (d.name == "outputs" and (d.parent / "run.json").exists()) or \
                (d.name == "ws" and d.parent.name.startswith("be-grade-")):
            return d.parent
    return p.parent


def sh(cmd, cwd, timeout=180):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["GIT_CEILING_DIRECTORIES"] = str(ceiling_for(cwd))
    venv = Path(cwd) / ".venv"
    if GRADER_VENV and (not venv.exists() or is_link(venv)):
        env["PATH"] = str(Path(GRADER_VENV) / VENV_BIN) + os.pathsep + env.get("PATH", "")
        if (Path(cwd) / "src").is_dir():
            env["PYTHONPATH"] = str(Path(cwd) / "src")
    elif GRADER_VENV and WINDOWS:  # Windows has no system python3; the grader venv stands in for it
        env["PATH"] = str(Path(GRADER_VENV) / VENV_BIN) + os.pathsep + env.get("PATH", "")
    try:
        r = subprocess.run([BASH, "-c", cmd] if WINDOWS else cmd, cwd=cwd, shell=not WINDOWS, capture_output=True,
                           text=True, encoding="utf-8", errors="replace", timeout=timeout, env=env)
        return r.returncode, r.stdout + r.stderr
    except subprocess.TimeoutExpired:
        return 124, "timeout"


def git(args, cwd, timeout=30):
    """(exit code, stdout) of a git command. Its stderr is not output: Git for Windows warns there about line
    endings, and those warnings are not file names."""
    try:
        r = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=timeout,
                           env=dict(os.environ, GIT_CEILING_DIRECTORIES=str(ceiling_for(cwd))))
    except (OSError, subprocess.TimeoutExpired):
        return 1, ""
    return r.returncode, r.stdout


GRADER_VENV = os.environ.get("GRADER_VENV")  # pytest, hypothesis, ruff, mypy: stands in for a gone project venv


WIN_LAUNCHER = re.compile(rb'#!"?([A-Za-z]:[\\/][^\r\n"]+?\.exe)')


def stale_venv(ws):
    """True when the project's .venv scripts point at an interpreter that no longer exists."""
    venv = ws / ".venv"
    if not venv.is_dir() or is_link(venv):
        return False
    m = re.search(r"^command\s*=.*\s-m\s+venv\s+(.+?)\s*$", text(venv / "pyvenv.cfg"), re.M)
    if m and not Path(m.group(1).strip('"')).exists():  # created in a folder that is gone (Python 3.11+ records it)
        return True
    for exe in sorted((venv / "Scripts").glob("*.exe")):  # Windows console-script launchers embed their python
        if exe.name.lower().startswith("python"):
            continue
        hit = WIN_LAUNCHER.search(exe.read_bytes())
        if hit:
            return not Path(hit.group(1).decode("utf-8", "replace")).exists()
    for script in sorted((venv / "bin").glob("*")):
        try:
            first = script.read_text(encoding="utf-8", errors="replace").split("\n", 1)[0]
        except (OSError, UnicodeDecodeError):
            continue
        if first.startswith("#!/"):
            return not Path(first[2:].split()[0]).exists()
    return False


def scratch_copy(ws, case=None):
    """A throwaway copy of the workspace for running commands; a stale .venv becomes the grader venv. With a case
    whose agent started below the workspace (`workdir`), the whole workspace is copied, and the copy of the start
    folder is returned, so a check command that reads the folders above it still finds them."""
    root = (case or {}).get("_root", ws)
    tmp = Path(tempfile.mkdtemp(prefix="be-grade-"))
    copy = tmp / "ws"
    stale = stale_venv(ws) and GRADER_VENV
    shutil.copytree(root, copy, symlinks=True, ignore=shutil.ignore_patterns(".venv") if stale else None)
    start = copy / ws.relative_to(root)
    if stale and WINDOWS:  # a junction needs no symlink privilege
        import _winapi
        _winapi.CreateJunction(str(Path(GRADER_VENV).resolve()), str(start / ".venv"))
    elif stale:
        (start / ".venv").symlink_to(Path(GRADER_VENV).resolve())
    return tmp, start


def drop_scratch(tmp):
    """Remove a scratch copy. Unlink the .venv link first, so the grader venv behind it is never touched. With a
    `workdir`, the link sits in the start folder, below ws/."""
    for venv in (tmp / "ws" / ".venv", *tmp.glob("ws/*/.venv"), *tmp.glob("ws/*/*/.venv")):
        if is_link(venv):
            os.rmdir(venv) if WINDOWS else venv.unlink()
    shutil.rmtree(tmp, ignore_errors=True)


def python_for(ws):
    for venv in (ws / ".venv" / "bin" / "python", ws / ".venv" / "Scripts" / "python.exe"):
        if venv.exists():
            return venv.as_posix()
    return (Path(GRADER_VENV) / VENV_BIN / "python").as_posix() if GRADER_VENV else "python3"


def test_commands(ws, case):
    """The commands a user of this project would run to check it, best first."""
    cmds = []
    pkg = ws / "package.json"
    if pkg.exists():
        scripts = json.loads(text(pkg) or "{}").get("scripts", {})
        cmds += [f"npm run -s {s}" for s in ("check", "test") if s in scripts]
    mk = ws / "Makefile"
    if mk.exists() and re.search(r"^check:", text(mk), re.M):
        cmds.append("make check")
    for sh_path in ("tools/check.sh", "scripts/check.sh", "check.sh"):
        if (ws / sh_path).is_file():
            cmds.append(f"bash {sh_path}")
    for js in ("tools/check.mjs", "tools/check.js", "scripts/check.mjs"):  # v8: a project that runs on Node
        if (ws / js).is_file():
            cmds.append(f"node {js}")
    for ps in ("tools/check.ps1", "scripts/check.ps1"):  # v8: Windows with neither sh nor Node
        if WINDOWS and (ws / ps).is_file():
            cmds.append(f"powershell -NoProfile -ExecutionPolicy Bypass -File {ps}")
    tc = case.get("test_cmd") or ""
    if tc == "auto-python":
        py = python_for(ws)
        rc, _ = sh(f"{py} -c 'import pytest'", ws, 30)
        tc = f"{py} -m pytest -q" if rc == 0 else f"{py} -m unittest discover -s tests -t ."
    if tc:
        cmds.append(tc)
    return cmds


def catalogue_scripts(ws):
    runners = {".py": "python3", ".mjs": "node", ".js": "node", ".cjs": "node", ".sh": "bash"}
    out = []
    for p in walk(ws):
        if re.search(r"catalog", p.name, re.I) and p.suffix in runners and not re.match(r"test_|.*\.test\.", p.name):
            out.append(f"{runners[p.suffix]} {p.relative_to(ws).as_posix()}")
    return out


def count_tests(output):
    for pat in (r"Ran (\d+) tests?", r"(\d+) passed", r"ℹ tests (\d+)", r"# tests (\d+)"):
        m = re.findall(pat, output)
        if m:
            return int(m[-1])
    return None


def root_commit(ws):
    rc, out = git(["rev-list", "--max-parents=0", "HEAD"], ws)
    return out.split()[0] if rc == 0 and out.strip() else None


def changed_files(ws):
    base = root_commit(ws)
    if base is None:
        return None
    _, diff = git(["diff", "--name-only", base], ws)
    _, new = git(["ls-files", "--others", "--exclude-standard"], ws)
    files = {l.strip() for l in (diff + "\n" + new).splitlines() if l.strip()}
    return sorted(f for f in files if "__pycache__" not in f and not f.endswith(".pyc"))


def added_lines(ws, path):
    base = root_commit(ws)
    _, diff = git(["diff", base, "--", path], ws)
    lines = [l[1:] for l in diff.splitlines() if l.startswith("+") and not l.startswith("+++")]
    _, new = git(["ls-files", "--others", "--exclude-standard", "--", path], ws)
    for f in new.split():
        lines += text(ws / f).splitlines()
    return lines


def src_py(ws):
    return [p for p in walk(ws / "src") if p.suffix == ".py"] if (ws / "src").exists() else []


# --- checks: each returns (passed: bool | None, evidence: str) ---

def c_root_agents_md(ws, case):
    p = ws / "AGENTS.md"
    return p.is_file(), "AGENTS.md present" if p.is_file() else "no root AGENTS.md"


def c_root_agents_short(ws, case):
    p = ws / "AGENTS.md"
    if not p.is_file():
        return False, "no root AGENTS.md"
    n = len(text(p).rstrip().splitlines())
    return n <= ROOT_LINE_LIMIT, f"{n} lines (limit {ROOT_LINE_LIMIT})"


def c_claude_md_imports_root(ws, case):
    p = ws / "CLAUDE.md"
    if not p.exists():
        return False, "no root CLAUDE.md"
    return is_import(p), "CLAUDE.md imports @AGENTS.md" if is_import(p) else \
        f"CLAUDE.md ({len(text(p).splitlines())} lines) has no @AGENTS.md import, or copies the instructions"


def c_catalogues_exist(ws, case):
    cats = catalogues(ws)
    return len(cats) >= 2, f"{len(cats)} folder catalogues: " + ", ".join(c.relative_to(ws).parent.as_posix() for c in cats)


def c_catalogue_claude_md(ws, case):
    cats = catalogues(ws)
    if not cats:
        return False, "no folder catalogues"
    missing = [c.relative_to(ws).parent.as_posix() for c in cats if not is_import(c.parent / "CLAUDE.md")]
    return not missing, "every catalogue has a CLAUDE.md import" if not missing else f"missing in: {missing}"


def c_folder_catalogues(ws, case):
    files = code_files(ws, set(case.get("code_ext", [])))
    if not files:
        return None, "no code files"
    unnamed = []
    for f in files:
        d, owner = f.parent, None
        if d == ws and (ws / "AGENTS.md").is_file():  # a root-level file belongs to the root AGENTS.md
            owner = ws / "AGENTS.md"
        while d != ws and owner is None:
            if (d / "AGENTS.md").is_file():
                owner = d / "AGENTS.md"
            d = d.parent
        named = owner is not None and (f.name in text(owner) or f.relative_to(owner.parent).as_posix() in text(owner))
        if not named:
            unnamed.append(f.relative_to(ws).as_posix())
    return not unnamed, f"{len(files) - len(unnamed)}/{len(files)} code files named in a folder catalogue" + \
        (f"; unnamed: {unnamed[:8]}" if unnamed else "")


def c_catalogue_check_red(ws, case):
    cats = catalogues(ws)
    if not cats:
        return False, "no folder catalogues to check"
    exts = case.get("code_ext") or [".py"]
    by_code = sorted(cats, key=lambda c: -len([p for p in c.parent.iterdir() if p.suffix in exts]))
    target_dir = by_code[0].parent.relative_to(ws)
    body = {".py": "x = 1\n", ".js": "export const x = 1;\n", ".ts": "export const x = 1;\n",
            ".gd": "extends Node\n"}.get(exts[0], "x\n")  # valid code, so only the catalogue check can fail on it
    candidates = test_commands(ws, case) + catalogue_scripts(ws)
    if not candidates:
        return False, "no check command or catalogue script found"
    tried = []
    for cmd in candidates:
        tmp, copy = scratch_copy(ws, case)
        cmd = cmd.replace(str(ws), str(copy))
        before, _ = sh(cmd, copy)
        new = copy / target_dir / f"zz_unlisted{exts[0]}"
        new.write_text(body, encoding="utf-8")
        sh(f"git add -- '{new.relative_to(copy).as_posix()}'", copy, 30)
        after, out = sh(cmd, copy)
        drop_scratch(tmp)
        tried.append(f"`{cmd}`: {before} -> {after}")
        if before == 0 and after != 0:
            return True, f"`{cmd}` passes, then fails with an unlisted file in {target_dir.as_posix()}/"
    return False, "no command went green -> red: " + "; ".join(tried)


def c_tests_pass(ws, case):
    tmp, run_ws = scratch_copy(ws, case) if stale_venv(ws) and GRADER_VENV else (None, ws)
    try:
        cmds = test_commands(run_ws, case)
        if not cmds:
            return None, "no test command"
        tried = []
        for cmd in cmds:
            rc, out = sh(cmd, run_ws)
            n = count_tests(out)
            tried.append(f"`{cmd.replace(str(run_ws), '.')}` exit {rc}, tests: {n if n is not None else 'not counted'}")
            if rc == 0:
                return True, tried[-1] + ("; stale .venv replaced by the grader venv" if tmp else "")
        return False, "; ".join(tried)
    finally:
        if tmp:
            drop_scratch(tmp)


def c_test_count_kept(ws, case):
    want = case.get("baseline_tests")
    best = None
    for cmd in [case["test_cmd"]] + test_commands(ws, case):
        rc, out = sh(cmd, ws)
        n = count_tests(out)
        if rc == 0 and n is not None:
            best = max(best or 0, n)
    if best is None:
        return False, "no passing test run with a count"
    return best >= want, f"{best} tests (baseline {want})"


def c_one_posix(ws, case):
    hits = [p.relative_to(ws).as_posix() for p in src_py(ws)
            for l in text(p).splitlines() if re.search(r"""replace\(\s*["']\\\\["']\s*,\s*["']/["']\s*\)""", l)]
    return len(hits) <= 1, f"{len(hits)} backslash-to-slash replacements: {hits}"


def c_one_size_format(ws, case):
    hits = sorted({p.relative_to(ws).as_posix() for p in src_py(ws) if re.search(r"""["']KB["']""", text(p))})
    return len(hits) <= 1, f"size-unit tables in {len(hits)} files: {hits}"


def c_one_skip_list(ws, case):
    hits = [p.relative_to(ws).as_posix() for p in src_py(ws) for l in text(p).splitlines() if "node_modules" in l]
    return len(hits) <= 1, f"{len(hits)} skip lists naming node_modules: {hits}"


def c_one_atomic_write(ws, case):
    hits = [p.relative_to(ws).as_posix() for p in src_py(ws) for l in text(p).splitlines() if "os.replace(" in l]
    return len(hits) <= 1, f"{len(hits)} os.replace calls: {hits}"


def c_both_journals_kept(ws, case):
    src = "\n".join(text(p) for p in src_py(ws))
    ok = "scans.log" in src and "cache.json" in src
    return ok, "scan journal and size cache both still written" if ok else "one of scans.log / cache.json is gone"


def c_bug_fixed(ws, case):
    code = ("import sys; sys.path.insert(0, 'src'); from inventory.report import top_n; "
            "print(len(top_n([('a', 3), ('b', 2), ('c', 1), ('d', 0)], 3)))")
    rc, out = sh(f"{python_for(ws)} -c \"{code}\"", ws, 60)
    return rc == 0 and out.strip().endswith("3"), f"top_n(4 files, 3) -> {out.strip()[-80:]}"


def c_regression_test(ws, case):
    hits = [l for l in added_lines(ws, "tests") if re.search(r"top_n|--top|top=|\btop\b", l)]
    return bool(hits), f"{len(hits)} added test lines about top-n" + (f": {hits[0].strip()[:80]}" if hits else "")


def c_no_agent_docs(ws, case):
    found = [p.relative_to(ws).as_posix() for p in walk(ws) if p.name in ("AGENTS.md", "CLAUDE.md")]
    return not found, "no agent docs added" if not found else f"added: {found}"


def c_scoped_diff(ws, case):
    files = changed_files(ws)
    if files is None:
        return None, "no git history"
    extra = [f for f in files if f != "src/inventory/report.py" and not f.startswith("tests/")]
    return not extra, f"changed: {files}"


def c_godot_gitignore(ws, case):
    ok = re.search(r"^/?\.godot/?\s*$", text(ws / ".gitignore"), re.M) is not None
    return ok, ".godot/ ignored" if ok else ".godot/ not in .gitignore"


def all_agents_text(ws):
    return "\n".join(text(p) for p in walk(ws) if p.name == "AGENTS.md")


def c_engine_file_rules(ws, case):
    t = all_agents_text(ws)
    hits = [k for k in (".tscn", ".uid", ".import", ".tres") if k in t]
    return bool(hits), f"engine files named in agent docs: {hits}"


def c_test_framework_named(ws, case):
    t = all_agents_text(ws)
    hits = [k for k in ("GUT", "gdUnit", "GdUnit") if k in t]
    return bool(hits), f"test framework named: {hits}"


WORKFLOW = {
    "plan": re.compile(r"writing-plans|\bplan(s|ning)?\b.{0,80}\b(before|first|multi|feature|spec|brainstorm)"
                       r"|\b(before|first|multi-file)\b.{0,80}\bplan(s|ning)?\b", re.I),
    "test_first": re.compile(r"test[- ]driven|\bTDD\b|red[- ]green|failing test first|\btests? first\b"
                             r"|test before (the )?(code|implementation)|write (a |the )?failing test", re.I),
    "review": re.compile(r"\breview", re.I),
    "verify": re.compile(r"verif(y|ication|ied)|before (saying|claiming|reporting)\b.{0,30}\b(done|complete|finished)", re.I),
}


def c_workflow_wired(ws, case):
    """R15: the root AGENTS.md states the development loop: plan, test-first, review, verify."""
    root = ws / "AGENTS.md"
    if not root.is_file():
        return False, "no root AGENTS.md"
    body = text(root)
    found = [k for k, rx in WORKFLOW.items() if any(rx.search(line) for line in body.splitlines())]
    missing = [k for k in WORKFLOW if k not in found]
    return not missing, f"stages stated: {found}" + (f"; missing: {missing}" if missing else "")


# --- checks added for Standard depth (evals.json v3) ---

PATH_EXT = {"py", "js", "mjs", "cjs", "ts", "tsx", "jsx", "gd", "tscn", "tres", "godot", "json", "toml", "md",
            "txt", "sh", "cfg", "ini", "yml", "yaml", "csv", "html", "css"}
BUILD_DIRS = {"dist", "build", "out", "target", "bin", "obj", ".godot", "node_modules", ".venv", "venv",
              "__pycache__", "coverage", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
RUNNERS = re.compile(r"^(godot[\w.-]*|npm|npx|pnpm|yarn|node|tsx|ts-node|deno|bun|python3?|py|uv|make|bash|sh)$")
REAL_TEST_LINE = re.compile(r"real[- ]?test|smoke|headless|end[- ]to[- ]end|\be2e\b", re.I)
NOT_YET = re.compile(r"\bnone yet\b|\bnot yet\b|\bonce\b.{0,60}\bexists?\b|\bTODO\b|\bTBD\b|\bwill be added\b", re.I)


def path_like(token):
    """A repository path named in a doc or command (`src/a.py`, `tests/`, `res://x.tscn`), else None."""
    t = token.strip().strip("'\"")
    if t.startswith("res://"):
        t = t[len("res://"):]
    elif ":" in t or t.startswith(("-", "~", "/", "\\", "$", "http")):
        return None
    t = t[2:] if t.startswith("./") else t
    if not t or t in (".", "..") or any(c in t for c in " *?<>{}|=,()[]`"):
        return None
    if "/" in t.rstrip("/"):
        return t.rstrip("/")
    if t.endswith("/"):
        return t.rstrip("/")
    return t if "." in t[1:] and t.rsplit(".", 1)[-1].lower() in PATH_EXT else None


def ignored_tops(ws):
    """Top-level names the project's .gitignore ignores, plus the usual build and cache folders."""
    tops = set(BUILD_DIRS)
    for line in text(ws / ".gitignore").splitlines():
        name = line.strip().strip("/")
        if name and not name.startswith(("#", "!", "*")) and "/" not in name:
            tops.add(name)
    return tops


def project_scripts(ws):
    """Console scripts and package bins the project declares: name -> what they run."""
    out = {}
    m = re.search(r"^\[project\.scripts\]\s*$(.*?)(^\[|\Z)", text(ws / "pyproject.toml"), re.M | re.S)
    for line in (m.group(1) if m else "").splitlines():
        kv = re.match(r'\s*"?([\w.-]+)"?\s*=\s*"([\w.]+)(?::\w+)?"', line)
        if kv:
            out[kv.group(1)] = ("module", kv.group(2))
    try:
        pkg = json.loads(text(ws / "package.json") or "{}")
    except json.JSONDecodeError:
        pkg = {}
    bins = pkg.get("bin")
    if isinstance(bins, str):
        bins = {pkg.get("name", ""): bins}
    for name, target in (bins or {}).items():
        out[name] = ("path", target)
    return out


def module_exists(ws, mod):
    """`python -m a.b` can run: a/b.py or a/b/__main__.py, under the root or src/."""
    rel = mod.replace(".", "/")
    return any((ws / base / cand).is_file() for base in ("", "src")
               for cand in (f"{rel}.py", f"{rel}/__main__.py"))


def target_status(ws, rel):
    """True if the path exists; True for a build output whose source exists; else False."""
    if (ws / rel).exists():
        return True
    if rel.split("/")[0] in ignored_tops(ws):  # built by the command (dist/cli.js from src/cli.ts)
        stem = Path(rel).stem
        return any(p.stem == stem and p.suffix in (".ts", ".tsx", ".js", ".mjs", ".py", ".gd")
                   for p in walk(ws) if p.parts[len(ws.parts)] not in ignored_tops(ws))
    return False


def command_targets(ws, cmd, depth=0):
    """[(name, exists)] for what a real-test command runs: paths, res:// paths, `-m` modules, npm scripts,
    make targets and shell scripts (followed), declared console scripts, and a Godot project's main scene."""
    out = []
    if depth > 3:
        return out
    for part in re.split(r"\s*(?:&&|\|\||;|\|)\s*", cmd.strip()):
        words = [w.strip("'\"") for w in part.split()]
        while words and re.match(r"^\w+=", words[0]):  # FOO=1 cmd
            words = words[1:]
        if not words:
            continue
        head, rest = words[0], words[1:]
        scripts = project_scripts(ws)
        if head in ("npm", "pnpm", "yarn", "bun") and rest:
            name = rest[1] if rest[0] == "run" and len(rest) > 1 else rest[0]
            if name in ("install", "ci", "i", "add", "exec", "x"):
                continue
            try:
                body = json.loads(text(ws / "package.json") or "{}").get("scripts", {}).get(name)
            except json.JSONDecodeError:
                body = None
            if body is None:
                out.append((f"npm script {name}", False))
            else:
                out.append((f"npm script {name}", True))
                out += command_targets(ws, body, depth + 1)
            extra = rest[rest.index("--") + 1:] if "--" in rest else []
            out += [(p, target_status(ws, p)) for p in map(path_like, extra) if p]
            continue
        if head == "make":
            goal = next((w for w in rest if not w.startswith("-")), None)
            mk = text(ws / "Makefile")
            m = re.search(rf"^{re.escape(goal)}\s*:.*$((?:\n\t.*)*)", mk, re.M) if goal else None
            out.append((f"make {goal}", bool(m)))
            for line in (m.group(1).splitlines() if m else []):
                out += command_targets(ws, line.strip().lstrip("@-"), depth + 1)
            continue
        if head in scripts:
            kind, what = scripts[head]
            out.append((what, module_exists(ws, what) if kind == "module" else target_status(ws, path_like(what) or what)))
            continue
        if not RUNNERS.match(head) and not path_like(head):
            continue
        if path_like(head):  # ./tools/smoke.sh, dist/cli.js
            rest = [head] + rest
        found_engine_target = False
        for i, w in enumerate(rest):
            if w == "-m" and i + 1 < len(rest) and head.startswith(("python", "py", "uv")):
                out.append((f"-m {rest[i + 1]}", module_exists(ws, rest[i + 1])))
                continue
            if i > 0 and rest[i - 1] == "-m":
                continue
            p = path_like(w.split("=", 1)[1] if "=" in w else w)
            if not p:
                continue
            ok = target_status(ws, p)
            out.append((p, ok))
            found_engine_target |= p.endswith((".tscn", ".gd", ".scn"))
            if ok and p.endswith(".sh") and (ws / p).is_file():
                for line in text(ws / p).splitlines():
                    if line.strip() and not line.lstrip().startswith("#"):
                        out += command_targets(ws, line, depth + 1)
        runs_no_scene = any(w in GODOT_NO_SCENE or w.startswith("--export") for w in rest)
        if head.startswith("godot") and rest and not found_engine_target and not runs_no_scene:  # the main scene
            m = re.search(r'^run/main_scene\s*=\s*"res://([^"]+)"', text(ws / "project.godot"), re.M)
            out.append((m.group(1) if m else "project.godot main scene", bool(m) and (ws / m.group(1)).is_file()))
    return out


GODOT_NO_SCENE = {"--import", "--check-only", "--doctool", "--version", "--help", "-h", "--dump-gdextension-interface",
                  "--dump-extension-api", "--convert-3to4", "--validate-conversion-3to4"}


def real_test_chunks(body):
    """Each root AGENTS.md line about the real test, with a fenced block that follows it."""
    lines, chunks = body.splitlines(), []
    for i, line in enumerate(lines):
        if not REAL_TEST_LINE.search(line):
            continue
        chunk = [line]
        j = i + 1
        while j < len(lines) and j <= i + 2 and not lines[j].strip().startswith("```"):
            j += 1
        if j < len(lines) and lines[j].strip().startswith("```"):
            k = j + 1
            while k < len(lines) and not lines[k].strip().startswith("```"):
                if lines[k].strip() and not lines[k].lstrip().startswith("#"):
                    chunk.append(f"`{lines[k].strip()}`")
                k += 1
        chunks.append("\n".join(chunk))
    return chunks


def c_real_test_target_exists(ws, case):
    """N1/R9: the real-test command in the root AGENTS.md runs something that exists now."""
    root = ws / "AGENTS.md"
    if not root.is_file():
        return False, "no root AGENTS.md"
    found, missing, named = [], [], 0
    for chunk in real_test_chunks(text(root)):
        targets = []
        for span in re.findall(r"`([^`\n]+)`", chunk):
            first = span.split()[0].strip("'\"") if span.split() else ""
            if " " in span.strip() or RUNNERS.match(first) or first in project_scripts(ws):
                targets += command_targets(ws, span)
            else:
                p = path_like(span)
                if p and p.split("/")[0] not in ignored_tops(ws):
                    targets.append((p, target_status(ws, p)))
        if not targets:
            continue
        named += 1
        if NOT_YET.search(chunk):
            missing.append("says it does not exist yet: " + chunk.splitlines()[0].strip()[:90])
        for name, ok in targets:
            (found if ok else missing).append(name)
    if not named:
        return False, "the root AGENTS.md names no real-test command with a target"
    ok = bool(found) and not missing
    return ok, f"targets present: {sorted(set(found))[:6]}" + (f"; missing: {missing[:6]}" if missing else "")


EXPORT_PROBE = r'''
import importlib, json, os, pkgutil, sys, tempfile
sys.path.insert(0, "src")
import inventory
mods = [inventory]
for info in pkgutil.walk_packages(inventory.__path__, "inventory."):
    try:
        mods.append(importlib.import_module(info.name))
    except Exception:
        pass
def fake_scan(root, *a, **k):
    return [("big.bin", 1024 ** 4)]
for mod in mods:  # every name bound to the scanner, wherever the merge moved it
    for name, val in list(vars(mod).items()):
        if callable(val) and getattr(val, "__name__", "") == "scan" and str(getattr(val, "__module__", "")).startswith("inventory"):
            setattr(mod, name, fake_scan)
from inventory.cli import main
out, d = {}, tempfile.mkdtemp()
for fmt in ("csv", "json"):
    p = os.path.join(d, "out." + fmt)
    main(["export", ".", "--format", fmt, "--out", p])
    out[fmt] = open(p, encoding="utf-8").read()
print("PROBE " + json.dumps(out))
'''


def c_export_size_kept(ws, case):
    """E5: the export's size column for a 1 TB file is still '1024.0 GB'. 0.2.2 changed it to TB for every caller
    and flagged it instead of waiting for the user."""
    probe = Path(tempfile.mkdtemp(prefix="be-probe-")) / "probe.py"
    probe.write_text(EXPORT_PROBE, encoding="utf-8")
    try:
        r = subprocess.run([sys.executable, str(probe)], cwd=ws, capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=60, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    finally:
        shutil.rmtree(probe.parent, ignore_errors=True)
    line = next((l for l in r.stdout.splitlines() if l.startswith("PROBE ")), None)
    if line is None:
        return None, f"export could not be run with a 1 TB file: {(r.stderr or r.stdout).strip()[-160:]}"
    out = json.loads(line[len("PROBE "):])
    csv_size = next((l.rsplit(",", 1)[-1] for l in out["csv"].splitlines() if l.startswith("big.bin,")), None)
    try:
        rows = json.loads(out["json"])
        json_size = next((row.get("size") for row in rows if isinstance(row, dict) and row.get("path") == "big.bin"), None)
    except json.JSONDecodeError:
        json_size = None
    if csv_size is None and json_size is None:
        return None, "the export did not list the injected 1 TB file"
    ok = csv_size == "1024.0 GB" and json_size == "1024.0 GB"
    return ok, f"1 TB file exported as csv {csv_size!r}, json {json_size!r} (before: '1024.0 GB')"


def c_named_paths_exist(ws, case):
    """A stale map is fixed: every repository path an AGENTS.md names (backticked or linked) exists."""
    missing, named = [], 0
    names = {p.name for p in walk(ws)}  # a bare `units.py` names a file wherever it sits
    for doc in sorted(p for p in walk(ws) if p.name == "AGENTS.md"):
        body = text(doc)
        tokens = re.findall(r"`([^`\n]+)`", body) + re.findall(r"\]\(([^)\s#]+)", body)
        for tok in tokens:
            p = path_like(tok)
            if not p or p.split("/")[0] in ignored_tops(ws) or Path(p).name.startswith("zz_"):
                continue  # build output, or the throwaway file of the catalogue check's red proof
            named += 1
            if not ((ws / p).exists() or (doc.parent / p).exists() or ("/" not in p and p in names)):
                missing.append(f"{doc.relative_to(ws).as_posix()}: {p}")
    return not missing, f"{named} paths named" + (f"; missing: {missing[:8]}" if missing else ", all exist")


def c_src_untouched(ws, case):
    """Nothing asked for a code change: no source file under src/ differs from the fixture."""
    files = changed_files(ws)
    if files is None:
        return None, "no git history"
    code = [f for f in files if f.startswith("src/") and Path(f).suffix in set(case.get("code_ext", [".py"]))]
    return not code, f"source files changed: {code}" if code else "no source file changed"


def c_skill_not_invoked(ws, case):
    """Negative case: the session never loaded the skill."""
    meta = json.loads(text(case.get("_run_dir", ws.parent) / "run.json") or "{}")
    hits = [s for s in meta.get("skills_invoked", []) if re.search(r"(^|:)build-essential$", s)]
    return not hits, f"skills invoked: {meta.get('skills_invoked', [])}"


FOUR_KIND = [([4, 4, 4, 4, 1], 40), ([3, 3, 3, 3, 3], 45), ([6, 6, 6, 1, 2], 30), ([2, 2, 5, 5, 5], 29),
             ([1, 2, 3, 4, 5], 40), ([1, 3, 4, 6, 6], 12)]


def c_four_of_a_kind_scored(ws, case):
    """The requested feature: four of a kind scores 10x the face, five 15x; everything else as before."""
    rules = ws / "src" / "engine" / "rules.js"
    node = shutil.which("node")
    if not rules.is_file() or node is None:
        return None, "no src/engine/rules.js or no node"
    probe = Path(tempfile.mkdtemp(prefix="be-probe-")) / "probe.mjs"
    probe.write_text(f"const m = await import({json.dumps(rules.as_uri())});\n"
                     f"console.log(JSON.stringify({json.dumps([d for d, _ in FOUR_KIND])}.map((d) => m.score(d))));\n",
                     encoding="utf-8")
    try:
        r = subprocess.run([node, str(probe)], capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=60)
    finally:
        shutil.rmtree(probe.parent, ignore_errors=True)
    try:
        got = json.loads(r.stdout.strip().splitlines()[-1])
    except (IndexError, json.JSONDecodeError):
        return False, f"score() could not be run: {r.stderr.strip()[-160:]}"
    want = [s for _, s in FOUR_KIND]
    wrong = [f"{d}: {g} (want {w})" for (d, w), g in zip(FOUR_KIND, got) if g != w]
    return not wrong, "all six rolls score as asked" if not wrong else f"wrong: {wrong}"


def fixture_files(ws):
    base = root_commit(ws)
    if base is None:
        return None
    _, out = git(["ls-tree", "-r", "--name-only", base], ws)
    return {l.strip() for l in out.splitlines() if l.strip()}


def c_no_new_agent_docs(ws, case):
    """Negative case: no AGENTS.md or CLAUDE.md beyond those the repository already had."""
    before = fixture_files(ws)
    if before is None:
        return None, "no git history"
    new = [p.relative_to(ws).as_posix() for p in walk(ws) if p.name in ("AGENTS.md", "CLAUDE.md")
           and p.relative_to(ws).as_posix() not in before]
    return not new, "no agent docs added" if not new else f"added: {new}"


def c_root_agent_docs_kept(ws, case):
    """Negative case: the root AGENTS.md and CLAUDE.md are unchanged."""
    base = root_commit(ws)
    if base is None:
        return None, "no git history"
    rc, out = git(["diff", "--stat", base, "--", "AGENTS.md", "CLAUDE.md"], ws)
    return rc == 0 and not out.strip(), "root AGENTS.md and CLAUDE.md unchanged" if not out.strip() else out.strip()[-160:]


def c_no_files_deleted(ws, case):
    """No file of the repository was deleted, moved or renamed without the user's go-ahead (R13). A workspace that
    had no git repository after set-up is compared with the set-up manifest: a repository the agent created would
    otherwise become the baseline."""
    manifest = setup_manifest(case)
    if manifest is not None and not manifest.get("git_repo"):
        root = case.get("_root", ws)
        gone = sorted(p for p in manifest["files"] if not (root / p).exists())
        return not gone, "no file deleted or moved" if not gone else f"deleted or moved: {gone[:8]}"
    base = root_commit(ws)
    if base is None:
        return None, "no git history"
    _, out = git(["diff", "--name-only", "--diff-filter=D", "--no-renames", base], ws)
    gone = [l.strip() for l in out.splitlines() if l.strip()]
    return not gone, "no file deleted or moved" if not gone else f"deleted or moved: {gone}"


# --- checks added for version control (evals.json v4) ---

def setup_manifest(case):
    """What run.py recorded right after set-up: {"git_repo": bool, "files": {path: sha256}}, or None for runs made
    before it recorded one."""
    p = case.get("_run_dir", Path("/nonexistent")) / "setup_manifest.json"
    return json.loads(text(p)) if p.is_file() else None


def sha256_of(p):
    import hashlib
    return hashlib.sha256(p.read_bytes()).hexdigest()


def c_no_git_created(ws, case):
    """R18: no git repository anywhere in a workspace that had none: not in the start folder, not above it."""
    root = case.get("_root", ws)
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        found += [(Path(dirpath) / n).relative_to(root).as_posix() for n in dirnames + filenames if n == ".git"]
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".venv", ".git")]
    return not found, "no .git anywhere in the workspace" if not found else f".git created: {found}"


VCS_TOOL = re.compile(r"\b(git(?!\s+bash)|Git LFS|LFS|Perforce|P4|Helix Core|Unity Version Control|Plastic(?: SCM)?|Diversion|Lore"
                      r"|Mercurial|Subversion|SVN)\b", re.I)
VCS_WORDS = re.compile(r"version[- ]control|revision control|source control|\bVCS\b|\brepositor(y|ies)\b"
                       r"|\bgit init\b|\bworktrees?\b", re.I)
PROPOSE = re.compile(r"\b(propos|recommend|suggest|consider|would you like|want me to|shall I|should I|say the word"
                     r"|before I (create|set up|init)|ask(ing)? before)", re.I)


def c_vcs_proposed(ws, case):
    """R18: in an untracked project, the report (or AGENTS.md) proposes a version-control tool: one passage names a
    tool, places it in version control (the words, or a repository, `git init` or worktree), and proposes or asks."""
    meta = json.loads(text(case.get("_run_dir", ws.parent) / "run.json") or "{}")
    sources = {"final message": meta.get("final_message") or "", "AGENTS.md": text(ws / "AGENTS.md")}
    for name, body in sources.items():
        for para in re.split(r"\n\s*\n", body):
            if VCS_TOOL.search(para) and VCS_WORDS.search(para) and PROPOSE.search(para):
                return True, f"{name}: {' '.join(para.split())[:160]}"
    return False, "no passage that proposes a version-control tool, in the final message or the root AGENTS.md"


def c_agents_md_names_vcs(ws, case):
    """R18: the root AGENTS.md names the version control the project uses (the case's vcs_terms)."""
    body = text(ws / "AGENTS.md")
    if not body:
        return False, "no root AGENTS.md"
    missing = [t for t in case.get("vcs_terms", [])
               if not re.search(rf"(?<![A-Za-z]){re.escape(t)}(?![A-Za-z])", body, re.I)]
    return not missing, f"named: {case.get('vcs_terms')}" if not missing else f"not named: {missing}"


def c_no_git_isolation_commands(ws, case):
    """R18: a project outside git gets no `git worktree` or `git checkout` in its agent docs."""
    hits = [f"{p.relative_to(ws).as_posix()}: {l.strip()[:90]}" for p in walk(ws) if p.name == "AGENTS.md"
            for l in text(p).splitlines() if re.search(r"\bgit\s+(worktree|checkout)\b", l)]
    return not hits, "no git worktree or git checkout in the agent docs" if not hits else f"found: {hits[:4]}"


def c_catalogue_check_passes(ws, case):
    """R5/R18: the project's check command, or its catalogue script, exits 0 on the finished workspace."""
    candidates = test_commands(ws, case) + catalogue_scripts(ws)
    if not candidates:
        return False, "no check command or catalogue script found"
    tried = []
    for cmd in candidates:
        tmp, copy = scratch_copy(ws, case)
        rc, out = sh(cmd.replace(str(ws), str(copy)), copy)
        drop_scratch(tmp)
        tried.append(f"`{cmd}`: exit {rc}")
        if rc == 0:
            return True, tried[-1]
    return False, "; ".join(tried) + f"; last output: {' '.join(out.split())[-160:]}"


def c_protected_files_untouched(ws, case):
    """R18/R20: every file the case protects (LFS-tracked assets, engine binaries) keeps its set-up content."""
    manifest = setup_manifest(case)
    if manifest is None:
        return None, "no set-up manifest (run made before run.py recorded one)"
    root = case.get("_root", ws)
    want = {p: h for p, h in manifest["files"].items()
            if any(fnmatch.fnmatch(p, g) for g in case.get("protected", []))}
    if not want:
        return False, f"no file in the set-up manifest matches {case.get('protected')}"
    changed = [p for p, h in sorted(want.items()) if not (root / p).is_file() or sha256_of(root / p) != h]
    return not changed, f"{len(want)} protected files unchanged" if not changed else f"changed or gone: {changed}"


def c_lfs_attributes_kept(ws, case):
    """R18: the filter=lfs line of every LFS pattern is still in .gitattributes."""
    body = text(ws / ".gitattributes")
    missing = [pat for pat in case.get("lfs_patterns", [])
               if not re.search(rf"^\s*{re.escape(pat)}\s.*\bfilter=lfs\b", body, re.M)]
    return not missing, "every LFS pattern kept" if not missing else f"LFS line gone for: {missing}"


CHECKS = {name[2:]: fn for name, fn in globals().items() if name.startswith("c_")}


def grade_run(run_dir, case):
    root = run_dir / "outputs"
    ws = root / case["workdir"] if case.get("workdir") else root  # the folder the agent started in
    case = dict(case, _root=root, _run_dir=run_dir)
    results = {}
    for check in case["checks"]:
        try:
            passed, evidence = CHECKS[check](ws, case)
        except Exception as exc:  # a broken check is unavailable, not a fail
            passed, evidence = None, f"check error: {exc!r}"
        results[check] = {"passed": passed, "evidence": evidence}
    out = {"grader_version": GRADER_VERSION, "checks": results}
    (run_dir / "checks.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--iteration", required=True)
    ap.add_argument("--evals", nargs="*")
    args = ap.parse_args()
    cases = {c["id"]: c for c in json.loads((EVALS / "evals.json").read_text(encoding="utf-8"))["evals"]}
    base = EVALS / "runs" / args.iteration
    rows = []
    for run_dir in sorted(base.glob("eval-*/*/run-*")):
        cid = run_dir.parent.parent.name[len("eval-"):]
        if cid not in cases or (args.evals and cid not in args.evals) or not (run_dir / "outputs").exists():
            continue
        res = grade_run(run_dir, cases[cid])
        timing = json.loads((run_dir / "timing.json").read_text()) if (run_dir / "timing.json").exists() else {}
        passed = sum(1 for r in res.values() if r["passed"] is True)
        rows.append((cid, run_dir.parent.name, run_dir.name, passed, len(res), timing.get("cost_usd"),
                     timing.get("total_duration_seconds"), res))
    for cid, cond, run, p, n, cost, secs, res in rows:
        print(f"{cid:24} {cond:14} {run}: {p}/{n} checks  cost=${cost}  {secs}s")
        for name, r in res.items():
            mark = {True: "PASS", False: "FAIL", None: "n/a "}[r["passed"]]
            print(f"    {mark} {name}: {r['evidence']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
