import { test } from "node:test";
import assert from "node:assert/strict";
import { tideLevel, isLowTide } from "../src/game/tides.js";

test("high tide at hour 0, low tide at hour 6", () => {
  assert.equal(tideLevel(0), 10);
  assert.equal(tideLevel(6), 0);
});

test("the cycle repeats every 12 hours, also for negative hours", () => {
  assert.equal(tideLevel(15), tideLevel(3));
  assert.equal(tideLevel(-6), tideLevel(6));
});

test("low tide is a level of 2 or less", () => {
  assert.equal(isLowTide(6), true);
  assert.equal(isLowTide(0), false);
});
