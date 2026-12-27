extends CanvasLayer
class_name MobileControls

signal movement_changed(value: Vector2)
signal camera_dragged(delta_x: float)
signal interact_requested

const SETTINGS_PATH := "user://white_casino_controls.cfg"

var root_control: Control
var joystick: CasinoVirtualJoystick
var camera_drag_area: CameraDragArea
var settings_panel: PanelContainer
var size_slider: HSlider
var size_value_label: Label
var sensitivity_slider: HSlider
var sensitivity_value_label: Label
var position_button: Button
var action_buttons: Array[Button] = []
var joystick_scale := 1.0
var joystick_on_left := true
var camera_sensitivity := 0.008


class CasinoVirtualJoystick extends Control:
	signal value_changed(value: Vector2)

	var scale_factor := 1.0
	var knob_offset := Vector2.ZERO
	var active_touch := -1
	var mouse_active := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP
		queue_redraw()

	func _draw() -> void:
		var center := size * 0.5
		var outer_radius := 66.0 * scale_factor
		var knob_radius := 25.0 * scale_factor
		draw_circle(center, outer_radius, Color(0.055, 0.05, 0.06, 0.78))
		draw_arc(center, outer_radius, 0.0, TAU, 48, Color(0.55, 0.43, 0.34, 0.75), 2.0, true)
		draw_circle(center, 34.0 * scale_factor, Color(0.18, 0.15, 0.16, 0.5))
		draw_circle(center + knob_offset, knob_radius, Color(0.68, 0.54, 0.39, 0.95))
		draw_arc(center + knob_offset, knob_radius, 0.0, TAU, 32, Color(0.9, 0.76, 0.55, 0.95), 2.0, true)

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
		var max_distance := 41.0 * scale_factor
		knob_offset = (position - center).limit_length(max_distance)
		var value := knob_offset / max_distance
		if value.length() < 0.12:
			value = Vector2.ZERO
		value_changed.emit(value)
		queue_redraw()

	func _reset_stick() -> void:
		knob_offset = Vector2.ZERO
		value_changed.emit(Vector2.ZERO)
		queue_redraw()


class CameraDragArea extends Control:
	signal dragged(delta_x: float)

	var active_touch := -1
	var mouse_active := false

	func _ready() -> void:
		mouse_filter = Control.MOUSE_FILTER_STOP

	func _gui_input(event: InputEvent) -> void:
		if event is InputEventScreenTouch:
			if event.pressed and active_touch == -1:
				active_touch = event.index
				accept_event()
			elif not event.pressed and event.index == active_touch:
				active_touch = -1
				accept_event()
		elif event is InputEventScreenDrag and event.index == active_touch:
				dragged.emit(event.relative.x)
				accept_event()
		elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
			mouse_active = event.pressed
			accept_event()
		elif event is InputEventMouseMotion and mouse_active:
			dragged.emit(event.relative.x)
			accept_event()


func _ready() -> void:
	root_control = Control.new()
	root_control.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root_control.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(root_control)

	var title := Label.new()
	title.text = "WHITE CASINO  /  PROTOTYPE"
	title.position = Vector2(22.0, 16.0)
	title.add_theme_color_override("font_color", Color("#e2c99e"))
	title.add_theme_font_size_override("font_size", 18)
	root_control.add_child(title)

	if not (OS.has_feature("mobile") or DisplayServer.is_touchscreen_available()):
		return

	_load_settings()
	_create_camera_drag_area()
	_create_joystick()
	_create_action_buttons()
	_create_settings_menu()


func _load_settings() -> void:
	var config := ConfigFile.new()
	if config.load(SETTINGS_PATH) == OK:
		joystick_scale = clampf(float(config.get_value("controls", "joystick_scale", 1.0)), 0.75, 1.5)
		joystick_on_left = bool(config.get_value("controls", "joystick_on_left", true))
		camera_sensitivity = clampf(float(config.get_value("controls", "camera_sensitivity", 0.008)), 0.003, 0.02)


func _save_settings() -> void:
	var config := ConfigFile.new()
	config.set_value("controls", "joystick_scale", joystick_scale)
	config.set_value("controls", "joystick_on_left", joystick_on_left)
	config.set_value("controls", "camera_sensitivity", camera_sensitivity)
	config.save(SETTINGS_PATH)


func _create_camera_drag_area() -> void:
	camera_drag_area = CameraDragArea.new()
	camera_drag_area.name = "CameraDragArea"
	camera_drag_area.dragged.connect(_on_camera_dragged)
	root_control.add_child(camera_drag_area)
	_apply_camera_drag_layout()


func _apply_camera_drag_layout() -> void:
	if camera_drag_area == null:
		return
	camera_drag_area.anchor_top = 0.0
	camera_drag_area.anchor_bottom = 1.0
	camera_drag_area.offset_top = 0.0
	camera_drag_area.offset_bottom = 0.0
	if joystick_on_left:
		camera_drag_area.anchor_left = 0.52
		camera_drag_area.anchor_right = 1.0
	else:
		camera_drag_area.anchor_left = 0.0
		camera_drag_area.anchor_right = 0.48
	camera_drag_area.offset_left = 0.0
	camera_drag_area.offset_right = 0.0


func _create_joystick() -> void:
	joystick = CasinoVirtualJoystick.new()
	joystick.name = "MovementJoystick"
	joystick.value_changed.connect(_on_joystick_value_changed)
	root_control.add_child(joystick)
	_apply_joystick_layout()


func _apply_joystick_layout() -> void:
	if joystick == null:
		return
	var control_size := Vector2(160.0, 160.0) * joystick_scale
	joystick.scale_factor = joystick_scale
	joystick.size = control_size
	joystick.anchor_top = 1.0
	joystick.anchor_bottom = 1.0
	if joystick_on_left:
		joystick.anchor_left = 0.0
		joystick.anchor_right = 0.0
		joystick.offset_left = 24.0
		joystick.offset_right = 24.0 + control_size.x
	else:
		joystick.anchor_left = 1.0
		joystick.anchor_right = 1.0
		joystick.offset_left = -24.0 - control_size.x
		joystick.offset_right = -24.0
	joystick.offset_top = -control_size.y - 28.0
	joystick.offset_bottom = -28.0
	joystick.queue_redraw()


func _create_action_buttons() -> void:
	for old_button in action_buttons:
		old_button.queue_free()
	action_buttons.clear()
	if joystick_on_left:
		_make_action_button("E", Vector2(-118.0, -126.0), true, func(): interact_requested.emit())
	else:
		_make_action_button("E", Vector2(60.0, -126.0), false, func(): interact_requested.emit())


func _make_action_button(label_text: String, offset: Vector2, right_anchor: bool, action: Callable) -> void:
	var button := Button.new()
	button.text = label_text
	button.focus_mode = Control.FOCUS_NONE
	button.add_theme_font_size_override("font_size", 22)
	_set_button_rect(button, offset, right_anchor)
	button.pressed.connect(action)
	root_control.add_child(button)
	action_buttons.append(button)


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


func _create_settings_menu() -> void:
	var settings_button := Button.new()
	settings_button.text = "⚙"
	settings_button.tooltip_text = "Настройки управления"
	settings_button.focus_mode = Control.FOCUS_NONE
	settings_button.add_theme_font_size_override("font_size", 24)
	settings_button.anchor_left = 1.0
	settings_button.anchor_right = 1.0
	settings_button.offset_left = -82.0
	settings_button.offset_right = -22.0
	settings_button.offset_top = 18.0
	settings_button.offset_bottom = 78.0
	settings_button.pressed.connect(_toggle_settings)
	root_control.add_child(settings_button)

	settings_panel = PanelContainer.new()
	settings_panel.name = "ControlsSettingsPanel"
	settings_panel.anchor_left = 1.0
	settings_panel.anchor_right = 1.0
	settings_panel.offset_left = -330.0
	settings_panel.offset_right = -22.0
	settings_panel.offset_top = 90.0
	settings_panel.offset_bottom = 360.0
	settings_panel.visible = false
	settings_panel.mouse_filter = Control.MOUSE_FILTER_STOP
	root_control.add_child(settings_panel)

	var layout := VBoxContainer.new()
	layout.add_theme_constant_override("separation", 8)
	settings_panel.add_child(layout)

	var heading := Label.new()
	heading.text = "НАСТРОЙКИ УПРАВЛЕНИЯ"
	heading.add_theme_color_override("font_color", Color("#e2c99e"))
	layout.add_child(heading)

	var size_label := Label.new()
	size_label.text = "Размер стика"
	layout.add_child(size_label)

	size_slider = HSlider.new()
	size_slider.min_value = 0.75
	size_slider.max_value = 1.5
	size_slider.step = 0.05
	size_slider.value = joystick_scale
	size_slider.custom_minimum_size = Vector2(240.0, 28.0)
	size_slider.value_changed.connect(_on_stick_size_changed)
	layout.add_child(size_slider)

	size_value_label = Label.new()
	layout.add_child(size_value_label)
	_update_size_label(joystick_scale)

	position_button = Button.new()
	position_button.text = "Сторона стика: слева" if joystick_on_left else "Сторона стика: справа"
	position_button.pressed.connect(_toggle_joystick_side)
	layout.add_child(position_button)

	var sensitivity_label := Label.new()
	sensitivity_label.text = "Чувствительность камеры"
	layout.add_child(sensitivity_label)

	sensitivity_slider = HSlider.new()
	sensitivity_slider.min_value = 0.003
	sensitivity_slider.max_value = 0.02
	sensitivity_slider.step = 0.001
	sensitivity_slider.value = camera_sensitivity
	sensitivity_slider.custom_minimum_size = Vector2(240.0, 28.0)
	sensitivity_slider.value_changed.connect(_on_camera_sensitivity_changed)
	layout.add_child(sensitivity_slider)

	sensitivity_value_label = Label.new()
	layout.add_child(sensitivity_value_label)
	_update_sensitivity_label(camera_sensitivity)

	var close_button := Button.new()
	close_button.text = "Закрыть"
	close_button.pressed.connect(_toggle_settings)
	layout.add_child(close_button)


func _toggle_settings() -> void:
	settings_panel.visible = not settings_panel.visible


func _on_stick_size_changed(value: float) -> void:
	joystick_scale = value
	_apply_joystick_layout()
	_update_size_label(value)
	_save_settings()


func _update_size_label(value: float) -> void:
	if size_value_label != null:
		size_value_label.text = "%d%%" % int(round(value * 100.0))


func _toggle_joystick_side() -> void:
	joystick_on_left = not joystick_on_left
	position_button.text = "Сторона стика: слева" if joystick_on_left else "Сторона стика: справа"
	_apply_joystick_layout()
	_apply_camera_drag_layout()
	_create_action_buttons()
	_save_settings()


func _on_camera_sensitivity_changed(value: float) -> void:
	camera_sensitivity = value
	_update_sensitivity_label(value)
	_save_settings()


func _update_sensitivity_label(value: float) -> void:
	if sensitivity_value_label != null:
		sensitivity_value_label.text = "%.3f" % value


func _on_camera_dragged(delta_x: float) -> void:
	camera_dragged.emit(delta_x * camera_sensitivity)


func _on_joystick_value_changed(value: Vector2) -> void:
	movement_changed.emit(value)
