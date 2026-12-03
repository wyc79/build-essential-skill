"""Blind two arms of each case for a judge: X/Y in random order, the skill's name masked as <skill> in every
file the judge reads; the X/Y key is written outside the judge folder.

Usage: python3 evals/prep_judge.py evals/runs/<iteration> <judge-dir> <key-file> <case-id> ...
                                   [--run N] [--swap <case-id> ...] [--seed S] [--versus <iteration>]

--run picks which repeat of each arm is judged (run-N; default 1). The X/Y order comes from the seed;
--swap flips it for the named cases, so the same case can be judged with the skill's output on either
side across runs (a check for position bias). The key records the seed, the run and every swap.
--versus compares two candidates instead of the arms: this iteration's with_skill run ("current") against
the same repeat of <iteration>'s with_skill run ("previous").
Then give each <judge-dir>/<case>/ to a judge with no access to the skill (brief in evals/README.md).
"""
import argparse
import json
import random
import shutil
import subprocess
from pathlib import Path

MASK = "build-essential"
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".venv", "node_modules", ".godot", ".pytest_cache",
                                ".ruff_cache", ".mypy_cache")  # .godot: an engine cache, names past Windows' path limit


def git(args, cwd):
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, encoding="utf-8",
                          errors="replace").stdout


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("runs", type=Path, help="evals/runs/<iteration>")
    ap.add_argument("out", type=Path, help="judge workspace root")
    ap.add_argument("key_file", type=Path, help="where the X/Y key goes (not shown to the judge)")
    ap.add_argument("cases", nargs="+")
    ap.add_argument("--run", type=int, default=1)
    ap.add_argument("--swap", nargs="*", default=[], metavar="CASE")
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--versus", metavar="ITERATION", help="judge with_skill here against with_skill there")
    a = ap.parse_args()

    evals = {c["id"]: c for c in json.loads((a.runs.parent.parent / "evals.json").read_text(encoding="utf-8"))["evals"]}
    rng = random.Random(a.seed)
    key = {"seed": a.seed, "run": a.run, "swapped": sorted(a.swap), "cases": {}}
    if a.versus:
        key["versus"] = {"previous": f"{a.versus}/with_skill", "current": f"{a.runs.name}/with_skill"}
    for cid in a.cases:
        arms = ["previous", "current"] if a.versus else ["without_skill", "with_skill"]
        rng.shuffle(arms)
        if cid in a.swap:
            arms.reverse()
        key["cases"][cid] = {"X": arms[0], "Y": arms[1]}
        for label, arm in zip("XY", arms):
            runs = a.runs.parent / a.versus if arm == "previous" else a.runs
            src = runs / f"eval-{cid}" / ("with_skill" if a.versus else arm) / f"run-{a.run}"
            dst = a.out / cid / label
            if dst.exists():
                shutil.rmtree(dst)
            ws = src / "outputs"
            shutil.copytree(ws, dst / "workspace", ignore=IGNORE)
            base = git(["rev-list", "--max-parents=0", "HEAD"], ws).split()[0]
            git(["add", "-A", "-N", "."], ws)  # show new files in the diff
            diff = git(["diff", base, "--", ".", ":!*__pycache__*", ":!node_modules"], ws)
            git(["reset", "-q"], ws)
            (dst / "diff.patch").write_text(diff, encoding="utf-8")
            meta = json.loads((src / "run.json").read_text(encoding="utf-8"))
            (dst / "final_message.md").write_text((meta.get("final_message") or "").replace(MASK, "<skill>"),
                                                  encoding="utf-8")
            (dst / "commands_run.txt").write_text(
                "\n".join(c.replace(MASK, "<skill>") for c in meta.get("bash_commands", [])), encoding="utf-8")
        task = (f"# Task given to both agents\n\n{evals[cid]['prompt']}\n\n# Assertions to grade (for X and for Y)\n\n"
                + "\n".join(f"{i + 1}. {s}" for i, s in enumerate(evals[cid]["assertions"])) + "\n")
        (a.out / cid / "task.md").write_text(task, encoding="utf-8")
    for f in a.out.rglob("*"):
        if f.is_file():
            try:
                t = f.read_text(encoding="utf-8")
            except (UnicodeDecodeError, OSError):
                continue
            if MASK in t:
                f.write_text(t.replace(MASK, "<skill>"), encoding="utf-8")
    a.key_file.write_text(json.dumps(key, indent=2), encoding="utf-8")
    print(json.dumps(key["cases"]))


if __name__ == "__main__":
    main()
