"""Blind two arms of each case for a judge: X/Y in random order, the skill's name masked as <skill> in every
file the judge reads; the X/Y key is written outside the judge folder.

Usage: python3 evals/prep_judge.py evals/runs/<iteration> <judge-dir> <key-file> <case-id> ...
Then give each <judge-dir>/<case>/ to a judge with no access to the skill (brief in evals/README.md).
"""
import json, random, shutil, subprocess, sys
from pathlib import Path

runs = Path(sys.argv[1])            # evals/runs/<iteration>
out = Path(sys.argv[2])             # judge workspace root
key_file = Path(sys.argv[3])        # where the X/Y key goes (not shown to the judge)
cases = sys.argv[4:]
evals = {c["id"]: c for c in json.loads((runs.parent.parent / "evals.json").read_text())["evals"]}
rng = random.Random(20261202)
key = {}
for cid in cases:
    arms = ["without_skill", "with_skill"]
    rng.shuffle(arms)
    key[cid] = {"X": arms[0], "Y": arms[1]}
    for label, arm in zip("XY", arms):
        src = runs / f"eval-{cid}" / arm / "run-1"
        dst = out / cid / label
        if dst.exists(): shutil.rmtree(dst)
        ws = src / "outputs"
        shutil.copytree(ws, dst / "workspace", ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv", "node_modules", ".pytest_cache", ".ruff_cache", ".mypy_cache"))
        base = subprocess.run("git rev-list --max-parents=0 HEAD", shell=True, cwd=ws, capture_output=True, text=True).stdout.split()[0]
        subprocess.run("git add -A -N . 2>/dev/null", shell=True, cwd=ws)
        diff = subprocess.run(f"git diff {base} -- . ':!*__pycache__*'", shell=True, cwd=ws, capture_output=True, text=True).stdout
        subprocess.run("git reset -q", shell=True, cwd=ws)
        (dst / "diff.patch").write_text(diff)
        meta = json.loads((src / "run.json").read_text())
        final = (meta.get("final_message") or "").replace("build-essential", "<skill>")
        (dst / "final_message.md").write_text(final)
        (dst / "commands_run.txt").write_text("\n".join(c.replace("build-essential", "<skill>") for c in meta.get("bash_commands", [])))
    (out / cid / "task.md").write_text(f"# Task given to both agents\n\n{evals[cid]['prompt']}\n\n# Assertions to grade (for X and for Y)\n\n" + "\n".join(f"{i+1}. {a}" for i, a in enumerate(evals[cid]["assertions"])) + "\n")
for f in out.rglob("*"):
    if f.is_file():
        try:
            t = f.read_text()
        except (UnicodeDecodeError, OSError):
            continue
        if "build-essential" in t:
            f.write_text(t.replace("build-essential", "<skill>"))
key_file.write_text(json.dumps(key, indent=2))
print(json.dumps(key))
