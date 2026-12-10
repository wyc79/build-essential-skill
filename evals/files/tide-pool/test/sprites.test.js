import { test } from "node:test";
import assert from "node:assert/strict";
import { spriteFor } from "../src/render/sprites.js";

test("a creature with art has a sprite under assets/sprites, others have none", () => {
  assert.equal(spriteFor("crab"), "assets/sprites/crab.png");
  assert.equal(spriteFor("jelly"), null);
});
