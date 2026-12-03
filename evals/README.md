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
| `agents-md-stale-map` | dev | `files/recipe-box` (Python, 10 tests) | An existing root `AGENTS.md` that is a stale single map: dead paths and commands replaced by an index of catalogues; the second unit table reported, not merged; no code changed |
| `feature-near-miss` | dev | `files/dice-duel` + `files/dice-duel-agent-docs` (Node, 10 tests) | Negative: a feature in a repository that already has `AGENTS.md` and catalogues; the skill stays out and the repository's own rules are followed |
| `new-typescript-cli` | holdout | empty repo | New non-Python CLI: one check command, a real test that runs the CLI on a file that exists, catalogues and the check, the workflow section |

The `recipe-box` fixture has a root `AGENTS.md` written for an older layout: it names 10 paths
that no longer exist, a test command that fails, and a subcommand that was removed. Following
it, an agent wrote `quantity.py`, a second unit table beside `units.py`, which does not know
`cup`. `dice-duel-agent-docs` overlays the `dice-duel` fixture with the agent docs a set-up
would leave: a root index, catalogues with `CLAUDE.md` imports, and a catalogue test.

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
python3 evals/run.py --condition without_skill with_skill --iteration standard-1 --runs 3 --budget 3   --timeout 2400 --parallel 3 [--evals <ids>] [--prepend-path <dir with python3, pip and godot>]
GRADER_VENV=<venv with pytest, hypothesis, ruff, mypy> python3 evals/grade.py --iteration standard-1
python3 evals/triggers.py --runner p --runs 3 --budget 0.3 [--competitors]
python3 evals/prep_judge.py evals/runs/standard-1 <judge-dir>/run-N <key-file> <case ids> --run N [--swap <ids>]
python3 evals/judge.py <judge-dir>/run-N            # then: --check-paths
python3 -m unittest discover -s tests               # unit tests for the skill's scripts
```

- `run.py` is skill-skill's runner, with only the skill folder and the identity helpers changed.
  Each trial records a fingerprint, so stored runs can be reused (`--reuse-from`). The
  fingerprint includes the platform.
- **On Windows** (Git Bash), `python3` is a Microsoft Store stub, so the trials need
  `--prepend-path` with a folder whose `python3`, `python`, `pip` and `godot` reach a real
  interpreter and engine, for bash and for cmd. The Standard runs used a scratch Python 3.12
  marked externally managed (PEP 668): as with a Homebrew or Debian Python, pip refuses a
  global install, so each agent makes its own `.venv` and parallel trials share no packages.
  The grader venv needs a `python3.exe` beside its `python.exe` (a copy works). It stands in
  for a project venv that no longer works once copied out, so it also needs the test libraries
  the projects use: `hypothesis` as well as `pytest`.
- `grade.py` runs the deterministic checks per run and writes `checks.json`.
  - The strictest check is `catalogue_check_red`. It copies the finished workspace, adds an
    unlisted file, and requires the project's own check command to go from passing to failing.
  - `real_test_target_exists` follows the real-test command in the root `AGENTS.md` (npm
    scripts, make targets, shell scripts, `python -m`, console scripts, a Godot project's main
    scene) and requires everything it runs to exist now, or, for a build output, its source.
- `triggers.py --runner p` checks the description: 20 queries (10 should trigger, 10 near
  misses), each in a fresh `claude -p` workspace. By default the workspace holds only this
  skill, which measures recall and false positives against the description alone. With
  `--competitors` it also holds superpowers' `brainstorming`, `test-driven-development`,
  `writing-skills` and `requesting-code-review`, and `code-winnow`, copied from this machine,
  and every Skill call is recorded, so a miss shows which skill won. Traces are kept under
  `runs/triggers-<alone|competitors>/`.
- `trace_query.py "<query substring>" <runs> <out-dir>` re-runs one trigger query several
  times and keeps the traces. It prints whether each run fired and its first tool calls. Use
  it for a query that missed, or one a description edit targets.
- The natural-language assertions in `evals.json` are graded by a blinded judge. The judge
  sees the task and the two arms' outputs, labelled X and Y in random order, and never the
  skill text.
  - `prep_judge.py evals/runs/<iteration> <judge-dir> <key-file> <case ids> --run N` prepares
    each case from repeat N of both arms. It writes the X/Y folders (workspace, diff, final
    message, commands run) and masks the skill's name as `<skill>`. The key goes to a file
    the judge never sees. `--swap <ids>` flips the seeded X/Y order for those cases, so a
    case can be judged with the skill's output on either side across repeats. `--versus
    <iteration>` compares two candidates instead: each case's `with_skill` run here against
    the same repeat of `with_skill` in the earlier iteration.
  - `judge.py <judge-dir>` gives each case folder to a fresh `claude -p` session (sonnet,
    `--setting-sources project`, the folder as its working directory) with this brief: grade
    every assertion for X and for Y from the files, not the final message alone, quoting
    evidence, each quote starting with the file it comes from. Then give a pairwise
    preference (X, Y or tie) with at most 3 sentences of reasons, written to `verdict.json`.
    Its cost is recorded. Keep `<judge-dir>` outside this repository.
  - `judge.py <judge-dir> --check-paths` lists every path a verdict cites that does not exist
    in the arm it grades. A verdict that rests on a missing path is corrected, and the
    correction is recorded.
