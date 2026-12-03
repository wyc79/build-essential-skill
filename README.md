# build-essential

**Set up a repository for agent-assisted development.**

With the skill's set-up, coding agents:

- reuse what exists instead of rebuilding it;
- know when they have broken something;
- work in a planned, test-first, reviewed loop.

An Agent Skill for starting a new package, library, CLI, app or game repository, and for
retrofitting an existing one. It wires the development loop to the skills you already use, such
as superpowers, the Karpathy guidelines and the TDD skills, instead of restating them. It
de-duplicates code only when you ask. It works with Claude Code, Codex and any agent that reads
`AGENTS.md`.

## Why

Agents rebuild what they cannot find. The usual fix, one big map in the root `AGENTS.md`, goes
stale: an agent editing one folder treats the root file as outside its task. In the two projects
this skill comes from, that led to:

- a demo project rebuilt although an identical fixture already existed;
- 5 resolvers for the same thing;
- 7 copies of one regex;
- 9 skip lists;
- about 35 inline status checks that disagreed in 3 places.

Two more facts surprised us:

- **Claude Code does not read `AGENTS.md` on its own.** Headless `claude -p` runs never saw the
  root `AGENTS.md` until a `CLAUDE.md` holding `@AGENTS.md` was added.
- **A folder's `CLAUDE.md` is loaded only when a file there is opened with Read.** Shell `cat`
  or a new file write loads nothing.

## What it sets up

| Piece | What it is |
|---|---|
| Root `AGENTS.md` | At most 120 lines: what the project is; the check and real-test commands; an index of the folder catalogues; the dependency direction; the rules for reusing code and for tests; what never to do without asking |
| `CLAUDE.md` | One line, `@AGENTS.md`, beside every `AGENTS.md`, so Claude Code loads it |
| Folder catalogues | An `AGENTS.md` of at most 60 lines per code folder. It says what the folder owns, where each file and its main functions are, what it may depend on, how to test it, and the rules for changing it. Updated in the same commit as the files. |
| Catalogue check | [`check_catalogues.py`](build-essential/scripts/check_catalogues.py), wired into the project's check command. It fails when a file is missing from its catalogue, a path named in a catalogue or the root `AGENTS.md` is gone, a catalogue is too long or not indexed, or a code folder has none. Shown failing once before it counts. |
| Check and real-test commands | One command for types, lint, format, unit tests and the catalogue check. One that builds what ships and runs it the way a user would. Tools are picked per ecosystem: TS, Python, C/C++, C#/Unity, Godot, Rust, Go. |
| Test rules | Baseline first; counts never drop; existing tests are the spec (nothing loosened); bug fixes come with a test seen failing; a pass on retry is a failure; test data is invented |
| Workflow | A section of the root `AGENTS.md`, one line per stage: shape, plan, build test-first, debug, delegate (at most 3 subagents), review, verify. Each line names the skill you have installed for that stage (superpowers, `karpathy-guidelines`, a TDD skill, `code-winnow`, …), then the rule for an agent without it. Questions go to a tracker, not into TODO comments. |
| Team plugin settings | For Claude Code, the project's `.claude/settings.json` lists those plugins, so teammates enable the same ones. Written in a new repository, proposed in an existing one. |
| Code graph, when it pays | For a large repository, or before a cross-cutting change: an impact aid such as code-review-graph, built after the layout settles. Never part of the check. |

For an **existing** repository it first records the test baseline and writes the catalogues
(the map). It then looks for duplicates:

1. A same-name scan, with
   [`find_duplicate_names.py`](build-essential/scripts/find_duplicate_names.py).
2. A shared-literal scan (`--literals`), for the same list, set or regex written out under
   different names.
3. A mechanism review, for the same job done under different names.

When you asked for de-duplication, it then:

1. Draws up a drift table: every copy run on the same edge inputs, one row per difference.
2. Writes characterization tests that pin each caller's current output, before any merge.
3. Decides each difference. The default is to preserve it as a parameter.
4. Merges in packages, ordered by bug risk.
5. Records the duplicates kept on purpose.

Otherwise it reports what it found and leaves the code alone.

## Install

```sh
npx skills add wyc79/build-essential-skill
```

Or copy the skill folder into your agent's skills directory:

```sh
git clone https://github.com/wyc79/build-essential-skill
cp -r build-essential-skill/build-essential ~/.claude/skills/
```

Start a new agent session afterwards.

## Use

> I'm starting a new Godot 4 deckbuilder in this repo. Set it up so Claude Code and Codex can build it with me
> without re-creating systems.

> Write the AGENTS.md for this repo; agents keep re-writing helpers that already exist.

> Set this repo up for AI-assisted development with Claude Code: workflow, skills, test-first, review.

> This repo is full of copy-pasted helpers from AI agents. Reorganise it and merge the duplicates without
> breaking anything.

It does not trigger for a single bug fix or feature, or for building one feature test-first, in a
repository that is already organised. Those follow the repository's own `AGENTS.md` and the
skills it names.

## Layout

```text
build-essential/            # the installable skill
├── SKILL.md                # the two modes (new / existing), what each step must produce, the report
├── references/             # how to do each step; read when the step comes up
│   ├── agents-md.md        # root template, CLAUDE.md import, catalogue format, the check
│   ├── workflow.md         # the development loop, which skill runs each stage, team settings, code graphs
│   ├── consolidate.md      # duplicate scan, mechanism review, merge packages, subagent briefs
│   ├── testing.md          # check vs real tests, fixture runs, the test rules, flaky tests
│   ├── tools.md            # tools by ecosystem, duplicate finders, code graphs
│   └── games.md            # Unity and Godot hard rules, boundaries, headless smoke tests
└── scripts/                # Python 3.9+, standard library only
    ├── check_catalogues.py
    └── find_duplicate_names.py
tests/                      # unit tests for the scripts: python3 -m unittest discover -s tests
evals/                      # requirements, eval cases, fixtures, runner, grader, results
```

## Skills it points to

These are named in a project's `AGENTS.md` only when you have them installed. An agent without
them follows the one-line rule beside each name.

| Stage | Skills |
|---|---|
| Shape, plan, isolate | [superpowers](https://github.com/obra/superpowers): `brainstorming`, `writing-plans`, `executing-plans`, `using-git-worktrees`; mattpocock-skills `grilling` |
| Build, debug | superpowers `test-driven-development`, `systematic-debugging`; mattpocock-skills `tdd`, `diagnosing-bugs`; [Karpathy guidelines](https://github.com/forrestchang/andrej-karpathy-skills) |
| Delegate, review, verify | superpowers `subagent-driven-development`, `requesting-code-review`, `verification-before-completion`; `code-winnow` |
| Agent docs, skills | mattpocock-skills `writing-for-agents`; [skill-skill](https://github.com/wyc79/skill-skill) |

## Requirements and permissions

- **Python 3.9+** for the two scripts (standard library only). git is used when present.
- **The skill installs nothing globally.** Project tools such as ruff, eslint and GUT are added
  as project-local dev dependencies.
- **Asks first, in an existing repository:**
  - moving or renaming files;
  - changing behaviour users would notice;
  - adding dependencies or team plugin settings;
  - merging duplicates you did not ask it to merge.
- **Never unasked:** pushing or publishing.

## Evaluation

Built test-first with [skill-skill](https://github.com/wyc79/skill-skill), in this order:

1. requirements ([evals/requirements.md](evals/requirements.md));
2. eval cases, written before the skill;
3. a no-skill baseline;
4. the same cases with the skill.

Results at Standard depth, round 3, for the 0.2.5 candidate, released as 0.3.0 with only the
version line changed (2026-12-03):
`claude-sonnet-5-5` on Claude Code 2.1.335 (native Windows), 8 cases (3 holdouts, 2
negatives), 3 runs per case per arm:

| | Without the skill | With it |
|---|---|---|
| Deterministic checks | 121/234 | 231/234 |
| Blinded judge's assertions | 43/93 | 91/93 |
| Judge's preference, 24 pairs | never | the skill's output in 19; a tie in 5 |
| Loads when it should, and only then: 20 requests, 3 runs each | | 20/20 alone; 20/20 with 5 neighbouring skills installed |
| Cost per trial | $0.092 | $0.236 (about 2.6×) |
| skills-ref reference validator | | valid |

**How triggering was tested.**

- **The requests.** Each of the 20 ran 3 times in a fresh session:
  - 10 ask for a set-up and should load the skill;
  - 10 are near misses that should not, such as a single bug fix or a diff review.

  A request counts as correct when it goes the right way in at least 2 of its 3 runs.
- **Alone:** build-essential was the only skill installed.
- **With 5 neighbouring skills:** five skills with nearby jobs were installed as well:
  superpowers `brainstorming`, `test-driven-development`, `writing-skills` and
  `requesting-code-review`, and `code-winnow`.
  - The agent still chose build-essential for every set-up request, and for no near miss.
  - Four near misses went to the neighbour that fits them, in every run:
    - "Create a skill…" to `writing-skills`;
    - "Review my staged diff…" to `code-winnow`;
    - "Use TDD to add…" to `test-driven-development`;
    - "Brainstorm three ideas…" to `brainstorming`.
  - The other six near misses loaded no skill.
- **When it ran.** These runs were made on the 0.2.3 candidate. An agent chooses a skill by
  its description, which has not changed since.

**Verdict: release.** Every item of the release gate holds:

- Every run with the skill passes every dev-case check the baseline fails.
- No holdout regresses.
- The two negative cases leave the repository alone.

The 3 failed checks with the skill are a regression test that neither arm writes in the
small bug-fix case, by design. There is no earlier release to compare with. Against the
previous candidate, the skill passed 231 checks to 227, and the judge preferred it in 7
pairs and the previous candidate in 4. Details, all three rounds, and what still fails are
in [evals/results/summary.md](evals/results/summary.md).

## Known limitations

- **Evaluated on one model, one agent and one platform:** `claude-sonnet-5-5` through Claude
  Code on Windows. Codex was not run.
- **The root-file check skips some paths.** It does not check build output, git-ignored
  files, paths outside the repository, or slash names with no extension whose first part
  does not exist (such as `owner/repo`). A dead path of those shapes is not caught.
- **Check the pin tests a de-duplication report lists.** In one run of three, the report
  said every kept difference was pinned by a test, and one of them (file permissions) was
  not.
- **A question may be answered without the skill.** "How should I organise CLAUDE.md and
  AGENTS.md across the folders" loaded it in 2 of 3 runs. In the third, the agent answered
  from general knowledge. Requests that ask only for de-duplication loaded it in every run
  here, but in 3 of 10 runs on 0.2.2 with an earlier model they did not. If it does not
  load, invoke it by name (`/build-essential`).
- **The real-test command is checked to exist, not run, by the evaluation.** Run it once
  after the set-up, and read "Behaviour differences" in the report.
- **Workflow lines are pointers.** A teammate without the named skills follows the one-line rule
  beside each name. Committed plugin settings enable the plugins but do not install them.
- **The catalogue check needs Python.** Repositories that must not depend on Python can port it
  as a test in their own framework, as PalimTeX did in TypeScript.
- **Hand-written catalogues can still go stale in their prose.** The check catches missing and
  dead paths, in the catalogues and the root `AGENTS.md`, not a description that is wrong.
- **`find_duplicate_names.py` finds copies by name, and with `--literals`, by shared lists and
  regexes.** The same job written differently needs the mechanism review.

## License

MIT. See [LICENSE](LICENSE).
