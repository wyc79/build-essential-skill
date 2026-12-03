import test from 'node:test';
import assert from 'node:assert/strict';
import { score, applyTurn } from '../src/engine/rules.js';
import { newGame } from '../src/engine/state.js';

test('straights score 40', () => {
  assert.equal(score([3, 1, 2, 5, 4]), 40);
  assert.equal(score([6, 2, 3, 4, 5]), 40);
});

test('pairs and triples', () => {
  assert.equal(score([2, 2, 5, 5, 5]), 2 * 2 + 5 * 5);
  assert.equal(score([1, 3, 4, 6, 6]), 12);
});

test('applyTurn adds points, passes the turn, and finds a winner', () => {
  let s = newGame(['a', 'b']);
  s = { ...s, players: [{ name: 'a', points: 90 }, { name: 'b', points: 0 }] };
  s = applyTurn(s, [6, 6, 6, 1, 2]);
  assert.equal(s.players[0].points, 120);
  assert.equal(s.turn, 1);
  assert.equal(s.winner, 'a');
});
