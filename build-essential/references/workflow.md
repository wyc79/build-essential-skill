# The development loop, wired to the skills the user has

**Input:** the repository with its check working (N1–N4, or E1–E2).

**Output:**

- a `## Workflow` section in the root `AGENTS.md`, one line per stage. Each line names the
  skill that runs the stage, then gives the rule for an agent without that skill;
- for Claude Code, the plugins in the project's `.claude/settings.json`. Write it in a new
  repository; propose it in an existing one.

The skills below do the work inside a task. This step only points each stage at one of them.
Leave their content in the skills: `AGENTS.md` carries the pointer and the one-line fallback.

## 1. Find what the user has

Look rather than assume:

- the `enabledPlugins` key in `~/.claude/settings.json` and in the project's
  `.claude/settings.json`. Read the key itself (`grep -A 20 '"enabledPlugins"' <file>`), not
  the top of the file: it often sits below long `permissions` and `hooks` blocks;
- installed plugins: `~/.claude/plugins/installed_plugins.json`;
- skill folders: `~/.claude/skills/`, `.claude/skills/`, and other agents' skill folders if
  present;
- marketplace sources, for step 4: `~/.claude/plugins/known_marketplaces.json`.

If you cannot look, ask in one line, or write the fallback rules alone. Name a skill only
when it is installed for the user or listed in the project settings. Any other name is a
dead pointer.

## 2. The stages

| Stage | When | Skill, if installed | Rule without it |
|---|---|---|---|
| Shape | New feature, or an unclear ask | `superpowers:brainstorming`, `mattpocock-skills:grilling` | Ask until the goal, inputs, outputs and done-check are written down |
| Plan | A change across modules, or more than an hour of work | `superpowers:writing-plans`, then `superpowers:executing-plans` | The plan goes in a file (tasks, each with its files, test and done-check). A planning session changes no code. |
| Isolate | Parallel work, or a dirty tree | `superpowers:using-git-worktrees`, under git only | The tool's own isolate verb ([version-control.md](version-control.md)). Without one, each agent owns the files its brief names, and a shared file goes to one task at a time. |
| Build | Every change to behaviour | `superpowers:test-driven-development` or `mattpocock-skills:tdd` | A failing test first, then the least code that passes it, then refactor with the check green |
| Keep it small | Every change | `andrej-karpathy-skills:karpathy-guidelines` | State assumptions. Make the smallest change that does the task, with no speculative abstraction and no drive-by edits. |
| Debug | A failing test or a bug report | `superpowers:systematic-debugging` or `mattpocock-skills:diagnosing-bugs` | Reproduce it with a failing test before changing code. Fix the cause. |
| Delegate | 3 or more independent tasks | `superpowers:subagent-driven-development` | At most 3 at once. Each brief names the catalogues, the files the agent owns, the decided behaviour and the test rules. Without per-task isolation it also names the files every task touches (catalogues, the test registry, manifests, the decisions file): tasks take turns on them. One build at a time when the build is one running app or shares state. The lead re-runs every check. |
| Impact | A change to a shared module in a large repository | A code graph (section 5) | The catalogue's "used by" line, plus a search for callers |
| Review | Before a merge, PR or check-in | `superpowers:requesting-code-review`, `code-winnow` for generated chaff | Read the diff (the tool's own, or against a snapshot) against the plan and the rules in `AGENTS.md` (reuse gate, tests, scope) |
| Verify | Before saying "done" | `superpowers:verification-before-completion` | Run the check, and the real test when its surfaces changed. Report the counts you saw. |
| Decisions | A design choice others must follow | `mattpocock-skills:domain-modeling` (glossary, ADRs) | One paragraph in the project's existing decisions file or folder (such as a `DECISIONS.md`); in `docs/decisions/` only when there is none |
| Agent docs | Editing `AGENTS.md`, a catalogue or a skill | `mattpocock-skills:writing-for-agents`, `skill-skill` for skills | Keep the root file at 120 lines or fewer, each rule stated once |

Plugin skills are written `plugin:skill`. A skill in a skills folder goes by its bare name.

**Skills that assume git.** Name `superpowers:using-git-worktrees`, or any other skill built on
git branches, only when the project uses git. Under another tool, or none, the Isolate line
gives that tool's rule from [version-control.md](version-control.md).

## 3. Write it into AGENTS.md

Plan, Build (test first), Review and Verify always get a line, in any repository, however
small. Add the other stages this project will use. Fill in the real check command and
tracker. Point a line at the folder or file the project already uses for that job, such as a
design folder or a `DECISIONS.md`. Create a folder only when there is none, such as
`docs/plans/` or `docs/decisions/`, with a one-line `README.md` saying what goes there: the
catalogue check fails on a named folder that does not exist. Example, for a user who has superpowers and the Karpathy guidelines:

```markdown
## Workflow

Each stage names a skill; an agent without it follows the rule after the dash.

- **New feature or unclear ask:** `superpowers:brainstorming`, then `superpowers:writing-plans` — the plan goes
  in `docs/plans/` before any code; a planning session changes no code.
- **Every behaviour change:** `superpowers:test-driven-development` — a failing test first, then the least code
  that passes it.
- **Every change:** `andrej-karpathy-skills:karpathy-guidelines` — assumptions stated, smallest change, no drive-by edits.
- **Bug:** `superpowers:systematic-debugging` — reproduce with a failing test before changing code.
- **3+ independent tasks:** `superpowers:subagent-driven-development` — at most 3 at once; the lead re-runs every check.
- **Before merge:** `superpowers:requesting-code-review` — read the diff against the plan and these rules.
- **Before saying done:** `superpowers:verification-before-completion` — run `<check>` and report the counts.
- **Open questions and follow-ups:** <the tracker: issues, `docs/plans/`>. They never go in TODO comments in code
  or shipped files.
- **Set-up once per clone:** `claude plugin install superpowers@superpowers-marketplace --scope project` (and the
  same for each plugin in `.claude/settings.json`).
```

**Why the tracker line matters:** in PalimTeX, agents left TODO and "verify" notes inside the
deliverable files. Readers never saw them, and the notes polluted the output.

## 4. Team settings (Claude Code)

```json
{
  "extraKnownMarketplaces": {
    "superpowers-marketplace": { "source": { "source": "github", "repo": "obra/superpowers-marketplace" } },
    "karpathy-skills": { "source": { "source": "github", "repo": "forrestchang/andrej-karpathy-skills" } }
  },
  "enabledPlugins": {
    "superpowers@superpowers-marketplace": true,
    "andrej-karpathy-skills@karpathy-skills": true
  }
}
```

- **Copy the names and sources from the user's own settings.** The example is one user's set.
- **Committed, it only enables the plugins.** It downloads nothing, according to the Claude Code
  docs, checked 2026-12-02. Each teammate:
  1. accepts the workspace trust dialog;
  2. runs `claude plugin install <name>@<marketplace> --scope project` once per clone.

  The last Workflow line says so.
- **Commit `.claude/settings.json`; ignore `.claude/settings.local.json`.**
- **Codex** reads `AGENTS.md` from the repository root down to the folder it starts in. The
  Workflow section reaches it with no other set-up.

## 5. Code graphs: when

A code graph answers "who calls this, and what does a change touch?"

| Use one | Skip it |
|---|---|
| A repository of a few hundred source files or more | A small repository, where catalogues and a search answer the same question |
| Before a cross-cutting change: a rename, or moving a shared module | |
| Languages without compiler find-references, such as C++ built by scripts | |

- **Build it once the layout is settled.** Build after a restructure, not before. weave-ime did
  this.
- **It is not a duplicate finder.** For duplicates, use the name and literal scans and the
  mechanism review ([consolidate.md](consolidate.md)).
- **Check its telemetry first,** and what its install edits.
- **Keep its database in an ignored folder,** and keep the graph out of the check.
- **Trial numbers and cautions:** [tools.md](tools.md).
