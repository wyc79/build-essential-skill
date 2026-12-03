---
name: ai
description: The computer opponent's choices. Look here to change how the computer plays.
depends: engine
---

## Owns / does not own
Owns which dice the computer holds. Does not own scoring (`src/engine/rules.js`).

## What is where
- `opponent.js`: the computer's hold choice; `chooseHold`, `expectedGain`

## Depends on / used by
May import the engine. Used by `src/main.js`.

## Build and test
`npm test`; tested in `test/opponent.test.js`.

## Rules when changing here
- Known duplicate: `opponent.js` keeps its own copy of the scoring rules (`quickScore`). It is tracked as
  an issue; until it is merged, a change to the scoring rules is mirrored here or `quickScore` is
  replaced by the engine's `score`.
