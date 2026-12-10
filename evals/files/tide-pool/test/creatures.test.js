import { test } from "node:test";
import assert from "node:assert/strict";
import { visibleCreatures } from "../src/game/creatures.js";

test("tide-pool creatures show only at low tide", () => {
  assert.ok(visibleCreatures(6).includes("crab"));
  assert.ok(!visibleCreatures(0).includes("crab"));
});

test("open-water creatures are always visible", () => {
  for (const hour of [0, 3, 6, 9]) {
    assert.ok(visibleCreatures(hour).includes("fish"));
  }
});
