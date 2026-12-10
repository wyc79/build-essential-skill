# Tools by ecosystem

**Input:** the language and what ships. **Output:**

- the tools behind the check command and the real-test command;
- a boundary enforcer where one exists.

**How to pick:**

- Prefer what the ecosystem already standardises on.
- Install tools as project-local dev dependencies. Nothing is installed globally without
  asking.
- Commands differ between versions, so check `--help`.

## The check command, by ecosystem

| Ecosystem | Types | Lint and format | Tests (property testing) | Boundary enforcer | Real test |
|---|---|---|---|---|---|
| TypeScript / Node | `tsc --noEmit` | eslint + prettier, or biome | vitest, or `node --test` (fast-check) | dependency-cruiser, or eslint `no-restricted-imports` | Build, then run the CLI on fixtures. Webviews: Playwright or headless Chrome. VS Code extensions: `@vscode/test-electron` in a real host. |
| Python | mypy or pyright | ruff (`ruff check`, `ruff format --check`) | pytest (hypothesis) | import-linter (`lint-imports`) | Build the wheel, install it into a fresh venv, run the CLI on fixtures |
| C / C++ | the compiler with `-Wall -Werror` | clang-format, clang-tidy | ctest with GoogleTest or Catch2 | One include root per module plus a check script. The catalogue's `depends:` line is the declared boundary. | Release build run on fixtures |
| C# / Unity | the compiler | `dotnet format`, `.editorconfig` | Unity Test Framework, EditMode and PlayMode | `.asmdef` references | Batchmode build plus a smoke scene. See [games.md](games.md). |
| Godot (GDScript) | typed GDScript | gdtoolkit (`gdformat --check`, `gdlint`) | GUT or gdUnit4, headless | none; the catalogue's `depends:` line | Headless smoke scene with a fixed seed. See [games.md](games.md). |
| Rust | the compiler | `cargo fmt --check`, `cargo clippy -D warnings` | `cargo test` (proptest) | crates in a workspace | `cargo build --release`, then run |
| Go | the compiler, `go vet` | gofmt, staticcheck | `go test ./...` | `internal/` packages | `go build`, then run |

One command runs the whole check column plus the catalogue check, for example `npm run check`,
`make check` or `tools/check.sh`. Name that command in the root `AGENTS.md`, and nothing else
there.

## Finding duplicates and dead code

| Tool | Finds | Note |
|---|---|---|
| `scripts/find_duplicate_names.py` (this skill) | The same function or class name in several files (Python, JS/TS, Go, Rust, C#, Java/Kotlin, GDScript, Lua, Ruby, Swift) | Copies, not drift. Compare the bodies with `--context`. Keep an allowlist. |
| `find_duplicate_names.py --literals` (this skill) | The same list, set, unit table or regex written out in several files, under any names | Pairs of files sharing 3+ literals, and long literals repeated. Read both sites: some pairs share by chance. |
| jscpd (`npx jscpd`) | Copy-pasted blocks, in many languages | Good for literal copies. It misses renamed or rewritten ones. |
| `pylint --disable=all --enable=duplicate-code` | Copied Python blocks | |
| knip (TS/JS), vulture (Python) | Unused exports, files and dependencies | Has false positives: classes thrown via `new`, exports used by reflection. Verify each hit. |
| Mechanism review by a reading agent | The same job under different names | The only one of these that finds it. See [consolidate.md](consolidate.md). |

## Code graphs: an aid, not a map

These answer "who calls this, and what does a change touch". They do not answer which folder
owns a job, what must stay byte-for-byte, or where new code goes. Keep the catalogues either
way.

- **code-review-graph** (v2.4.0, tried on a TypeScript repository of 178 files):
  - `build` took 12.6 s;
  - `query callers_of` matched grep and the compiler's find-references, with nicer output;
  - `impact --files` sized a change's test scope well (61 nodes in 24 files for one widely
    used helper);
  - `search` found 3–4 of 7 regex copies, so it is not a duplicate finder;
  - `dead-code` returned false positives and missed a real case.

  Use the CLI only. Its `install` step edits the agent's client config. Keep the database in an
  ignored folder.
- **CodeGraph** (tree-sitter, MCP server): read from its pages, not run here.
  - Its install is global, adds MCP permissions and writes into `CLAUDE.md` / `AGENTS.md`.
  - Telemetry is on by default.
  - Its C++ support treats `.h` as C, and `.mm` parses incompletely.

  Trial it with telemetry off, local-only, and no permission changes.

**Worth it** for large repositories, or for languages without compiler find-references, such as
C++ built by scripts. Optional for a TypeScript repository of a few hundred files. When to add one, and the
`AGENTS.md` line for it: [workflow.md](workflow.md), section 5.

## Delegating bulk mechanical work

Renames, boilerplate and first-pass summaries of large files can go to a cheaper headless agent,
such as `claude -p` on a cheaper model.

- Give it self-contained tasks.
- Hand it only files the project's version control tracks (with none, files the owner named),
  and never private data.
- Review its diff, and check every number it quotes against the source.

Judgement across files (duplication, design, ownership) stays with the main agent.
