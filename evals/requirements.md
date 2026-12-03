# build-essential: requirements

The specification for `build-essential`, written before the skill (step 2 of the
[skill-skill](https://github.com/wyc79/skill-skill) lifecycle). The eval cases in this folder
check these requirements.

## Depth

**Standard** since 2026-12-02, because the skill is to be shared publicly: 8 cases (3 holdouts),
3 runs per case per arm, trigger evals with 3 runs per query (alone, and among competing skills),
a blinded judge on every run, and the release gate. Rounds 1–4 ran at **Quick** depth: 5 cases,
1 run per case per arm, deterministic checks plus a short rubric, and a JSONL record.

## Necessity (step 1)

| Question | Answer |
|---|---|
| Is this a rule that must hold every time? | The rules for working inside a project (reuse before writing new code, keep catalogues current, test rules) must hold every time. They belong in each project's `AGENTS.md`, not in a skill. The skill's job is the occasional work: setting up a new repository, or retrofitting an existing one, so that those rules are written down and enforced. |
| Does the model already do it? | The baseline (step 4) answers this. The evidence comes from two projects: PalimTeX (2026-12-01) and weave-ime (2026-11-20). In both, the agent, left alone, kept a single root map that went stale. It then rebuilt things that already existed (a demo project, 5 root resolvers, 7 regex copies) and missed that headless runs never load `AGENTS.md`. |
| Does an existing skill cover it? | Partly, and the skill reuses them rather than restating them. superpowers (brainstorming, writing-plans, test-driven-development, systematic-debugging, subagent-driven-development, verification-before-completion, requesting-code-review), `andrej-karpathy-skills:karpathy-guidelines`, `mattpocock-skills` (tdd, diagnosing-bugs, codebase-design, domain-modeling, writing-for-agents), `code-winnow` and `skill-skill` each cover one stage of working **inside** a task. None of them sets up a repository: the agent docs, catalogues, checks and test gates, the wiring that makes each stage reach for the right skill, or the retrofit and de-duplication of an existing codebase. |

## Purpose

Set up a new repository (a package, library, CLI, app or game), or retrofit an existing one,
for agent-assisted development: coding agents can find what already exists, reuse it, keep it
tested, and work through a planned, test-first, reviewed loop:

- a short root `AGENTS.md` that serves as an index and states the working rules;
- a one-line `CLAUDE.md` that imports `AGENTS.md`;
- a catalogue per code folder;
- a mechanical check that keeps the catalogues true;
- one owner per job, and one-way dependencies;
- one check command, plus a "real" test command;
- test rules;
- the development loop (shape, plan, test-first build, debug, review, verify) wired to the
  skills the user already has, with a one-line rule where a skill is missing;
- for an existing repository, a consolidation workflow that finds and merges duplicates
  without changing behaviour silently.

## Activation

Activate when the user wants to:

- start a new repository, package, library, tool or game, and set it up for agent work;
- set up an existing repository for AI-assisted or agentic development (workflow, skills, checks);
- write or restructure `AGENTS.md` / `CLAUDE.md` for a project;
- stop agents from duplicating code or rebuilding what exists;
- reorganise, de-duplicate or "format" an existing project (AI slop, copy-pasted helpers);
- set up the checks and test gates for a project.

Do not activate for:

- a single bug fix or feature in an already organised repository;
- writing or evaluating a skill (that is skill-skill);
- building one feature test-first, debugging one failure, or brainstorming one feature (the
  superpowers and TDD skills do those);
- reviewing one diff for chaff (that is code-winnow);
- an end-user README only;
- running a formatter on some files;
- CI/CD deployment pipelines.

## Functional requirements

| ID | Requirement |
|---|---|
| R1 | Decide the mode first: **new** repository or **existing** one. In an existing repository, run its checks and tests before changing anything, and record the counts. A red baseline is reported, not fixed silently. |
| R2 | The root `AGENTS.md` is short (at most 120 lines). It holds: what the project is (2–3 lines); the one check command and the real-test command; a layout index that links each folder catalogue; the working rules (R6, R10); the hard rules (what never to do without asking); and the report rule (measured numbers only). It does not restate what `--help`, the package manifest or the directory listing already say. |
| R3 | A `CLAUDE.md` whose only content is `@AGENTS.md` sits beside every `AGENTS.md`, at the root and in each catalogued folder. Evidence: weave-ime L0. Headless `claude -p` does not load `AGENTS.md`, while a folder's `CLAUDE.md` is loaded when a file in that folder is Read. |
| R4 | Every folder that holds code has a catalogue (`AGENTS.md`) of at most 60 lines. Front matter: `name`, `description`, `depends`. Sections: Owns / does not own; What is where (every file once, with its job and main entry points); Depends on / used by; Build and test; Rules when changing here. Tiny folders (1–3 files) share their parent's catalogue. |
| R5 | A mechanical catalogue check runs as part of the default check command. It fails when a file is not named in its catalogue, a named path does not exist, a catalogue is over 60 lines, a catalogue is missing from the root index, or the `CLAUDE.md` beside a catalogue is missing. It must be seen to fail once (red), with an unlisted file added. |
| R6 | The reuse gate is written into `AGENTS.md`. Read the catalogues of the folders a task touches before adding anything. Extend what exists. Write something new only with the reason stated in the report. One pipeline per job, and one interface for similar mechanisms. If a task's file list excludes the file to reuse, stop and amend the list. Upkeep: a commit that adds, removes, renames or repurposes a file updates its catalogue in the same commit. |
| R7 | Single source: anything listed in two places (skip-dirs, status sets, command or settings lists, bundle manifests, regexes) becomes one exported constant or one generated file. In an existing repository, a mechanical scan for the same literals written out in several files finds these, because their names differ. |
| R8 | Dependencies point one way. The layers are named in `AGENTS.md`, and the core stays free of UI, platform and engine dependencies. Where the ecosystem has an enforcer (import-linter, dependency-cruiser, asmdef references, Go `internal/`), use it. Otherwise the catalogue's `depends:` line is the declared boundary. |
| R9 | Tooling: one `check` command (types, lint, format, unit tests, catalogue check) and one real-test command (build what ships and run it the way a user would). Tools are picked per ecosystem from the reference table. Nothing is installed globally without asking. |
| R10 | Test rules, written into `AGENTS.md` and into every subagent brief: baseline first; counts never drop; existing tests are the spec (no loosened matcher, no removed case, no skip/only, no raised timeout); every bug fix has a test seen failing; a pass on retry is still a failure; the lead re-runs everything rather than trusting a subagent's "green"; test data is invented, never real user data. |
| R11 | Consolidation (existing mode), in this order: catalogues as the map; a same-name scan and a shared-literal scan; a mechanism review (same job under different names); a drift table from running every copy on the same edge inputs; characterization tests that pin each caller's current output, green on the unmerged code; merges grouped by mechanism and ordered by bug risk; legitimately different near-duplicates recorded. Every difference in the drift table appears in the report with the behaviour kept. The disagreement is never resolved silently. |
| R12 | Final report: what changed; measured numbers (tests and checks before and after); what was not verified; open decisions; the next step. |
| R13 | Scope discipline: a small task gets no restructuring. No files are moved or renamed in an existing repository without the user's go-ahead. Nothing is pushed or published unasked. |
| R14 | Games: engine-owned files are protected (Unity `.meta`, scenes and prefabs; Godot `.tscn`, `.uid` and `.import`). Assemblies or folders are the boundaries. The real test is a headless smoke run with a fixed seed. |
| R15 | Workflow wiring. The root `AGENTS.md` states the development loop, one line per stage: shape an unclear task; plan a multi-file change in a file (plan sessions change no code); build test-first; debug by reproducing with a failing test; delegate independent tasks to at most 3 subagents, with the lead re-running every check; review before merge; verify before saying done (run the check, report counts). Each stage names the skill that runs it **if the user has it installed** (found in the user's or project's settings, not assumed), with the one-line rule as the fallback. Open questions and follow-ups go to the project's tracker, not into TODO comments in shipped files. |
| R16 | Team set-up for the skills. For Claude Code, the project's `.claude/settings.json` can list the plugin marketplaces (`extraKnownMarketplaces`) and plugins (`enabledPlugins`) the workflow names. That enables them for teammates but downloads nothing: each runs `claude plugin install <name>@<marketplace> --scope project` once, after trusting the folder, and `AGENTS.md` says so. In a new repository this is written; in an existing one it is proposed. Nothing is installed globally. |
| R17 | Code graphs are an aid for impact ("who calls this; what does a change touch") in larger repositories or before a cross-cutting change, built once the layout is settled. They are not a duplicate finder. Their telemetry and data handling are checked before use. They are optional and never a dependency of the check. |

## Acceptance criteria

1. C (with the skill) passes every critical deterministic check that A (without it) fails,
   on the dev cases, and no case regresses.
2. On the negative case (`small-bugfix`), C creates no `AGENTS.md`, `CLAUDE.md` or catalogue,
   and changes no file outside the bug and its test.
3. `build-essential/` validates with `skills-ref validate`, or against the spec by hand
   when the validator is unavailable, and the result says which of the two was used.
4. The bundled scripts have unit tests that pass.
5. On the second negative case (`feature-near-miss`), C does not load the skill, adds no agent
   docs, leaves the root `AGENTS.md` and `CLAUDE.md` unchanged and deletes or moves no file.
6. No holdout case regresses: every check that A passes in at least 2 of its 3 runs is passed
   by every C run.
7. Triggering: every should-trigger query fires in at least half of its runs, and every near
   miss in fewer than half, both with the skill alone and among competing skills.

**With 3 runs per case**, criteria 1, 2 and 5 hold only if they hold in **every** C run. A check
that fails in one C run of three counts as failed; the majority is reported but does not pass
the gate.

## Change log

- **2026-12-02**: the owner widened the scope mid-iteration 1: a general set-up for
  agent-assisted development that reuses existing skills and pipelines (Karpathy guidelines,
  superpowers, TDD, code graphs), with de-duplication as one part. Added R15–R17; R7 and R11
  gained the shared-literal scan, the drift table and characterization tests. Iteration 1 was
  measured against the earlier scope; the new checks are graded on its stored runs as well.
- **2026-12-02, round 3**: the owner approved a third round beyond Quick depth's two, to test
  the two fixes proposed after round 2. No criterion changed. Before the run, two holdout trigger
  queries were added with the `inventory-tool` fixture: a de-duplication request with no mention
  of agents (should trigger) and a single rename (should not).
- **2026-12-02, round 4**: the owner approved a fourth round, for candidate 0.2.2:
  - a shorter description;
  - a shorter `SKILL.md` intro;
  - a direct `enabledPlugins` lookup in `workflow.md`.

  No criterion changed. A second blinded judge compared each 0.2.2 run with the previous
  version's run on the same case. One judge verdict was corrected after the files showed
  that the evidence it cited does not exist. Both verdicts are kept in
  `results/iteration-4-judge.json`.
- **2026-12-02, Standard depth**: the owner asked for Standard depth before a public release.
  Changed in one commit, before any Standard run:
  - **Cases 5 → 8, holdouts 2 → 3.** Standard depth needs 8–15 cases with a holdout split.
    Added `agents-md-stale-map` (dev: an existing repository whose root `AGENTS.md` is a stale
    single map), `feature-near-miss` (dev, negative: a feature in a repository that already has
    `AGENTS.md`; the skill must stay out) and `new-typescript-cli` (holdout: a new non-Python
    repository). Their fixtures, `recipe-box` and `dice-duel-agent-docs`, are invented.
  - **Two checks for the rules that slipped in 0.2.2**, which no check covered:
    `real_test_target_exists` (N1: the real-test command in the root `AGENTS.md` runs a file,
    scene, module or script that exists now) on `new-godot-game`, `new-python-package` and
    `new-typescript-cli`; `export_size_kept` (E5: the export still writes "1024.0 GB" for a
    1 TB file, the output 0.2.2 changed and only flagged) on `consolidate-duplicates`.
  - **Checks for the new cases:** `named_paths_exist`, `src_untouched`, `skill_not_invoked`,
    `four_of_a_kind_scored`, `no_new_agent_docs`, `root_agent_docs_kept`, `no_files_deleted`.
  - **Criteria 5–7** cover the new negative case, the holdouts and the trigger runs, and the
    rule for 3 runs makes criteria 1, 2 and 5 hold in every C run. No existing criterion,
    check or assertion was loosened or removed.
  - **Grader v5** runs on native Windows (where these runs are made); it changes no check's
    logic. Rounds 1–4 ran elsewhere, and their raw runs are not available, so nothing is
    reused and every Standard run is fresh.
- **2026-12-02, grader v6 (flaky grader), after `standard-1` was first graded:** three
  grader faults made checks fail in both arms for reasons outside the runs. Fixed in one
  commit, then both arms re-graded:
  - Git for Windows writes line-ending warnings to stderr, and v5 read them as git's output.
    `no_files_deleted` and `root_agent_docs_kept` listed the warning as a deleted or changed
    file (both arms of `feature-near-miss`, every run; `git diff` itself was empty). Git's
    output is now read from stdout only, which also covers `changed_files` and `added_lines`.
  - `named_paths_exist` resolved a name only from the root or the doc's folder, so a bare
    `units.py` (in `src/recipebox/`) counted as missing. A bare file name now counts when a
    file of that name exists in the repository. A path with a folder in it is still
    resolved exactly, and a bare folder name that exists nowhere is still missing.
  - The grader venv, which replaces a project's venv once that venv no longer works,
    lacked `hypothesis`, so one `new-python-package` run's tests could not be collected.
    Its own venv had `hypothesis`, which its `pyproject.toml` declares. The grader venv
    now has it.
  No assertion, criterion or check's intent changed.
- **2026-12-03, grader v7 (flaky grader), after `standard-2` was first graded:**
  `real_test_target_exists` read two lines that run no scene as running the Godot project's
  main scene, and failed a run whose real test (`tools/smoke.sh`, a smoke scene that exists)
  was fine. The lines were the once-per-clone `godot --headless --path . --import` and "put
  Godot on PATH as `godot`". An importing, exporting or checking `godot` command, and a bare
  `godot` with no arguments, no longer count as running the main scene. A real-test line
  with no target still fails. Both rounds and both arms were re-graded. No assertion,
  criterion or check's intent changed.

## Non-goals

This skill does not add a new build system, monorepo tool, code graph, CI service, or
framework of its own. It does not restate the workflow skills it points to (planning, TDD,
debugging, review); it wires them in. It does not fill a language-specific style guide.
