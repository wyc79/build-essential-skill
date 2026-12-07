// The sprite for each creature, and the ambient sound.
export const SPRITES = {
  crab: "assets/sprites/crab.png",
  starfish: "assets/sprites/starfish.png",
};

export const AMBIENT = "assets/audio/waves.ogg";

export function spriteFor(creature) {
  return SPRITES[creature] ?? null;
}
