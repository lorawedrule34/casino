extends Node3D

const CasinoRoom3D = preload("res://scripts/world/casino_room_3d.gd")
const CasinoPlayer3D = preload("res://scripts/player/player_3d.gd")
const MobileControls3D = preload("res://scripts/ui/mobile_controls_3d.gd")

func _ready() -> void:
	_build_environment()
	var room := CasinoRoom3D.new()
	room.name = "CasinoRoom"
	add_child(room)

	var player := CasinoPlayer3D.new()
	player.name = "Player"
	player.position = Vector3(0.0, 0.1, 2.0)
	add_child(player)

	var controls := MobileControls3D.new()
	controls.name = "MobileControls"
	add_child(controls)
	controls.movement_changed.connect(player.set_move_input)
	controls.camera_dragged.connect(player.rotate_camera)


func _build_environment() -> void:
	var world := WorldEnvironment.new()
	var environment := Environment.new()
	environment.background_mode = Environment.BG_COLOR
	environment.background_color = Color("#080709")
	environment.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	environment.ambient_light_color = Color("#766879")
	environment.ambient_light_energy = 0.45
	world.environment = environment
	add_child(world)

	var key_light := DirectionalLight3D.new()
	key_light.rotation_degrees = Vector3(-48.0, -32.0, 0.0)
	key_light.light_color = Color("#e8c99a")
	key_light.light_energy = 0.65
	key_light.shadow_enabled = true
	add_child(key_light)
