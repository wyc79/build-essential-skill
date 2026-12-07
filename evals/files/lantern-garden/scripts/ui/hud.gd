extends CanvasLayer
## The heads-up display: the current hour of the night.

@onready var hour_label: Label = $HourLabel


func show_hour(hour: int) -> void:
	hour_label.text = "Hour %d" % hour
