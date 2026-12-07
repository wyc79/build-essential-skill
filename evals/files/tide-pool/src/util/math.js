export function clamp(n, lo, hi) {
  return Math.min(hi, Math.max(lo, n));
}

export function lerp(a, b, t) {
  return a + (b - a) * t;
}
