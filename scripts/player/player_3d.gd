extends CharacterBody3D
class_name CasinoPlayer3D

var move_input := Vector2.ZERO
var camera_pivot: Node3D
var camera: Camera3D
var visual: Node3D
var animation_player: AnimationPlayer
var current_animation := ""

const MOVE_SPEED := 4.2
const CAMERA_SENSITIVITY := 1.0

const COLORS := {
	"skin": Color("#c49a7c"),
	"hair": Color("#17151b"),
	"coat": Color("#542b36"),
	"coat_shadow": Color("#321c29"),
	"shirt": Color("#d6cbb7"),
	"gold": Color("#bd9251"),
	"trousers": Color("#211d27"),
	"boots": Color("#17141b"),
	"eyes": Color("#21151b")
}


func _ready() -> void:
	_build_character()
	_build_animations()
	_build_camera()
	_play_animation("idle")


func _physics_process(delta: float) -> void:
	var forward := -camera_pivot.global_basis.z
	forward.y = 0.0
	forward = forward.normalized()
	var right := camera_pivot.global_basis.x
	right.y = 0.0
	right = right.normalized()
	var direction := (right * move_input.x + forward * -move_input.y).normalized()

	velocity.x = direction.x * MOVE_SPEED
	velocity.z = direction.z * MOVE_SPEED
	if not is_on_floor():
		velocity.y -= 18.0 * delta
	else:
		velocity.y = 0.0
	move_and_slide()

	if direction.length() > 0.05:
		visual.rotation.y = atan2(direction.x, direction.z)
		_play_animation("walk")
	else:
		_play_animation("idle")


func _build_character() -> void:
	var collision := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.30
	capsule.height = 1.78
	collision.shape = capsule
	collision.position.y = 0.89
	add_child(collision)

	visual = Node3D.new()
	visual.name = "Visual"
	add_child(visual)

	# Long casino coat and shirt front.
	_add_box(visual, "CoatBody", Vector3(0.62, 0.78, 0.38), Vector3(0.0, 1.02, 0.0), COLORS.coat)
	_add_box(visual, "Shirt", Vector3(0.20, 0.55, 0.035), Vector3(0.0, 1.08, 0.205), COLORS.shirt)
	_add_box(visual, "Tie", Vector3(0.075, 0.32, 0.045), Vector3(0.0, 1.12, 0.232), COLORS.coat_shadow)
	_add_box(visual, "LeftLapel", Vector3(0.075, 0.38, 0.045), Vector3(-0.15, 1.25, 0.215), COLORS.gold, Vector3(0.0, 0.0, -0.22))
	_add_box(visual, "RightLapel", Vector3(0.075, 0.38, 0.045), Vector3(0.15, 1.25, 0.215), COLORS.gold, Vector3(0.0, 0.0, 0.22))
	_add_box(visual, "CoatHem", Vector3(0.64, 0.10, 0.40), Vector3(0.0, 0.63, 0.0), COLORS.coat_shadow)
	_add_box(visual, "Belt", Vector3(0.52, 0.07, 0.40), Vector3(0.0, 0.70, 0.0), COLORS.gold)

	# Neck and angular head.
	_add_box(visual, "Neck", Vector3(0.18, 0.18, 0.18), Vector3(0.0, 1.48, 0.0), COLORS.skin)
	var head := Node3D.new()
	head.name = "Head"
	head.position = Vector3(0.0, 1.66, 0.0)
	visual.add_child(head)
	_add_box(head, "Face", Vector3(0.39, 0.43, 0.34), Vector3(0.0, 0.0, 0.015), COLORS.skin)
	_add_box(head, "HairTop", Vector3(0.43, 0.16, 0.39), Vector3(0.0, 0.20, -0.015), COLORS.hair)
	_add_box(head, "HairBack", Vector3(0.42, 0.34, 0.12), Vector3(0.0, 0.01, -0.19), COLORS.hair)
	_add_box(head, "HairFringe", Vector3(0.42, 0.13, 0.12), Vector3(0.0, 0.12, 0.19), COLORS.hair)
	_add_box(head, "SideLockL", Vector3(0.10, 0.29, 0.13), Vector3(-0.17, -0.06, 0.12), COLORS.hair)
	_add_box(head, "SideLockR", Vector3(0.10, 0.29, 0.13), Vector3(0.17, -0.06, 0.12), COLORS.hair)
	_add_box(head, "EyeL", Vector3(0.045, 0.035, 0.025), Vector3(-0.09, 0.01, 0.19), COLORS.eyes)
	_add_box(head, "EyeR", Vector3(0.045, 0.035, 0.025), Vector3(0.09, 0.01, 0.19), COLORS.eyes)

	# Articulated arms. Pivots sit at the shoulders; lower pieces follow them.
	var left_arm := _make_limb(visual, "LeftArm", Vector3(-0.38, 1.34, 0.0), COLORS.coat, Vector3(0.18, 0.48, 0.20))
	_add_box(left_arm, "LeftCuff", Vector3(0.19, 0.12, 0.21), Vector3(0.0, -0.47, 0.0), COLORS.gold)
	_add_box(left_arm, "LeftHand", Vector3(0.15, 0.16, 0.16), Vector3(0.0, -0.59, 0.0), COLORS.skin)
	var right_arm := _make_limb(visual, "RightArm", Vector3(0.38, 1.34, 0.0), COLORS.coat, Vector3(0.18, 0.48, 0.20))
	_add_box(right_arm, "RightCuff", Vector3(0.19, 0.12, 0.21), Vector3(0.0, -0.47, 0.0), COLORS.gold)
	_add_box(right_arm, "RightHand", Vector3(0.15, 0.16, 0.16), Vector3(0.0, -0.59, 0.0), COLORS.skin)

	# Separate legs provide a readable walk cycle.
	var left_leg := _make_limb(visual, "LeftLeg", Vector3(-0.17, 0.66, 0.0), COLORS.trousers, Vector3(0.23, 0.58, 0.25))
	_add_box(left_leg, "LeftBoot", Vector3(0.25, 0.16, 0.38), Vector3(0.0, -0.34, 0.07), COLORS.boots)
	_add_box(left_leg, "LeftBootTrim", Vector3(0.25, 0.045, 0.39), Vector3(0.0, -0.27, 0.07), COLORS.gold)
	var right_leg := _make_limb(visual, "RightLeg", Vector3(0.17, 0.66, 0.0), COLORS.trousers, Vector3(0.23, 0.58, 0.25))
	_add_box(right_leg, "RightBoot", Vector3(0.25, 0.16, 0.38), Vector3(0.0, -0.34, 0.07), COLORS.boots)
	_add_box(right_leg, "RightBootTrim", Vector3(0.25, 0.045, 0.39), Vector3(0.0, -0.27, 0.07), COLORS.gold)


func _make_limb(parent: Node3D, label: String, at: Vector3, color: Color, dimensions: Vector3) -> Node3D:
	var pivot := Node3D.new()
	pivot.name = label
	pivot.position = at
	parent.add_child(pivot)
	_add_box(pivot, label + "Mesh", dimensions, Vector3(0.0, -dimensions.y * 0.5, 0.0), color)
	return pivot


func _add_box(parent: Node3D, label: String, dimensions: Vector3, at: Vector3, color: Color, rotation := Vector3.ZERO) -> MeshInstance3D:
	var mesh := MeshInstance3D.new()
	mesh.name = label
	var box := BoxMesh.new()
	box.size = dimensions
	mesh.mesh = box
	mesh.position = at
	mesh.rotation = rotation
	mesh.material_override = _make_material(color)
	parent.add_child(mesh)
	return mesh


func _build_animations() -> void:
	animation_player = AnimationPlayer.new()
	animation_player.name = "AnimationPlayer"
	visual.add_child(animation_player)

	var library := AnimationLibrary.new()
	library.add_animation("idle", _make_idle_animation())
	library.add_animation("walk", _make_walk_animation())
	animation_player.add_animation_library("", library)


func _make_idle_animation() -> Animation:
	var animation := Animation.new()
	animation.resource_name = "Idle"
	animation.length = 2.4
	animation.loop_mode = Animation.LOOP_LINEAR
	_add_value_track(animation, "Head:rotation:y", [0.0, 0.6, 1.2, 1.8, 2.4], [0.0, 0.035, 0.0, -0.035, 0.0])
	_add_value_track(animation, ".:position:y", [0.0, 1.2, 2.4], [0.0, 0.025, 0.0])
	_add_value_track(animation, "LeftArm:rotation:x", [0.0, 1.2, 2.4], [0.0, -0.035, 0.0])
	_add_value_track(animation, "RightArm:rotation:x", [0.0, 1.2, 2.4], [0.0, 0.035, 0.0])
	return animation


func _make_walk_animation() -> Animation:
	var animation := Animation.new()
	animation.resource_name = "Walk"
	animation.length = 0.72
	animation.loop_mode = Animation.LOOP_LINEAR
	var times := [0.0, 0.18, 0.36, 0.54, 0.72]
	_add_value_track(animation, "LeftLeg:rotation:x", times, [0.48, 0.0, -0.48, 0.0, 0.48])
	_add_value_track(animation, "RightLeg:rotation:x", times, [-0.48, 0.0, 0.48, 0.0, -0.48])
	_add_value_track(animation, "LeftArm:rotation:x", times, [-0.38, 0.0, 0.38, 0.0, -0.38])
	_add_value_track(animation, "RightArm:rotation:x", times, [0.38, 0.0, -0.38, 0.0, 0.38])
	_add_value_track(animation, ".:position:y", times, [0.0, 0.055, 0.0, 0.055, 0.0])
	return animation


func _add_value_track(animation: Animation, path: String, times: Array, values: Array) -> void:
	var track := animation.add_track(Animation.TYPE_VALUE)
	animation.track_set_path(track, NodePath(path))
	animation.value_track_set_update_mode(track, Animation.UPDATE_CONTINUOUS)
	for index in range(times.size()):
		animation.track_insert_key(track, times[index], values[index])


func _play_animation(animation_name: String) -> void:
	if current_animation == animation_name:
		return
	current_animation = animation_name
	animation_player.play(animation_name, 0.12)


func _build_camera() -> void:
	camera_pivot = Node3D.new()
	camera_pivot.name = "CameraPivot"
	camera_pivot.position = Vector3(0.0, 1.4, 0.0)
	add_child(camera_pivot)

	camera = Camera3D.new()
	camera.name = "OrbitCamera"
	camera.position = Vector3(0.0, 4.2, 8.0)
	camera.rotation_degrees = Vector3(-25.0, 0.0, 0.0)
	camera.fov = 48.0
	camera.current = true
	camera_pivot.add_child(camera)


func set_move_input(value: Vector2) -> void:
	move_input = value.limit_length(1.0)


func rotate_camera(delta_x: float) -> void:
	camera_pivot.rotate_y(-delta_x * CAMERA_SENSITIVITY)


func _make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 1.0
	return material
