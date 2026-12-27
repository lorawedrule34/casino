import bpy, os, json
from mathutils import Vector

OUT = os.path.abspath("build/protagonist_base")
os.makedirs(OUT, exist_ok=True)
target = bpy.data.collections.get("Body Male - Stylized")
if target is None:
    raise RuntimeError("Missing collection: Body Male - Stylized")
keep = set(target.objects)
meshes = [o for o in keep if o.type == "MESH"]
body = next((o for o in meshes if o.name == "GEO-body_male_stylized"), None)
if body is None:
    raise RuntimeError("Main stylized male body mesh not found")

# Keep the selected body and its separate eye meshes; discard unrelated library assets.
for obj in list(bpy.data.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

# Refine silhouette: taller, narrower torso/limbs, less broad shoulders and hips.
# This is a conservative first proportion pass, not final sculpting.
z_values = [v.co.z for v in body.data.vertices]
z_min, z_max = min(z_values), max(z_values)
height = z_max - z_min
x_center = (min(v.co.x for v in body.data.vertices) + max(v.co.x for v in body.data.vertices)) / 2
y_center = (min(v.co.y for v in body.data.vertices) + max(v.co.y for v in body.data.vertices)) / 2

def lerp_profile(t, points):
    for i in range(len(points)-1):
        a, va = points[i]
        b, vb = points[i+1]
        if a <= t <= b:
            f = (t-a)/(b-a)
            return va + (vb-va)*f
    return points[0][1] if t < points[0][0] else points[-1][1]

width_profile = [
    (0.00, 0.88), (0.12, 0.82), (0.28, 0.83), (0.42, 0.80),
    (0.52, 0.73), (0.62, 0.77), (0.76, 0.82), (0.84, 0.78),
    (0.91, 0.76), (1.00, 0.92)
]
depth_profile = [
    (0.00, 0.92), (0.25, 0.88), (0.50, 0.82), (0.70, 0.86),
    (0.86, 0.82), (1.00, 0.94)
]
for v in body.data.vertices:
    t = (v.co.z-z_min)/height
    sx = lerp_profile(t, width_profile)
    sy = lerp_profile(t, depth_profile)
    v.co.x = x_center + (v.co.x-x_center)*sx
    v.co.y = y_center + (v.co.y-y_center)*sy
    v.co.z = z_min + (v.co.z-z_min)*1.055
body.data.update()

# Match separate eyes to the mild vertical stretch and head scale.
for obj in meshes:
    if obj == body:
        continue
    obj.location.z = z_min + (obj.location.z-z_min)*1.055
    obj.scale.x *= 0.96
    obj.scale.y *= 0.96
    obj.scale.z *= 0.96

bpy.context.view_layer.update()
scene = bpy.context.scene
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.resolution_x = 900
scene.render.resolution_y = 1200
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False
scene.world.color = (0.045, 0.045, 0.045)

points = []
for obj in meshes:
    points.extend([obj.matrix_world @ Vector(corner) for corner in obj.bound_box])
mins = [min(p[i] for p in points) for i in range(3)]
maxs = [max(p[i] for p in points) for i in range(3)]
center = [(mins[i]+maxs[i])/2 for i in range(3)]
span = max(maxs[i]-mins[i] for i in range(3))

cam_data = bpy.data.cameras.new("BaseReviewCamera")
cam = bpy.data.objects.new("BaseReviewCamera", cam_data)
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.type = "ORTHO"
cam.data.ortho_scale = span*1.18
def aim(obj, point):
    obj.rotation_euler = (Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
for name, loc, energy, size in [
    ("BaseKey",(span*1.4,-span*2.0,span*1.5),1300,span),
    ("BaseFill",(-span*1.8,-span,span*.7),700,span*1.2),
    ("BaseRim",(span*.8,span*1.8,span*1.4),1000,span*.9)
]:
    data=bpy.data.lights.new(name,"AREA")
    light=bpy.data.objects.new(name,data)
    scene.collection.objects.link(light)
    light.location=loc
    data.energy=energy
    data.shape="DISK"
    data.size=size
    aim(light,center)

views=[
    ("front",(0,-span*3,0)),
    ("side",(span*3,0,0)),
    ("back",(0,span*3,0)),
    ("threequarter",(span*2.2,-span*2.2,0))
]
for name,off in views:
    cam.location=(center[0]+off[0],center[1]+off[1],center[2])
    aim(cam,center)
    scene.render.filepath=os.path.join(OUT,f"slim_{name}.png")
    bpy.ops.render.render(write_still=True)

inventory={"source_collection":target.name,"blender_version":bpy.app.version_string,
           "proportion_pass":{"height_scale":1.055,"width_profile":width_profile,"depth_profile":depth_profile},
           "objects":[]}
for obj in meshes:
    inventory["objects"].append({
        "name":obj.name,"vertices":len(obj.data.vertices),"edges":len(obj.data.edges),
        "polygons":len(obj.data.polygons),"dimensions":[round(v,5) for v in obj.dimensions],
        "vertex_groups":[g.name for g in obj.vertex_groups],
        "armature_modifiers":[m.object.name if m.object else None for m in obj.modifiers if m.type=="ARMATURE"],
        "materials":[m.name if m else None for m in obj.data.materials]
    })
with open(os.path.join(OUT,"slim_base_report.json"),"w",encoding="utf-8") as f:
    json.dump(inventory,f,ensure_ascii=False,indent=2)

bpy.ops.object.select_all(action="DESELECT")
for obj in meshes: obj.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"white_casino_base_male_slim_v02.glb"),export_format="GLB",use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_base_male_slim_v02.blend"))
print("PROTAGONIST_SLIM_BASE_V02_READY",inventory)
