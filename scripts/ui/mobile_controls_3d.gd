extends CanvasLayer
class_name MobileControls3D

signal movement_changed(value: Vector2)
signal camera_dragged(delta_x: float)

var joystick: Control
var drag_area: Control


class TouchJoystick extends Control:
	signal changed(value: Vector2)
	var knob := Vector2.ZERO
	var active_index := -1

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _draw() -> void:
		var center := size * 0.5
		draw_circle(center, 62.0, Color(0.06, 0.05, 0.06, 0.8))
		draw_arc(center, 62.0, 0.0, TAU, 48, Color("#987b5c"), 2.0, true)
		draw_circle(center + knob, 24.0, Color("#c4a174"))

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventScreenTouch:
			if event.pressed and active_index == -1:
				active_index = event.index
				_update_value(event.position)
			elif not event.pressed and event.index == active_index:
				active_index = -1
				_reset()
		elif event is InputEventScreenDrag and event.index == active_index:
			_update_value(event.position)
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			if event.pressed:
				_update_value(event.position)
			else:
				_reset()
		elif event is InputEventMouseMotion and Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
			_update_value(event.position)

	func _update_value(position: Vector2) -> void:
		knob = (position - size * 0.5).limit_length(38.0)
		var value := knob / 38.0
		if value.length() < 0.12:
			value = Vector2.ZERO
		changed.emit(value)
		queue_redraw()

	func _reset() -> void:
		knob = Vector2.ZERO
		changed.emit(Vector2.ZERO)
		queue_redraw()


class TouchCameraArea extends Control:
	signal dragged(delta_x: float)
	var active_index := -1
	var mouse_drag := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventScreenTouch:
			if event.pressed and active_index == -1:
				active_index = event.index
			elif not event.pressed and event.index == active_index:
				active_index = -1
		elif event is InputEventScreenDrag and event.index == active_index:
			dragged.emit(event.relative.x * 0.008)
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			mouse_drag = event.pressed
		elif event is InputEventMouseMotion and mouse_drag:
			dragged.emit(event.relative.x * 0.008)


func _ready() -> void:
	var root := Control.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root)

	var heading := Label.new()
	heading.text = "WHITE CASINO  /  3D PROTOTYPE"
	heading.position = Vector2(10.0, 8.0)
	heading.add_theme_color_override("font_color", Color("#e2c99e"))
	root.add_child(heading)

	if not (OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()):
		return

	joystick = TouchJoystick.new()
	joystick.position = Vector2(20.0, 190.0)
	joystick.size = Vector2(140.0, 140.0)
	joystick.changed.connect(func(value: Vector2): movement_changed.emit(value))
	root.add_child(joystick)

	drag_area = TouchCameraArea.new()
	drag_area.anchor_left = 0.5
	drag_area.anchor_right = 1.0
	drag_area.anchor_bottom = 1.0
	drag_area.mouse_filter = Control.MOUSE_FILTER_STOP
	drag_area.dragged.connect(func(value: float): camera_dragged.emit(value))
	root.add_child(drag_area)
