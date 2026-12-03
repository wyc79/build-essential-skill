---
name: engine
description: The rules and the game state (dice, scoring, turns). Look here for anything about how points are scored.
depends: none
---

## Owns / does not own
Owns the rules: dice rolls, scoring and turn order. Does not own the screen (`src/ui/`) or the computer's
choices (`src/ai/`).

## What is where
- `dice.js`: the one seeded random-number generator and dice roller; `makeRng`, `roll`
- `rules.js`: the one scoring function and the turn logic; `score`, `applyTurn`, `TARGET`
- `state.js`: a new game's state; `newGame`

## Depends on / used by
Imports nothing. Used by `src/main.js`; the opponent may use it.

## Build and test
`npm test`. The rules are tested in `test/rules.test.js`, the dice in `test/dice.test.js`.

## Rules when changing here
- Same seed, same game: never call `Math.random` here.
- `score` takes the five final dice and returns points; keep it a pure function.
