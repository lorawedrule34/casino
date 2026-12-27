extends CanvasLayer
class_name MobileControls

signal movement_changed(value: Vector2)
signal rotate_requested(direction: int)
signal interact_requested

var held_directions: Dictionary = {}


func _ready() -> void:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	var title := Label.new()
	title.text = "WHITE CASINO  /  PROTOTYPE"
	title.position = Vector2(22.0, 16.0)
	title.add_theme_color_override("font_color", Color("#e2c99e"))
	title.add_theme_font_size_override("font_size", 18)
	root.add_child(title)

	if not DisplayServer.is_touchscreen_available():
		return

	_make_hold_button(root, "↑", Vector2(88.0, -190.0), Vector2(0.0, -1.0), false)
	_make_hold_button(root, "←", Vector2(22.0, -124.0), Vector2(-1.0, 0.0), false)
	_make_hold_button(root, "→", Vector2(154.0, -124.0), Vector2(1.0, 0.0), false)
	_make_hold_button(root, "↓", Vector2(88.0, -58.0), Vector2(0.0, 1.0), false)

	_make_action_button(root, "↶", Vector2(-154.0, -126.0), true, func(): rotate_requested.emit(-1))
	_make_action_button(root, "↷", Vector2(-82.0, -126.0), true, func(): rotate_requested.emit(1))
	_make_action_button(root, "E", Vector2(-118.0, -198.0), true, func(): interact_requested.emit())


func _make_hold_button(
	root: Control,
	label_text: String,
	offset: Vector2,
	direction: Vector2,
	right_anchor: bool
) -> void:
	var button := Button.new()
	button.text = label_text
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 24)
	_set_button_rect(button, offset, right_anchor)
	button.button_down.connect(_on_direction_down.bind(direction))
	button.button_up.connect(_on_direction_up.bind(direction))
	root.add_child(button)


func _make_action_button(
	root: Control,
	label_text: String,
	offset: Vector2,
	right_anchor: bool,
	action: Callable
) -> void:
	var button := Button.new()
	button.text = label_text
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 22)
	_set_button_rect(button, offset, right_anchor)
	button.pressed.connect(action)
	root.add_child(button)


func _set_button_rect(button: Button, offset: Vector2, right_anchor: bool) -> void:
	var anchor := 1.0 if right_anchor else 0.0
	button.anchor_left = anchor
	button.anchor_right = anchor
	button.anchor_top = 1.0
	button.anchor_bottom = 1.0
	button.offset_left = offset.x
	button.offset_top = offset.y
	button.offset_right = offset.x + 64.0
	button.offset_bottom = offset.y + 64.0


func _on_direction_down(direction: Vector2) -> void:
	held_directions[direction] = true
	_emit_movement()


func _on_direction_up(direction: Vector2) -> void:
	held_directions.erase(direction)
	_emit_movement()


func _emit_movement() -> void:
	var value := Vector2.ZERO
	for direction in held_directions:
		value += direction
	movement_changed.emit(value.limit_length(1.0))
