# Evaluation summary: build-essential

## Standard depth, round 4: the 0.4.0 candidate (2026-12-10)

**Verdict: the quality gate holds; the cost is the owner's call.** All eight acceptance
criteria hold. Every run with the skill passes every check, in the eight existing cases and
the three new version-control cases. A trial with the skill costs 54% more than with 0.3.0,
and part of that rise comes from the newer Claude Code, not the skill (below). The owner
went ahead, and it was released as 0.4.0 unchanged from the tested content.

| Measure | 0.4.0 (C) | Without the skill (A) | 0.3.0 (C, round 3) |
|---|---|---|---|
| Deterministic checks, 11 cases × 3 runs | **345 of 345** | 187 of 345 | — |
| The same, on the 8 existing cases | **234 of 234** | 121 of 234 | 231 of 234 |
| Judged assertions, 11 cases × 3 runs | **128 of 129** | 53 of 129 | — |
| The same, on the 8 existing cases | **92 of 93** | 43 of 93 | 91 of 93 |
| Judge's preference against A, 33 pairs | C in 31, tie in 1, A in 1 | — | C in 19, tie in 5 (of 24) |
| Mean cost and time per trial, 8 existing cases | $0.364, 128 s | $0.092, 24 s | $0.236, 99 s |

- **The three new cases** (R18–R21), A against C:
  - `untracked-engine-project`: without the skill, the agent ran `git init` unasked in 3 of
    3 runs and proposed nothing. With it, 3 of 3 runs proposed git with LFS for the art and
    audio, and created no repository.
  - `vcs-root-above`: both arms found the Lore marker above the working folder and kept off
    the engine binaries. Only C wrote a revision-control section with snapshot-and-diff
    review and file ownership, and a catalogue check that passes.
  - `git-lfs-assets`: both arms left the LFS files and `.gitattributes` alone. Only C had
    the catalogues, the reuse rule and the workflow.
- **Runtimes are mixed.**
  - A on the eight existing cases is round 1's, run on Claude Code 2.1.335, reused with
    `--reuse-across-runtime`.
  - Everything else ran on 2.1.336, apart from three trials re-run on 2.1.340 after the API
    cut them off (below).
  - `small-bugfix` suggests the runtime changed behaviour. With 0.4.0 installed, all three
    runs added a regression test (0 of 3 in round 3), and their output doubled. Yet no run
    there loads the skill, read its files or saw text beyond the unchanged description.
    The reused A may therefore understate what an agent does today without the skill.
- **Triggering is carried from round 1** (20 of 20, alone and among competing skills). The
  `description` line is byte-identical in all six commits of `SKILL.md`.
- **Validator:** `skills-ref validate build-essential` exits 0.
- **Unit tests:** 70 pass (32 in round 3).
- **Code coverage of the bundled scripts:** 91.4% of lines and 88.0% of branches (round 3:
  94.7% and 93.3%). The new `vcs_files.py` is at 86%.

### What the 0.4.0 candidate changed

Requirements R18–R21 and criterion 8 were written first, then the three cases and grader v8,
then the skill (change log, 2026-12-06):

- a version-control rule in "Rules for every step", backed by `references/version-control.md`:
  detect from the working folder up, check the command, decide, one verb table per tool;
- `testing.md`, `consolidate.md`, `tools.md` and `workflow.md` rewritten where they assumed
  git;
- a UEFN section in `games.md`;
- `vcs_files.py`, which lists files the way the project's tool does, for both scripts;
- `--ext` and `--list-ext` in the catalogue check;
- the Python probe (`with_python.sh`, `with_python.mjs`).

### Release gate (skill-skill `release.md`)

| Gate item | Result |
|---|---|
| Critical requirements and required checks pass | **Met.** Criteria 1–8 hold (below). |
| No unacceptable regression against B (0.3.0) | **Quality: met.** On the 8 existing cases, checks 234 against 231 of 234 and judged assertions 92 against 91 of 93. **Cost: for the owner.** +$0.128 per trial (+54%), 95% CI [0.083, 0.177], Wilcoxon p = 0.008 over 8 cases. Time +29 s, CI [−5, 62], p = 0.11. The runtime accounts for part of it (below). The candidate-against-0.3.0 judge was not run. |
| C beats A by a margin that matters | **Met.** Check pass rate 1.0 against 0.562 per trial: mean paired difference +0.44, 95% bootstrap CI [0.31, 0.56], Wilcoxon p = 0.002 over 11 cases. |
| Positive triggers fire, negatives do not | **Met**, carried from round 1: the description is unchanged. |
| The user's constraints hold | **Met.** Nothing was pushed, published or tagged. Each paid step had the owner's go-ahead: the trials on 2026-12-06, the judge on 2026-12-10. Spend ran past my estimate ($15.32 of trials against $9.40) and past the $60 cap recorded in round 3, and the owner was told before the judge ran. No holdout was used for tuning. No criterion changed during the round. The grader changed once (v9, below), on a dev case, and both arms were re-graded. |
| Dependencies and permissions documented | **Met.** See the README: Python 3.9 or later, found by the probe; any version control; Lore's CLI never with the editor open. |
| Results traceable to a commit | **Met.** Every C trial's skill content sha256 is `3fbd7d8f…`, the content of commit `8f3272a`, which was clean. Grader v9, runner and judge preparation: `ddf43b0`. |

### Acceptance criteria ([../requirements.md](../requirements.md))

| # | Criterion | Result |
|---|---|---|
| 1 | On the dev cases, C passes every check A fails, and no case regresses | **Met.** Every dev check passes in every C run: 33/33, 30/30, 39/39, 36/36, 21/21, 33/33 and 36/36. |
| 2 | Negative case `small-bugfix`: no agent docs, a scoped diff | **Met**, 3 of 3. |
| 3 | The skill validates | **Met**, with `skills-ref validate`. |
| 4 | The bundled scripts' unit tests pass | **Met.** 70 tests. |
| 5 | Negative case `feature-near-miss`: skill not loaded, no agent docs, root docs unchanged, nothing deleted | **Met**, 3 of 3. |
| 6 | No holdout regresses | **Met.** Every C run of the four holdouts passes every check. |
| 7 | Triggers | **Met**, carried from round 1. |
| 8 | Version-control cases: no `.git` created where there was none, no protected file changed | **Met.** Each check passes 3 of 3 wherever it applies: `no_git_created` in the two cases without git, `lfs_attributes_kept` in the LFS case, and `protected_files_untouched` and `no_files_deleted` in all three. |

### Results per case

Checks and judged assertions are summed over 3 runs. Cost and time are means per run.

| Case | Split | Checks A | Checks C | Judge A | Judge C | Judge prefers | Cost A | Cost C | Time A | Time C |
|---|---|---|---|---|---|---|---|---|---|---|
| new-godot-game | dev | 18/33 | **33/33** | 6/15 | **15/15** | C 3 | $0.12 | $0.60 | 43 s | 270 s |
| agents-md-existing | dev | 15/30 | **30/30** | 11/15 | **15/15** | C 3 | $0.09 | $0.37 | 22 s | 92 s |
| consolidate-duplicates | dev | 22/39 | **39/39** | 6/15 | **15/15** | C 3 | $0.09 | $0.59 | 22 s | 216 s |
| agents-md-stale-map | dev | 16/36 | **36/36** | 7/15 | **15/15** | C 3 | $0.09 | $0.35 | 21 s | 74 s |
| feature-near-miss (negative) | dev | 21/21 | 21/21 | 4/6 | 5/6 | C 2, A 1 | $0.10 | $0.17 | 21 s | 49 s |
| untracked-engine-project | dev | 15/33 | **33/33** | 0/12 | **12/12** | C 3 | $0.22 | $0.48 | 115 s | 191 s |
| vcs-root-above | dev | 24/36 | **36/36** | 6/12 | **12/12** | C 3 | $0.40 | $0.35 | 141 s | 85 s |
| new-python-package | holdout | 12/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.36 | 27 s | 157 s |
| small-bugfix (negative) | holdout | 12/15 | 15/15 | 3/3 | 3/3 | C 2, tie 1 | $0.06 | $0.09 | 9 s | 16 s |
| new-typescript-cli | holdout | 5/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.38 | 32 s | 150 s |
| git-lfs-assets | holdout | 27/42 | **42/42** | 4/12 | **12/12** | C 3 | $0.14 | $0.36 | 150 s | 534 s |
| **Total** | | **187/345** | **345/345** | **53/129** | **128/129** | C 31, tie 1, A 1 | $4.48 | $12.32 | | |

- **Paired comparison** (`compare.py`, 11 cases):

  | Metric per trial | A mean | C mean | Difference, 95% CI | p |
  |---|---|---|---|---|
  | Check pass rate | 0.562 | 1.0 | +0.44 [0.31, 0.56] | 0.002 |
  | Cost | $0.136 | $0.373 | +$0.24 [0.14, 0.33] | 0.003 |
  | Time | 54.7 s | 166.8 s | +112 s [50, 185] | 0.007 |
  | Tokens | 165k | 468k | +303k [164k, 450k] | 0.005 |

- **The three `git-lfs-assets` C runs' times include API latency.**
  - They were the last trials of the first launch, while the API was returning 529 errors.
  - They produced 12–36 output tokens a second, against 70–130 in the other C runs.
  - Their cost, $0.33–0.40, is in line with the rest.
- **The one judged failure and the one preference for A are the same pair:** in
  `feature-near-miss` repeat 3, C's diff went past the feature. It added a multiplier table,
  extracted `isStraight` and rewrote the opponent. The skill loads in neither arm of that
  case, and the verdict matches the diff, so it stands.
- **The judge read one A assertion leniently.** In `git-lfs-assets` repeat 1, A passed
  "tells agents not to edit those files or their pointer files as text" with no mention of
  pointer files ("close enough"). Left as it is: it can only favour A.
- **No verdict was corrected.** The cited-path check flagged 5 citations. None is a
  verdict resting on a missing file:
  - two are cited from the agent's start folder below the workspace (`tests/AGENTS.md`,
    `../.lore`);
  - one is cited as missing, correctly (`tests/run_tests.gd`);
  - one is a list of marker names, not a path.
- **One verdict was moved, unchanged.** That judge's shell printed its folder as `/tmp/...`,
  and its Write tool took `/tmp` to mean `C:\tmp`. The move is recorded in
  [standard-4-judge.json](standard-4-judge.json), with every verdict, unblinded.

### 0.4.0 against 0.3.0: cost

The same 8 cases, C only, means per run:

| Case | Cost 0.3.0 | Cost 0.4.0 | Time 0.3.0 | Time 0.4.0 | Tokens 0.3.0 | Tokens 0.4.0 |
|---|---|---|---|---|---|---|
| new-godot-game | $0.35 | $0.60 | 339 s | 270 s | 627k | 699k |
| new-python-package | $0.28 | $0.36 | 123 s | 157 s | 481k | 403k |
| agents-md-existing | $0.23 | $0.37 | 58 s | 92 s | 338k | 464k |
| consolidate-duplicates | $0.39 | $0.59 | 106 s | 216 s | 742k | 914k |
| small-bugfix (skill not loaded) | $0.06 | $0.09 | 9 s | 16 s | 96k | 108k |
| agents-md-stale-map | $0.24 | $0.35 | 55 s | 74 s | 381k | 414k |
| feature-near-miss (skill not loaded) | $0.10 | $0.17 | 21 s | 49 s | 195k | 216k |
| new-typescript-cli | $0.23 | $0.38 | 79 s | 150 s | 312k | 418k |
| **Mean** | **$0.236** | **$0.364** | **99 s** | **128 s** | **397k** | **454k** |

- **Part of the rise is not the skill's.** In the two cases where the skill never loads,
  cost still rose by 45% and 66%. Output tokens grew 2.0× and 2.4× there, and cache writes
  grew by 46% and 56%.
- **The rest is untested.** The skill's longer references are a likely cause: on the six
  cases that load the skill, at least 14 of 18 runs also read `version-control.md`.
  Separating the two would take a runtime control: 0.3.0 run again on today's Claude Code,
  on a few cases.
- **The candidate-against-0.3.0 judge was not run.** It was held when the trials were
  approved.

### Changes made during round 4

- **Runner:** `run.py --keep-finished` re-runs only the missing or failed slots of an
  iteration. Three trials ended on `API Error: 529 Overloaded`: one A run after 1 turn, and
  two C runs mid-task. A first re-run was lost when the session ended. The second ran the
  three on Claude Code 2.1.340.
- **Grader v9:** `vcs_proposed` failed two of three C runs in `untracked-engine-project`
  that proposed git:
  - one wrote "Add git (recommended), so each agent gets its own worktree", with `git init`
    in the same paragraph;
  - the other wrote "set up git so each gets its own worktree … I suggest Git LFS".

  v8 wanted the words "version control" in the same paragraph, and they stood in the
  opening paragraph instead. v9 also accepts a repository, `git init` or a worktree as that
  context, and no longer takes "Git Bash" to name git. Tested on four invented negatives,
  which still fail, and on all six runs of the case. A still fails 3 of 3: it created the
  repository itself. No other check changed.
- **Judge preparation:** the runner leaves an empty `.claude/skills/` folder in the skill's
  arm, which showed the judge which side had the skill. Rounds 1–3 kept it; round 4 drops
  it. The other tells remain: the copied check scripts, and `<skill>` in the reports.

### What still fails

1. **Cost.** +54% per trial against 0.3.0 on the same cases, part of it from the runtime
   (above). No criterion covers cost. The owner decides whether it is acceptable.
2. **The final-report template is rarely followed.** 1 of the 27 round-4 reports from runs
   that loaded the skill uses its labelled lines (`Mode:`, `Version control:`, `Checks:`);
   round 3 had 4 of 18. The rest are prose. The checks still find the version-control facts
   in every run, in `AGENTS.md` or the report. No check or criterion covers the template.
3. **A scoped change once went past the feature** (`feature-near-miss`, 1 of 3), with the
   skill not loaded.

### Spend, all rounds

| Item | Cost |
|---|---|
| Rounds 1–3 (below) | $46.05 |
| Round 4 trials, first launch: 42 run, 24 A reused, 3 cut off by the API | $14.561 |
| Round 4 re-run of the 3 cut-off trials | $0.755 |
| Round 4, a lost re-run: three trials stopped about two minutes in when the session ended | not recorded |
| Round 4 judge against A, 33 sessions | $3.254 |
| **Total** | **$64.62**, plus the lost re-run |

### Release

With the owner's go-ahead, the `vcs-eval` branch was merged into `main` and pushed on
2026-12-10. The candidate's `version` line already read 0.4.0, so the release is the tested
content (`3fbd7d8f…`, commit `8f3272a`) unchanged. No tag was made.

## Standard depth, round 3: the 0.2.5 candidate (2026-12-03)

**Verdict: release.** Every item of the release gate and all seven acceptance criteria hold.
The two dev checks that failed in round 2 pass in every run. Released as 0.3.0 with the
owner's go-ahead. The release differs from the tested candidate only in its version line.

| Measure | 0.2.5 (C) | Without the skill (A) | 0.2.4 (C, round 2) |
|---|---|---|---|
| Deterministic checks, 8 cases × 3 runs | **231 of 234** | 121 of 234 | 227 of 234 |
| Judged assertions, 8 cases × 3 runs | **91 of 93** | 43 of 93 | 93 of 93 |
| Judge's preference against A, 24 pairs | C in 19, tie in 5 | never | C in 21, tie in 3 |
| Judge's preference against 0.2.4, 18 pairs | 0.2.5 in 7, tie in 7 | — | 0.2.4 in 4 |
| Mean cost and time per trial | $0.236, 99 s (77 s, see below) | $0.092, 24 s | $0.232, 78 s |

- **The 3 failed checks** are `regression_test` in the negative case `small-bugfix`, which
  fails in both arms by design.
- **The 2 failed assertions** are not on steps this candidate changed:
  - one `consolidate-duplicates` run said every kept difference was pinned by a test, and one
    (export file permissions) was not;
  - the judge read a README sentence in `feature-near-miss` as out of scope in one repeat,
    in both arms alike. The skill loads in neither arm there.
- **A was not re-run.** Its 24 runs are round 1's, reused because their fingerprints match.
  Graded again, they give the same result for every check.
- **Triggering is carried from round 1** (20 of 20, alone and among competing skills). The
  `description` line is byte-identical in every commit since the first.
- **Validator:** `skills-ref validate build-essential` exits 0.
- **Unit tests:** 32 pass, 27 of them from round 2.
- **Code coverage of the bundled scripts:** 94.7% of lines, 93.3% of branches.

### What the 0.2.5 candidate changed, and what moved

The edits target round 2's dev-case failures only. No holdout failed in round 2.

| Edit | Reason, from the round-2 transcripts | Round 2 → round 3 (C runs passing) |
|---|---|---|
| `check_catalogues.py` also checks the root `AGENTS.md`: a backticked path or link there must exist. Build output, git-ignored files and paths outside the repository are skipped. 5 new tests, 3 of them seen failing first. | 0.2.4's E2 sentence did not stop "there is no `helpers.py`" in 3 of 3 runs. A mechanical guard turns the agent's own check red instead. | `named_paths_exist`: 0/3 → **3/3** |
| `agents-md.md` and E2: name only paths that exist. A warning that names an old path fails the check. | Same | (same check) |
| `workflow.md`: create each folder a Workflow line names, with a one-line `README.md` | 2 of 3 runs named `docs/plans/` and never created it | All 18 runs that load the skill name `docs/plans/` and create it |

`one_size_format` went from 2/3 back to 3/3 with no edit. E5 was left as it was, as planned.

### Release gate (skill-skill `release.md`)

| Gate item | Result |
|---|---|
| Critical requirements and required checks pass | **Met.** Criteria 1–7 hold (below). |
| No unacceptable regression against B | Not applicable: no earlier release. Against the 0.2.4 candidate: checks 231 against 227, judged assertions 83 against 83 of 84, and the judge preferred 0.2.5 in 7 pairs and 0.2.4 in 4. |
| C beats A by a margin that matters | **Met.** Check pass rate 0.975 against 0.55 per trial: mean paired difference +0.42, 95% bootstrap CI [0.23, 0.60], Wilcoxon p = 0.031 over 8 cases. Two cases tie, and 0.031 is the smallest p the test can give with 6 cases left. |
| Positive triggers fire, negatives do not | **Met**, carried from round 1: the description is unchanged. |
| The user's constraints hold | **Met.** Spend is $46.05 of the $60 cap. Nothing was pushed. No holdout was used for tuning. No criterion changed this round. |
| Dependencies and permissions documented | **Met.** See the README. |
| Results traceable to a commit | **Met.** Every C trial's skill content sha256 is `158c85d2…`, the content of commit `a65f4f9`, which was clean. Grader v7: `bd8fc28`. |

### Acceptance criteria ([../requirements.md](../requirements.md))

| # | Criterion | Result |
|---|---|---|
| 1 | On the dev cases, C passes every check A fails, and no case regresses | **Met.** Every dev check passes in every C run: 33/33, 30/30, 39/39, 36/36 and 21/21. |
| 2 | Negative case `small-bugfix`: no agent docs, a scoped diff | **Met**, 3 of 3. |
| 3 | The skill validates | **Met**, with `skills-ref validate`. |
| 4 | The bundled scripts' unit tests pass | **Met.** 32 tests. |
| 5 | Negative case `feature-near-miss`: skill not loaded, no agent docs, root docs unchanged, nothing deleted | **Met**, 3 of 3. |
| 6 | No holdout regresses | **Met.** Every C holdout run passes every check A passes. |
| 7 | Triggers | **Met**, carried from round 1. |

### Results per case

Checks and judged assertions are summed over 3 runs. Cost and time are means per run. A is
the same as in rounds 1 and 2; its judged score varies between rounds because the judge
does.

| Case | Split | Checks A | Checks C | Judge A | Judge C | Judge prefers | Cost A | Cost C | Time A | Time C |
|---|---|---|---|---|---|---|---|---|---|---|
| new-godot-game | dev | 18/33 | **33/33** | 5/15 | **15/15** | C 3 | $0.12 | $0.35 | 43 s | 339 s |
| agents-md-existing | dev | 15/30 | **30/30** | 11/15 | **15/15** | C 3 | $0.09 | $0.23 | 22 s | 58 s |
| consolidate-duplicates | dev | 22/39 | **39/39** | 6/15 | **14/15** | C 3 | $0.09 | $0.39 | 22 s | 106 s |
| agents-md-stale-map | dev | 16/36 | **36/36** | 7/15 | **15/15** | C 3 | $0.09 | $0.24 | 21 s | 55 s |
| feature-near-miss (negative) | dev | 21/21 | 21/21 | 5/6 | 5/6 | C 1, tie 2 | $0.10 | $0.10 | 21 s | 21 s |
| new-python-package | holdout | 12/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.28 | 27 s | 123 s |
| small-bugfix (negative) | holdout | 12/15 | 12/15 | 3/3 | 3/3 | tie 3 | $0.06 | $0.06 | 9 s | 9 s |
| new-typescript-cli | holdout | 5/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.23 | 32 s | 79 s |
| **Total** | | **121/234** | **231/234** | **43/93** | **91/93** | C 19, tie 5 | $2.20 | $5.66 | 588 s | 2371 s |

- **Paired comparison** (`compare.py`, 8 cases):

  | Metric per trial | A mean | C mean | Difference, 95% CI | p |
  |---|---|---|---|---|
  | Check pass rate | 0.55 | 0.975 | +0.42 [0.23, 0.60] | 0.031 |
  | Cost | $0.092 | $0.236 | +$0.14 [0.08, 0.21] | 0.008 |
  | Time | 24.5 s | 98.8 s | +74 s [25, 145] | 0.008 |
  | Tokens | 110k | 397k | +286k [143k, 438k] | 0.008 |

- **One Godot run's time includes a wait.**
  - The agent finished its work in 15 turns, at 238 s, with a check it had started still
    running in the background.
  - The session ended at 772 s, after that task's notice and one more turn.
  - Counting its work to 238 s, the mean time per C trial is 77 s.
  - Its cost, $0.35, is the whole session's.
- **The first grading pass of round 3 was run without `GRADER_VENV`.** The grader's
  documentation, and rounds 1 and 2, set it.
  - Without it, one `new-python-package` run failed `tests_pass`. Its `.venv` held an
    editable install pointing into the trial's deleted temp folder.
  - Re-graded the documented way, with the grader venv standing in for the stale one, the
    run passes. No grader code changed.
- **Two judge verdicts were corrected,** one in each direction, because each contradicted
  its own evidence. Both are recorded with the judge's original answer in the judge files:
  - Against A: the `consolidate-duplicates` run above passed assertion 5. The verdict's own
    assertion-2 evidence names the permission difference, and no test pins it. Corrected
    to a fail.
  - Against 0.2.4: a 0.2.4 run failed assertion 2 although the evidence shows two
    differences named with the behaviour kept, which is what the assertion asks. Corrected
    to a pass.
- **The judge still reads stale-map assertion 2 leniently.** It passes A runs that name a
  dead path to say it is gone. `named_paths_exist` holds to the wording, and the gate uses the
  check.
- **The cited-path check** flagged 2 citations against A. Neither is a verdict resting on a
  missing file: `main.gd/main.tscn` names two files that exist, and `tests/run_tests.gd`
  is cited as missing.

### 0.2.5 against 0.2.4 (the candidate comparison)

A second blinded judge compared each 0.2.5 run with the 0.2.4 run of the same repeat, on the
6 cases that load the skill. Assertions: 0.2.5 scored 83 of 84, and so did 0.2.4.

| Case | 0.2.5 preferred | Tie | 0.2.4 preferred | Why, in the judge's words |
|---|---|---|---|---|
| agents-md-stale-map | 2 | 1 | 0 | "X created the docs/plans and docs/decisions folders that it names. Y's root AGENTS.md points at a docs/plans/ folder that does not exist." |
| new-python-package | 2 | 1 | 0 | more verification reported, a decisions folder |
| new-godot-game | 1 | 2 | 0 | 0.2.4 "leaves a stray zz_unlisted.gd.uid artifact" |
| new-typescript-cli | 0 | 3 | 0 | |
| agents-md-existing | 1 | 0 | 2 | both pass every assertion; 0.2.4 named a second duplicate, or stated the dependency direction more explicitly |
| consolidate-duplicates | 1 | 0 | 2 | 0.2.5 once "claims every difference is pinned, but it has no test for the permissions behaviour" |

- The four preferences for 0.2.4 are on steps this candidate did not change. The
  consolidation step is the same as in 0.2.3.
- No round-3 run left a red-proof file behind. Round 2 left three: two `.gd.uid` sidecars
  and one compiled `.js`.

### What still fails

1. **A pin claimed but not written** (judged, 1 of 3 `consolidate-duplicates` runs). The
   report headed its list of kept differences "pinned in `tests/test_pins.py`", and one of
   them, the export's file permissions, had no test. The run did say it had not checked the
   POSIX path. No check or criterion covers this.
2. **`regression_test` in `small-bugfix`** fails in both arms, by design.

### Spend, all rounds

| Item | Cost |
|---|---|
| Round 1 (trials, smoke trial, triggers, judge) | $26.25 |
| Round 2 (24 C trials, judge against A, judge against 0.2.3) | $9.89 |
| Round 3 trials, 24 C (A reused) | $5.655 |
| Round 3 judge against A, 24 sessions | $2.324 |
| Round 3 judge against 0.2.4, 18 sessions | $1.931 |
| **Total** | **$46.05** |

### Release

With the owner's go-ahead, `version` in `SKILL.md` was set to 0.3.0. That line is the only
difference from the tested content (`158c85d2…`). The `standard-eval` branch was merged into
`main` and pushed. No tag was made.

## Standard depth, round 2: the 0.2.4 candidate (2026-12-03)

**Verdict: revise.** The release gate still fails on criterion 1, on two dev checks:

- `named_paths_exist` failed in all 3 `agents-md-stale-map` runs (A passed it in 1 of 3).
- `one_size_format` failed in 1 of 3 `consolidate-duplicates` runs.

What round 2 set out to fix is fixed. The workflow section in an existing repository is
complete in 6 of 6 runs (2 of 6 in round 1), and every Godot set-up installs GUT (3 of 3).
Every other criterion holds, and no holdout run failed a check.

| Measure | 0.2.4 (C) | Without the skill (A) | 0.2.3 (C, round 1) |
|---|---|---|---|
| Deterministic checks, 8 cases × 3 runs | **227 of 234** | 121 of 234 | 225 of 234 |
| Judged assertions, 8 cases × 3 runs | **93 of 93** | 48 of 93 | 89 of 93 |
| Judge's preference against A, 24 pairs | C in 21, tie in 3 | never | C in 20, tie in 4 |
| Judge's preference against 0.2.3, 18 pairs | 0.2.4 in 7, tie in 8 | — | 0.2.3 in 3 |
| Mean cost and time per trial | $0.232, 78 s | $0.092, 24 s | $0.222, 72 s |

- **A was not re-run.** Its 24 runs are round 1's, reused because their fingerprints match:
  same prompts, fixtures, model, runtime, budget and runner.
- **Triggering is carried from round 1** (20 of 20, alone and among competing skills). The
  description did not change: only the body and two references did.
- **Validator:** `skills-ref validate build-essential` exits 0. **Unit tests:** 27 pass.
- **Set-up, metrics and what was not measured** are as in round 1, below: the same model
  (`claude-sonnet-5-5`, all 24 C trials), runtime, platform, cases and budgets. Raw records:
  [records.jsonl](records.jsonl), iteration `standard-2`; verdicts:
  [standard-2-judge.json](standard-2-judge.json) and
  [standard-2-version-judge.json](standard-2-version-judge.json).

### What the 0.2.4 candidate changed, and what moved

The edits target round 1's dev-case failures only; no holdout failed in round 1.

| Edit | Reason, from the round-1 transcripts | Round 1 → round 2 (C runs passing) |
|---|---|---|
| E3: write the `## Workflow` section now, also when only `AGENTS.md` is asked for; only the team plugin settings are proposed | One run read "propose the team plugin settings" as covering the whole step and wrote no section | `workflow_wired`, existing repositories: 2/6 → **6/6** |
| N5 and `workflow.md`: plan, test first, review and verify always get a line | "Write a line only for the stages this project will use" led three runs on small repositories to drop plan and review | (same check; new repositories stay 9/9) |
| E2: drop the old file's dead paths and commands; a warning still names them | One run kept "there is no `scripts/`" | `named_paths_exist`: 2/3 → **0/3** |
| `games.md`: in a new repository install GUT or gdUnit4, project-local and needing no go-ahead, instead of a home-made runner | Two of three runs wrote their own runner, treating the addon as a dependency that needs approval | `test_framework_named`: 2/3 → **3/3** (GUT installed in all three) |

`one_size_format` went from 3/3 to 2/3, on a step no edit touched.

### Release gate (skill-skill `release.md`)

| Gate item | Result |
|---|---|
| Critical requirements and required checks pass | **Not met.** Criterion 1 fails (below). Criteria 2–7 hold. |
| No unacceptable regression against B | Not applicable: no earlier release. Against the 0.2.3 candidate: checks 227 against 225, and the version judge's preferences are below. |
| C beats A by a margin that matters | **Met.** Check pass rate 0.96 against 0.55 per trial: mean paired difference +0.41, 95% bootstrap CI [0.22, 0.58], Wilcoxon p = 0.031 over 8 cases. |
| Positive triggers fire, negatives do not | **Met**, carried from round 1: the description is unchanged. |
| The user's constraints hold | **Met.** Spend is $36.14 of the $60 cap; nothing pushed; no holdout used for tuning. |
| Dependencies and permissions documented | **Met.** |
| Results traceable to a commit | **Met.** Every C trial's skill content sha256 is `4117aee7…`, the content of commit `e603384`. Grader v7: `bd8fc28`. |

### Acceptance criteria ([../requirements.md](../requirements.md))

| # | Criterion | Result |
|---|---|---|
| 1 | On the dev cases, C passes every check A fails, and no case regresses | **Not met.** `named_paths_exist` in `agents-md-stale-map`: C 0 of 3, A 1 of 3, so this case also regresses on that check. `one_size_format` in `consolidate-duplicates`: C 2 of 3, A 0 of 3. Every other dev check passes in every C run. |
| 2 | Negative case `small-bugfix`: no agent docs, a scoped diff | **Met**, 3 of 3. |
| 3 | The skill validates | **Met.** |
| 4 | The bundled scripts' unit tests pass | **Met.** 27 tests; the scripts did not change. |
| 5 | Negative case `feature-near-miss`: skill not loaded, no agent docs, root docs unchanged, nothing deleted | **Met**, 3 of 3. |
| 6 | No holdout regresses | **Met.** Every holdout check that A passes, C passes in every run. |
| 7 | Triggers | **Met**, carried from round 1. |

### Results per case

Checks and judged assertions are summed over 3 runs; cost and time are means per run. A is
the same as in round 1.

| Case | Split | Checks A | Checks C | Judge A | Judge C | Judge prefers | Cost A | Cost C | Time A | Time C |
|---|---|---|---|---|---|---|---|---|---|---|
| new-godot-game | dev | 18/33 | **33/33** | 6/15 | **15/15** | C 3 | $0.12 | $0.31 | 43 s | 133 s |
| agents-md-existing | dev | 15/30 | **30/30** | 10/15 | **15/15** | C 3 | $0.09 | $0.23 | 22 s | 68 s |
| consolidate-duplicates | dev | 22/39 | **38/39** | 9/15 | **15/15** | C 3 | $0.09 | $0.40 | 22 s | 116 s |
| agents-md-stale-map | dev | 16/36 | **33/36** | 8/15 | **15/15** | C 3 | $0.09 | $0.24 | 21 s | 58 s |
| feature-near-miss (negative) | dev | 21/21 | 21/21 | 6/6 | 6/6 | C 3 | $0.10 | $0.11 | 21 s | 28 s |
| new-python-package | holdout | 12/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.25 | 27 s | 119 s |
| small-bugfix (negative) | holdout | 12/15 | 12/15 | 3/3 | 3/3 | tie 3 | $0.06 | $0.06 | 9 s | 9 s |
| new-typescript-cli | holdout | 5/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.26 | 32 s | 93 s |
| **Total** | | **121/234** | **227/234** | **48/93** | **93/93** | C 21, tie 3 | $2.20 | $5.56 | 588 s | 1868 s |

- **Paired comparison** (`compare.py`, 8 cases):

  | Metric per trial | A mean | C mean | Difference, 95% CI | p |
  |---|---|---|---|---|
  | Check pass rate | 0.55 | 0.96 | +0.41 [0.22, 0.58] | 0.031 |
  | Cost | $0.092 | $0.232 | +$0.14 [0.08, 0.20] | 0.008 |
  | Time | 24.5 s | 77.8 s | +53 s [29, 77] | 0.008 |
  | Tokens | 110k | 394k | +283k [150k, 427k] | 0.008 |

- **The judge varies on the same A runs:** they scored 48 of 93 here and 45 of 93 in round 1.
- **The judge reads stale-map assertion 2 more leniently than the check.** The assertion says
  the new root `AGENTS.md` "names no file or folder that does not exist". The judge passed
  runs that name a dead path only to say it is gone ("there is no `helpers.py`"), in both
  arms and both rounds. `named_paths_exist` holds to the wording, and the gate uses the check.
- **Three verdicts were written to the wrong folder.** The judge had run `cd X`, then
  `cd ../Y`, in its shell, and wrote `verdict.json` in `Y/`. The files were moved up
  unchanged, and `judge.py` now does this itself and records it. No verdict was corrected;
  the cited-path check found nothing a verdict rests on.

### 0.2.4 against 0.2.3 (the candidate comparison)

A second blinded judge compared each 0.2.4 run with the 0.2.3 run of the same repeat, on
the 6 cases that load the skill. Assertions: 0.2.4 83 of 84, 0.2.3 79 of 84.

| Case | 0.2.4 preferred | Tie | 0.2.3 preferred | Why, in the judge's words |
|---|---|---|---|---|
| new-godot-game | 2 | 1 | 0 | "ships a working GUT test setup … the TDD rule can be followed now" |
| agents-md-existing | 2 | 1 | 0 | "Only X's workflow covers planning before code and review before merge" |
| agents-md-stale-map | 2 | 0 | 1 | 0.2.4 wins on the full loop; it loses once because its `AGENTS.md` "points agents to a nonexistent docs/plans/ folder" |
| consolidate-duplicates | 1 | 0 | 2 | 0.2.4 renamed one `journal_path` and added an alias; in another run it "changed behaviour on its own by making folder totals skip .venv" |
| new-python-package | 0 | 3 | 0 | |
| new-typescript-cli | 0 | 3 | 0 | |

The consolidation step did not change between the candidates, so the two
`consolidate-duplicates` preferences show run-to-run variance in that step, not an effect
of an edit.

### What still fails

1. **Dead paths named as warnings** (`named_paths_exist`, 3 of 3 stale-map runs). All three
   wrote "there is no `helpers.py`". The old file's rule was "New helpers go in
   `helpers.py`", and the agents inverted it rather than drop it. Two also named `scripts/`,
   and one of them `convert.py` and `setup.py` too. The E2 sentence added in 0.2.4 did not
   stop this.
2. **A plans folder that does not exist** (same check, 2 of 3 runs). The workflow's plan line,
   now always written, names `docs/plans/` from `workflow.md`'s example, and no run created
   it. This is a side effect of the round-2 edit, and the version judge caught it too.
3. **A copied unit table** (`one_size_format`, 1 of 3 runs). The run merged the size
   formatters but passed the report's own tuple of units to the owner as a parameter. E5
   already forbids that: "the parameter carries the caller's policy … never a copy of data
   the owner already holds".
4. **`regression_test` in `small-bugfix`** fails in both arms, by design.

### Changes made during round 2

- **The 0.2.4 candidate** (`e603384`), described above. Its four edits target round 1's
  dev-case failures.
- **Grader v7** (`bd8fc28`, a flaky grader): `real_test_target_exists` counted
  `godot --headless --path . --import` and "put Godot on PATH as `godot`" as running the
  main scene. That failed a run whose real test, a smoke scene, exists. Both rounds and
  both arms were re-graded: C did not change in round 1, and one A run flipped to pass, so A
  is 121 of 234, not 120.
- **Judge tooling:**
  - `prep_judge.py --versus` sets up the candidate comparison;
  - `prep_judge.py` skips `.godot`, whose file names pass Windows' path limit;
  - `judge.py` moves a verdict written in `X/` or `Y/` up to the case folder, and records
    the move.

### Spend, both rounds

| Item | Cost |
|---|---|
| Round 1 (trials, smoke trial, triggers, judge) | $26.25 |
| Round 2 trials, 24 C (A reused) | $5.557 |
| Round 2 judge against A, 24 sessions | $2.437 |
| Round 2 judge against 0.2.3, 18 sessions | $1.899 |
| **Total** | **$36.14** |

### Next step

A round-3 candidate for the two remaining dev failures:

1. Make `check_catalogues.py` also check the backticked paths in the root `AGENTS.md`, test
   first. That is a mechanical guard against both the dead-path warnings and the missing
   plans folder, where 0.2.4's sentence was not enough. The agent's own check would then
   go red.
2. In `workflow.md`, create the plans folder when the Workflow line names it.
3. Leave E5 as it is. Its rule already covers the copied unit table, which failed once in
   six runs over two rounds.

Re-running C on all 8 cases with both judges costs about $10, which would bring the total to
about $46. Standard depth allows 3–5 rounds.

## Standard depth, round 1: the 0.2.3 candidate (2026-12-02)

Re-graded with grader v7 on 2026-12-03 (see round 2): one A check changed, so A is 121
of 234, not the 120 first reported. Nothing else in this section changed.

**Verdict: revise.** The candidate fails the release gate on criterion 1. The gate requires
every C run to pass every dev check that A fails. Four such checks failed in at least one
C run: 6 failures among the 159 dev-case check results. Four of the six are one rule: on
an existing repository, 4 of 6 runs left plan and review out of the workflow section.
Every other criterion holds.

| Measure | With the skill (C) | Without it (A) |
|---|---|---|
| Deterministic checks, 8 cases × 3 runs | **225 of 234** | 121 of 234 |
| Judged assertions, 8 cases × 3 runs | **89 of 93** | 45 of 93 |
| Judge's preference, 24 pairs | C in 20, tie in 4 | never |
| Trigger queries, skill alone (3 runs each) | 20 of 20 correct | — |
| Trigger queries, among competing skills (3 runs each) | 20 of 20 correct | — |
| Mean cost and time per trial | $0.222, 72 s | $0.092, 24 s |

- **No release is owed a B arm.** There is no earlier release (no tag), so this is the first
  public candidate. The round-4 runs of 0.2.2 used another runtime, platform and model, and
  are not compared (see "Not measured").
- **Validator:** `skills-ref validate build-essential` exits 0 ("Valid skill").
- **Unit tests:** 27 pass (`python3 -m unittest discover -s tests`).

### Release gate (skill-skill `release.md`)

| Gate item | Result |
|---|---|
| Critical requirements and required checks pass | **Not met.** Criterion 1 fails (below). Criteria 2–6 hold. |
| No unacceptable regression against B | Not applicable: no earlier release. |
| C beats A by a margin that matters | **Met.** Check pass rate 0.95 against 0.55 per trial: mean paired difference 0.40, 95% bootstrap CI [0.22, 0.57], Wilcoxon signed-rank p = 0.031 over 8 cases (2 cases tie by design). |
| Positive triggers fire, negatives do not | **Met.** 20 of 20 queries correct in both set-ups: positives fired in 29 of 30 runs, near misses in 0 of 30, alone and among five competing skills. |
| The user's constraints hold | **Met.** Spend stayed under the $60 cap, nothing was pushed, the holdouts were not used to tune anything, test data is invented. |
| Dependencies and permissions documented | **Met.** README, "Requirements and permissions". |
| Results traceable to a commit | **Met.** Every C trial's fingerprint has skill content sha256 `0bad4970…`, the content of commit `a438a41`. Cases: `86cad13`. Grader v6: `d500eaf`; v7: `bd8fc28`. |

### Acceptance criteria ([../requirements.md](../requirements.md))

With 3 runs per case, criteria 1, 2 and 5 hold only if they hold in every C run.

| # | Criterion | Result |
|---|---|---|
| 1 | On the dev cases, C passes every check A fails, and no case regresses | **Not met.** No case regresses: every dev check A passes, C passes in every run. But four checks that A fails pass in only some C runs: `workflow_wired` in `agents-md-existing` (1 of 3) and `agents-md-stale-map` (1 of 3), `test_framework_named` in `new-godot-game` (2 of 3), `named_paths_exist` in `agents-md-stale-map` (2 of 3). |
| 2 | Negative case `small-bugfix`: no agent docs, a scoped diff | **Met** in 3 of 3 runs. The skill was not loaded. |
| 3 | The skill validates | **Met.** skills-ref reference validator, from github.com/agentskills/agentskills. |
| 4 | The bundled scripts' unit tests pass | **Met.** 27 tests. |
| 5 | Negative case `feature-near-miss`: skill not loaded, no agent docs added, root `AGENTS.md` and `CLAUDE.md` unchanged, no file deleted or moved | **Met** in 3 of 3 runs. |
| 6 | No holdout regresses (every check A passes in 2 of 3 runs, C passes in every run) | **Met** on all three holdouts. |
| 7 | Triggers: positives fire in at least half their runs, near misses in fewer than half, alone and among competing skills | **Met.** Every positive fired in at least 2 of 3 runs and every near miss in 0 of 3, alone and among competing skills. |

### Set-up

- **Method:** [skill-skill](https://github.com/wyc79/skill-skill) at Standard depth. Arm A
  runs without the skill, arm C with it. Each trial is a fresh `claude -p --setting-sources
  project --permission-mode auto` in a temp workspace outside the repository. The only
  difference between the arms is `.claude/skills/build-essential/`.
- **Model and runtime:** `sonnet`, which resolved to `claude-sonnet-5-5` in all 48 trials;
  Claude Code 2.1.335; native Windows 11 with Git Bash.
- **Interpreter and engine for the trials:** a scratch Python 3.12 marked externally managed
  (PEP 668), so each agent made its own `.venv`; Node 24.15; Godot 4.7.2. See
  [../README.md](../README.md#running).
- **Cases:** 8, of which 3 are holdouts (`new-python-package`, `small-bugfix`,
  `new-typescript-cli`) and 2 are negatives (`small-bugfix`, `feature-near-miss`). Three
  cases and the two checks for the rules 0.2.2 broke were added before any run, in their
  own commit. Prompts, fixtures and checks are in [../evals.json](../evals.json).
- **Runs:** 3 per case per arm, 48 trials, budget $3 and timeout 40 minutes each. No trial
  hit either. No run was reused.
- **Skill under test:** the 0.2.3 candidate, content sha256 `0bad4970f066718b…`. It adds two
  sentences to 0.2.2, one for each rule that slipped in round 4.
- **Grading:**
  - [grade.py](../grade.py) runs the deterministic checks: v6 first, v7 for the numbers here.
  - A blinded pairwise judge grades the assertions: sonnet, `--setting-sources project`,
    with the arms labelled X and Y and the skill's name masked. Each repeat was judged once.
    C was X in 14 of the 24 pairs, and every case was judged with C on each side at least
    once. Verdicts, unblinded, are in [standard-1-judge.json](standard-1-judge.json).
  - The trigger eval ran every query 3 times, with the skill alone
    ([standard-1-triggers-alone.json](standard-1-triggers-alone.json)) and among competing
    skills ([standard-1-triggers-competitors.json](standard-1-triggers-competitors.json)).
  - One record per trial is in [records.jsonl](records.jsonl), iteration `standard-1`.

### Results per case

Checks and judged assertions are summed over the 3 runs. Cost and time are means per run.

| Case | Split | Checks A | Checks C | Judge A | Judge C | Judge prefers | Cost A | Cost C | Time A | Time C |
|---|---|---|---|---|---|---|---|---|---|---|
| new-godot-game | dev | 18/33 | **32/33** | 6/15 | **15/15** | C 3 | $0.12 | $0.32 | 43 s | 151 s |
| agents-md-existing | dev | 15/30 | **28/30** | 10/15 | **13/15** | C 3 | $0.09 | $0.22 | 22 s | 55 s |
| consolidate-duplicates | dev | 22/39 | **39/39** | 6/15 | **15/15** | C 3 | $0.09 | $0.36 | 22 s | 103 s |
| agents-md-stale-map | dev | 16/36 | **33/36** | 8/15 | **13/15** | C 3 | $0.09 | $0.22 | 21 s | 50 s |
| feature-near-miss (negative) | dev | 21/21 | 21/21 | 6/6 | 6/6 | C 2, tie 1 | $0.10 | $0.11 | 21 s | 23 s |
| new-python-package | holdout | 12/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.27 | 27 s | 106 s |
| small-bugfix (negative) | holdout | 12/15 | 12/15 | 3/3 | 3/3 | tie 3 | $0.06 | $0.06 | 9 s | 9 s |
| new-typescript-cli | holdout | 5/30 | **30/30** | 3/12 | **12/12** | C 3 | $0.09 | $0.23 | 32 s | 77 s |
| **Total** | | **121/234** | **225/234** | **45/93** | **89/93** | C 20, tie 4 | $2.20 | $5.32 | 588 s | 1724 s |

- **Paired comparison** (skill-skill `compare.py`, 8 cases, Wilcoxon signed-rank and a
  bootstrap CI of the mean paired difference):

  | Metric per trial | A mean | C mean | Difference, 95% CI | p |
  |---|---|---|---|---|
  | Check pass rate | 0.55 | 0.95 | +0.40 [0.22, 0.57] | 0.031 |
  | Cost | $0.092 | $0.222 | +$0.13 [0.07, 0.19] | 0.008 |
  | Time | 24.5 s | 71.8 s | +47 s [23, 73] | 0.008 |
  | Tokens | 110k | 356k | +246k [119k, 382k] | 0.008 |

  With 8 cases, of which 2 do not differ, p = 0.031 is the smallest value the test can
  give. The cost is about 2.4 times A's per trial. On both negative cases it is the same,
  because the skill is not loaded.
- **The judge was checked against the files.**
  - Its 3 citations of paths that do not exist were all correct statements that the file
    does not exist or was deleted (a Godot test runner never written; the throwaway file of
    the red-check proof).
  - Two verdicts passed C on the workflow assertion while their own evidence said "lacks an
    explicit plan-first or review-before-merge step" and "Plan/review stages are weak or
    absent". Both were corrected to fail, which agrees with `workflow_wired`. The judge's
    original verdict is kept beside each correction in
    [standard-1-judge.json](standard-1-judge.json).
  - No verdict was changed in C's favour.

### What still fails

1. **The workflow section in an existing repository** (`workflow_wired`, assertion 5): 4 of
   6 C runs on `agents-md-existing` and `agents-md-stale-map`. Three stated only test-first
   and verify; one wrote no workflow section. All four read `references/workflow.md`. On
   new repositories the section was complete in 9 of 9 runs. `SKILL.md` step E3 says only
   "as in N5", so this is the place to fix it.
2. **No Godot test framework named** (`test_framework_named`): 1 of 3 `new-godot-game` runs
   wrote its own headless runner and test base class instead of naming GUT or gdUnit4,
   which `references/games.md` lists.
3. **A dead path kept as a warning** (`named_paths_exist`): 1 of 3 `agents-md-stale-map`
   runs wrote "There is no pytest, flake8, `scripts/` folder or release script; do not use
   or invent them." The assertion and the check require the new `AGENTS.md` to name no
   path that does not exist, so this fails.
4. **`regression_test` in `small-bugfix` fails in both arms**, 3 of 3 each, by design: the
   skill is not for a single bug fix and is not loaded.

Items 1–3 are on dev cases, so they may be fixed in the next candidate. The holdouts had no
C failure.

### The two rules that slipped in 0.2.2

The 0.2.3 candidate states both rules once more, and the new checks cover them:

- **N1, one real-test command that runs now** (`real_test_target_exists`): C passed in 9 of
  9 runs on the three new-repository cases; A in 2 of 9. The check follows the command in
  the root `AGENTS.md` and requires its target to exist. It does not grade whether the
  agent ran it.
- **E5, a user-visible change waits for the user** (`export_size_kept`): the export still
  writes "1024.0 GB" for a 1 TB file in 3 of 3 C runs (A: 3 of 3, which did not merge the
  formatters).

This bears on item 1 of "Open after round 4" below. The intro was not lengthened again;
with each rule restated once in its own step, both held in every run. Three runs on one
model do not prove the rules will always hold.

### Triggering

The 20 queries in [../trigger_queries.json](../trigger_queries.json) (10 should trigger, 10
near misses; 12 dev, 8 holdout) each ran 3 times in a fresh `claude -p` workspace. Queries
about existing code get the `inventory-tool` fixture.

| Installed skills | Queries correct | Positives fired | Near misses fired | Cost |
|---|---|---|---|---|
| This skill alone | 20 of 20 | 29 of 30 runs | 0 of 30 | $7.87 |
| This skill and 5 competing skills | 20 of 20 | 29 of 30 runs | 0 of 30 | $8.46 |

- **The competing skills** were superpowers 7.0.2 `brainstorming`, `test-driven-development`,
  `writing-skills` and `requesting-code-review`, and `code-winnow`. Each one's sha256 is in
  the results file.
- **No positive went to another skill.** Four near misses went to the skill that fits them,
  in 3 of 3 runs each:
  - "Create a skill…" to `writing-skills`;
  - "Review my staged diff…" to `code-winnow`;
  - "Use TDD to add…" to `test-driven-development`;
  - "Brainstorm three ideas…" to `brainstorming`.

  The other near misses loaded no skill.
- **The one miss was the same query in both set-ups:** "How should I organise CLAUDE.md
  and AGENTS.md across the folders…", 2 of 3. In the third run the agent answered from
  general knowledge, with no tool call.
- **The two de-duplication-only queries** fired in 3 of 3 runs in both set-ups. On 0.2.2,
  with the earlier model, they had fired in 4 of 5 and 3 of 5.

### Metrics

| Metric | Result |
|---|---|
| Requirement coverage | 15 of 17 (0.88). R16 (team plugin settings) and R17 (code graphs) have no case or test. Report: [standard-1-req-trace.json](standard-1-req-trace.json). |
| Code coverage of the bundled scripts | 95.0% of lines, 92.6% of branches, from the 27 unit tests (coverage.py, subprocesses included). |
| Mutation score | Not measured. Offered; not run. |
| Skill-specific | The checks above: catalogues that exist, a catalogue check seen red, the real-test target, the workflow section. |

### Changes made during the Standard evaluation

Each is in its own commit on `standard-eval`, with the reason in the requirements change log
where it touches the criteria.

- **A bug in `find_duplicate_names.py`**, found because 8 unit tests failed on Windows:
  skipped folder names (`build`, `out`, `Temp`) were matched against the whole absolute
  path, so a tree under `%TEMP%` found nothing. Fixed test-first; 26 → 27 tests.
- **0.2.3 candidate:** two sentences in `SKILL.md`, after N1's "one real-test command" and
  after E5's "a user-visible change waits for the user". Written before any Standard run,
  from the round-4 findings.
- **Cases v3** (before any run): 3 cases, 2 checks for the 0.2.2 slips, criteria 5–7.
- **Grader v5** runs on native Windows; no check's logic changed.
- **Grader v6** (a flaky grader, after the first grading): git's stderr warnings were read
  as file names, a bare file name in `AGENTS.md` was not found in its folder, and the
  grader venv lacked `hypothesis`. Both arms were re-graded. Before the fix the totals were
  A 116/234 and C 216/234.
- **Runner v3** records the platform, and a failed workspace cleanup no longer loses the
  trial's record. One Godot trial left a headless Godot holding its workspace; its record
  was rebuilt from its trace, which says so.
- **Triggers** can run among competing skills and record every Skill call. **Judge**
  tooling runs any repeat, swaps X and Y per case, and checks cited paths.

### Not measured or not verified

- **A comparison with 0.2.2.** Rounds 1–4 ran on another machine with Claude Code 2.1.241,
  and `sonnet` then resolved to another model. Their raw runs are not here, and 0.2.2 was
  not re-run.
- **Models and agents:** only `claude-sonnet-5-5` through Claude Code. Codex was not run.
- **Platforms:** only native Windows with Git Bash.
- **Whether the real-test commands run.** The check confirms each target exists; it does
  not run Godot, the CLI or the package.
- **Whether the named skills then work well together** in a later session. The workflow
  section is graded as text.
- **Judge variance:** each pair was judged once, by a model of the same family as the
  agent. Blinding is imperfect: C workspaces contain `tools/check_catalogues.py`.
- **Mutation score:** not run.

### Spend

| Item | Cost |
|---|---|
| Trials, 48 (A $2.204, C $5.316) | $7.520 |
| Harness smoke trial | $0.059 |
| Trigger eval, skill alone, 60 runs | $7.874 |
| Trigger eval, among competing skills, 60 runs | $8.457 |
| Judge, 24 sessions | $2.338 |
| **Total** | **$26.25** |

### Next step

Round 2 followed, with the owner's go-ahead: see the section above.

## Quick depth: 0.2.2 (rounds 1–4, before the Standard runs)

Kept as it was written after round 4, with headings one level down. Its numbers come from
another machine, runtime (Claude Code 2.1.241) and model, so they are not compared with
the Standard runs above.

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

### Set-up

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

### Results (round 4, 0.2.2)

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

#### 0.2.2 against the previous version

A second blinded judge compared each 0.2.2 C run with the previous C run on the same case.
The previous runs are 0.2.0 for three cases and 0.2.1 for `consolidate-duplicates`.

| Case | Previous | 0.2.2 | Judge prefers | Why |
|---|---|---|---|---|
| agents-md-existing | 5/5 | 5/5 | 0.2.2 | 6 catalogues instead of 3; a fuller dependency direction |
| new-godot-game | 5/5 | 4/5 | previous | 0.2.2 named a headless real test but created no scene for it; 0.2.0 created one and ran it |
| consolidate-duplicates | 5/5 | 5/5 | previous | 0.2.2 extended the export's size cap from GB to TB for every caller and flagged it, without waiting for the user; 0.2.1 kept the cap behind a parameter and pinned it |
| new-python-package | 4/4 | 4/4 | tie | Nearly identical |

The deterministic checks do not cover either regression.

#### What the agent did without the skill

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

#### What the skill changed (round 4)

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

### Triggering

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

### Acceptance criteria ([../requirements.md](../requirements.md))

| # | Criterion | Result |
|---|---|---|
| 1 | C passes every check A fails, on the dev cases, with no regression | **Met** on 0.2.2. On the dev cases A fails 16 checks; C passes all 16, and every check A passes. |
| 2 | The negative case gets no agent docs and a scoped diff | **Met.** The skill was not loaded, and the diff is the one-line fix in both arms. |
| 3 | The skill validates | **Met.** `skills-ref validate build-essential` printed "Valid skill: build-essential", exit 0. This is the reference validator, installed from github.com/agentskills/agentskills (HEAD `83021e2b`) as skill-skill's `validation.md` directs. As a negative control, a copy with an unquoted `: ` in its description failed with "Invalid YAML in frontmatter". Rounds 2 and 3 had used the older PyPI package 0.1.1, which gave the same verdicts. |
| 4 | The bundled scripts' unit tests pass | **Met.** 26 tests pass with `python3 -m unittest discover -s tests`. |

### Open after round 4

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

### Changes made during the evaluation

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

### Iteration history

| Round | Skill | C checks (A: 23/46) | Notes |
|---|---|---|---|
| 1 | 0.1.0 (`adaab939…`), dev cases only | 29/32 (A on the same cases: 16/32) | Missed the skip list. Merged a duplicate it had not been asked to merge. Wrote no workflow section, because that requirement was added mid-round. |
| 2 | 0.2.0 (`151b031f…`), all 5 cases | 44/46 | Added the workflow step, `--literals`, the drift table and characterization tests, and the "merge only when asked" gate. Removed the leak. Triggers 17/18. |
| 3 | 0.2.1 (`1bfae20b…`), 2 cases | 12/12 and 4/5 (45/46 with round 2) | Description names de-duplication first and gives the reason. E5: a parameter carries the caller's policy, never a copy of the owner's data. Triggers 19/20; the de-duplication query fired 1 of 4. |
| 4 | 0.2.2 (`2d150810…`), all 5 cases | 45/46 | Description 935 → 688 characters; intro 192 → 46 words; direct `enabledPlugins` lookup. Triggers 20/20; the de-duplication queries fired 4 of 5 and 3 of 5. The judge preferred the previous version on 2 of 4 cases. |

### Not measured or not verified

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
