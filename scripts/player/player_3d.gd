extends CharacterBody3D
class_name CasinoPlayer3D

var move_input := Vector2.ZERO
var camera_yaw := 0.0
var camera_pivot: Node3D
var camera: Camera3D
var visual: Node3D

const MOVE_SPEED := 4.2
const CAMERA_SENSITIVITY := 1.0


func _ready() -> void:
	_build_character()
	_build_camera()


func _physics_process(_delta: float) -> void:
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
		velocity.y -= 18.0 * get_physics_process_delta_time()
	else:
		velocity.y = 0.0
	move_and_slide()

	if direction.length() > 0.05:
		visual.rotation.y = atan2(direction.x, direction.z)


func _build_character() -> void:
	var collision := CollisionShape3D.new()
	var capsule := CapsuleShape3D.new()
	capsule.radius = 0.34
	capsule.height = 1.75
	collision.shape = capsule
	collision.position.y = 0.88
	add_child(collision)

	visual = Node3D.new()
	visual.name = "TemporaryPixelArtCharacterBlockout"
	add_child(visual)

	var body := MeshInstance3D.new()
	var body_mesh := CapsuleMesh.new()
	body_mesh.radius = 0.3
	body_mesh.height = 1.15
	body.mesh = body_mesh
	body.position.y = 0.88
	body.material_override = _make_material(Color("#34242d"))
	visual.add_child(body)

	var head := MeshInstance3D.new()
	var head_mesh := BoxMesh.new()
	head_mesh.size = Vector3(0.48, 0.48, 0.42)
	head.mesh = head_mesh
	head.position = Vector3(0.0, 1.62, 0.0)
	head.material_override = _make_material(Color("#b18a72"))
	visual.add_child(head)

	var coat := MeshInstance3D.new()
	var coat_mesh := BoxMesh.new()
	coat_mesh.size = Vector3(0.68, 0.72, 0.42)
	coat.mesh = coat_mesh
	coat.position = Vector3(0.0, 0.92, 0.0)
	coat.material_override = _make_material(Color("#542b36"))
	visual.add_child(coat)


func _build_camera() -> void:
	camera_pivot = Node3D.new()
	camera_pivot.name = "CameraPivot"
	camera_pivot.position = Vector3(0.0, 1.4, 0.0)
	add_child(camera_pivot)

	camera = Camera3D.new()
	camera.name = "OrbitCamera"
	camera.position = Vector3(0.0, 5.2, 8.0)
	camera.fov = 48.0
	camera.current = true
	camera_pivot.add_child(camera)
	camera.look_at(Vector3(0.0, 0.0, 0.0), Vector3.UP)


func set_move_input(value: Vector2) -> void:
	move_input = value.limit_length(1.0)


func rotate_camera(delta_x: float) -> void:
	camera_pivot.rotate_y(-delta_x * CAMERA_SENSITIVITY)


func _make_material(color: Color) -> StandardMaterial3D:
	var material := StandardMaterial3D.new()
	material.albedo_color = color
	material.roughness = 1.0
	return material
