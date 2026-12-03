export const TARGET = 100;

function counts(dice) {
  const c = new Map();
  for (const d of dice) c.set(d, (c.get(d) ?? 0) + 1);
  return c;
}

// Score of one final roll: straights beat sets; otherwise each pair is 2x face, each triple 5x face.
export function score(dice) {
  const sorted = [...dice].sort((a, b) => a - b).join('');
  if (sorted === '12345' || sorted === '23456') return 40;
  let total = 0;
  for (const [face, n] of counts(dice)) {
    if (n >= 3) total += face * 5;
    else if (n === 2) total += face * 2;
  }
  return total;
}

export function applyTurn(state, dice) {
  const players = state.players.map((p, i) =>
    i === state.turn ? { ...p, points: p.points + score(dice) } : p,
  );
  const winner = players.find((p) => p.points >= TARGET)?.name ?? null;
  return { ...state, players, turn: (state.turn + 1) % players.length, winner };
}
