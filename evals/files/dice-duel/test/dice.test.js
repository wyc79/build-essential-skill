import test from 'node:test';
import assert from 'node:assert/strict';
import { makeRng, roll } from '../src/engine/dice.js';

test('same seed, same rolls', () => {
  assert.deepEqual(roll(makeRng(7), 10), roll(makeRng(7), 10));
});

test('rolls are 1..sides', () => {
  for (const d of roll(makeRng(1), 200)) assert.ok(d >= 1 && d <= 6);
});
