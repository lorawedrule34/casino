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
for obj in list(bpy.data.objects):
    if obj not in keep:
        bpy.data.objects.remove(obj, do_unlink=True)

# v03: deliberately lankier, androgynous silhouette. The source asset is
# reloaded on every CI run, so this is a clean proportion pass, not cumulative.
z_values = [v.co.z for v in body.data.vertices]
z_min, z_max = min(z_values), max(z_values)
height = z_max-z_min
x_center = (min(v.co.x for v in body.data.vertices)+max(v.co.x for v in body.data.vertices))/2
y_center = (min(v.co.y for v in body.data.vertices)+max(v.co.y for v in body.data.vertices))/2

def profile(t, points):
    for i in range(len(points)-1):
        a, va = points[i]; b, vb = points[i+1]
        if a <= t <= b:
            f=(t-a)/(b-a)
            return va+(vb-va)*f
    return points[0][1] if t<points[0][0] else points[-1][1]

# Reduce the broad masculine shoulder/hip mass while keeping the head readable.
width_profile = [
    (0.00,0.82),(0.08,0.78),(0.18,0.68),(0.28,0.70),
    (0.38,0.67),(0.48,0.64),(0.56,0.66),(0.64,0.69),
    (0.72,0.70),(0.80,0.68),(0.88,0.70),(0.94,0.82),(1.00,0.96)
]
depth_profile = [
    (0.00,0.88),(0.18,0.82),(0.32,0.78),(0.48,0.73),
    (0.58,0.76),(0.70,0.78),(0.84,0.76),(0.94,0.86),(1.00,0.96)
]
def remap_height(t):
    # Lengthen legs below the pelvis more than the upper body.
    if t <= 0.53:
        return t*1.14
    return 0.53*1.14+(t-0.53)*1.04

for v in body.data.vertices:
    t=(v.co.z-z_min)/height
    sx=profile(t,width_profile)
    sy=profile(t,depth_profile)
    v.co.x=x_center+(v.co.x-x_center)*sx
    v.co.y=y_center+(v.co.y-y_center)*sy
    v.co.z=z_min+height*remap_height(t)
body.data.update()

# Keep eyes aligned with the mild head-height adjustment.
for obj in meshes:
    if obj == body:
        continue
    t=max(0.0,min(1.0,(obj.location.z-z_min)/height))
    obj.location.z=z_min+height*remap_height(t)
    obj.scale.x*=0.98; obj.scale.y*=0.98; obj.scale.z*=0.98

bpy.context.view_layer.update()
scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=900; scene.render.resolution_y=1200
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.film_transparent=False
scene.world.color=(0.045,0.045,0.045)

points=[]
for obj in meshes:
    points.extend([obj.matrix_world @ Vector(corner) for corner in obj.bound_box])
mins=[min(p[i] for p in points) for i in range(3)]
maxs=[max(p[i] for p in points) for i in range(3)]
center=[(mins[i]+maxs[i])/2 for i in range(3)]
span=max(maxs[i]-mins[i] for i in range(3))
cam_data=bpy.data.cameras.new("BaseReviewCamera")
cam=bpy.data.objects.new("BaseReviewCamera",cam_data)
scene.collection.objects.link(cam); scene.camera=cam
cam.data.type="ORTHO"; cam.data.ortho_scale=span*1.18
def aim(obj, point):
    obj.rotation_euler=(Vector(point)-obj.location).to_track_quat("-Z","Y").to_euler()
for name,loc,energy,size in [
    ("BaseKey",(span*1.4,-span*2.0,span*1.5),1300,span),
    ("BaseFill",(-span*1.8,-span,span*.7),700,span*1.2),
    ("BaseRim",(span*.8,span*1.8,span*1.4),1000,span*.9)
]:
    data=bpy.data.lights.new(name,"AREA")
    light=bpy.data.objects.new(name,data); scene.collection.objects.link(light)
    light.location=loc; data.energy=energy; data.shape="DISK"; data.size=size
    aim(light,center)
views=[("front",(0,-span*3,0)),("side",(span*3,0,0)),
       ("back",(0,span*3,0)),("threequarter",(span*2.2,-span*2.2,0))]
for name,off in views:
    cam.location=(center[0]+off[0],center[1]+off[1],center[2])
    aim(cam,center)
    scene.render.filepath=os.path.join(OUT,f"slender_v03_{name}.png")
    bpy.ops.render.render(write_still=True)

inventory={"source_collection":target.name,"blender_version":bpy.app.version_string,
 "pass":"slender_androgynous_v03","height_mapping":"legs 1.14x, upper body 1.04x",
 "width_profile":width_profile,"depth_profile":depth_profile,"objects":[]}
for obj in meshes:
    inventory["objects"].append({"name":obj.name,"vertices":len(obj.data.vertices),
      "edges":len(obj.data.edges),"polygons":len(obj.data.polygons),
      "dimensions":[round(v,5) for v in obj.dimensions],
      "vertex_groups":[g.name for g in obj.vertex_groups],
      "armature_modifiers":[m.object.name if m.object else None for m in obj.modifiers if m.type=="ARMATURE"],
      "materials":[m.name if m else None for m in obj.data.materials]})
with open(os.path.join(OUT,"slender_v03_report.json"),"w",encoding="utf-8") as f:
    json.dump(inventory,f,ensure_ascii=False,indent=2)
bpy.ops.object.select_all(action="DESELECT")
for obj in meshes: obj.select_set(True)
bpy.context.view_layer.objects.active=body
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"white_casino_protagonist_slender_v03.glb"),
                          export_format="GLB",use_selection=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist_slender_v03.blend"))
print("PROTAGONIST_SLENDER_V03_READY",inventory)
