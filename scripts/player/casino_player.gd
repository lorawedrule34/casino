extends Node2D
class_name CasinoPlayer

var room: Node2D
var logical_position := Vector2(9.0, 7.0)
var move_speed := 4.2
var mobile_input := Vector2.ZERO
var camera: Camera2D


func _ready() -> void:
	z_index = 20
	camera = Camera2D.new()
	camera.name = "PlayerCamera"
	camera.zoom = Vector2.ONE
	add_child(camera)
	camera.make_current()
	queue_redraw()


func _process(delta: float) -> void:
	var screen_direction := mobile_input

	if Input.is_key_pressed(KEY_LEFT) or Input.is_key_pressed(KEY_A):
		screen_direction.x -= 1.0
	if Input.is_key_pressed(KEY_RIGHT) or Input.is_key_pressed(KEY_D):
		screen_direction.x += 1.0
	if Input.is_key_pressed(KEY_UP) or Input.is_key_pressed(KEY_W):
		screen_direction.y -= 1.0
	if Input.is_key_pressed(KEY_DOWN) or Input.is_key_pressed(KEY_S):
		screen_direction.y += 1.0

	if screen_direction.length() > 1.0:
		screen_direction = screen_direction.normalized()

	# Keep movement relative to the camera after the player rotates the view.
	screen_direction = screen_direction.rotated(camera.rotation)
	var logical_direction := Vector2(
		0.5 * (screen_direction.x / 32.0 + screen_direction.y / 16.0),
		0.5 * (screen_direction.y / 16.0 - screen_direction.x / 32.0)
	).normalized()

	if logical_direction.length_squared() > 0.001:
		_move_in_world(logical_direction * move_speed * delta)

	if room != null:
		global_position = room.to_global(room.world_to_screen(logical_position))


func _move_in_world(motion: Vector2) -> void:
	var candidate := logical_position + motion
	candidate.x = clampf(candidate.x, 0.8, 17.2)
	candidate.y = clampf(candidate.y, 0.8, 13.2)

	if room == null or not room.is_blocked(candidate):
		logical_position = candidate
		return

	# Simple axis sliding keeps movement from sticking on furniture corners.
	var candidate_x := Vector2(candidate.x, logical_position.y)
	var candidate_y := Vector2(logical_position.x, candidate.y)
	if not room.is_blocked(candidate_x):
		logical_position.x = candidate_x.x
	if not room.is_blocked(candidate_y):
		logical_position.y = candidate_y.y


func set_mobile_input(value: Vector2) -> void:
	mobile_input = value


func rotate_camera(direction: int) -> void:
	camera.rotation = wrapf(camera.rotation + float(direction) * PI * 0.5, -TAU, TAU)


func _draw() -> void:
	# Temporary character silhouette. It will be replaced by an animated sprite.
	draw_colored_polygon(
		PackedVector2Array([
			Vector2(-13.0, 0.0),
			Vector2(0.0, -7.0),
			Vector2(13.0, 0.0),
			Vector2(0.0, 7.0)
		]),
		Color(0.0, 0.0, 0.0, 0.35)
	)
	draw_rect(Rect2(-8.0, -31.0, 16.0, 25.0), Color("#29242a"))
	draw_rect(Rect2(-7.0, -43.0, 14.0, 14.0), Color("#c59a79"))
	draw_rect(Rect2(-8.0, -46.0, 16.0, 7.0), Color("#211b22"))
	draw_rect(Rect2(-7.0, -9.0, 5.0, 8.0), Color("#8d6a53"))
	draw_rect(Rect2(2.0, -9.0, 5.0, 8.0), Color("#8d6a53"))
