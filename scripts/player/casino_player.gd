extends Node2D
class_name CasinoPlayer

const WALK_TEXTURE: Texture2D = preload("res://assets/sprites/player/player_walk.png")

var room
var logical_position := Vector2(9.0, 7.0)
var move_speed := 4.2
var mobile_input := Vector2.ZERO
var camera: Camera2D
var player_sprite: Sprite2D
var walk_animation_time := 0.0
var is_walking := false
var camera_quadrant := 0


func _ready() -> void:
	z_index = 20
	camera = Camera2D.new()
	camera.name = "PlayerCamera"
	camera.zoom = Vector2.ONE
	camera.ignore_rotation = false
	camera.enabled = true
	add_child(camera)
	camera.make_current()

	player_sprite = Sprite2D.new()
	player_sprite.name = "PlayerSprite"
	player_sprite.texture = WALK_TEXTURE
	player_sprite.hframes = 4
	player_sprite.frame = 0
	player_sprite.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	player_sprite.position = Vector2(0.0, -36.0)
	player_sprite.centered = true
	add_child(player_sprite)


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

	screen_direction = screen_direction.rotated(-camera.rotation)
	var logical_direction := Vector2(
		0.5 * (screen_direction.x / 32.0 + screen_direction.y / 16.0),
		0.5 * (screen_direction.y / 16.0 - screen_direction.x / 32.0)
	).normalized()

	if logical_direction.length_squared() > 0.001:
		_move_in_world(logical_direction * move_speed * delta)
		if not is_walking:
			is_walking = true
			walk_animation_time = 0.0
		walk_animation_time += delta
		player_sprite.frame = int(walk_animation_time * 9.0) % 4
	elif is_walking:
		player_sprite.frame = 0
		is_walking = false
		walk_animation_time = 0.0

	if room != null:
		global_position = room.to_global(room.world_to_screen(logical_position))


func _move_in_world(motion: Vector2) -> void:
	var candidate := logical_position + motion
	candidate.x = clampf(candidate.x, 0.8, 17.2)
	candidate.y = clampf(candidate.y, 0.8, 13.2)

	if room == null or not room.is_blocked(candidate):
		logical_position = candidate
		return

	var candidate_x := Vector2(candidate.x, logical_position.y)
	var candidate_y := Vector2(logical_position.x, candidate.y)
	if not room.is_blocked(candidate_x):
		logical_position.x = candidate_x.x
	if not room.is_blocked(candidate_y):
		logical_position.y = candidate_y.y


func set_mobile_input(value: Vector2) -> void:
	mobile_input = value


func rotate_camera(direction: int) -> void:
	camera_quadrant = posmod(camera_quadrant + direction, 4)
	camera.rotation = float(camera_quadrant) * PI * 0.5
	camera.force_update_scroll()
	camera.reset_smoothing()
	print("WHITE CASINO: camera quadrant = ", camera_quadrant, " rotation = ", camera.rotation_degrees, " degrees")
