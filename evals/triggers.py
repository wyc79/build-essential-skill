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

With `--competitors` (runner p), each workspace also holds the skills most likely to compete
for the same queries, copied from this machine: superpowers' brainstorming,
test-driven-development, writing-skills and requesting-code-review, and code-winnow. Missing
ones are skipped and listed. Every Skill call is recorded, so a miss shows which skill won.

Usage: python3 evals/triggers.py [--runner p] [--runs 3] [--model sonnet] [--split dev|holdout]
                                 [--competitors] [--budget 0.3] [--parallel 4]
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CASES = ROOT / "evals" / "runs" / "trigger-cases"
MATCH = r'"skill"\s*:\s*"(?:[\w-]+:)?build-essential"'
FIXTURE_GIT = {"GIT_AUTHOR_NAME": "Eval Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.invalid",
               "GIT_COMMITTER_NAME": "Eval Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.invalid"}
SUPERPOWERS = ["brainstorming", "test-driven-development", "writing-skills", "requesting-code-review"]


def tree_sha(path):
    h = hashlib.sha256()
    for p in sorted(Path(path).rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts:  # the same hash as run.py's content_hash
            h.update(p.relative_to(path).as_posix().encode())
            h.update(p.read_bytes().replace(b"\r\n", b"\n"))
    return h.hexdigest()


def find_competitors():
    """[(name, folder, label)] for the competing skills installed here, newest superpowers first.
    The label names the source without a home-directory path, so it can go into committed results."""
    home = Path.home()
    found = []
    versions = sorted(home.glob(".claude/plugins/cache/*/superpowers/*/skills"),
                      key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"[.-]", p.parent.name)])
    for name in SUPERPOWERS:
        hits = [v / name for v in versions if (v / name / "SKILL.md").is_file()]
        if hits:
            found.append((name, hits[-1], f"superpowers {hits[-1].parent.parent.name}"))
    for base in (home / ".claude" / "skills", home / ".agents" / "skills"):
        cw = base / "code-winnow"
        if (cw / "SKILL.md").is_file():
            found.append(("code-winnow", cw.resolve(), "code-winnow (user skill)"))
            break
    return found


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


def fired_with_claude_p(q, idx, run, args, competitors, trace_dir):
    """skill-skill's `claude -p` trigger recipe (backend-claude-code.md): a fresh workspace with this skill
    installed (and, with --competitors, the competing skills beside it); did the session call the Skill tool
    with it? A query about existing code names a `fixture` (a folder of evals/files/), copied in as a
    one-commit git repo, so the agent finds code when it looks before deciding."""
    ws = Path(tempfile.mkdtemp(prefix="be-trigger-"))
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CLAUDE")}
    if q.get("fixture"):
        shutil.copytree(ROOT / "evals" / "files" / q["fixture"], ws, dirs_exist_ok=True)
        for git in (["git", "init", "-q"], ["git", "add", "-A"], ["git", "commit", "-qm", "existing project"]):
            subprocess.run(git, cwd=ws, env=dict(env, **FIXTURE_GIT), capture_output=True)
    skills = ws / ".claude" / "skills"
    shutil.copytree(ROOT / "build-essential", skills / "build-essential")
    for name, src, _ in competitors:
        shutil.copytree(src, skills / name)
    cmd = [shutil.which("claude") or "claude", "-p", "--setting-sources", "project", "--model", args.model,
           "--permission-mode", "auto", "--no-session-persistence", "--output-format", "stream-json", "--verbose",
           "--max-budget-usd", str(args.budget), "--disallowedTools", "Bash(claude:*)", "--", q["query"]]
    try:
        proc = subprocess.run(cmd, cwd=ws, env=env, capture_output=True, text=True, encoding="utf-8",
                              errors="replace", timeout=600, stdin=subprocess.DEVNULL)
        stdout = proc.stdout
    except subprocess.TimeoutExpired as exc:
        stdout = exc.stdout.decode("utf-8", "replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
    shutil.rmtree(ws, ignore_errors=True)
    (trace_dir / f"{idx:02d}-run-{run}.jsonl").write_text(stdout, encoding="utf-8")
    fired, cost, called = False, None, []
    for line in stdout.splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == "result":
            cost = msg.get("total_cost_usd")
        for block in (msg.get("message", {}) or {}).get("content", []) or [] if msg.get("type") == "assistant" else []:
            if block.get("type") == "tool_use" and block.get("name") == "Skill":
                called.append(str((block.get("input") or {}).get("skill", "")))
                if re.search(MATCH, json.dumps(block.get("input", {}))):
                    fired = True
    return fired, cost, called


def main_claude_p(args, queries):
    import concurrent.futures as cf
    competitors = find_competitors() if args.competitors else []
    label = "competitors" if args.competitors else "alone"
    if args.competitors:
        missing = sorted(set(SUPERPOWERS + ["code-winnow"]) - {n for n, _, _ in competitors})
        print("competing skills: " + ", ".join(f"{n} ({src})" for n, _, src in competitors)
              + (f"; not found: {missing}" if missing else ""), flush=True)
    trace_dir = ROOT / "evals" / "runs" / f"triggers-{label}"
    if trace_dir.exists():
        shutil.rmtree(trace_dir)
    trace_dir.mkdir(parents=True)
    rows, correct, total = [], 0, 0.0
    jobs = [(i, q, r) for i, q in enumerate(queries) for r in range(1, args.runs + 1)]
    with cf.ThreadPoolExecutor(max_workers=args.parallel) as pool:
        results = list(pool.map(lambda j: (j[0], fired_with_claude_p(j[1], j[0], j[2], args, competitors, trace_dir)),
                                jobs))
    for i, q in enumerate(queries):
        mine = [res for qi, res in results if qi == i]
        rate = sum(f for f, _, _ in mine) / len(mine)
        total += sum(c or 0 for _, c, _ in mine)
        ok = rate >= 0.5 if q["should_trigger"] else rate < 0.5
        correct += ok
        rows.append({"query": q["query"], "split": q["split"], "should_trigger": q["should_trigger"],
                     "fixture": q.get("fixture"), "trigger_rate": round(rate, 3), "correct": ok, "runs": len(mine),
                     "skills_called": [called for _, _, called in mine]})
        print(f"{'OK ' if ok else 'BAD'} rate={rate:.2f} {'+' if q['should_trigger'] else '-'} {q['query'][:70]}")
    version = subprocess.run([shutil.which("claude") or "claude", "--version"], capture_output=True, text=True).stdout
    summary = {"accuracy": round(correct / len(rows), 3), "n_queries": len(rows), "runs_per_query": args.runs,
               "model": args.model, "claude_version": version.strip(), "budget_usd_per_run": args.budget,
               "runner": "claude -p --setting-sources project, " + (
                   "this skill among competing skills" if competitors else "only this skill installed"),
               "skill_sha256": tree_sha(ROOT / "build-essential"),
               "competitors": [{"skill": n, "source": src, "sha256": tree_sha(p)} for n, p, src in competitors],
               "cost_usd": round(total, 4), "queries": rows}
    out = ROOT / "evals" / "runs" / f"trigger-summary-{label}.json"
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"trigger accuracy {summary['accuracy']} over {len(rows)} queries; cost ${summary['cost_usd']}; {out.name}")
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
    ap.add_argument("--competitors", action="store_true",
                    help="runner p: also install the competing skills found on this machine (see above)")
    ap.add_argument("--parallel", type=int, default=4, help="runner p: query runs at once")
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
