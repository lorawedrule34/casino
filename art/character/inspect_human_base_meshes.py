import bpy
import json
import os
from mathutils import Vector

OUT = os.path.abspath("build/base_meshes")
os.makedirs(OUT, exist_ok=True)

def obj_bounds(obj):
    pts = [obj.matrix_world @ Vector(corner) for corner in obj.bound_box]
    return {
        "min": [min(p[i] for p in pts) for i in range(3)],
        "max": [max(p[i] for p in pts) for i in range(3)],
    }

objects = []
for obj in bpy.data.objects:
    if obj.type == "MESH":
        objects.append({
            "name": obj.name,
            "vertices": len(obj.data.vertices),
            "edges": len(obj.data.edges),
            "polygons": len(obj.data.polygons),
            "dimensions": [round(v, 4) for v in obj.dimensions],
            "location": [round(v, 4) for v in obj.location],
            "collections": [c.name for c in obj.users_collection],
            "asset": bool(getattr(obj, "asset_data", None)),
            "bounds": obj_bounds(obj),
        })

collections = []
for col in bpy.data.collections:
    collections.append({
        "name": col.name,
        "objects": [o.name for o in col.objects],
        "children": [c.name for c in col.children],
        "asset": bool(getattr(col, "asset_data", None)),
    })

inventory = {
    "blender_version": bpy.app.version_string,
    "file": bpy.data.filepath,
    "mesh_objects": objects,
    "collections": collections,
}
with open(os.path.join(OUT, "inventory.json"), "w", encoding="utf-8") as f:
    json.dump(inventory, f, ensure_ascii=False, indent=2)

print("=== MESH OBJECT INVENTORY ===")
for item in objects:
    print(item["name"], "verts=", item["vertices"], "polys=", item["polygons"], "dims=", item["dimensions"], "collections=", item["collections"])
print("=== COLLECTION INVENTORY ===")
for item in collections:
    print(item)

# Render a neutral turntable-style preview of every mesh object with geometry.
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 640
scene.render.resolution_y = 640
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.055, 0.055, 0.055)

# Create a temporary studio camera and lights.
cam_data = bpy.data.cameras.new("InspectionCamera")
cam = bpy.data.objects.new("InspectionCamera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.lens = 50

def aim(obj, point):
    obj.rotation_euler = (Vector(point) - obj.location).to_track_quat("-Z", "Y").to_euler()

for name, loc, energy, size in [
    ("Key", (4, -6, 7), 1100, 5),
    ("Fill", (-5, -3, 3), 650, 5),
    ("Rim", (2, 5, 5), 900, 4),
]:
    data = bpy.data.lights.new(name, "AREA")
    light = bpy.data.objects.new(name, data)
    scene.collection.objects.link(light)
    light.location = loc
    data.energy = energy
    data.shape = "DISK"
    data.size = size
    aim(light, (0, 0, 1))

# Keep previews focused on recognizable human base-body assets.
keywords = ("stylized_body_male", "primitive_body_male_stylized", "realistic_body_male",
            "stylized_body_female", "primitive_body_female_stylized", "realistic_body_female")
candidates = [o for o in bpy.data.objects if o.type == "MESH" and any(k in o.name.lower() for k in keywords)]
if not candidates:
    candidates = [o for o in bpy.data.objects if o.type == "MESH"]

for index, obj in enumerate(candidates[:12]):
    # Hide every other mesh, preserving non-mesh studio objects.
    mesh_objects = [o for o in bpy.data.objects if o.type == "MESH"]
    for other in mesh_objects:
        other.hide_render = (other != obj)
    bpy.context.view_layer.update()

    bounds = obj_bounds(obj)
    center = [(bounds["min"][i] + bounds["max"][i]) / 2 for i in range(3)]
    extent = [bounds["max"][i] - bounds["min"][i] for i in range(3)]
    span = max(extent) or 1.0
    cam.location = (center[0] + span * 2.8, center[1] - span * 3.8, center[2] + span * 1.8)
    aim(cam, center)
    cam.data.ortho_scale = span * 1.65
    scene.render.filepath = os.path.join(OUT, f"mesh_{index:02d}_{obj.name.replace('/', '_').replace(' ', '_')}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", scene.render.filepath)

for obj in bpy.data.objects:
    if obj.type == "MESH":
        obj.hide_render = False

print("BASE_MESH_INSPECTION_OK", len(objects), "mesh objects", len(candidates), "candidates rendered")
