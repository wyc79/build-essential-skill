"""Trigger evaluation for build-essential (adapted from wyc79/skill-skill evals/triggers.py, MIT).

Two runners:
- `--runner p` (used for the published results): one fresh `claude -p` session per query
  run, with only this skill installed. A query with a `fixture` gets that folder of
  evals/files/ as a one-commit git repo. A run counts as fired when it calls the Skill tool
  with build-essential.
- `--runner plugin-eval` (default): one `claude plugin eval` case per query under
  evals/runs/trigger-cases/ (gitignored), graded by a `tool_used: Skill` grader (positives:
  fired at least once; negatives: never fired). It needs plugin eval, which was in early
  access on Claude Code 2.1.241.

Usage: python3 evals/triggers.py [--runner p] [--runs 3] [--model sonnet] [--split dev|holdout]
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "runs" / "trigger-cases"
MATCH = r'"skill"\s*:\s*"(?:[\w-]+:)?build-essential"'


def write_cases(queries):
    if CASES.exists():
        shutil.rmtree(CASES)
    for i, q in enumerate(queries):
        slug = re.sub(r"[^a-z0-9]+", "-", q["query"].lower())[:40].strip("-")
        case = CASES / f"{i:02d}-{'pos' if q['should_trigger'] else 'neg'}-{slug}"
        (case / "graders").mkdir(parents=True)
        (case / "prompt.md").write_text(
            "---\nplugins: [\"../../../../build-essential\"]\nmax_turns: 3\n"
            "allowed_tools: [Skill, Read, Glob, Grep]\n"
            f"tags: [{q['split']}, {'positive' if q['should_trigger'] else 'negative'}]\n---\n\n{q['query']}\n",
            encoding="utf-8")
        bounds = "min: 1" if q["should_trigger"] else "min: 0\nmax: 0"
        (case / "graders" / "skill.md").write_text(
            f"---\ntype: tool_used\ntool: Skill\ninput_match: '{MATCH}'\n{bounds}\n---\n", encoding="utf-8")


def fired_with_claude_p(q, model, budget):
    """skill-skill's `claude -p` trigger recipe (backend-claude-code.md): a fresh workspace with only this
    skill installed; did the session call the Skill tool with it? A query about existing code names a
    `fixture` (a folder of evals/files/), copied in as a one-commit git repo, so the agent finds code
    when it looks before deciding."""
    import os, tempfile
    query = q["query"]
    ws = Path(tempfile.mkdtemp(prefix="be-trigger-"))
    if q.get("fixture"):
        shutil.copytree(ROOT / "evals" / "files" / q["fixture"], ws, dirs_exist_ok=True)
        subprocess.run("git init -q && git add -A && git commit -qm 'existing project'", shell=True, cwd=ws,
                       capture_output=True)
    shutil.copytree(ROOT / "build-essential", ws / ".claude" / "skills" / "build-essential")
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    cmd = [shutil.which("claude") or "claude", "-p", "--setting-sources", "project", "--model", model,
           "--permission-mode", "auto", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--max-budget-usd", str(budget), "--disallowedTools", "Bash(claude:*)", "--", query]
    proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, timeout=600, stdin=subprocess.DEVNULL)
    shutil.rmtree(ws, ignore_errors=True)
    fired, cost = False, None
    for line in proc.stdout.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == "result":
            cost = msg.get("total_cost_usd")
        for block in (msg.get("message", {}) or {}).get("content", []) or [] if msg.get("type") == "assistant" else []:
            if block.get("type") == "tool_use" and block.get("name") == "Skill" and \
                    re.search(MATCH, json.dumps(block.get("input", {}))):
                fired = True
    return fired, cost


def main_claude_p(args, queries):
    import concurrent.futures as cf
    rows, correct, total = [], 0, 0.0
    jobs = [(q, r) for q in queries for r in range(args.runs)]
    with cf.ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda j: (j[0], fired_with_claude_p(j[0], args.model, args.budget)), jobs))
    for q in queries:
        mine = [res for qq, res in results if qq is q]
        rate = sum(f for f, _ in mine) / len(mine)
        total += sum(c or 0 for _, c in mine)
        ok = rate >= 0.5 if q["should_trigger"] else rate < 0.5
        correct += ok
        rows.append({"query": q["query"], "split": q["split"], "should_trigger": q["should_trigger"], "fixture": q.get("fixture"),
                     "trigger_rate": round(rate, 3), "correct": ok, "runs": len(mine)})
        print(f"{'OK ' if ok else 'BAD'} rate={rate:.2f} {'+' if q['should_trigger'] else '-'} {q['query'][:70]}")
    summary = {"accuracy": round(correct / len(rows), 3), "n_queries": len(rows), "runs_per_query": args.runs,
               "model": args.model, "runner": "claude -p --setting-sources project, only this skill installed",
               "cost_usd": round(total, 4), "queries": rows}
    (ROOT / "evals" / "runs").mkdir(parents=True, exist_ok=True)
    (ROOT / "evals" / "runs" / "trigger-summary.json").write_text(json.dumps(summary, indent=2))
    print(f"trigger accuracy {summary['accuracy']} over {len(rows)} queries; cost ${summary['cost_usd']}")
    return 0


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--runner", choices=["plugin-eval", "p"], default="plugin-eval",
                    help="p: `claude -p` per query, for CLIs where `plugin eval` is unavailable (early access)")
    ap.add_argument("--budget", type=float, default=0.3, help="max USD per query run (runner p)")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--model", default="sonnet")
    ap.add_argument("--split", choices=["dev", "holdout"])
    ap.add_argument("--max-cost-usd", default="10")
    args = ap.parse_args()
    queries = json.loads((ROOT / "evals" / "trigger_queries.json").read_text(encoding="utf-8"))
    if args.split:
        queries = [q for q in queries if q["split"] == args.split]
    if args.runner == "p":
        return main_claude_p(args, queries)
    write_cases(queries)
    out = ROOT / "evals" / "runs" / "trigger-results.json"
    cmd = [shutil.which("claude") or "claude", "plugin", "eval", ".", "--eval-dir", "evals/runs/trigger-cases",
           "--ablation", "none", "--runs", str(args.runs), "--model", args.model, "--no-publish",
           "--max-cost-usd", args.max_cost_usd, "--json", str(out)]  # Claude Code 2.1.241 has no --trust-plugin or -j
    proc = subprocess.run(cmd, cwd=ROOT, stdin=subprocess.DEVNULL)
    data = json.loads(out.read_text(encoding="utf-8"))
    by_text = {q["query"]: q for q in queries}
    rows, correct = [], 0
    for case in data["cases"]:
        q = by_text[case["promptMarkdown"].strip()]
        runs = case["arms"]["with"]
        # The grader passes when the run behaved as wanted: fired (positives) or stayed silent (negatives).
        fired = [r["graders"][0]["passed"] == q["should_trigger"] for r in runs if r["graders"]]
        rate = sum(fired) / len(fired) if fired else 0.0
        ok = rate >= 0.5 if q["should_trigger"] else rate < 0.5
        correct += ok
        rows.append({"query": q["query"], "split": q["split"], "should_trigger": q["should_trigger"],
                     "trigger_rate": round(rate, 3), "correct": ok, "runs": len(runs)})
        print(f"{'OK ' if ok else 'BAD'} rate={rate:.2f} {'+' if q['should_trigger'] else '-'} {q['query'][:70]}")
    summary = {"accuracy": round(correct / len(rows), 3), "n_queries": len(rows), "runs_per_query": args.runs,
               "model": args.model, "cost_usd": data.get("costUsd"), "claude_version": data.get("claudeVersion"),
               "queries": rows}
    (ROOT / "evals" / "runs" / "trigger-summary.json").write_text(json.dumps(summary, indent=2))
    print(f"trigger accuracy {summary['accuracy']} over {len(rows)} queries; cost ${data.get('costUsd')}")
    return proc.returncode


if __name__ == "__main__":
    sys.exit(main())
