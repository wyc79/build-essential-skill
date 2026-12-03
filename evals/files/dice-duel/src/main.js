import readline from 'node:readline/promises';
import { stdin, stdout, argv } from 'node:process';
import { makeRng, roll } from './engine/dice.js';
import { applyTurn, TARGET } from './engine/rules.js';
import { newGame } from './engine/state.js';
import { chooseHold } from './ai/opponent.js';
import { renderBoard, renderDice } from './ui/render.js';
import { parseHold } from './ui/input.js';

const seedArg = argv.indexOf('--seed');
const rng = makeRng(seedArg > 0 ? Number(argv[seedArg + 1]) : Date.now());
const rl = readline.createInterface({ input: stdin, output: stdout });
let state = newGame(['You', 'Computer']);

while (!state.winner) {
  console.log(`\n${renderBoard(state, TARGET)}`);
  let dice = roll(rng, 5);
  const hold =
    state.turn === 0
      ? parseHold(await rl.question(`${renderDice(dice)}  hold which? `))
      : chooseHold(dice);
  dice = dice.map((d, i) => (hold[i] ? d : roll(rng, 1)[0]));
  console.log(`${state.players[state.turn].name} final: ${renderDice(dice, hold)}`);
  state = applyTurn(state, dice);
}
console.log(`\n${state.winner} wins!`);
rl.close();
