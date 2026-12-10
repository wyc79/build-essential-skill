import { isLowTide } from "./tides.js";

const POOL_CREATURES = ["crab", "starfish", "anemone"];
const OPEN_WATER = ["fish", "jelly"];

// The creatures a player can find at the given hour: tide-pool creatures only at low tide.
export function visibleCreatures(hour) {
  return isLowTide(hour) ? [...POOL_CREATURES, ...OPEN_WATER] : [...OPEN_WATER];
}
