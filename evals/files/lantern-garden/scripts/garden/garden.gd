extends Node2D
## The garden scene: lanterns and plants on a grid; the night advances one hour at a time.

@export var radius := 2

var hour := 0
var lanterns := {}  # Vector2i -> fuel left
var plants := {}  # Vector2i -> hours lit


func place_lantern(pos: Vector2i) -> void:
	lanterns[pos] = Lanterns.MAX_FUEL


func plant(pos: Vector2i) -> void:
	plants[pos] = 0


func advance_hour() -> void:
	hour += 1
	for pos in lanterns:
		lanterns[pos] = Lanterns.burn(lanterns[pos], 1)
	for plant_pos in plants:
		for lantern_pos in lanterns:
			if lanterns[lantern_pos] > 0 and Lanterns.lights(lantern_pos, plant_pos, radius):
				plants[plant_pos] += 1
				break
	$Hud.show_hour(hour)


func blooming() -> int:
	var count := 0
	for plant_pos in plants:
		if Growth.stage_for(plants[plant_pos]) == "bloom":
			count += 1
	return count
