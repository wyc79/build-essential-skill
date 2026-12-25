# AGENTS.md, CLAUDE.md and folder catalogues

**Input:** the repository, or the planned skeleton. **Output:**

- a root `AGENTS.md` (the index and the rules) and a root `CLAUDE.md`;
- a catalogue in every code folder, each with a `CLAUDE.md` beside it;
- the catalogue check, wired into the check command and seen red once.

## What goes where

| File | Holds | Loaded |
|---|---|---|
| Root `AGENTS.md` | What the project is; the check and real-test commands; the index of catalogues; the dependency direction; the working rules; the workflow; the hard rules | Codex and most other agents read it themselves. Claude Code reads it only through `CLAUDE.md`. |
| Root `CLAUDE.md` | The single line `@AGENTS.md` | Claude Code, interactive and headless (`claude -p`) |
| `<folder>/AGENTS.md` | That folder's catalogue | By agents that read it before a task (the root rule tells them to). Codex also loads the ones on the path from the root to the folder it starts in. |
| `<folder>/CLAUDE.md` | The single line `@AGENTS.md` | Claude Code, when a file in that folder is opened with the Read tool |

**Why the import line.** This was measured in weave-ime on 2026-11-20 with Claude Code
2.1.241.

- A headless `claude -p` run in the repository did **not** receive the root `AGENTS.md` until
  a root `CLAUDE.md` containing `@AGENTS.md` was added.
- A folder's `AGENTS.md` alone was never loaded. A folder's `CLAUDE.md` with `@AGENTS.md` loaded
  that folder's `AGENTS.md`, two levels deep, when a file there was opened with Read.
- Shell `cat` or `grep`, and writing a new file, loaded nothing.

Codex builds its instructions at start-up. It joins the `AGENTS.md` files from the repository
root down to the folder it starts in, one per folder (OpenAI's AGENTS.md docs, checked
2026-12-02). A catalogue off that path is loaded only if the agent opens it.

So automatic loading is a safety net. The rule "read the catalogue first" is the mechanism.

A markdown link (`[AGENTS.md](AGENTS.md)`) imports nothing. Keep instructions out of
`CLAUDE.md`, so there is one source.

## Root AGENTS.md template

Fill this in and keep it at 120 lines or fewer.

- **Cache only what cannot be looked up:** conventions, reasons, gotchas and hard rules.
- **Leave out** the script list, the folder tree (the index replaces it) and generic advice.
- **State each rule once.**
- **Name only paths that exist,** as in the catalogues: the check reads the root file too. To
  steer agents off an old path, name where the job lives now. A warning that names the old
  path ("there is no `helpers.py`") keeps it in front of every agent, and fails the check.
  Create a folder the file names for later use, such as `docs/plans/`.

```markdown
# AGENTS.md

<2–3 lines: what this is, who uses it. Link the plan or status doc if there is one.>

## Check

- `<check command>`: types, lint, format, unit tests and the catalogue check. Green before every commit or check-in.
- `<real-test command>`: builds what ships and runs it the way a user would. Run it when a change touches <surfaces>.

## Revision control

<At most 8 lines: the tool and its root; the read-only commands agents may run; the owner's actions, in the
tool's own words; how parallel work is kept apart; how a subagent's diff is reviewed; binary and locked
files. Examples for git and for Lore: version-control.md in the build-essential skill.>

## Layout: folder catalogues

Each code folder has a catalogue: an `AGENTS.md` of at most 60 lines saying what the folder owns, where each
file and its main functions are, what it may depend on, how to test it, and the rules for changing it.
**Before adding anything (a helper, module, system, fixture, script or setting), read the catalogues of the
folders the task touches, and extend what is there.**

| Folder | Catalogue |
|---|---|
| `src/core/` | [core](src/core/AGENTS.md): <one line: what it owns> |
| `tests/` | [tests](tests/AGENTS.md): <one line> |

Dependencies point one way: <cli, ui, engine adapters> → `<core>`. `<core>` imports no <UI, engine, platform, network>.

**Upkeep:** a change (a commit, changelist or check-in) that adds, removes, renames or changes the job of a
file updates its folder's catalogue in the same change. `<check command>` fails otherwise.

## How to work

- **Reuse before writing new.** Find the code that already does the job (catalogues first, then search) and
  extend it. Write something new only when the existing code cannot do the job, and say why in your report.
  One pipeline per job; similar mechanisms behind one interface; anything listed in two places becomes one
  constant. If a task's file list leaves out the file that holds what should be reused, stop and ask for it.
- **Tests.** Existing tests are the spec: never loosen an assertion, delete a case, add skip/only, or raise a
  timeout to get green. A bug fix comes with a test seen failing first. A test that passes only on retry is a
  failure. Test data is invented.
- **Reports** lead with what changed and why, give measured numbers only, and say what was not run.

## Workflow

<One line per stage: the skill that runs it, then the rule for an agent without it. See workflow.md in the
build-essential skill for the stages, and fill in only the skills this user has installed. The two lines
below go in every project: copy them whole, every sentence.>
- **Two or more items:** build in waves — one implementer and one focused review per item, even where a skill
  asks for re-reviews. Merge an item once the checks pass and it is no worse than main; every other finding goes
  on the follow-up list. Join branches that touch the same files early.
- **Before a release:** one hardening wave on the whole, which works through the follow-up list. Review until
  clean only for a fix that goes straight to users.

## Never without asking

- <project-specific: share or publish, named in the tool's words (push, submit, check in); spend money or
  call paid APIs; add or upgrade dependencies; edit engine-owned files; touch secrets; move or rename files;
  change frozen data or configs>
```

## Catalogue format

```markdown
---
name: core
description: <one sentence: what this folder owns, and when a task should look here>
depends: <the only folders this one may import, or "none">
---

## Owns / does not own
<2–3 lines. Name the neighbour that owns the nearby job.>

## What is where
- `paths.py`: the one path normaliser and containment check; `normalise`, `resolve_inside`
- `store.py`: the one atomic writer and the JSON store; `replace_file`, `Store`

## Depends on / used by
<imports allowed; who imports this>

## Build and test
<the one command for this folder, e.g. `pytest tests/core`>

## Rules when changing here
<invariants, frozen bytes, deliberate duplicates and why>
```

- **Every file once**, as a backticked path relative to the catalogue, with its job and its
  main entry points.
- **Write "the one X"** for each shared mechanism ("the one atomic writer"). That phrase is
  what stops a second one being written.
- **Describe from the source.** Read the files, and note anything odd: drafting catalogues
  finds bugs.
- **Backticked tokens that look like paths must exist.** These are tokens containing `/` or a
  file extension. Write commands, package names and ids so they don't look like paths, or
  leave them unbackticked. Write a pattern with a placeholder: `<name>.gd`.
- **Folders of fixtures or assets** take `scope: shallow` in the front matter. Name only
  their direct children, with sub-folders written as `name/`.

**Granularity:**

- One catalogue per module folder.
- Folders of 1–3 files share their parent's catalogue.
- Split into sub-folder catalogues when a catalogue nears 60 lines (about 25 files), and add
  each new one to the index.

Not catalogued: generated output, vendored code and records (results, docs). Say so under the
index.

## The check

Copy `scripts/check_catalogues.py` and `scripts/vcs_files.py` from this skill into the project,
side by side, for example into `tools/`. Then make the check command run the first. Where
`python3` may not run (on Windows it can be the Store alias), copy the probe too and call the
script through it ([version-control.md](version-control.md), section 8).

| Project | Wiring |
|---|---|
| npm | `"check": "... && node tools/with_python.mjs tools/check_catalogues.py"` |
| Python | A test such as `tests/test_catalogues.py` that imports the script and asserts `check(ROOT)[0] == []`. Then it counts in the test run. |
| make, Godot, Unity, C++ | A `check` target or a `tools/check.sh` that runs the tests, then `bash tools/with_python.sh tools/check_catalogues.py` |
| UEFN, or any engine that builds only in its editor | A `tools/check.sh` with a `--catalogues-only` mode: the part an agent can run with the editor closed or busy ([games.md](games.md)) |
| No Python allowed | Port it as a test in the project's own framework. PalimTeX did this as `catalogues.test.ts`. |

**Code files** are those whose extension is on the script's list: `--list-ext` prints it. List
the extensions the project's code uses. For each one missing, add `--ext <ext>` to the command
in the check: a language the list does not know is a folder the check never asks about.

The script fails when:

- a file is missing from its nearest catalogue;
- a path named in a catalogue, or in the root `AGENTS.md`, is gone (in the root file, build
  output, files the version control ignores and paths outside the project are skipped);
- `name`, `description` or `depends` is missing;
- a catalogue is over 60 lines;
- a catalogue is not linked from the root index;
- a `CLAUDE.md` import is missing;
- a code folder has no catalogue.

Files come from `git ls-files` under git. Under another tool, or none, they come from a walk
that honours the tool's ignore file when its rules are gitignore's (`vcs_files.py` lists which).
Engine sidecars (`.meta`, `.uid`, `.import`), Unreal `.uasset` and `.umap` files, and ignored
files are skipped. Run it with `--help` for the options.

**Red proof**, both parts:

1. Add `zz_unlisted.<ext>` to a catalogued folder and run the check command. It must fail and
   name the file.
2. Once per code extension the project uses: make a new folder `zz_probe/` holding one file
   of that extension, `zz_probe/probe.<ext>`, and run the check command. It must fail with
   `zz_probe/: 1 code file(s) and no catalogue`. If it passes, the check does not see that
   language: add it with `--ext` and run again. Delete the folder.

Delete the unlisted file too, and the check is green again.

**After every merge, run the check again.** Two parallel changes can each grow a catalogue to
60 lines and merge cleanly into 61.

**Notes and scratch files** go outside the project, or into a folder that the linters and the
check already ignore. Under git, a folder named in `.git/info/exclude` is ignored on this
machine only, by git and by the catalogue check; linters differ, so check that they skip it.
