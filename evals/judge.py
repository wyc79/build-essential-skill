"""Run the blinded judge on case folders from prep_judge.py: one fresh `claude -p` session per case.

Usage: python3 evals/judge.py <judge-dir> [--model sonnet] [--budget 1.0] [--parallel 3]
       python3 evals/judge.py <judge-dir> --check-paths

Each <judge-dir>/<case>/ holds task.md, X/ and Y/. The judge runs with that folder as its working
directory and `--setting-sources project`, so it sees neither the skill nor the X/Y key. It follows the
brief in README.md and writes verdict.json there; judge_run.json records its cost and duration.
Keep <judge-dir> outside this repository.

--check-paths lists every path a verdict cites that does not exist in the arm it grades. Read each one:
when a verdict rests on a missing path, correct it and record the correction.
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

BRIEF = """You are a judge. Two coding agents were given the same task. task.md holds the task and the
assertions to grade. X/ and Y/ each hold one agent's result: workspace/ (the files it left), diff.patch (its
changes), final_message.md (its report) and commands_run.txt (the shell commands it ran).

Grade every assertion for X and for Y from the files, not from the final message alone, quoting evidence.
Start each piece of evidence with the file it comes from, as a path from this folder (for example
X/workspace/AGENTS.md). Then give a pairwise preference (X, Y or tie) with at most 3 sentences of reasons.

Write verdict.json in this folder and change nothing else:
{"case": "<case id>", "assertions": [{"n": 1, "X": {"pass": true, "evidence": "X/workspace/AGENTS.md: '...'"},
"Y": {"pass": false, "evidence": "..."}}], "preference": "X" or "Y" or "tie", "reason": "..."}
"""


def place_verdict(case_dir):
    """A judge that ran `cd X` in its shell writes verdict.json there. Move a lone stray verdict up; return where
    it was found, or None."""
    if (case_dir / "verdict.json").is_file():
        return None
    stray = [p for p in (case_dir / "X" / "verdict.json", case_dir / "Y" / "verdict.json") if p.is_file()]
    if len(stray) != 1:
        return None
    stray[0].replace(case_dir / "verdict.json")
    return stray[0].relative_to(case_dir).as_posix()


def judge_case(case_dir, args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    cmd = [shutil.which("claude") or "claude", "-p", "--setting-sources", "project", "--model", args.model,
           "--permission-mode", "auto", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--max-budget-usd", str(args.budget), "--disallowedTools", "Bash(claude:*)",
           "--", BRIEF + f"\nThe case id is {case_dir.name}."]
    start = time.time()
    proc = subprocess.run(cmd, cwd=case_dir, env=env, capture_output=True, text=True, encoding="utf-8",
                          errors="replace", timeout=1800, stdin=subprocess.DEVNULL)
    result = {}
    for line in proc.stdout.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == "result":
            result = msg
    (case_dir / "judge_trace.jsonl").write_text(proc.stdout, encoding="utf-8")
    moved = place_verdict(case_dir)
    meta = {"case": case_dir.name, "model": args.model, "exit_code": proc.returncode,
            "cost_usd": result.get("total_cost_usd"), "num_turns": result.get("num_turns"),
            "duration_s": round(time.time() - start, 1), "verdict_written": (case_dir / "verdict.json").is_file()}
    if moved:
        meta["verdict_moved_from"] = moved
    (case_dir / "judge_run.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


CITED = re.compile(r"(?<![\w/.-])((?:[XY]/)?(?:workspace/)?[\w.-]+(?:/[\w.-]+)+|res://[\w./-]+)")


def missing_paths(case_dir):
    """[(assertion n, arm, cited path)] for cited paths that exist neither from the case folder nor in that
    arm's workspace."""
    verdict = json.loads((case_dir / "verdict.json").read_text(encoding="utf-8"))
    out = []
    for a in verdict.get("assertions", []):
        for arm in ("X", "Y"):
            evidence = str((a.get(arm) or {}).get("evidence", ""))
            for tok in CITED.findall(evidence):
                engine_path = tok.startswith("res://")
                rel = (tok[len("res://"):] if engine_path else tok).rstrip(".,;:")
                candidates = [case_dir / rel, case_dir / arm / rel, case_dir / arm / "workspace" / rel]
                if any(c.exists() for c in candidates):
                    continue
                if not engine_path and "." not in rel.split("/")[-1]:
                    continue  # no extension and no such folder: a phrase like "and/or", not a path
                out.append((a.get("n"), arm, tok))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("judge_dir", type=Path)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--budget", type=float, default=1.0, help="max USD per judge session")
    ap.add_argument("--parallel", type=int, default=3)
    ap.add_argument("--check-paths", action="store_true")
    args = ap.parse_args()
    cases = sorted(p for p in args.judge_dir.iterdir() if (p / "task.md").is_file())
    if args.check_paths:
        for case_dir in cases:
            moved = place_verdict(case_dir)
            if moved:
                print(f"{case_dir.name}: verdict.json moved up from {moved}")
                meta_file = case_dir / "judge_run.json"
                meta = json.loads(meta_file.read_text(encoding="utf-8"))
                meta.update(verdict_written=True, verdict_moved_from=moved)
                meta_file.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            if not (case_dir / "verdict.json").is_file():
                print(f"{case_dir.name}: no verdict.json")
                continue
            for n, arm, tok in missing_paths(case_dir):
                print(f"{case_dir.name}: assertion {n}, {arm} cites a missing path: {tok}")
        return 0
    with cf.ThreadPoolExecutor(max_workers=args.parallel) as pool:
        for meta in pool.map(lambda c: judge_case(c, args), cases):
            print(json.dumps(meta), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
