# Games: Unity, Godot and Unreal (UEFN)

**Input:** a game project, new or existing. **Output:**

- the engine's hard rules, written into the root `AGENTS.md` under "Never without asking";
- a skeleton in which the game rules are testable without the engine;
- a headless smoke test, or, where the engine plays only in its editor, a written play test.

## Shape that works in any engine

- **Pure rules** live in their own folder and import no engine scene or UI types: cards,
  combat, map generation, scoring, save data. They are unit-tested headless.
- **Engine code** (nodes, MonoBehaviours, scenes, UI) is thin. It feeds input to the rules and
  shows the results.
- **One owner per system:** one random-number source (seeded), one save system, one event bus,
  one audio manager. The catalogue of the folder that owns each says "the one X", so a second
  one is not written.
- **Tunable numbers live in data files** (ScriptableObjects, `.tres` resources, JSON), not in
  code.
- **Real test:** a smoke scene, started headless with a fixed seed and scripted inputs. It plays
  N frames or turns, checks an end state, and exits with a non-zero code on failure.
  **Fixture run:** replay recorded input logs and compare the end states.

## Unity

**Hard rules for `AGENTS.md`:**

- Do not hand-edit `.unity` scene or `.prefab` files. They are YAML that merges badly. Scene and
  prefab work happens in the editor.
- Move or rename an asset together with its `.meta`. Never create or swap a `.meta` by hand.
- Serialized field names are data. Renaming one loses the inspector values unless it carries
  `[FormerlySerializedAs]`.
- Before removing a MonoBehaviour or a field, search `Assets/` for references from scenes and
  prefabs.
- Leave `ProjectSettings/` and `Packages/manifest.json` alone unless asked.

**Code rules:**

- New code avoids `Resources.Load` and `GameObject.Find`. Wire references through serialized
  fields or the existing systems.

**Boundaries:**

- Pure rules go in their own `.asmdef` (for example `<Game>.Rules`) with EditMode tests.
  Test assemblies cannot reference `Assembly-CSharp`.
- Add an `.asmdef` where a folder needs tests or a boundary. Prefer widening an existing one.

**Tests:**

- The Unity Test Framework runs from the command line:
  `Unity -batchmode -projectPath . -runTests -testPlatform EditMode -testResults results.xml`.
- PlayMode tests use the same command with `-testPlatform PlayMode`.
- Do not add `-quit` with `-runTests`.
- Close the editor first.

**Catalogues:**

- Put them under `Assets/Scripts/<System>/`.
- Unity imports `.md` files inside `Assets/` and gives them a `.meta`. Commit those.
- The catalogue check skips `.meta` files, `Library/`, `Temp/`, `Logs/` and `obj/`.

## Godot 4

**Hard rules for `AGENTS.md`:**

- `.godot/` is generated: keep it out of version control.
- Commit `*.import` and `*.uid` files. Since 4.4, a `.uid` sits beside each script and shader:
  move or rename it together with its file.
- `.tscn` and `.tres` are text, but they refer to other files by uid and path. Move or rename
  resources in the editor, or update every reference. Do not restructure large scenes by hand.
- Autoloads are global singletons registered in `project.godot`: one per job. The catalogue of
  their folder lists them.

**Boundaries:**

- Pure rules are `RefCounted` or `Resource` classes with no scene-tree dependency, which makes
  them unit-testable.
- Godot has no import enforcer, so the catalogue's `depends:` line is the declared boundary.

**Tools:**

- **Format and lint:** gdtoolkit (`gdformat --check .`, `gdlint .`). Install it into a project
  venv.
- **Tests:** GUT or gdUnit4, run headless. In a new repository, install one into `addons/`:
  it is project-local, like a devDependency, so it needs no go-ahead. Do not write a test
  runner of your own. If it cannot be fetched, name the chosen framework and its install
  command in the test catalogue and in the report. GUT:
  `godot --headless -s addons/gut/gut_cmdln.gd -gdir=res://test -gexit`. gdUnit4:
  `addons/gdUnit4/runtest.sh -a res://test`, with `GODOT_BIN` set.
- **Smoke test:** `godot --headless --path . res://test/smoke.tscn`. The scene quits with an exit
  code.
- **The check command** is a `tools/check.sh` that runs gdformat, gdlint, the tests and the
  catalogue check.

**Catalogues:** the catalogue check skips `.uid`, `.import` and `.godot/`.

## Unreal Editor for Fortnite (UEFN)

Checked 2026-12-06 against Epic's docs, except where marked *seen in practice*: what a real UEFN
project (FNTI) showed and the docs do not state.

**Version control:** Lore (formerly Unreal Revision Control) keeps `.lore/` in the project
folder, above `Content/`, where users point. Use it as [version-control.md](version-control.md)
says. Never add git beside it: "Do not enable multiple version control methods outside of
Lore."

**Hard rules for `AGENTS.md`:**

- **Engine-owned files.** `.umap` and `.uasset` files, and the one-file-per-actor folders
  `__ExternalActors__/` and `__ExternalObjects__/`, belong to the editor. Never edit, move,
  rename or delete them outside it. Epic saves actor data "in external files", and says "content
  and Actor files should be submitted to source control from within the Editor". The two folder
  names are *seen in practice*.
- **Renames break the level's bindings.** Renaming, moving or deleting a Verse class that a
  device uses turns the device into a placeholder: "It blocks saving", and "Values of other
  properties are lost when you save". Renaming an `@editable` field or a Verse folder broke
  bindings too (*seen in practice*). Propose such renames; never make them unasked.
- **Verse compiles only in the open editor**, from the Verse menu ("Build Verse Code"). One
  editor build at a time: parallel agents take turns, and the owner says who builds.
- **Check each API against the installed digests.** A digest is "an automatically-generated
  listing of all public symbols", and "you can read a digest file to see what API and
  functionality is in an associated module". Read the installed version's digest, not memory or
  web examples, and name it in the report. Where the digest files sit is not in the docs: find
  them in the UEFN install, or ask.
- **Keep a text record of the wiring.** Which device is in the level, the Verse class it runs,
  and each `@editable` value all live in binary files that no diff shows. Write the bindings in
  a markdown file the catalogue lists (FNTI kept one per milestone), with what the owner read
  back from the editor after setting them, so a review can check them. Update it in the same
  change as the Verse code that relies on them.

**Checks:**

- **The check an agent can run** is the catalogue check, plus any test that needs no editor.
  Give `tools/check.sh` a mode for a closed or busy editor (FNTI called it
  `--catalogues-only`): it runs everything but the Verse build and prints that the build was
  not run.
- **The real test is a written play test**, the exception to N1: the steps a person follows in
  the editor (Launch Session), and the log lines that show a pass. Put it in the test
  catalogue. A person runs it; the report says it was not run.
- **The catalogue check** counts `.verse` as code, and skips `.uasset`, `.umap`,
  `__ExternalActors__/`, `__ExternalObjects__/` and Unreal's generated folders:
  `Intermediate/` and `Saved/` ("can be deleted and rebuilt"), and `DerivedDataCache/`
  ("disposable").
