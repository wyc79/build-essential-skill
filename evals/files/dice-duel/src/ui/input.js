// "1 3 5" -> hold dice 1, 3 and 5 (1-based); anything else holds nothing.
export function parseHold(text, count = 5) {
  const hold = Array(count).fill(false);
  for (const token of text.trim().split(/\s+/)) {
    const i = Number(token) - 1;
    if (Number.isInteger(i) && i >= 0 && i < count) hold[i] = true;
  }
  return hold;
}
