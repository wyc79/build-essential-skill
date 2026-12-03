function clamp(n, lo, hi) {
  return Math.max(lo, Math.min(hi, n));
}

export function bar(points, target, width = 20) {
  const filled = clamp(Math.round((points / target) * width), 0, width);
  return '#'.repeat(filled) + '.'.repeat(width - filled);
}

export function renderBoard(state, target) {
  return state.players
    .map((p, i) => `${i === state.turn ? '>' : ' '} ${p.name.padEnd(8)} ${bar(p.points, target)} ${p.points}`)
    .join('\n');
}

export function renderDice(dice, hold) {
  return dice.map((d, i) => (hold?.[i] ? `[${d}]` : ` ${d} `)).join(' ');
}
