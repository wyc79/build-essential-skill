# Tests and checks

**Input:** the repository and its commands. **Output:**

- a check command and a real-test command;
- a recorded baseline;
- the rules below, applied to every change and copied into every subagent brief.

## Two kinds of tests, both required

| Kind | What | Examples |
|---|---|---|
| **Check** (fast, every change) | Types, lint, format, unit, property and scenario tests, and the catalogue check | `npm run check`, `make check`, `pytest` |
| **Real** (what ships, run like a user) | Build the release artifact and run it the way a user would | the CLI on each fixture; webviews in headless Chrome; an editor extension in a real editor host; a game booting a smoke scene headless with a fixed seed |

**Fixture run.** Add this when the project has fixtures.

1. Run the built tool over every fixture, each in a temporary copy, using the commands a user
   runs.
2. Save normalised outputs and compare them before and after with `diff -r`.
3. Normalise field by field: temp paths, timestamps, UUIDs, random ids, durations, and the
   bytes of PDFs or other build output. Run the baseline 2–3 times first, so the normalisation
   is proven.
4. For a pure refactor the outputs are identical. Otherwise every difference traces to a
   listed change.

Unit tests read fixtures piece by piece. The fixture run catches what only shows when
everything runs together.

**Editor-only engines.** When the game builds and plays only inside an open editor (UEFN), the
real test is a written play test: the steps, and the log lines that show a pass. A person runs
it, and the report says it was not run ([games.md](games.md)).

## Rules

1. **Baseline first.** Run both kinds on the starting state (a commit, a synced changelist,
   or a snapshot) and record the counts and durations. A red baseline stops the work: report it, and let the user decide.
2. **Green at every merge.** Zero failures in both kinds, with no new skip/only/todo and no
   "known flaky" exception. Run again after merging. Identical files count as run: under git,
   the merge's tree equals the tested commit's (`git rev-parse <merge>^{tree}`); otherwise a
   snapshot diff shows nothing ([version-control.md](version-control.md)).
3. **Counts never drop.** The only exception is tests for deleted code, listed by name.
4. **Existing tests are the spec.**
   - Allowed: updating an import or a path because code moved.
   - Rejected: a weaker matcher (`toBe` to `toContain`), a removed case, a raised timeout, a
     broadened regex, or an expected value changed without a stated reason.
   - An intended behaviour change lists each changed assertion: old, new, and why.
5. **Every bug fix has a test seen failing.** Run the new test against the old code first.
   Use a snapshot copy, or under git the starting commit in a worktree. Never revert a file that
   holds work nobody has recorded (`git checkout --`, `p4 revert`, `svn revert` and the like).
6. **A pass on retry is a failure.** Name the cause (timing, shared state, order, environment)
   before merging.
7. **The lead re-runs everything.** A subagent's "all green" is a claim. Re-run on its branch,
   or on its files as they stand, before merging, and read every diff to an existing test file against rule 4.
8. **Fixtures are inputs.** Never edit a fixture to make a run pass. Add one only to model a
   new case, and update its catalogue entry.
9. **Test data is invented.** Real user projects are read-only checks on a copy. Nothing from
   them goes into tests, fixtures or scenario docs.
10. **No test-only branches in production code.** Do not mock the module being changed.
11. **Record the numbers.** Counts and durations, measured. Add the machine load for any timing
    failure.

## Known-failures suite

When a user reports a failure:

- replay it through the surface they used (CLI, editor, browser, game);
- add variations of the failing conditions;
- list it in `docs/known-failures.md` with a short quote of the report, without the user's
  data, and mark it pending until the fix lands.

Every build must pass the suite.

## Flaky tests and shared machines

- **Instrument before fixing.** Reproduce with a synthetic minimal case that fails every time.
  Give the investigator competing hypotheses, and ask for controls that separate them.
- **Several agents on one machine create flakes** that one agent never sees.
  - Serialize the full test runs.
  - Give each agent its own scratch sub-folder.
  - Bound every wait loop. Wait on a PID (`while kill -0 $PID; do sleep 30; done`) or a
    non-self-matching pattern (`pgrep -f "[f]oo.py"`).
  - Check `ps` for leftover loops afterwards.
- **A harness that opens windows**, such as a real editor or a game, gets a warning to the
  user. It must not depend on the window being visible: covered windows stop rendering in
  Chromium.
- **When the user runs the product while agents rebuild it**, give them a frozen build from
  verified main.
