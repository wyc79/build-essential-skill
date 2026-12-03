---
name: ui
description: Terminal output and input parsing. Look here to change what the player sees or types.
depends: engine
---

## Owns / does not own
Owns text in and text out. Does not own the rules (`src/engine/`) or the game loop (`src/main.js`).

## What is where
- `render.js`: the score board and the dice line; `renderBoard`, `renderDice`, `bar`
- `input.js`: turns "1 3 5" into a hold mask; `parseHold`

## Depends on / used by
May import the engine. Used by `src/main.js`.

## Build and test
`npm test`; `parseHold` is tested in `test/opponent.test.js`.

## Rules when changing here
- No game rules here; ask the engine.
