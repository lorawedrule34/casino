import bpy, os, json
from mathutils import Vector

OUT = os.path.abspath("build/protagonist_base")
os.makedirs(OUT, exist_ok=True)
target = bpy.data.collections.get("Body Male - Stylized")
if target is None:
    raise RuntimeError("Missing collection: Body Male - Stylized")

keep = set(target.objects)
meshes = [o for o in keep if o.type == "MESH"]
if not meshes:
    raise RuntimeError("Selected collection contains no mesh objects")

# Preserve only the selected base asset objects; remove unrelated library contents.
for obj in list(bpy.data.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.045, 0.045, 0.045)

# Recalculate world-space bounds of the body and accessory meshes.
bpy.context.view_layer.update()
points = []
for obj in meshes:
    points.extend([obj.matrix_world @ Vector(corner) for corner in obj.bound_box])
mins = [min(p[i] for p in points) for i in range(3)]
maxs = [max(p[i] for p in points) for i in range(3)]
center = [(mins[i] + maxs[i]) / 2 for i in range(3)]
span = max(maxs[i] - mins[i] for i in range(3))

cam_data = bpy.data.cameras.new("BaseReviewCamera")
cam = bpy.data.objects.new("BaseReviewCamera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = span * 1.18

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

for name, loc, energy, size in [
    ("BaseKey", (span*1.4, -span*2.0, span*1.5), 1300, span*1.0),
    ("BaseFill", (-span*1.8, -span*1.0, span*0.7), 700, span*1.2),
    ("BaseRim", (span*0.8, span*1.8, span*1.4), 1000, span*0.9),
]:
    data = bpy.data.lights.new(name, "AREA")
    light = bpy.data.objects.new(name, data)
    scene.collection.objects.link(light)
    light.location = loc
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    aim(light, center)

views = [
    ("front", (0, -span*3.0, center[2])),
    ("side", (span*3.0, 0, center[2])),
    ("back", (0, span*3.0, center[2])),
    ("threequarter", (span*2.2, -span*2.2, center[2])),
]
for name, offset in views:
    cam.location = (center[0]+offset[0], center[1]+offset[1], center[2]+offset[2]-center[2])
    aim(cam, center)
    scene.render.filepath = os.path.join(OUT, f"base_{name}.png")
    bpy.ops.render.render(write_still=True)

inventory = {
    "source_collection": target.name,
    "blender_version": bpy.app.version_string,
    "objects": []
}
for obj in meshes:
    arm_mods = [m for m in obj.modifiers if m.type == "ARMATURE"]
    inventory["objects"].append({
        "name": obj.name,
        "vertices": len(obj.data.vertices),
        "edges": len(obj.data.edges),
        "polygons": len(obj.data.polygons),
        "dimensions": [round(v, 5) for v in obj.dimensions],
        "vertex_groups": [g.name for g in obj.vertex_groups],
        "armature_modifiers": [m.object.name if m.object else None for m in arm_mods],
        "materials": [m.name if m else None for m in obj.data.materials],
    })
with open(os.path.join(OUT, "base_mesh_report.json"), "w", encoding="utf-8") as f:
    json.dump(inventory, f, ensure_ascii=False, indent=2)

# Export only the selected mesh objects, not the temporary review camera/lights.
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes:
    obj.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, "white_casino_base_male_stylized.glb"), export_format="GLB", use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "white_casino_base_male_stylized.blend"))
print("PROTAGONIST_BASE_READY", inventory)
