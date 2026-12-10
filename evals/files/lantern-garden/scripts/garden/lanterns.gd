class_name Lanterns
extends RefCounted
## Lantern rules: fuel burns one unit an hour; a lit lantern reaches plants within its radius.

const MAX_FUEL := 12


static func burn(fuel: int, hours: int) -> int:
	return clampi(fuel - hours, 0, MAX_FUEL)


static func lights(lantern_pos: Vector2i, plant_pos: Vector2i, radius: int) -> bool:
	var d := lantern_pos - plant_pos
	return absi(d.x) + absi(d.y) <= radius
