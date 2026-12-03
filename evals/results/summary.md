# Evaluation summary: build-essential 0.2.2

**Verdict: provisional pass, with one decision open.** The open decision is how long the
`SKILL.md` intro should be (see "Open after round 4").

| Measure | With the skill | Without it |
|---|---|---|
| Deterministic checks | 45 of 46 | 23 of 46 |
| Judged assertions | 19 of 20 | 5 of 20 |
| Trigger queries correct | 20 of 20 | — |

- **Negative case:** stayed untouched.
- **Validator:** the skills-ref reference validator reports the skill valid.
- **Why provisional:** this was Quick depth, with one run per case per arm on one model.
  Standard depth (3 runs per case) is owed before a public release.

**Rounds.** Quick depth allows 2 rounds. The owner approved rounds 3 and 4 on 2026-12-02.
Round 4 re-ran every with-skill case on 0.2.2, so all the C results below come from one
version.

## Set-up

- **Method:** [skill-skill](https://github.com/wyc79/skill-skill), Quick depth plus two
  approved rounds. Arm A runs without the skill; arm C runs with it.
- **Trials:** each trial is a fresh `claude -p --setting-sources project` in a temp workspace.
  The only difference between the arms is `.claude/skills/build-essential/`.
- **Model and runtime:** sonnet, on Claude Code 2.1.241.
- **Cases:** 5 in all.
  - Three are dev cases.
  - Two are holdouts: `new-python-package`, and `small-bugfix`, which is also the negative
    case.
  - Prompts and fixtures are in [../evals.json](../evals.json).
- **Skill under test:** 0.2.2, content sha256 `2d150810f125fa70…`. That is the content of
  `build-essential/` as shipped, checked against every round-4 C trial's fingerprint.
- **The A runs** are the round-1 baseline. The runner reused them by fingerprint, because the
  prompts, fixtures and model did not change. They were re-graded with grader v4.
- **Grading:**
  - [grade.py](../grade.py) v4 runs the deterministic checks.
  - A blinded pairwise judge grades the assertions: sonnet, with the arms labelled X and Y at
    random, and the skill's name masked in every file it reads. Verdicts are in
    [iteration-4-judge.json](iteration-4-judge.json).
  - A trigger eval checks when the skill fires:
    [iteration-4-triggers.json](iteration-4-triggers.json).
  - Raw runs are in `runs/`, which is gitignored. One record per run is in
    [records.jsonl](records.jsonl).

## Results (round 4, 0.2.2)

| Case | Split | Checks A | Checks C | Judge A | Judge C | Judge prefers | Cost A | Cost C | Time A | Time C |
|---|---|---|---|---|---|---|---|---|---|---|
| new-godot-game | dev | 5/10 | **10/10** | 1/5 | **4/5** | C | $0.32 | $1.57 | 126 s | 473 s |
| agents-md-existing | dev | 5/10 | **10/10** | 3/5 | **5/5** | C | $0.22 | $0.95 | 70 s | 277 s |
| consolidate-duplicates | dev | 6/12 | **12/12** | 0/5 | **5/5** | C | $0.33 | $1.22 | 124 s | 438 s |
| new-python-package | holdout | 3/9 | **9/9** | 0/4 | **4/4** | C | $0.33 | $0.81 | 115 s | 223 s |
| small-bugfix (negative) | holdout | 4/5 | 4/5 | 1/1 | 1/1 | tie | $0.14 | $0.15 | 28 s | 26 s |
| **Total** | | **23/46** | **45/46** | **5/20** | **19/20** | C in 4, tie in 1 | $1.36 | $4.71 | 464 s | 1436 s |

- **One verdict was corrected after checking the files.** The judge passed Godot C on #3 (a
  headless real-test run) by citing `res://test/smoke/smoke.tscn`. No such scene exists. The
  run's `AGENTS.md` says "Real test, once a smoke scene exists". The second judge (see the next
  section) failed the same run on #3 for that reason.
- **The judge varies.** The A runs are the same ones judged in round 2, where they scored
  7/20; here they scored 5/20.
  - The `consolidate-duplicates` A run scored 3/5, 3/5 and 0/5 across rounds 2, 3 and 4.
  - So per-assertion verdicts from one judge pass are noisy. The deterministic checks are not.
- **Cost and time:** the skill costs about 3.5 times as much and takes about 3.1 times as long
  per set-up. On the negative case it costs the same, because the skill is not loaded.

### 0.2.2 against the previous version

A second blinded judge compared each 0.2.2 C run with the previous C run on the same case.
The previous runs are 0.2.0 for three cases and 0.2.1 for `consolidate-duplicates`.

| Case | Previous | 0.2.2 | Judge prefers | Why |
|---|---|---|---|---|
| agents-md-existing | 5/5 | 5/5 | 0.2.2 | 6 catalogues instead of 3; a fuller dependency direction |
| new-godot-game | 5/5 | 4/5 | previous | 0.2.2 named a headless real test but created no scene for it; 0.2.0 created one and ran it |
| consolidate-duplicates | 5/5 | 5/5 | previous | 0.2.2 extended the export's size cap from GB to TB for every caller and flagged it, without waiting for the user; 0.2.1 kept the cap behind a parameter and pinned it |
| new-python-package | 4/4 | 4/4 | tie | Nearly identical |

The deterministic checks do not cover either regression.

### What the agent did without the skill

- **No folder catalogues and no catalogue check** in any of the four cases that wrote agent
  docs. It kept one root map or registry, the pattern that went stale in PalimTeX and weave-ime.
- **No development loop** in any of the three cases that wrote agent docs: no plan, test-first,
  review or verification step.
- **new-python-package:** `CLAUDE.md` was a markdown link to `AGENTS.md`, which Claude Code
  does not load.
- **consolidate-duplicates:**
  - wrote no agent docs;
  - left two size formatters;
  - fixed two bugs with no test for either;
  - reported no test counts.
- **agents-md-existing:** stated no dependency direction.

### What the skill changed (round 4)

- **Catalogues and the check:** every code folder got a catalogue and a `CLAUDE.md` import. The
  catalogue check was wired into the project's check command and seen red on an unlisted file.
- **Workflow wiring:** all four runs that loaded the skill named the user's installed skills for
  each stage, with a fallback rule. Three read `enabledPlugins` with the `grep` line that 0.2.2
  added. The fourth listed the plugin cache.
  - The skills named: superpowers, `andrej-karpathy-skills:karpathy-guidelines`,
    `mattpocock-skills`, `code-winnow`.
  - In round 3, one run read only the top of the settings file and missed them.
- **agents-md-existing:** the opponent's copy of the scoring rules was reported, not merged.
- **consolidate-duplicates:**
  - all four duplicate families were merged;
  - `'10.0 B'` was kept for the report through a `bytes_decimal` parameter and pinned;
  - the skip-list drift and the leftover `.tmp` file were fixed with tests seen failing first;
  - the two `journal_path` functions were kept apart and pinned;
  - tests went from 11 to 14;
  - the GB-to-TB change is the regression in the table above.

## Triggering

The 20 queries in [../trigger_queries.json](../trigger_queries.json) were each run once with
`claude -p`, with only this skill installed.

- **Mix:** 10 should trigger and 10 are near misses.
- **Split:** 12 are dev queries and 8 are holdouts.
- **Fixture:** queries about existing code get the `inventory-tool` fixture.

| Round | Description | Queries | Accuracy | Cost |
|---|---|---|---|---|
| 1 | 0.1.0 | first 14, empty workspace | 14/14 | $2.16 |
| 2 | 0.2.0 | 18, empty workspace / with fixtures | 17/18 / 17/18 | $2.76 / $3.55 |
| 3 | 0.2.1 | 20, with fixtures | 19/20 | $4.09 |
| **4** | **0.2.2** | **20, with fixtures** | **20/20** | $4.36 |

**The two queries that ask only for de-duplication** were also repeated. Counts are fired out
of runs:

| Query | Split | 0.2.0 | 0.2.1 | 0.2.2 |
|---|---|---|---|---|
| "this codebase is full of AI slop and copy-pasted utilities, can you restructure it and dedupe everything without breaking it" | dev | 0 of 9 | 1 of 4 | **4 of 5** |
| "Half the helpers in this repo are near-copies of each other from different agent sessions. Clean that up so there's one of each, and keep the tests green." | holdout | — | 2 of 4 | **3 of 5** |

- **Both are now at or above skill-skill's pass threshold of 0.5.** The samples are small.
- **What changed in the 0.2.2 description:**
  - it no longer summarises the steps;
  - "agents keep re-creating helpers" became part of the opening sentence;
  - the "Not for" list is shorter;
  - "even when it looks simple" goes before the reason.

  These changed together, so their effects cannot be separated.
- **Every miss looked the same.** The agent read the code, did the work itself and ended
  normally. No miss was cut short by the budget. Every run that fired loaded the skill within
  its first two tool calls.
- **All 10 near misses stayed quiet** in every round.

## Acceptance criteria ([../requirements.md](../requirements.md))

| # | Criterion | Result |
|---|---|---|
| 1 | C passes every check A fails, on the dev cases, with no regression | **Met** on 0.2.2. On the dev cases A fails 16 checks; C passes all 16, and every check A passes. |
| 2 | The negative case gets no agent docs and a scoped diff | **Met.** The skill was not loaded, and the diff is the one-line fix in both arms. |
| 3 | The skill validates | **Met.** `skills-ref validate build-essential` printed "Valid skill: build-essential", exit 0. This is the reference validator, installed from github.com/agentskills/agentskills (HEAD `83021e2b`) as skill-skill's `validation.md` directs. As a negative control, a copy with an unquoted `: ` in its description failed with "Invalid YAML in frontmatter". Rounds 2 and 3 had used the older PyPI package 0.1.1, which gave the same verdicts. |
| 4 | The bundled scripts' unit tests pass | **Met.** 26 tests pass with `python3 -m unittest discover -s tests`. |

## Open after round 4

1. **The length of the intro.** 0.2.2 cut the `SKILL.md` intro from 192 to 46 words.
   - **For the cut:** the deterministic checks did not move.
   - **Against it:** the version judge preferred the longer-intro runs on two cases. Each of
     those runs broke a rule that the steps still state and that the old intro also repeated:
     - "one real-test command" (N1);
     - "each caller's behaviour is kept unless a difference is decided" (E5).
   - With one run per case, this cannot be told apart from run-to-run variance.
2. **The holdout de-duplication query fires in 3 of 5 runs.** In the other two the agent
   de-duplicated on its own.
3. **`regression_test` in `small-bugfix` fails in both arms.** This is by design: the skill is
   not for single bug fixes. The rule belongs in the target project's `AGENTS.md`, which the
   skill writes.

Fixed in round 4: the search for installed skills now reads `enabledPlugins` itself (see "What
the skill changed").

## Changes made during the evaluation

All of these were re-graded on both arms. The details are in the requirements change log.

- **Scope widened** by the owner on 2026-12-02, during round 1: the skill became a general
  set-up for agent-assisted development that reuses existing skills.
  - Added R15–R17, the `workflow_wired` check and three rubric lines.
  - Added a pinning assertion to `consolidate-duplicates`.
- **Grader v3:**
  - root-level code files belong to the root `AGENTS.md`;
  - `tools/check.sh`-style commands count as check commands;
  - the `workflow_wired` check was added.
- **Grader v4:** a project `.venv` built inside the trial's temp folder is stale once copied
  out, because its `#!` lines point at the deleted folder. The commands now run in a scratch
  copy with the grader's venv. Only `new-python-package` C (round 2) changed: 8/9 → 9/9.
- **Trigger harness:** queries about existing code get a fixture repository, because in an
  empty workspace the agent stops to ask for the code.
- **Eval leak removed before round 2.** The consolidate reference had used the fixture's
  planted legitimate pair (`journal_path`) as its example, and the round-1 C run cited it. It
  now uses findings from PalimTeX.
- **Round 3** (approved by the owner): two holdout trigger queries were added before the run.
  The skill's name is masked in the judged files from this round on.
- **Round 4** (approved by the owner):
  - the 0.2.2 candidate made three changes:
    - a shorter description;
    - a shorter intro;
    - a direct `enabledPlugins` lookup in `workflow.md`;
  - all five C cases were re-run;
  - a second judge compared each run with the previous version;
  - the case order was changed so 2 cases swap X and Y relative to round 2, a partial check
    for position bias;
  - the switch to the Git skills-ref validator.

## Iteration history

| Round | Skill | C checks (A: 23/46) | Notes |
|---|---|---|---|
| 1 | 0.1.0 (`adaab939…`), dev cases only | 29/32 (A on the same cases: 16/32) | Missed the skip list. Merged a duplicate it had not been asked to merge. Wrote no workflow section, because that requirement was added mid-round. |
| 2 | 0.2.0 (`151b031f…`), all 5 cases | 44/46 | Added the workflow step, `--literals`, the drift table and characterization tests, and the "merge only when asked" gate. Removed the leak. Triggers 17/18. |
| 3 | 0.2.1 (`1bfae20b…`), 2 cases | 12/12 and 4/5 (45/46 with round 2) | Description names de-duplication first and gives the reason. E5: a parameter carries the caller's policy, never a copy of the owner's data. Triggers 19/20; the de-duplication query fired 1 of 4. |
| 4 | 0.2.2 (`2d150810…`), all 5 cases | 45/46 | Description 935 → 688 characters; intro 192 → 46 words; direct `enabledPlugins` lookup. Triggers 20/20; the de-duplication queries fired 4 of 5 and 3 of 5. The judge preferred the previous version on 2 of 4 cases. |

## Not measured or not verified

- **Variance:** one run per case per arm. Standard depth repeats each case 3 times. It would
  also settle item 1 above.
- **Models and agents:** only sonnet was run. Codex was not run; its `AGENTS.md` loading is
  taken from OpenAI's docs.
- **Whether the named skills then run well together** in a later session. The workflow
  section was graded as text.
- **Competition with the user's plugins.** The trigger eval loaded only this skill, against
  skill-skill's advice to run it among other skills.
- **Trigger runs per query:** one, not the 3 skill-skill asks for. Only the two de-duplication
  queries got repeats.
- **How closely the judge read.** Each judge made 2–4 tool calls. One verdict cited a file that
  does not exist. Blinding is imperfect: C workspaces contain `tools/check_catalogues.py`.
- **The dollar cost of the judge subagents** (about 700k tokens over rounds 2–4).
- **Measured spend:**
  - trials: $15.15 (A $1.36; C $2.88, $4.57, $1.63 and $4.71 in rounds 1–4);
  - trigger runs and repeats: $22.46.
