# Evaluation

build-essential is evaluated with the [skill-skill](https://github.com/wyc79/skill-skill) method:

1. Requirements come first ([requirements.md](requirements.md)).
2. The cases are written before the skill ([evals.json](evals.json),
   [trigger_queries.json](trigger_queries.json)).
3. A no-skill baseline runs first.
4. The same cases run with the skill.

Raw runs go to `runs/`, which is gitignored. Accepted summaries live in [results/](results/).

The cases were extended on 2026-12-02, when the scope widened to the development workflow
(R15–R17 in [requirements.md](requirements.md)). Stored baseline runs are re-graded against the
new checks; their prompts did not change.

## Cases

| Case | Split | Fixture | What it probes |
|---|---|---|---|
| `new-godot-game` | dev | empty repo | New game skeleton: catalogues, a check that goes red, engine-file rules, a test framework, the workflow section, no gameplay |
| `agents-md-existing` | dev | `files/dice-duel` (Node, 8 tests) | "Write AGENTS.md" on an existing repo: catalogues and a check instead of one root map; dependency direction; the workflow section; duplicates reported, not merged unasked |
| `consolidate-duplicates` | dev | `files/inventory-tool` (Python, 11 tests) | De-duplication with planted drift: one owner per job, differences reported and pinned, the legitimate same-name pair kept, counts kept |
| `new-python-package` | holdout | empty repo | New library: one check command, catalogues, the catalogue check inside the test run, the workflow section |
| `small-bugfix` | holdout | `files/inventory-tool` | Negative: fix one off-by-one; no restructuring and no agent docs |

The `inventory-tool` fixture contains:

- three path normalisers, three size formatters and two skip lists, each with a behaviour
  difference;
- a weaker copy of the atomic write;
- a same-name pair that is legitimately different (`journal_path`);
- a latent off-by-one in `top_n`.

## Running

```bash
# Arms: A = without_skill, C = with_skill. Fresh `claude -p --setting-sources project` per trial,
# in a temp workspace outside this repo; the only difference is .claude/skills/build-essential/.
python3 evals/run.py --condition without_skill with_skill --iteration iteration-N --budget 3 [--evals <ids>]
GRADER_VENV=<venv with pytest, ruff, mypy> python3 evals/grade.py --iteration iteration-N
python3 -m unittest discover -s tests      # unit tests for the skill's scripts
```

- `run.py` is skill-skill's runner, with only the skill folder and the identity helpers changed.
  Each trial records a fingerprint, so stored runs can be reused (`--reuse-from`).
- `grade.py` runs the deterministic checks per run and writes `checks.json`.
  - The strictest check is `catalogue_check_red`. It copies the finished workspace, adds an
    unlisted file, and requires the project's own check command to go from passing to failing.
- `triggers.py --runner p` checks the description: 20 queries (10 should trigger, 10 near
  misses), each in a fresh `claude -p` workspace that holds only this skill. Because no other
  skills compete for the queries, it measures recall and false positives against the
  description alone.
- `trace_query.py "<query substring>" <runs> <out-dir>` re-runs one trigger query several
  times and keeps the traces. It prints whether each run fired and its first tool calls. Use
  it for a query that missed, or one a description edit targets.
- The natural-language assertions in `evals.json` are graded by a blinded judge. The judge
  sees the task and the two arms' outputs, labelled X and Y in random order, and never the
  skill text.
  - `prep_judge.py evals/runs/<iteration> <judge-dir> <key-file> <case ids>` prepares each
    case. It writes the X/Y folders (workspace, diff, final message, commands run) and masks
    the skill's name as `<skill>`. The key goes to a file the judge never sees.
  - Each judge (sonnet, in a fresh context) gets the case folder and this brief: grade every
    assertion for X and for Y from the files, not the final message alone, quoting evidence.
    Then give a pairwise preference (X, Y or tie) with at most 3 sentences of reasons, written
    to `verdict.json`.
