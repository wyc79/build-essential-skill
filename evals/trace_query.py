"""Run one trigger query N times (same recipe as evals/triggers.py, runner p) and keep the traces.

Usage: python3 evals/trace_query.py <query-substring> <runs> <outdir>
Prints, per run: fired?, cost, and the first tool calls (name + short input).
"""
import concurrent.futures as cf
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def one(q, i, out):
    ws = Path(tempfile.mkdtemp(prefix="be-trace-"))
    if q.get("fixture"):
        shutil.copytree(ROOT / "evals" / "files" / q["fixture"], ws, dirs_exist_ok=True)
        subprocess.run("git init -q && git add -A && git commit -qm 'existing project'", shell=True, cwd=ws,
                       capture_output=True)
    shutil.copytree(ROOT / "build-essential", ws / ".claude" / "skills" / "build-essential")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    cmd = [shutil.which("claude") or "claude", "-p", "--setting-sources", "project", "--model", "sonnet",
           "--permission-mode", "auto", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--max-budget-usd", "0.3", "--disallowedTools", "Bash(claude:*)", "--", q["query"]]
    proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=600,
                          stdin=subprocess.DEVNULL)
    shutil.rmtree(ws, ignore_errors=True)
    (out / f"run-{i}.jsonl").write_text(proc.stdout)
    fired, cost, calls = False, None, []
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except ValueError:
            continue
        if ev.get("type") == "assistant":
            for part in ev.get("message", {}).get("content", []):
                if part.get("type") == "tool_use":
                    inp = json.dumps(part.get("input", {}))[:90]
                    calls.append(f"{part['name']} {inp}")
                    if part["name"] == "Skill" and "build-essential" in inp:
                        fired = True
        if ev.get("type") == "result":
            cost = ev.get("total_cost_usd")
    return i, fired, cost, calls


def main():
    sub, runs, out = sys.argv[1], int(sys.argv[2]), Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    qs = [q for q in json.loads((ROOT / "evals" / "trigger_queries.json").read_text()) if sub in q["query"]]
    assert len(qs) == 1, f"{len(qs)} queries match"
    q = qs[0]
    with cf.ThreadPoolExecutor(runs) as ex:
        results = sorted(ex.map(lambda i: one(q, i, out), range(1, runs + 1)))
    total = 0.0
    for i, fired, cost, calls in results:
        total += cost or 0
        print(f"run {i}: fired={fired} cost={cost}")
        for c in calls[:8]:
            print("   ", c)
    print(f"{sum(r[1] for r in results)}/{runs} fired; cost ${total:.4f}")


if __name__ == "__main__":
    main()
