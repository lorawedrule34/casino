extends CanvasLayer
class_name MobileControls

signal movement_changed(value: Vector2)
signal rotate_requested(direction: int)
signal interact_requested


class CasinoVirtualJoystick extends Control:
	signal value_changed(value: Vector2)

	const OUTER_RADIUS := 66.0
	const KNOB_RADIUS := 25.0
	var knob_offset := Vector2.ZERO
	var active_touch := -1
	var mouse_active := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		queue_redraw()

	func _draw() -> void:
		var center := size * 0.5
		draw_circle(center, OUTER_RADIUS, Color(0.055, 0.05, 0.06, 0.78))
		draw_arc(center, OUTER_RADIUS, 0.0, TAU, 48, Color(0.55, 0.43, 0.34, 0.75), 2.0, true)
		draw_circle(center, 34.0, Color(0.18, 0.15, 0.16, 0.5))
		draw_circle(center + knob_offset, KNOB_RADIUS, Color(0.68, 0.54, 0.39, 0.95))
		draw_arc(center + knob_offset, KNOB_RADIUS, 0.0, TAU, 32, Color(0.9, 0.76, 0.55, 0.95), 2.0, true)

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventScreenTouch:
			if event.pressed and active_touch == -1:
				active_touch = event.index
				_update_stick(event.position)
				accept_event()
			elif not event.pressed and event.index == active_touch:
				active_touch = -1
				_reset_stick()
				accept_event()
		elif event is InputEventScreenDrag and event.index == active_touch:
			_update_stick(event.position)
			accept_event()
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			mouse_active = event.pressed
			if mouse_active:
				_update_stick(event.position)
			else:
				_reset_stick()
			accept_event()
		elif event is InputEventMouseMotion and mouse_active:
			_update_stick(event.position)
			accept_event()

	func _update_stick(position: Vector2) -> void:
		var center := size * 0.5
		knob_offset = (position - center).limit_length(OUTER_RADIUS - KNOB_RADIUS)
		var value := knob_offset / (OUTER_RADIUS - KNOB_RADIUS)
		if value.length() < 0.12:
			value = Vector2.ZERO
		value_changed.emit(value)
		queue_redraw()

	func _reset_stick() -> void:
		knob_offset = Vector2.ZERO
		value_changed.emit(Vector2.ZERO)
		queue_redraw()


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

	if not (OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()):
		return

	var joystick := CasinoVirtualJoystick.new()
	joystick.name = "MovementJoystick"
	joystick.anchor_left = 0.0
	joystick.anchor_right = 0.0
	joystick.anchor_top = 1.0
	joystick.anchor_bottom = 1.0
	joystick.offset_left = 24.0
	joystick.offset_top = -188.0
	joystick.offset_right = 184.0
	joystick.offset_bottom = -28.0
	joystick.value_changed.connect(_on_joystick_value_changed)
	root.add_child(joystick)

	_make_action_button(root, "↶", Vector2(-154.0, -126.0), true, func(): rotate_requested.emit(-1))
	_make_action_button(root, "↷", Vector2(-82.0, -126.0), true, func(): rotate_requested.emit(1))
	_make_action_button(root, "E", Vector2(-118.0, -198.0), true, func(): interact_requested.emit())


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


func _on_joystick_value_changed(value: Vector2) -> void:
	movement_changed.emit(value)
