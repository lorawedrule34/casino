extends Node2D
class_name CasinoRoom

const GRID_WIDTH := 18
const GRID_HEIGHT := 14
const TILE_WIDTH := 64.0
const TILE_HEIGHT := 32.0
const ORIGIN := Vector2(576.0, 80.0)

const BLOCKED_AREAS := [
	Rect2(Vector2(3.1, 2.2), Vector2(0.9, 0.9)),
	Rect2(Vector2(14.0, 2.2), Vector2(0.9, 0.9)),
	Rect2(Vector2(3.1, 10.8), Vector2(0.9, 0.9)),
	Rect2(Vector2(14.0, 10.8), Vector2(0.9, 0.9)),
	Rect2(Vector2(5.5, 5.2), Vector2(1.7, 1.2)),
	Rect2(Vector2(11.0, 5.2), Vector2(1.7, 1.2))
]


func world_to_screen(cell: Vector2) -> Vector2:
	return ORIGIN + Vector2(
		(cell.x - cell.y) * TILE_WIDTH * 0.5,
		(cell.x + cell.y) * TILE_HEIGHT * 0.5
	)


func is_blocked(cell: Vector2) -> bool:
	for area in BLOCKED_AREAS:
		if area.has_point(cell):
			return true
	return false


func _draw() -> void:
	_draw_floor()
	_draw_walls()
	_draw_elevator()
	_draw_columns()
	_draw_furniture()
	_draw_slot_machines()


func _draw_floor() -> void:
	for x in range(GRID_WIDTH):
		for y in range(GRID_HEIGHT):
			var a := world_to_screen(Vector2(x, y))
			var b := world_to_screen(Vector2(x + 1, y))
			var c := world_to_screen(Vector2(x + 1, y + 1))
			var d := world_to_screen(Vector2(x, y + 1))
			var points := PackedVector2Array([a, b, c, d])
			var tile_color := Color("#29252a")
			if (x + y) % 4 == 0:
				tile_color = Color("#30282b")
			elif (x * 3 + y) % 7 == 0:
				tile_color = Color("#332b2b")
			draw_colored_polygon(points, tile_color)
			draw_polyline(
				PackedVector2Array([a, b, c, d, a]),
				Color("#40363a"),
				1.0,
				true
			)

	# Central red carpet: a broad, restrained accent rather than a full-screen pattern.
	_draw_diamond(world_to_screen(Vector2(9.0, 7.0)), Vector2(220.0, 110.0), Color("#55272e"))
	_draw_diamond(world_to_screen(Vector2(9.0, 7.0)), Vector2(184.0, 92.0), Color("#642d34"))


func _draw_walls() -> void:
	# Back wall. The central opening is reserved for the elevator.
	for x in range(GRID_WIDTH):
		if x >= 7 and x <= 10:
			continue
		var a := world_to_screen(Vector2(x, 0))
		var b := world_to_screen(Vector2(x + 1, 0))
		_draw_wall_segment(a, b)

	# Left wall with a wide opening into the adjoining casino area.
	for y in range(GRID_HEIGHT):
		if y >= 5 and y <= 7:
			continue
		var a := world_to_screen(Vector2(0, y))
		var b := world_to_screen(Vector2(0, y + 1))
		_draw_wall_segment(a, b)

	# Short decorative partitions help define the room without blocking the view.
	var partition_a := world_to_screen(Vector2(4.0, 0.0))
	var partition_b := world_to_screen(Vector2(4.0, 2.0))
	_draw_wall_segment(partition_a, partition_b, 58.0)
	var partition_c := world_to_screen(Vector2(14.0, 0.0))
	var partition_d := world_to_screen(Vector2(14.0, 2.0))
	_draw_wall_segment(partition_c, partition_d, 58.0)


func _draw_wall_segment(a: Vector2, b: Vector2, height: float = 104.0) -> void:
	var top_a := a + Vector2(0.0, -height)
	var top_b := b + Vector2(0.0, -height)
	draw_colored_polygon(
		PackedVector2Array([a, b, top_b, top_a]),
		Color("#211e24")
	)
	draw_line(top_a, top_b, Color("#79604a"), 3.0, true)
	draw_line(a, b, Color("#45363a"), 2.0, true)


func _draw_elevator() -> void:
	var p := world_to_screen(Vector2(9.0, 0.0))
	draw_rect(Rect2(p + Vector2(-58.0, -106.0), Vector2(116.0, 106.0)), Color("#17171c"))
	draw_rect(Rect2(p + Vector2(-48.0, -96.0), Vector2(44.0, 96.0)), Color("#66513b"))
	draw_rect(Rect2(p + Vector2(4.0, -96.0), Vector2(44.0, 96.0)), Color("#66513b"))
	draw_rect(Rect2(p + Vector2(-3.0, -96.0), Vector2(6.0, 96.0)), Color("#b18a51"))
	draw_rect(Rect2(p + Vector2(-12.0, -120.0), Vector2(24.0, 12.0)), Color("#a83b43"))
	draw_rect(Rect2(p + Vector2(-7.0, -117.0), Vector2(14.0, 5.0)), Color("#f0c77b"))


func _draw_columns() -> void:
	for cell in [
		Vector2(3.5, 2.5),
		Vector2(14.5, 2.5),
		Vector2(3.5, 10.5),
		Vector2(14.5, 10.5)
	]:
		var p := world_to_screen(cell)
		_draw_diamond(p + Vector2(0.0, 2.0), Vector2(34.0, 17.0), Color("#17151a"))
		draw_rect(Rect2(p + Vector2(-10.0, -78.0), Vector2(20.0, 78.0)), Color("#51443d"))
		draw_rect(Rect2(p + Vector2(-14.0, -82.0), Vector2(28.0, 9.0)), Color("#94734d"))
		draw_rect(Rect2(p + Vector2(-12.0, -12.0), Vector2(24.0, 8.0)), Color("#806044"))


func _draw_furniture() -> void:
	# Reception counter near the elevator.
	var counter := world_to_screen(Vector2(7.0, 2.0))
	_draw_diamond(counter, Vector2(112.0, 48.0), Color("#4b302d"))
	draw_rect(Rect2(counter + Vector2(-46.0, -42.0), Vector2(92.0, 30.0)), Color("#5d4034"))
	draw_rect(Rect2(counter + Vector2(-46.0, -45.0), Vector2(92.0, 7.0)), Color("#b08a55"))

	# Low lounge tables and sofas.
	_draw_diamond(world_to_screen(Vector2(5.0, 9.0)), Vector2(100.0, 48.0), Color("#38282a"))
	_draw_diamond(world_to_screen(Vector2(13.0, 9.0)), Vector2(100.0, 48.0), Color("#38282a"))
	_draw_diamond(world_to_screen(Vector2(9.0, 10.0)), Vector2(62.0, 30.0), Color("#76503b"))


func _draw_slot_machines() -> void:
	for cell in [Vector2(5.0, 3.0), Vector2(7.0, 3.0), Vector2(11.0, 3.0), Vector2(13.0, 3.0)]:
		var p := world_to_screen(cell)
		_draw_diamond(p + Vector2(0.0, 3.0), Vector2(38.0, 19.0), Color("#171419"))
		draw_rect(Rect2(p + Vector2(-13.0, -52.0), Vector2(26.0, 52.0)), Color("#4b3034"))
		draw_rect(Rect2(p + Vector2(-9.0, -45.0), Vector2(18.0, 19.0)), Color("#c08c4b"))
		draw_rect(Rect2(p + Vector2(-6.0, -41.0), Vector2(12.0, 11.0)), Color("#302b31"))
		draw_rect(Rect2(p + Vector2(-5.0, -17.0), Vector2(10.0, 5.0)), Color("#d2b16d"))


func _draw_diamond(center: Vector2, size: Vector2, color: Color) -> void:
	var half_w := size.x * 0.5
	var half_h := size.y * 0.5
	draw_colored_polygon(
		PackedVector2Array([
			center + Vector2(0.0, -half_h),
			center + Vector2(half_w, 0.0),
			center + Vector2(0.0, half_h),
			center + Vector2(-half_w, 0.0)
		]),
		color
	)
