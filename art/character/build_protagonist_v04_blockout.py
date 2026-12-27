import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("build/character")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

# Neutral clay material: this stage is about silhouette, not costume detail.
clay = bpy.data.materials.new("Blockout | neutral clay")
clay.diffuse_color = (0.34, 0.36, 0.40, 1)
clay.use_nodes = True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.34, 0.36, 0.40, 1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.88
dark = bpy.data.materials.new("Blockout | dark guide")
dark.diffuse_color = (0.20, 0.22, 0.26, 1)
dark.use_nodes = True
dark.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.20, 0.22, 0.26, 1)

def make_mesh(name, verts, faces, material=clay, smooth=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.materials.append(material)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for p in me.polygons:
        p.use_smooth = smooth
    return ob

def loft_z(name, rings, sides=24, material=clay):
    # Each ring: z, half-width, half-depth, center-x, center-y.
    verts, faces = [], []
    for z, rx, ry, cx, cy in rings:
        for i in range(sides):
            a = 2 * math.pi * i / sides
            verts.append((cx + math.cos(a)*rx, cy + math.sin(a)*ry, z))
    for j in range(len(rings)-1):
        for i in range(sides):
            a=j*sides+i; b=j*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces.append(tuple(range(sides-1,-1,-1)))
    faces.append(tuple((len(rings)-1)*sides+i for i in range(sides)))
    return make_mesh(name, verts, faces, material)

def segment(name, start, end, r1, r2, depth_scale=1.0, material=clay, sides=16):
    # A tapered, rounded-ended limb segment oriented between two points.
    a, b = Vector(start), Vector(end)
    axis = (b-a).normalized()
    u = axis.cross(Vector((0,1,0)))
    if u.length < 0.001:
        u = axis.cross(Vector((1,0,0)))
    u.normalize()
    v = axis.cross(u).normalized()
    length = (b-a).length
    rings = [
        (0.00, 0.52), (0.08, 0.88), (0.22, 1.0),
        (0.78, 1.0), (0.92, 0.88), (1.00, 0.52)
    ]
    verts, faces = [], []
    for t, factor in rings:
        center = a.lerp(b, t)
        radius = (r1*(1-t)+r2*t)*factor
        for i in range(sides):
            ang=2*math.pi*i/sides
            p=center + u*(math.cos(ang)*radius) + v*(math.sin(ang)*radius*depth_scale)
            verts.append(tuple(p))
    for j in range(len(rings)-1):
        for i in range(sides):
            x=j*sides+i; y=j*sides+(i+1)%sides
            faces.append((x,y,y+sides,x+sides))
    faces += [tuple(range(sides-1,-1,-1)), tuple((len(rings)-1)*sides+i for i in range(sides))]
    return make_mesh(name, verts, faces, material)

def ellipsoid(name, loc, scale, material=clay, segments=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    ob=bpy.context.object
    ob.name=name
    ob.scale=scale
    ob.data.materials.append(material)
    for p in ob.data.polygons: p.use_smooth=True
    return ob

# Height target: about 2.15 Blender units. Character faces toward -Y.
# Pelvis and torso are deliberately shaped volumes, not a stack of cubes.
loft_z("Pelvis | blockout", [
    (0.91,.145,.105,0,0),(0.98,.205,.125,0,0),
    (1.08,.205,.13,0,0),(1.15,.17,.11,0,0)
], 32)
loft_z("Torso | tapered ribcage", [
    (1.08,.17,.105,0,0),(1.20,.19,.115,0,0),
    (1.34,.205,.12,0,0),(1.48,.235,.13,0,0),
    (1.57,.255,.125,0,0),(1.64,.205,.105,0,0)
], 32)
segment("Neck", (0,0,1.58), (0,0,1.76), .075,.065, .92)
# Head with a narrower jaw and wider cranium.
loft_z("Head | face and skull blockout", [
    (1.70,.045,.075,0,-.005),(1.74,.085,.095,0,-.005),
    (1.82,.112,.105,0,0),(1.94,.12,.112,0,.005),
    (2.03,.105,.10,0,.008),(2.08,.065,.07,0,.01),
    (2.095,.018,.025,0,.01)
], 32)

# Shoulder masses and arms in a relaxed A-pose.
for s, side in [(-1,"L"),(1,"R")]:
    ellipsoid("Shoulder "+side, (s*.225,0,1.56), (.115,.115,.12))
    segment("Upper arm "+side, (s*.24,0,1.55), (s*.43,-.005,1.39), .085,.067,.92)
    ellipsoid("Elbow "+side, (s*.43,-.005,1.39), (.068,.068,.07))
    segment("Forearm "+side, (s*.43,-.005,1.39), (s*.59,-.025,1.22), .066,.048,.88)
    ellipsoid("Palm "+side, (s*.625,-.035,1.17), (.065,.035,.085))
    # Four fingers and thumb, separated enough to read in the silhouette.
    for i in range(4):
        spread=(i-1.5)*.026
        x=s*(.64+spread)
        z=1.105-abs(i-1.5)*.006
        segment("Finger %d %s"%(i+1,side), (x,-.04,1.15), (x+s*.008,-.045,z), .012,.008,.85)
    segment("Thumb "+side, (s*.59,-.035,1.18), (s*.555,-.05,1.115), .021,.012,.9)

# Legs with a subtle natural stance; knees and ankles remain readable.
for s, side in [(-1,"L"),(1,"R")]:
    hip=(s*.105,0,.99)
    knee=(s*.12,-.005,.56)
    ankle=(s*.125,-.015,.13)
    ellipsoid("Hip "+side, hip, (.105,.105,.12))
    segment("Thigh "+side, hip, knee, .105,.078,.92)
    ellipsoid("Knee "+side, knee, (.079,.083,.078))
    segment("Shin "+side, knee, ankle, .073,.048,.88)
    ellipsoid("Ankle "+side, ankle, (.052,.055,.065))
    # Foot points forward (-Y).
    ellipsoid("Foot "+side, (s*.125,-.105,.075), (.073,.16,.065))

# Temporary centerline marker, hidden from final renders but useful in the blend.
# It is deliberately not an armature; rigging is a later stage.
guide_mat = bpy.data.materials.new("Guide | muted")
guide_mat.diffuse_color=(.12,.14,.18,1)
guide_mat.use_nodes=True
guide_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.12,.14,.18,1)

# Studio setup.
floor_mat=bpy.data.materials.new("Studio floor")
floor_mat.diffuse_color=(.055,.06,.07,1)
floor_mat.use_nodes=True
floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.055,.06,.07,1)
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-.012))
bpy.context.object.name="Studio floor"
bpy.context.object.data.materials.append(floor_mat)

scene=bpy.context.scene
scene.render.engine="BLENDER_EEVEE"
scene.render.resolution_x=900
scene.render.resolution_y=1100
scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.world.color=(.035,.035,.04)

for name, loc, energy, size, color in [
    ("Key",(-3,-4,4),520,3.5,(.78,.84,1)),
    ("Fill",(3,-3,2.4),260,3.0,(1,.86,.76)),
    ("Rim",(2,2,3.2),650,2.5,(.58,.68,1))
]:
    bpy.ops.object.light_add(type="AREA", location=loc)
    light=bpy.context.object; light.name=name
    light.data.energy=energy; light.data.shape="DISK"; light.data.size=size; light.data.color=color
    light.rotation_euler=(Vector((0,0,1.05))-light.location).to_track_quat("-Z","Y").to_euler()

bpy.ops.object.camera_add(location=(0,-6,2.1))
cam=bpy.context.object; cam.name="Review camera"
cam.data.type="ORTHO"; cam.data.ortho_scale=2.42
scene.camera=cam

views=[
    ("front",(0,-7,2.1)),
    ("side",(7,0,2.1)),
    ("back",(0,7,2.1)),
    ("threequarter",(4.8,-6.2,2.1))
]
for label, location in views:
    cam.location=location
    cam.rotation_euler=(Vector((0,0,1.04))-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=os.path.join(OUT,"protagonist_v04_"+label+".png")
    bpy.ops.render.render(write_still=True)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist_v04_blockout.blend"))
print("CHARACTER_V04_BLOCKOUT_OK", os.listdir(OUT))
