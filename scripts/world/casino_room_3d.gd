extends Node3D

const FLOOR_MATERIAL := preload("res://materials/floor_dark.tres")
const WALL_MATERIAL := preload("res://materials/wall_dark.tres")
const GOLD_MATERIAL := preload("res://materials/trim_gold.tres")
const CARPET_MATERIAL := preload("res://materials/carpet_burgundy.tres")
const SCREEN_MATERIAL := preload("res://materials/screen_warm.tres")

func _ready() -> void:
	_build_room()


func _build_room() -> void:
	_add_static_box("Floor", Vector3(20.0, 0.3, 14.0), Vector3(0.0, -0.15, 0.0), FLOOR_MATERIAL)
	_add_static_box("BackWall", Vector3(20.0, 4.2, 0.35), Vector3(0.0, 2.1, -7.0), WALL_MATERIAL)
	_add_static_box("LeftWall", Vector3(0.35, 4.2, 14.0), Vector3(-10.0, 2.1, 0.0), WALL_MATERIAL)
	_add_static_box("RightWall", Vector3(0.35, 4.2, 14.0), Vector3(10.0, 2.1, 0.0), WALL_MATERIAL)

	_add_box("CentralCarpet", Vector3(5.0, 0.08, 3.5), Vector3(0.0, 0.05, 0.0), CARPET_MATERIAL)
	_add_box("CarpetBorder", Vector3(5.35, 0.06, 3.85), Vector3(0.0, 0.025, 0.0), GOLD_MATERIAL, true)

	for x in [-7.0, 7.0]:
		for z in [-4.5, 4.5]:
			_add_column(Vector3(x, 0.0, z))

	_add_slot_machine(Vector3(-5.5, 0.0, -4.5))
	_add_slot_machine(Vector3(-2.5, 0.0, -4.5))
	_add_slot_machine(Vector3(2.5, 0.0, -4.5))
	_add_slot_machine(Vector3(5.5, 0.0, -4.5))
	_add_reception(Vector3(0.0, 0.0, -5.8))
	_add_elevator(Vector3(7.5, 0.0, -6.65))


func _add_static_box(label: String, dimensions: Vector3, at: Vector3, material: Material) -> void:
	var body := StaticBody3D.new()
	body.name = label
	body.position = at
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = dimensions
	mesh.mesh = box
	mesh.material_override = material
	body.add_child(mesh)
	var collision := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = dimensions
	collision.shape = shape
	body.add_child(collision)
	add_child(body)


func _add_box(label: String, dimensions: Vector3, at: Vector3, material: Material, raised := false) -> void:
	var mesh := MeshInstance3D.new()
	mesh.name = label
	var box := BoxMesh.new()
	box.size = dimensions
	mesh.mesh = box
	mesh.position = at
	mesh.material_override = material
	add_child(mesh)


func _add_column(at: Vector3) -> void:
	var body := StaticBody3D.new()
	body.position = at
	var shaft := MeshInstance3D.new()
	var cylinder := CylinderMesh.new()
	cylinder.top_radius = 0.28
	cylinder.bottom_radius = 0.34
	cylinder.height = 3.4
	shaft.mesh = cylinder
	shaft.position.y = 1.7
	shaft.material_override = WALL_MATERIAL
	body.add_child(shaft)
	_add_column_cap(body, Vector3(0.0, 3.45, 0.0))
	_add_column_cap(body, Vector3(0.0, 0.08, 0.0))
	var collision := CollisionShape3D.new()
	var shape := CylinderShape3D.new()
	shape.radius = 0.34
	shape.height = 3.4
	collision.shape = shape
	collision.position.y = 1.7
	body.add_child(collision)
	add_child(body)


func _add_column_cap(parent: Node3D, at: Vector3) -> void:
	var cap := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(0.85, 0.18, 0.85)
	cap.mesh = box
	cap.position = at
	cap.material_override = GOLD_MATERIAL
	parent.add_child(cap)


func _add_slot_machine(at: Vector3) -> void:
	var machine := Node3D.new()
	machine.position = at
	_add_child_box(machine, Vector3(0.9, 1.65, 0.65), Vector3(0.0, 0.85, 0.0), WALL_MATERIAL)
	_add_child_box(machine, Vector3(0.58, 0.58, 0.06), Vector3(0.0, 1.15, 0.34), GOLD_MATERIAL)
	_add_child_box(machine, Vector3(0.42, 0.36, 0.07), Vector3(0.0, 1.15, 0.39), SCREEN_MATERIAL)
	_add_child_box(machine, Vector3(0.28, 0.12, 0.08), Vector3(0.0, 0.48, 0.38), GOLD_MATERIAL)
	add_child(machine)


func _add_reception(at: Vector3) -> void:
	var desk := Node3D.new()
	desk.position = at
	_add_child_box(desk, Vector3(3.2, 1.2, 1.0), Vector3.ZERO, WALL_MATERIAL)
	_add_child_box(desk, Vector3(3.35, 0.12, 1.1), Vector3(0.0, 0.66, 0.0), GOLD_MATERIAL)
	add_child(desk)


func _add_elevator(at: Vector3) -> void:
	var elevator := Node3D.new()
	elevator.position = at
	_add_child_box(elevator, Vector3(2.8, 3.4, 0.25), Vector3(0.0, 1.7, 0.0), WALL_MATERIAL)
	_add_child_box(elevator, Vector3(0.08, 3.0, 0.08), Vector3(0.0, 1.7, 0.16), GOLD_MATERIAL)
	_add_child_box(elevator, Vector3(0.3, 0.12, 0.08), Vector3(0.0, 3.55, 0.16), SCREEN_MATERIAL)
	add_child(elevator)


func _add_child_box(parent: Node3D, dimensions: Vector3, at: Vector3, material: Material) -> void:
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = dimensions
	mesh.mesh = box
	mesh.position = at
	mesh.material_override = material
	parent.add_child(mesh)
