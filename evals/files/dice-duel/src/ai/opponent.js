// The computer's choice of dice to hold: keep the faces that already score.
function tally(dice) {
  const c = {};
  for (const d of dice) c[d] = (c[d] || 0) + 1;
  return c;
}

function quickScore(dice) {
  const s = [...dice].sort().join('');
  if (s === '12345' || s === '23456') return 40;
  let total = 0;
  for (const [face, n] of Object.entries(tally(dice))) {
    if (n >= 3) total += Number(face) * 5;
    else if (n == 2) total += Number(face) * 2;
  }
  return total;
}

export function chooseHold(dice) {
  if (quickScore(dice) === 40) return dice.map(() => true);
  const c = tally(dice);
  return dice.map((d) => c[d] >= 2);
}

export function expectedGain(dice) {
  return quickScore(dice);
}
