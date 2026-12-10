# Consolidating an existing repository

**Input:**

- a green baseline (counts recorded);
- catalogues for every code folder, with the check wired.

**Output:**

- one owner per job;
- the copies deleted;
- a drift table: every behaviour difference, decided and pinned by a characterization test;
- the deliberate duplicates recorded.

## 1. Same-name and shared-literal scans (cheap, first)

```bash
python3 <skill>/scripts/find_duplicate_names.py . --context 20      # add --include-tests to look at helpers in tests
python3 <skill>/scripts/find_duplicate_names.py . --literals        # the same list, set or regex in several files
```

`--literals` reports files that share 3 or more string literals, and any long literal
(12 characters or more, such as a regex) found in more than one file. Its findings are the
skip lists, status sets, unit tables and regexes that names never reveal. Literals common
across the codebase are dropped as noise. Check each finding by reading both sites: two
files can share three literals by chance.

Compare the bodies of every name it lists. The useful findings are **drift**: copies that
behave differently. Size matters less. Examples found this way in one TypeScript repo:

- a path-safety check where one copy missed symlinked parents;
- three local atomic writers, all weaker than the shared one (no Windows retry, no temp
  cleanup);
- overlapping and non-overlapping match counting, which breaks "exactly one match" checks;
- three ways of displaying small sizes.

Same name, different job (two `load_config`s, one reading the user's file and one the
project's) is **legitimately different**. Put it in the allowlist (`name  # reason`) and leave it alone.

## 2. Mechanism review (same job, different names)

Names do not find these. Hand a read-only review to one subagent, or do it yourself in a small
repository. Brief:

```text
Read-only. Map: the catalogues (root AGENTS.md index, then each folder's AGENTS.md).
Find mechanisms that do the same job under different names. Already known, skip: <same-name families>.
Look hardest at: path normalisation; skip or ignore lists; file writes; size, date or number formatting;
status predicates ("is this active / done"); parsers or regexes for the same syntax; config or root
discovery; retries and timeouts; caches; event handlers that fire twice for one event; lists kept in two
places (commands, settings keys, bundle or file lists).
For each finding give: every location as path:line, the behavioural difference between the copies,
whether merging changes behaviour, the module that should own it, and a bug-risk rank.
Also list near-duplicates you judge legitimately different, with the reason.
Confirm a suspected bug by running code, not by reading alone.
```

In one TypeScript repository of about 180 files, a 9-minute review found 12 ranked clusters,
including:

- 5 root resolvers;
- about 35 inline status predicates, disagreeing in 3 places;
- 7 copies of one regex;
- 9 skip lists;
- a validator with no callers that the host had re-implemented.

Two of the findings were bugs confirmed by running code.

**Optional aids:**

- **jscpd** finds copy-pasted blocks.
- A code graph (code-review-graph, CodeGraph) answers "who calls this, and what does a change
  touch". It does not find duplicate mechanisms. See [tools.md](tools.md).

## 3. Drift table and characterization tests, before merging

**Probe every copy.** Call each copy of a family on the same inputs:

- empty, zero, and boundary values (the first, the last, one past, a negative);
- doubled or mixed separators (`a//b`, `a\\b`);
- every case one body handles and another does not. Diff the bodies to find these.

One `python3 -c` (or `node -e`) loop that prints each copy's output per input is enough.

**Write the table.** One row per difference:

| Family | Input | Copy A → | Copy B → | Decision |
|---|---|---|---|---|
| match count | `"aaa"`, pattern `"aa"` | `search`: 2 (overlapping) | `replace`: 1 | preserve: an `overlapping` option; "exactly one match" checks pass `False` |
| path safety | a path under a symlinked parent | `server`: rejected | `cli`: accepted | bug: fix in its own change, failing test first |
| "is done" | status `archived` | `list view`: true | `badge`: false | ask: users see it in both places |

A family with no difference still gets a row: the inputs tried, and "same".

**Pin it.** Turn the table into characterization tests: each caller's current output on its
rows. They must pass on the unmerged code. After the merge, the same tests run against the
owner, with each caller's parameter. A merge that changes a caller's output then fails a test
instead of passing silently.

**Then decide each row:**

| Difference | Do |
|---|---|
| Callers rely on different behaviour (display style, limits, policy) | Preserve it. One implementation, with the caller's policy as a parameter or a policy object. The characterization test keeps each caller's output. |
| Clearly a bug, such as one copy missing a skip-dir or a safety check | Fix it in its own change (commit, changelist), with a test seen failing first, and list it as a behaviour change. |
| A change users would notice | Recommend a default and ask. In a run nobody can answer, preserve the behaviour and list it under "waiting for you". |

Hand a subagent the decided behaviour. Never let it choose.

## 4. Merge in packages

- **Group by mechanism, and order by bug risk.** Parsing and resolution come first, then
  state and status, then repeats in the UI or host.
- **One package at a time, kept apart the way the project's version control allows**
  ([version-control.md](version-control.md)): a branch per package under git; without
  branches, the package's files belong to it alone until it is done. Merge into the owner the
  catalogue names. Switch every caller. Delete the copies, not historical entry points.
- **Same change:** the catalogues of the touched folders, and the allowlist for repeats kept on
  purpose.
- **Run the full checks and the real tests per package.** See [testing.md](testing.md),
  especially "existing tests are the spec". Read every diff to an existing test file: a
  package touches many tests just to update imports, and a loosened assertion hides among them.
- **Packages run one after another** when builds share state: workspace symlinks, one build
  folder, one `node_modules`. Run in parallel only for read-only work, or for truly disjoint
  files kept apart the tool's way (under git, a worktree outside the repository).
- **A merge with many code conflicts** goes back to the agent that wrote the package, with the
  other package's notes.
- **Review each finished package** against the bug classes already fixed in this run. Green
  tests don't cover what nobody wrote a test for.

## 5. Keep it from coming back

- The reuse gate and the upkeep rule are in the root `AGENTS.md` (template in
  [agents-md.md](agents-md.md)).
- **Single-source lists.** Anything listed twice (skip-dirs, status sets, commands, settings
  keys, bundle lists) becomes one exported constant, or a manifest the build generates and the
  others read.
- **Duplicate-name scan.** Run it as a report now and then. Once the allowlist is curated, it
  can run in the check:
  `find_duplicate_names.py src --strict --allow .duplicate-names-allow`.

**Keep these deliberately duplicated:**

- test oracles that compute expected values independently of the implementation;
- frozen or historical configs and results;
- platform adapters;
- tiny helpers, where sharing would add a dependency edge across a boundary.

## Subagent brief for a merge package

```text
Task: merge <family> into <owner path>. Files: <owner>, <every copy>, <every caller>, <their tests>,
<the catalogues of these folders>.
Decided behaviour: <per difference: preserve as parameter X / fix bug Y with failing-first test / unchanged>.
Rules: read the catalogues first; baseline counts are <n> tests (<command>); counts never drop; no loosened
or deleted assertions, skip/only or raised timeouts; list every changed expected value with its reason;
update catalogues in the same change; do not touch files outside the list (ask instead).
Report: removed copies, migrated callers, commands run with counts, behaviour changes, anything not run.
```
