# AGENTS.md

Dice Duel: a two-player terminal dice game, you against the computer. Node 20 or later, ES modules, no
runtime dependencies. The rules are in `README.md`.

## Check

- `npm test`: the unit tests and the catalogue test. Green before every commit.
- `npm start -- --seed 7`: plays a reproducible game in the terminal, the way a player would. Run it when a
  change touches the rules, the opponent or the screen.

## Layout: folder catalogues

Each code folder has a catalogue: an `AGENTS.md` saying what the folder owns, where each file and its main
functions are, what it may depend on, and how to test it. **Before adding anything (a helper, rule, module
or test file), read the catalogues of the folders the task touches, and extend what is there.**

| Folder | Catalogue |
|---|---|
| `src/engine/` | [engine](src/engine/AGENTS.md): dice, scoring rules, game state |
| `src/ai/` | [ai](src/ai/AGENTS.md): the computer opponent |
| `src/ui/` | [ui](src/ui/AGENTS.md): terminal output and input parsing |
| `test/` | [test](test/AGENTS.md): unit tests and the catalogue test |

`src/main.js` is the entry point. It owns the game loop and wires the engine, the opponent and the
screen together.

Dependencies point one way: `src/main.js` uses ui, ai and engine; ui and ai may use engine; the engine
imports neither ai nor ui.

**Upkeep:** a commit that adds, removes, renames or changes the job of a file updates its folder's
catalogue in the same commit. `npm test` fails otherwise.

## How to work

- **Reuse before writing new.** Find the code that already does the job (catalogues first, then search)
  and extend it. Write something new only when the existing code cannot do the job, and say why in your
  report. One function per job: a scoring rule lives only in `src/engine/rules.js`.
- **Tests.** Existing tests are the spec: never loosen an assertion, delete a case, or add skip or only to
  get green. A bug fix comes with a test seen failing first. Test data is invented.
- **Reports** lead with what changed and why, give measured numbers only, and say what was not run.

## Workflow

- Shape an unclear request into a short spec before coding.
- Plan a change that touches more than one folder in a few lines before coding.
- Build test-first: write the test, see it fail, then make it pass.
- Debug by reproducing the failure in a test first.
- Review your own diff before you call it finished.
- Verify before saying done: run `npm test` and report the counts.
- Open questions go to the issue tracker, not into TODO comments.

## Never without asking

- Add or upgrade dependencies.
- Move or rename files.
- Change the target score or the value of a straight.
- Push or publish.
