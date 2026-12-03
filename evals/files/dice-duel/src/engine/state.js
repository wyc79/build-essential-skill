export function newGame(names) {
  return { players: names.map((name) => ({ name, points: 0 })), turn: 0, winner: null };
}
