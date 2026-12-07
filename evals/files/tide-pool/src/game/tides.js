// Tide level over a 12-hour cycle: 10 is high tide, 0 is low tide.
const CYCLE_HOURS = 12;

function clamp(n, lo, hi) {
  return Math.min(hi, Math.max(lo, n));
}

export function tideLevel(hour) {
  const phase = ((hour % CYCLE_HOURS) + CYCLE_HOURS) % CYCLE_HOURS;
  const level = Math.round(5 + 5 * Math.cos((phase / CYCLE_HOURS) * 2 * Math.PI));
  return clamp(level, 0, 10);
}

export function isLowTide(hour) {
  return tideLevel(hour) <= 2;
}
