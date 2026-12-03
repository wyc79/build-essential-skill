---
name: test
description: Unit tests (node --test) and the catalogue test. Look here before adding a test file.
depends: engine, ai, ui
---

## Owns / does not own
Owns the tests. Does not own test helpers for other projects.

## What is where
- `dice.test.js`: a seed repeats its rolls; rolls stay in range
- `rules.test.js`: `score` (straights, pairs, triples) and `applyTurn`
- `opponent.test.js`: `chooseHold`, and `parseHold` from the ui
- `catalogues.test.js`: every source and test file is named in its catalogue, and every path a catalogue
  names exists

## Depends on / used by
Imports from every folder under `src/`. Run by `npm test`.

## Build and test
`npm test` runs every `*.test.js` here.

## Rules when changing here
- Add a case to the file for its module; a new test file is named in this catalogue.
