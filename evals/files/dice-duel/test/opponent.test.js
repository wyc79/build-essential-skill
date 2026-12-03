import test from 'node:test';
import assert from 'node:assert/strict';
import { chooseHold } from '../src/ai/opponent.js';
import { parseHold } from '../src/ui/input.js';

test('holds every die of a straight', () => {
  assert.deepEqual(chooseHold([1, 2, 3, 4, 5]), [true, true, true, true, true]);
});

test('holds pairs', () => {
  assert.deepEqual(chooseHold([4, 1, 4, 6, 2]), [true, false, true, false, false]);
});

test('parseHold', () => {
  assert.deepEqual(parseHold('1 3'), [true, false, true, false, false]);
});
