---
name: build-essential
description: Sets up a new or existing repository so coding agents reuse what exists instead of rebuilding it. Use before de-duplicating, restructuring or "formatting" a codebase full of AI slop or copy-pasted helpers, even when it looks simple, because merging copies changes behaviour unless each difference is found and pinned by a test first. Also use when starting a package, library, CLI, app or game repository; when preparing a repository for agent-assisted development with Claude Code, Codex or other coding agents; or when writing AGENTS.md or CLAUDE.md. Not for a single fix or feature, a test-first feature, brainstorming, writing skills, reviewing a diff, end-user READMEs or deployment.
license: MIT
compatibility: Any Agent Skills runtime, any language and any version control. Scripts need Python 3.9+ (scripts/with_python.sh finds one); git is used only where the project uses it.
metadata:
  version: "0.4.1"
---

# build-essential

Sets a repository up so agents find what exists, know when they broke something, and work in a
plan, test-first, review, verify loop run by the skills the user already has. Each step says
what must happen; read the linked reference when you reach the step.

## Pick the mode

| Situation | Mode |
|---|---|
| Empty or nearly empty repository | **New**: steps N1–N6 |
| Code exists, and the user wants it set up for agents, documented, reorganised or de-duplicated | **Existing**: steps E1–E8 |
| A bug fix or feature in a repository that already has `AGENTS.md` | Not this skill. Follow that `AGENTS.md`. |

## Rules for every step

- **Version control.** Find the project's tool first, looking from the folder up to the
  filesystem root, and use its own verbs ([version-control.md](references/version-control.md)).
  Never assume git, create a repository, or fall back to another tool.
- **Installs.** Install nothing globally without asking. Project-local installs (a venv,
  devDependencies) are fine.
- **Changes that need the user's go-ahead in an existing repository:**
  - moving or renaming files;
  - changing behaviour users can see;
  - adding a dependency or team settings.
- **Never share (push, submit, check in) or publish unasked.**
- **Numbers.** Report only what you measured, and say what you did not run.
- **Test data is invented.** Never copy real user content, names or paths into tests.

## New repository

**N1. Skeleton and tools** ([tools.md](references/tools.md); games: [games.md](references/games.md))

- One module, one folder, at most 3 levels below the code root.
- Core logic goes in folders with no UI, engine, platform or network imports. Thin adapters
  wrap it.
- **One check command** runs types, lint, format, unit tests and the catalogue check.
- **One real-test command** builds what ships and runs it the way a user would.
  Create what it runs now (a smoke scene, a CLI call, a tiny example) and run it once; a command
  for something that does not exist yet does not count. The exception: an engine that plays only
  in its open editor (UEFN). There, write the play test's steps and the log lines that show a
  pass, and report it as not run ([games.md](references/games.md)).

**N2. Root `AGENTS.md` and `CLAUDE.md`** ([agents-md.md](references/agents-md.md))

- Use the template there, at most 120 lines: the revision-control section, the catalogue
  index, the dependency direction, the reuse gate, the test rules, the workflow (N5) and the
  hard rules.
- `CLAUDE.md` is the line `@AGENTS.md`. A markdown link does not load the file.

**N3. A catalogue in every code folder** ([agents-md.md](references/agents-md.md))

- Each catalogue is an `AGENTS.md` of at most 60 lines, with a `CLAUDE.md` holding `@AGENTS.md`
  beside it.
- A planned folder that is still empty gets its catalogue now, with its ownership filled in.

**N4. Wire the catalogue check, and see it go red.**

1. Copy [scripts/check_catalogues.py](scripts/check_catalogues.py) and
   [scripts/vcs_files.py](scripts/vcs_files.py) into `tools/`, catalogue `tools/` like any
   folder, and call the script from the check command.
2. Run it with `--list-ext`. Add `--ext` for each code extension the project uses that is
   missing.
3. Add an unlisted file and run the check. It must fail. Then, once per code extension, put
   one file of it in a new folder `zz_probe/` and run the check: it must fail on `zz_probe/`.
   Remove what you added.

**N5. Wire the workflow** ([workflow.md](references/workflow.md))

1. Find the skills the user has installed.
2. Write the `## Workflow` section: one line per stage, naming the skill, with the fallback
   rule after it. Plan, test first, waves, review and verify always get a line. The two waves
   lines are ready-made in the root template: copy them whole.
3. Write the team plugin settings.
4. Add a code graph only if the repository will be large.

**N6. Run the check command, then report.**

## Existing repository

**E1. Baseline** ([testing.md](references/testing.md))

1. Run the existing checks and tests before changing anything.
2. Record the test counts and durations.
3. If the baseline is red, report it and stop. Fixing it is the user's call.

**E2. Map** ([agents-md.md](references/agents-md.md))

1. Write a catalogue for every code folder, from the source, not from guesses.
2. Turn the root `AGENTS.md` into the index, and add the `CLAUDE.md` imports. Drop every path
   and command of the old file that is gone or fails. A warning such as "there is no
   `scripts/`" still names it, and the catalogue check fails on it.
3. Wire the check, and see it go red as in N4.

Even a request for "only the AGENTS.md" gets catalogues and the check. A root map without them
goes stale.

**E3. Wire the workflow**, as in N5 ([workflow.md](references/workflow.md)). Write the
`## Workflow` section now, also when the request names only `AGENTS.md`. Only the team plugin
settings are proposed in the report instead of written.

**E4. Find duplicates** ([consolidate.md](references/consolidate.md))

1. Run [scripts/find_duplicate_names.py](scripts/find_duplicate_names.py) `--context 20` for
   the same name defined in several places.
2. Run it again with `--literals` for the same list, set or regex written out in several
   files. Their names differ, so step 1 misses them.
3. Run a mechanism review for the same job done under different names.

**Merge only when the request asks** to de-duplicate, reorganise or clean up code. Otherwise:

1. List each family under "Found, not merged" in the report.
2. Leave the code as it is.
3. Go to E8.

**E5. Draw up the drift table, then pin it.** For each family of duplicates:

1. Run every copy on the same edge inputs. Use empty, zero, boundaries, doubled separators, and
   each case one body handles and another does not. Diff the bodies too.
2. Each difference becomes a row: family, input, output of each copy, decision.
3. Write characterization tests that pin each caller's current output on those inputs. They
   pass on the unmerged code before the merge starts.

**Decisions:**

- **Default: preserve.** One owner implements the job. A caller's differing behaviour becomes a
  parameter, and the characterization test keeps it. The parameter carries the caller's policy
  (a flag or a limit), never a copy of data the owner already holds (a list, table or pattern).
- **A clear bug** is fixed in its own change, with a test seen failing first, and listed as a
  behaviour change.
- **A user-visible change** waits for the user, with your recommendation. Applying it and
  flagging it in the report is not waiting: keep the old output behind a parameter until the
  user decides.

The step is done when every copy in every family has run on the inputs and every difference
has a row.

**E6. Merge in packages**, grouped by mechanism and ordered by bug risk
([consolidate.md](references/consolidate.md)).

- Delete the copies.
- Update the catalogues in the same change.
- Keep a legitimately different near-duplicate, and record why in its catalogue.

**E7. Run the full checks** after each package ([testing.md](references/testing.md)).

- Test counts are at least the baseline.
- Existing assertions are not loosened.
- A changed expected value is listed, with its reason.

**E8. Report.**

## Final report

```text
Mode: new | existing
Version control: <tool> at <root> (<marker>); command <on PATH | at <path> | missing | not run: editor open>; LFS <patterns | none>; proposed <tool or LFS patterns | nothing>
Checks: `<command>` before <n> tests (<s>s) -> after <m> tests (<s>s); real test: <command or "none yet">
Catalogue check: red on an unlisted file (<how>), green now; <k> catalogues; root AGENTS.md <lines> lines
Workflow: <stage -> skill, or "rule only">; team settings <written | proposed | none>
Merged: <family> -> <owner> (copies removed: <files>)
Behaviour differences: <family>: <input> -> <each copy's output> -> <kept, pinned by <test> | fixed, test <name> | waiting for you>
Found, not merged: <family>: <locations>
Kept apart on purpose: <name>: <reason>
Not verified: <everything not run>
Next: <one step>
```
