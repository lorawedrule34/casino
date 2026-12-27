import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("build/character")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.materials, bpy.data.curves, bpy.data.meshes, bpy.data.armatures, bpy.data.actions):
    pass

def mat(name, color, rough=0.92, metallic=0.0):
    m=bpy.data.materials.new(name)
    m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=rough
    bs.inputs["Metallic"].default_value=metallic
    return m

INK=mat("Ink black cloth",(0.018,0.016,0.023))
CLOTH=mat("Layered charcoal",(0.055,0.049,0.064))
EDGE=mat("Cold charcoal highlights",(0.14,0.13,0.15))
SKIN=mat("Pale porcelain skin",(0.72,0.61,0.57))
SKIN_SHADE=mat("Skin shadow",(0.39,0.30,0.30))
HAIR=mat("Blue black hair",(0.012,0.014,0.023))
HAIR_HI=mat("Hair edge",(0.09,0.09,0.12))
EYE=mat("Smoky grey eyes",(0.28,0.31,0.34))
PUPIL=mat("Near black pupils",(0.018,0.018,0.022))
PAPER=mat("Old paper tags",(0.68,0.65,0.58))
METAL=mat("Dull silver fasteners",(0.34,0.34,0.36),0.48,0.25)

# Armature in a neutral, upright A-pose. Character faces local -Y.
arm_data=bpy.data.armatures.new("Protagonist_Rig")
rig=bpy.data.objects.new("Protagonist_Rig",arm_data)
bpy.context.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode="EDIT")
bones={}
def bone(name, head, tail, parent=None, connected=False):
    b=arm_data.edit_bones.new(name); b.head=head; b.tail=tail
    if parent: b.parent=arm_data.edit_bones[parent]; b.use_connect=connected
    bones[name]=b
bone("root",(0,0,0),(0,0,0.12))
bone("pelvis",(0,0,0.78),(0,0,1.0),"root")
bone("spine",(0,0,1.0),(0,0,1.38),"pelvis")
bone("neck",(0,0,1.38),(0,0,1.53),"spine")
bone("head",(0,0,1.53),(0,0,1.88),"neck")
bone("upper_arm.L",(-0.22,0,1.34),(-0.48,0,1.08),"spine")
bone("lower_arm.L",(-0.48,0,1.08),(-0.54,0,0.79),"upper_arm.L",True)
bone("hand.L",(-0.54,0,0.79),(-0.56,-0.02,0.65),"lower_arm.L",True)
bone("upper_arm.R",(0.22,0,1.34),(0.48,0,1.08),"spine")
bone("lower_arm.R",(0.48,0,1.08),(0.54,0,0.79),"upper_arm.R",True)
bone("hand.R",(0.54,0,0.79),(0.56,-0.02,0.65),"lower_arm.R",True)
bone("thigh.L",(-0.14,0,0.82),(-0.15,0,0.45),"pelvis")
bone("shin.L",(-0.15,0,0.45),(-0.15,0,0.12),"thigh.L",True)
bone("foot.L",(-0.15,0,0.12),(-0.15,-0.2,0.07),"shin.L",True)
bone("thigh.R",(0.14,0,0.82),(0.15,0,0.45),"pelvis")
bone("shin.R",(0.15,0,0.45),(0.15,0,0.12),"thigh.R",True)
bone("foot.R",(0.15,0,0.12),(0.15,-0.2,0.07),"shin.R",True)
bpy.ops.object.mode_set(mode="OBJECT")
rig.show_in_front=True

def bind(obj, bone_name, material):
    if material: obj.data.materials.append(material)
    vg=obj.vertex_groups.new(name=bone_name)
    vg.add(list(range(len(obj.data.vertices))),1.0,"REPLACE")
    mod=obj.modifiers.new("Character skeleton","ARMATURE"); mod.object=rig
    obj.parent=rig
    return obj

def bevel(obj, width=0.025):
    mod=obj.modifiers.new("Soft pixel bevel","BEVEL"); mod.width=width; mod.segments=1
    obj.modifiers.new("Weighted corner normals","WEIGHTED_NORMAL")
    return obj

def cube(name, loc, scale, material, bone_name, bevel_width=0.02):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bevel(o,bevel_width)
    return bind(o,bone_name,material)

def uv(name, loc, scale, material, bone_name, segments=16, rings=12):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segments, ring_count=rings, radius=1, location=loc)
    o=bpy.context.object; o.name=name; o.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    for p in o.data.polygons: p.use_smooth=True
    return bind(o,bone_name,material)

def tapered(name, a, b, r1, r2, material, bone_name, verts=8):
    mid=(Vector(a)+Vector(b))*0.5
    direction=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r1, radius2=r2, depth=direction.length, location=mid)
    o=bpy.context.object; o.name=name
    o.rotation_mode="QUATERNION"; o.rotation_quaternion=direction.to_track_quat("Z","Y")
    bevel(o,0.012)
    return bind(o,bone_name,material)

def curve_obj(name, points, radius, material, bone_name, resolution=3):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.resolution_u=resolution
    cu.bevel_depth=radius; cu.bevel_resolution=1
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(points)-1)
    for bp,co in zip(sp.bezier_points,points):
        bp.co=co; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    ob=bpy.context.object
    return bind(ob,bone_name,material)

# Main silhouette: long, layered poncho-coat with an asymmetric hem.
# A low-poly custom shell replaces the primitive barrel used in the blockout.
rings=[(0.48,0.31,0.22),(0.62,0.39,0.25),(0.88,0.43,0.27),(1.18,0.36,0.235),(1.38,0.30,0.205),(1.48,0.25,0.18)]
verts=[]; faces=[]; n=16
for j,(z,rx,ry) in enumerate(rings):
    for i in range(n):
        ang=2*math.pi*i/n
        hem_drop=0.07 if j<2 and i in (0,1,7,8,9) else 0.0
        verts.append((math.cos(ang)*rx,math.sin(ang)*ry,z-hem_drop))
for j in range(len(rings)-1):
    for i in range(n):
        q=j*n+i; qn=j*n+(i+1)%n
        faces.append((q,qn,qn+n,q+n))
faces.append(tuple(range(n-1,-1,-1)))
me=bpy.data.meshes.new("Long layered coat shell"); me.from_pydata(verts,[],faces); me.materials.append(INK); me.update()
robe=bpy.data.objects.new("Long asymmetric poncho coat",me); bpy.context.collection.objects.link(robe)
bind(robe,"spine",None)

# Inner front opening and long side panels create layered cloth rather than a box tunic.
cube("Inner chest panel",(0,-0.226,1.12),(0.22,0.025,0.58),CLOTH,"spine",0.018)
for side,sign in [("L",-1),("R",1)]:
    panel=cube("Long coat side panel "+side,(0.28*sign,-0.018,0.72),(0.16,0.035,0.78),CLOTH,"spine",0.025)
    panel.rotation_euler[1]=sign*0.035

# Tall sculpted collar: front bib and side wings, framing but not swallowing the face.
cube("High collar front",(0,-0.245,1.43),(0.43,0.10,0.31),INK,"neck",0.035)
cube("High collar side L",(-0.205,-0.105,1.40),(0.10,0.22,0.27),INK,"neck",0.025)
cube("High collar side R",(0.205,-0.105,1.40),(0.10,0.22,0.27),INK,"neck",0.025)
# Small embroidered insignia from the approved sheet.
for i,ang in enumerate([-0.42,0.0,0.42]):
    mark=cube("Chest insignia %02d"%i,(0.105+i*0.045,-0.284,1.30-i*0.045),(0.022,0.008,0.085),PAPER,"neck",0.002)
    mark.rotation_euler[1]=ang
uv("Insignia ring",(0.22,-0.289,1.20),(0.018,0.008,0.018),PAPER,"neck",8,6)

# Narrow legs and tall strapped boots; keep the silhouette elongated.
for side,sign in [("L",-1),("R",1)]:
    x=0.135*sign
    tapered("Slim trouser "+side,(x,0,0.12),(x,0,0.58),0.065,0.075,INK,"thigh."+side,8)
    tapered("Tall boot "+side,(x,-0.045,0.045),(x,0,0.22),0.085,0.075,CLOTH,"foot."+side,8)
    for z in (0.22,0.34,0.46):
        strap=cube("Boot strap "+side+" "+str(z),(x,-0.079,z),(0.15,0.025,0.035),EDGE,"shin."+side,0.006)
        cube("Boot buckle "+side+" "+str(z),(x,-0.096,z),(0.035,0.012,0.025),METAL,"shin."+side,0.003)

# Wide hanging sleeves taper toward delicate hands; avoid oversized rectangular arms.
for side,sign in [("L",-1),("R",1)]:
    shoulder=(0.24*sign,0,1.34); elbow=(0.39*sign,-0.015,0.99); wrist=(0.43*sign,-0.035,0.70)
    tapered("Voluminous coat sleeve "+side,elbow,shoulder,0.145,0.19,INK,"upper_arm."+side,10)
    tapered("Narrow cuff sleeve "+side,wrist,elbow,0.085,0.12,CLOTH,"lower_arm."+side,8)
    tapered("Pale wrist wrap "+side,(0.43*sign,-0.035,0.70),(0.43*sign,-0.035,0.64),0.09,0.085,PAPER,"hand."+side,8)
    uv("Palm "+side,(0.43*sign,-0.045,0.57),(0.065,0.045,0.085),SKIN,"hand."+side,12,8)
    for k in range(4):
        fx=0.43*sign+(k-1.5)*0.028
        tapered("Finger %s %d"%(side,k),(fx,-0.055,0.53),(fx,-0.065,0.44+(0.012 if k in [1,2] else 0)),0.013,0.009,SKIN,"hand."+side,6)
    tapered("Thumb "+side,(0.37*sign,-0.05,0.58),(0.34*sign,-0.075,0.51),0.019,0.012,SKIN,"hand."+side,6)

# Neck and softly tapered face; lower jaw narrower than temples.
uv("Neck",(0,0,1.49),(0.105,0.105,0.17),SKIN,"neck",12,8)
head=uv("Face",(0,-0.005,1.72),(0.205,0.19,0.285),SKIN,"head",24,16)
# Cheeks, nose, lips, eye sockets and eyes on the front (-Y).
uv("Left cheek",(-0.105,-0.165,1.67),(0.075,0.045,0.075),SKIN,"head",12,8)
uv("Right cheek",(0.105,-0.165,1.67),(0.075,0.045,0.075),SKIN,"head",12,8)
uv("Nose bridge",(0,-0.188,1.70),(0.028,0.04,0.085),SKIN_SHADE,"head",10,8)
uv("Nose tip",(0,-0.219,1.66),(0.032,0.028,0.025),SKIN,"head",10,8)
uv("Mouth",(0,-0.195,1.585),(0.045,0.012,0.012),SKIN_SHADE,"head",12,6)
for side,sign in [("L",-1),("R",1)]:
    uv("Eye shadow "+side,(0.085*sign,-0.171,1.755),(0.078,0.035,0.055),SKIN_SHADE,"head",12,8)
    uv("Grey eye "+side,(0.085*sign,-0.199,1.756),(0.055,0.023,0.038),EYE,"head",16,8)
    uv("Pupil "+side,(0.085*sign,-0.218,1.756),(0.018,0.012,0.028),PUPIL,"head",12,8)
    uv("Eye glint "+side,(0.085*sign-0.012,-0.229,1.77),(0.008,0.006,0.009),PAPER,"head",8,6)

# Long, messy blue-black hair: layered locks frame the face and reach the shoulders.
uv("Hair crown",(0,0.012,1.955),(0.235,0.205,0.145),HAIR,"head",20,12)
# Uneven fringe, with thin tapered strands rather than thick uniform tubes.
for i in range(13):
    x=-0.205+i*0.034
    y=-0.165-(0.018 if i%2 else 0)
    z=1.99+0.012*math.sin(i*1.7)
    endz=1.72-0.045*(i%4)
    curve_obj("Fine fringe %02d"%i,[(x*0.38,y,z),(x,y-0.045,1.88),(x*1.12,y-0.025,endz)],0.012 if i%3 else 0.018,HAIR_HI if i%5==0 else HAIR,"head")
# Side locks fall past the jaw to the upper chest.
for side,sign in [("L",-1),("R",1)]:
    for j in range(5):
        x=sign*(0.16+0.018*j)
        curve_obj("Long side lock %s %d"%(side,j),[(sign*0.15,0.04,1.98),(x,-0.015,1.78),(sign*(0.22+0.018*j),-0.035,1.47-0.045*j)],0.016 if j%2 else 0.021,HAIR,"head")
# Back layers create a readable silhouette from side and rear views.
for i in range(9):
    x=-0.19+i*0.047
    curve_obj("Back hair layer %02d"%i,[(x,0.12,1.98),(x*1.12,0.19,1.76),(x*1.18,0.14,1.48-0.025*(i%3))],0.018,HAIR,"head")

# Signature twin arched head ornaments. Each rises above the crown, bends outward,
# then descends beside the head with small aged-paper streamers.
for side,sign in [("L",-1),("R",1)]:
    pts=[(0.10*sign,0.035,2.02),(0.16*sign,0.04,2.18),(0.30*sign,0.035,2.25),(0.43*sign,0.025,2.16),(0.48*sign,0.005,1.99),(0.46*sign,-0.015,1.83)]
    curve_obj("Arched head ornament "+side,pts,0.038,HAIR_HI,"head",4)
    # Multiple narrow paper strips hang from the descending outer section.
    for j in range(3):
        px=sign*(0.455+0.018*j)
        cube("Hanging paper streamer "+side+" "+str(j),(px,-0.025,1.82-0.055*j),(0.026,0.012,0.18+0.035*(j%2)),PAPER,"head",0.003)
        cube("Streamer ink "+side+" "+str(j),(px,-0.033,1.82-0.055*j),(0.006,0.004,0.075),EDGE,"head",0.001)

# Animation clips: all parts are bone-driven.
def make_action(name, length, poses):
    bpy.context.scene.frame_start=1
    bpy.context.scene.frame_end=length
    bpy.context.view_layer.objects.active=rig
    bpy.ops.object.mode_set(mode="POSE")
    for pb in rig.pose.bones:
        pb.rotation_mode="XYZ"
        pb.rotation_euler=(0,0,0)
        pb.keyframe_insert(data_path="rotation_euler",frame=1,group=pb.name)
    for frame, values in poses:
        bpy.context.scene.frame_set(frame)
        for bone_name, rot in values.items():
            pb=rig.pose.bones[bone_name]
            pb.rotation_euler=rot
            pb.keyframe_insert(data_path="rotation_euler",frame=frame,group=bone_name)
    action=rig.animation_data.action
    action.name=name
    for fc in action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation="BEZIER"
    bpy.ops.object.mode_set(mode="OBJECT")
    return action

rig.animation_data_create()
idle=make_action("Idle",48,[(1,{}),(13,{"head":(0,0.035,0),"spine":(0.01,0,0)}),(25,{}),(37,{"head":(0,-0.035,0),"spine":(-0.01,0,0)}),(49,{})])
walk=make_action("Walk",24,[(1,{"thigh.L":(0.45,0,0),"thigh.R":(-0.45,0,0),"upper_arm.L":(-0.3,0,0),"upper_arm.R":(0.3,0,0)}),(7,{}),(13,{"thigh.L":(-0.45,0,0),"thigh.R":(0.45,0,0),"upper_arm.L":(0.3,0,0),"upper_arm.R":(-0.3,0,0)}),(19,{}),(25,{"thigh.L":(0.45,0,0),"thigh.R":(-0.45,0,0),"upper_arm.L":(-0.3,0,0),"upper_arm.R":(0.3,0,0)})])
run=make_action("Run",18,[(1,{"thigh.L":(0.75,0,0),"thigh.R":(-0.75,0,0),"upper_arm.L":(-0.65,0,0),"upper_arm.R":(0.65,0,0),"spine":(-0.12,0,0)}),(5,{}),(10,{"thigh.L":(-0.75,0,0),"thigh.R":(0.75,0,0),"upper_arm.L":(0.65,0,0),"upper_arm.R":(-0.65,0,0),"spine":(-0.12,0,0)}),(14,{}),(19,{"thigh.L":(0.75,0,0),"thigh.R":(-0.75,0,0),"upper_arm.L":(-0.65,0,0),"upper_arm.R":(0.65,0,0),"spine":(-0.12,0,0)})])
# Keep all clips available for GLB export.
for act in (idle,walk,run):
    tr=rig.animation_data.nla_tracks.new(); tr.name=act.name
    strip=tr.strips.new(act.name,1,act)
rig.animation_data.action=None
bpy.ops.object.mode_set(mode="OBJECT")

# Presentation camera, dark studio floor, and soft key/fill lights.
floor_mat=mat("Studio background",(0.025,0.023,0.03))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.025))
floor=bpy.context.object; floor.name="Preview floor"; floor.data.materials.append(floor_mat)
bpy.ops.object.camera_add(location=(3.7,-6.8,2.9))
cam=bpy.context.object; cam.name="Preview camera"
target=Vector((0,0,1.05)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=3.15
scene=bpy.context.scene; scene.camera=cam
for name,loc,power,size,color in [
    ("Key",(-3,-4,5),520,4.0,(0.78,0.82,1.0)),
    ("Rim",(2,2,4),650,3.0,(0.58,0.62,0.8)),
    ("Fill",(4,-2,2),180,3.0,(1.0,0.83,0.72))]:
    bpy.ops.object.light_add(type="AREA",location=loc)
    light=bpy.context.object; light.name=name; light.data.energy=power; light.data.shape="DISK"; light.data.size=size; light.data.color=color
    light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()

scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(bpy.types,"BLENDER_EEVEE_NEXT") else "BLENDER_EEVEE"
scene.render.resolution_x=768; scene.render.resolution_y=1024; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"
scene.render.filepath=os.path.join(OUT,"protagonist_preview.png")
scene.render.film_transparent=False
scene.world.color=(0.025,0.025,0.03)
scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"
scene.view_settings.exposure=0
scene.view_settings.gamma=1
# Pixelated render: render small, then upscale with nearest-neighbour in compositor output settings.
scene.render.resolution_percentage=50
bpy.ops.render.render(write_still=True)

# Save editable Blender source and export rigged GLB with animation clips.
scene.render.resolution_percentage=100
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist.blend"))
bpy.ops.object.select_all(action="DESELECT")
rig.select_set(True)
for obj in bpy.context.scene.objects:
    if obj.type in {"MESH","CURVE"} and obj.name not in {"Preview floor"}:
        obj.select_set(True)
bpy.context.view_layer.objects.active=rig
bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,"white_casino_protagonist.glb"),export_format="GLB",use_selection=True,export_animations=True,export_skins=True,export_nla_strips=True,export_apply=True)
print("CHARACTER_EXPORT_OK", os.listdir(OUT))
