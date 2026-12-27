extends Node2D

const CasinoRoom = preload("res://scripts/world/casino_room.gd")
const CasinoPlayer = preload("res://scripts/player/casino_player.gd")
const MobileControls = preload("res://scripts/ui/mobile_controls.gd")

var player: Node2D


func _ready() -> void:
	var room = CasinoRoom.new()
	room.name = "CasinoMainHall"
	add_child(room)

	player = CasinoPlayer.new()
	player.name = "Player"
	player.room = room
	player.logical_position = Vector2(9.0, 7.0)
	add_child(player)

	var controls = MobileControls.new()
	controls.name = "MobileControls"
	add_child(controls)

	controls.movement_changed.connect(player.set_mobile_input)
	controls.rotate_requested.connect(player.rotate_camera)
	controls.interact_requested.connect(_on_interact)


func _unhandled_input(event: InputEvent) -> void:
	if not event is InputEventKey or not event.pressed or event.echo:
		return

	match event.keycode:
		KEY_Q:
			player.rotate_camera(-1)
		KEY_E:
			player.rotate_camera(1)
		KEY_SPACE:
			_on_interact()


func _on_interact() -> void:
	print("WHITE CASINO: interaction system placeholder")
