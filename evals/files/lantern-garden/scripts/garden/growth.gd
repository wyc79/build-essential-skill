class_name Growth
extends RefCounted
## Growth rules: how a plant grows from the hours of light it gets. No nodes, no scene tree.

const STAGES := ["seed", "sprout", "bud", "bloom"]
const HOURS_PER_STAGE := 6


static func stage_for(hours_lit: int) -> String:
	var index := clampi(hours_lit / HOURS_PER_STAGE, 0, STAGES.size() - 1)
	return STAGES[index]


static func hours_to_bloom(hours_lit: int) -> int:
	return maxi(0, HOURS_PER_STAGE * (STAGES.size() - 1) - hours_lit)
