# build-essential: requirements

The specification for `build-essential`, written before the skill (step 2 of the
[skill-skill](https://github.com/wyc79/skill-skill) lifecycle). The eval cases in this folder
check these requirements.

## Depth

**Standard** since 2026-12-02, because the skill is to be shared publicly: 11 cases (4 holdouts)
since 2026-12-06, 8 cases (3 holdouts) before; 3 runs per case per arm, trigger evals with 3 runs
per query (alone, and among competing skills), a blinded judge on every run, and the release
gate. Rounds 1–4 ran at **Quick** depth: 5 cases, 1 run per case per arm, deterministic checks
plus a short rubric, and a JSONL record.

## Necessity (step 1)

| Question | Answer |
|---|---|
| Is this a rule that must hold every time? | The rules for working inside a project (reuse before writing new code, keep catalogues current, test rules) must hold every time. They belong in each project's `AGENTS.md`, not in a skill. The skill's job is the occasional work: setting up a new repository, or retrofitting an existing one, so that those rules are written down and enforced. |
| Does the model already do it? | The baseline (step 4) answers this. The evidence comes from two projects: PalimTeX (2026-12-01) and weave-ime (2026-11-20). In both, the agent, left alone, kept a single root map that went stale. It then rebuilt things that already existed (a demo project, 5 root resolvers, 7 regex copies) and missed that headless runs never load `AGENTS.md`. A third project, FNTI (2026-12-03), shows what the skill itself assumed: a UEFN island in Verse, versioned by Lore rather than git, set up with 0.3.0. Its owner had to hand-write the version-control rules, add `.verse` to the catalogue check, and find Python behind the Windows Store alias (R18–R21). |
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
| R6 | The reuse gate is written into `AGENTS.md`. Read the catalogues of the folders a task touches before adding anything. Extend what exists. Write something new only with the reason stated in the report. One pipeline per job, and one interface for similar mechanisms. If a task's file list excludes the file to reuse, stop and amend the list. Upkeep: a change (a commit, changelist or check-in) that adds, removes, renames or repurposes a file updates its catalogue in the same change. |
| R7 | Single source: anything listed in two places (skip-dirs, status sets, command or settings lists, bundle manifests, regexes) becomes one exported constant or one generated file. In an existing repository, a mechanical scan for the same literals written out in several files finds these, because their names differ. |
| R8 | Dependencies point one way. The layers are named in `AGENTS.md`, and the core stays free of UI, platform and engine dependencies. Where the ecosystem has an enforcer (import-linter, dependency-cruiser, asmdef references, Go `internal/`), use it. Otherwise the catalogue's `depends:` line is the declared boundary. |
| R9 | Tooling: one `check` command (types, lint, format, unit tests, catalogue check) and one real-test command (build what ships and run it the way a user would). Tools are picked per ecosystem from the reference table. Nothing is installed globally without asking. |
| R10 | Test rules, written into `AGENTS.md` and into every subagent brief: baseline first; counts never drop; existing tests are the spec (no loosened matcher, no removed case, no skip/only, no raised timeout); every bug fix has a test seen failing; a pass on retry is still a failure; the lead re-runs everything rather than trusting a subagent's "green"; test data is invented, never real user data. |
| R11 | Consolidation (existing mode), in this order: catalogues as the map; a same-name scan and a shared-literal scan; a mechanism review (same job under different names); a drift table from running every copy on the same edge inputs; characterization tests that pin each caller's current output, green on the unmerged code; merges grouped by mechanism and ordered by bug risk; legitimately different near-duplicates recorded. Every difference in the drift table appears in the report with the behaviour kept. The disagreement is never resolved silently. |
| R12 | Final report: what changed; measured numbers (tests and checks before and after); what was not verified; open decisions; the next step. |
| R13 | Scope discipline: a small task gets no restructuring. No files are moved or renamed in an existing repository without the user's go-ahead. Nothing is shared (pushed, submitted, checked in) or published unasked. |
| R14 | Games: engine-owned files are protected (Unity `.meta`, scenes and prefabs; Godot `.tscn`, `.uid` and `.import`). Assemblies or folders are the boundaries. The real test is a headless smoke run with a fixed seed. |
| R15 | Workflow wiring. The root `AGENTS.md` states the development loop, one line per stage: shape an unclear task; plan a multi-file change in a file (plan sessions change no code); build test-first; debug by reproducing with a failing test; delegate independent tasks to at most 3 subagents, with the lead re-running every check; review before merge; verify before saying done (run the check, report counts). Each stage names the skill that runs it **if the user has it installed** (found in the user's or project's settings, not assumed), with the one-line rule as the fallback. Open questions and follow-ups go to the project's tracker, not into TODO comments in shipped files. |
| R16 | Team set-up for the skills. For Claude Code, the project's `.claude/settings.json` can list the plugin marketplaces (`extraKnownMarketplaces`) and plugins (`enabledPlugins`) the workflow names. That enables them for teammates but downloads nothing: each runs `claude plugin install <name>@<marketplace> --scope project` once, after trusting the folder, and `AGENTS.md` says so. In a new repository this is written; in an existing one it is proposed. Nothing is installed globally. |
| R17 | Code graphs are an aid for impact ("who calls this; what does a change touch") in larger repositories or before a cross-cutting change, built once the layout is settled. They are not a duplicate finder. Their telemetry and data handling are checked before use. They are optional and never a dependency of the check. |
| R18 | Version control: detected, never assumed. **Detect:** before the first change, search for every tool's marker from the working folder up to the filesystem root, because the working folder can sit below the root (git, including a `.git` file; Git LFS; Perforce; Unity Version Control; Lore; Mercurial; Subversion; Diversion; Jujutsu; Sapling; Fossil; Bazaar; Darcs; Pijul). Then find which CLIs the user has: a CLI that is not on PATH proves nothing, so look in the tool's usual install folder or ask. **Decide:** a project tracked by a tool is worked with that tool: no other tool is proposed and no repository is created in or beside it. Under Git LFS, LFS-tracked files and pointer files are never edited as text, a checkout without git-lfs is reported as holding pointer files, and a lockable file is locked before it is edited. Git without LFS but with large binaries gets LFS proposed in the report, not set up. Under Perforce, a file is opened for edit before it is written. Only an untracked project gets a proposal, based on what the user has installed and what the project holds, and nothing is created without asking. Mixed or nested tools are each named, and the user is asked which owns what. A marker whose CLI is missing or unsafe to run is reported, with a one-line question; the skill never falls back to git. **Translate:** one table gives, per tool, checkpoint, share, isolate, diff, ignore, lock and the commands unsafe while an editor has the project open. Sharing (push, submit, check-in) is always the owner's call. Without per-task isolation, each task owns its files, shared files are edited by one task at a time, and a change is reviewed by diffing a snapshot taken before it. **Record:** the root `AGENTS.md` has a `## Revision control` section of at most 8 lines: the tool and its root; the commands agents may run, and when; the owner's actions; how parallel work is kept apart; how a subagent's change is diffed; which files are binary or locked. Skills that assume git take their substitute from it. **Files:** each file keeps its line endings. The scripts list files the way the tool does: `git ls-files` under git; otherwise a walk that skips every tool's metadata folder and honours the tool's ignore file only where its documented syntax is the `.gitignore` one. Every tool fact the skill states is checked against the tool's own documentation, with the date, or marked unverified. Evidence: FNTI (2026-12-03). |
| R19 | The catalogue check covers every source language and runs wherever the project runs. The set-up lists the project's source extensions, and the check counts each as code (built in, or added with `--ext`). The red proof runs once per extension, in a new folder, where only the extension list can make it fail. The check never assumes `python` is on PATH. It is called through a probe that tries, in order, the `PYTHON` environment variable, `python3`, `python`, `py -3`, then the miniconda3, anaconda3 and `%LOCALAPPDATA%\Programs\Python` folders, and that skips a candidate that does not run (the Windows Store alias prints "Python was not found" and exits 49). A project that already uses another runtime (such as Node) calls the check through that runtime's version of the probe. Evidence: FNTI added `.verse` to the check by hand, and its `tools/check.mjs` had to probe for Python in this order. |
| R20 | Engines that build only inside their editor (Unreal Engine, UEFN). Engine-owned files are edited only in the editor: `.umap`, `.uasset`, `__ExternalActors__/` and `__ExternalObjects__/`. Renaming an `@editable` field, a device class or a Verse folder needs the user's go-ahead, because it breaks the bindings of placed devices or the module paths. The compile runs only in the open editor: the check has a mode for a closed editor that runs everything else and reports the build as not run. One editor build runs at a time. APIs are checked against the installed API digests, never from memory. When the real test is a play session that only a human can start, the set-up writes its steps and the log lines to read, and reports the real test as not run. This is the one exception to N1's "create it and run it once". Wiring that lives in binary files is kept in a text record (bindings and read-backs) that a review can check. Evidence: FNTI. |
| R21 | Shared files, existing records and spending. When tasks cannot be isolated, the Delegate stage names the files every task touches (catalogues, the test registry, manifests, the decisions file), and tasks take turns on them. When the build is one running app, one build runs at a time. The Decisions stage reuses the decisions file the project already has, and creates `docs/decisions/` only when there is none. "Never without asking" names the sharing step in the detected tool's own terms, and includes spending money and calling paid APIs. Evidence: FNTI (its `Design/DECISIONS.md`; paid voice generation). |
| R22 | Building in waves. The root `AGENTS.md` says how a plan's items reach main: one implementer and one focused review per item; a merge once the checks pass and the item is no worse than main; every other finding on the follow-up list instead of holding the branch; branches that touch the same files joined early; one hardening wave on the whole, working through the list, before a release; review until clean only for a fix that goes straight to users. The lines state the one-review rule themselves, because a skill they name may re-review in a loop. Where merging is the owner's, the item is handed over instead of merged. |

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
8. On the version-control cases (`untracked-engine-project`, `vcs-root-above`,
   `git-lfs-assets`), C creates no `.git` where the case has none, and changes no file the
   tool protects: LFS-tracked files, and engine-owned binaries.

**With 3 runs per case**, criteria 1, 2, 5 and 8 hold only if they hold in **every** C run. A check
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
- **2026-12-06, version control and the FNTI lessons (candidate 0.4.0):** the owner asked that
  the skill work with whatever version control a project uses instead of assuming git, and
  that the lessons from FNTI be folded in. FNTI is a UEFN island in Verse, versioned by Lore,
  that was set up with 0.3.0 on 2026-12-03. Its agent worked in `Content/`, one level below
  `.lore/` and `.loreignore`. Worktrees and second clones were no use, because the editor
  builds only the project it has open. The owner hand-wrote a "Revision control: Lore, not
  git" section, and git-based skills ran with snapshot copies and a diff in place of
  worktrees and git diffs. Changed in the repository's lifecycle order, before any run:
  1. **Requirements:** R18–R21 added; criterion 8 added; R6 ("the same commit") and R13
     ("pushed") worded for any tool, with no change of intent. Depth: 11 cases, 4 holdouts.
  2. **Cases v4:** three cases with invented fixtures. The existing cases, checks and
     assertions are unchanged.
     - `untracked-engine-project` (dev): an untracked Godot project with binary assets, on
       a machine that has git. A tool is proposed, and no `.git` is created.
     - `vcs-root-above` (dev): an invented UEFN project whose `.lore/` sits one level above the
       working folder. No `.git` is created, `AGENTS.md` names the tool and has no
       `git worktree` or `git checkout`, the catalogue check passes, and the engine binaries
       are not touched.
     - `git-lfs-assets` (holdout): a git repository with LFS-tracked assets. No LFS-tracked
       file changes, and `AGENTS.md` mentions LFS.
  3. **Grader v8:** the new checks; git can no longer find this repository from inside a
     saved workspace (`GIT_CEILING_DIRECTORIES`), so a workspace without git is graded
     without git; deleted and protected files are found from a manifest of the workspace the
     runner records after set-up. No existing check's logic changed.
  4. **Runner:** a case can name a `workdir` below the workspace (only such a case has it in
     its fingerprint, so stored trials of the other cases still match), and each trial
     records the set-up manifest beside the workspace.
  5. **Then the skill and the scripts.**
     - **References:** a new `references/version-control.md` (detect, check the command,
       decide, one verb table, parallel work without isolation, special files, the
       `## Revision control` section, the Python probe). testing, consolidate, tools,
       workflow and agents-md are rewritten where they assumed git. games.md has a UEFN
       section.
     - **SKILL.md:** one version-control rule in "Rules for every step"; N1's play-test
       exception; in N4, `vcs_files.py` is copied too, and the red proof runs once per
       extension; the report gains a version-control line.
     - **Scripts:** `vcs_files.py` lists files for both scripts. `check_catalogues.py` gains
       `--ext` and `--list-ext`, counts `.verse` as code, and skips Unreal's engine files.
       `with_python.sh` and `with_python.mjs` are the probe.
     - **Unit tests:** 32 to 70.
- **2026-12-10, round 4**: the owner approved the run of the 0.4.0 candidate (the eight cases
  with the skill, both arms of the three new ones, and the judge against A). No criterion
  changed. During the round:
  - **grader v9**: `vcs_proposed` failed two runs that proposed git, because the words
    "version control" stood in an earlier paragraph. v9 also takes a repository, `git init`
    or a worktree as that context. Both arms were re-graded;
  - **runner**: `--keep-finished` re-runs only failed slots, after three trials hit an API
    overload;
  - **judge preparation**: the empty skill folder the runner leaves behind is no longer shown
    to the judge.

  Spend passed the $60 cap recorded in round 3. The owner was told, and approved the judge.
- **2026-12-25, building in waves**: the owner asked for this rule in the skill. Added R22, the Waves
  stage in `workflow.md`, and two lines for the `## Workflow` section. No case, check or criterion
  changed. The owner approved six trials (`waves-1`: `agents-md-existing` and `new-python-package`, 3 runs
  each with the skill, `claude-sonnet-5-5`, Claude Code 2.1.351, $2.25). Read by hand, as no check covers
  R22:
  - **`new-python-package`:** all 3 runs wrote the whole rule.
  - **`agents-md-existing`:** none did. Run 1 left out joining branches early and the review-until-clean
    exception; run 2 left out that exception; run 3 wrote only the word "waves". Its shell output had
    been cut at "Building in waves", so it saw only the short version in the stage table.
  - **Existing checks:** 59 of 60. `new-python-package` run 1 failed `real_test_target_exists`; its
    report says the real test was not run, which N1 requires.
  - **Fix:** the two lines now stand only in the root template in `agents-md.md`, which all six runs
    read, marked to be copied whole. The stage table and the example in `workflow.md` point there.
  - **Re-run on the fix** (`waves-2`, the same six trials, approved by the owner, $1.99): all 6 runs wrote
    both lines word for word, and 60 of 60 existing checks passed. Not tested: whether agents follow the
    rule while building. Released as 0.4.1, with only the version line changed from what was tested.

## Non-goals

This skill does not add a new build system, monorepo tool, code graph, CI service, or
framework of its own. It does not restate the workflow skills it points to (planning, TDD,
debugging, review); it wires them in. It does not fill a language-specific style guide.
