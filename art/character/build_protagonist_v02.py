import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("build/character")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT")
bpy.ops.object.delete(use_global=False)

def material(name, color, roughness=0.88, metallic=0.0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1)
    m.use_nodes=True
    bs=m.node_tree.nodes.get("Principled BSDF")
    bs.inputs["Base Color"].default_value=(*color,1)
    bs.inputs["Roughness"].default_value=roughness
    bs.inputs["Metallic"].default_value=metallic
    return m

INK=material("01 | near-black woven cloth",(0.018,0.016,0.022))
CLOTH=material("02 | charcoal cloth",(0.052,0.047,0.058))
EDGE=material("03 | seam graphite",(0.16,0.15,0.17))
SKIN=material("04 | porcelain skin",(0.72,0.62,0.59))
SKIN_DARK=material("05 | facial shadow",(0.27,0.22,0.24))
EYE=material("06 | muted grey iris",(0.36,0.39,0.42))
HAIR=material("07 | blue black hair",(0.012,0.014,0.022))
HAIR_LIGHT=material("08 | hair planes",(0.055,0.057,0.073))
PAPER=material("09 | aged paper",(0.66,0.62,0.54))
METAL=material("10 | dark metal",(0.25,0.25,0.27),0.42,0.45)

def mesh_obj(name, verts, faces, mat, smooth=False):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=smooth
    return ob

def ellipsoid(name, loc, scale, mat, seg=32, rings=20):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=rings, radius=1, location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(mat)
    for p in ob.data.polygons: p.use_smooth=True
    return ob

def tapered_surface(name, centers, radii, mat, sides=12, depth_axis=(1,1)):
    verts=[]; faces=[]
    for (x,y,z),(rx,ry) in zip(centers,radii):
        for i in range(sides):
            a=2*math.pi*i/sides
            verts.append((x+math.cos(a)*rx*depth_axis[0], y+math.sin(a)*ry*depth_axis[1], z))
    for j in range(len(centers)-1):
        for i in range(sides):
            q=j*sides+i; qn=j*sides+(i+1)%sides
            faces.append((q,qn,qn+sides,q+sides))
    faces += [tuple(range(sides-1,-1,-1)), tuple((len(centers)-1)*sides+i for i in range(sides))]
    ob=mesh_obj(name,verts,faces,mat,True)
    bevel=ob.modifiers.new("Tiny tailored edge","BEVEL"); bevel.width=0.008; bevel.segments=2
    return ob

def ribbon(name, points, widths, mat, thickness=0.012):
    # Curved, tapered flat mesh ribbon. Front/back faces give a sculpted lock silhouette.
    verts=[]; faces=[]
    for idx,p in enumerate(points):
        v=Vector(p)
        tangent=(Vector(points[min(idx+1,len(points)-1)])-Vector(points[max(idx-1,0)])).normalized()
        side=tangent.cross(Vector((0,1,0))).normalized()
        if side.length<0.01: side=Vector((1,0,0))
        w=widths[idx]
        verts.extend([tuple(v-side*w/2),tuple(v+side*w/2),tuple(v-side*w/2+Vector((0,thickness,0))),tuple(v+side*w/2+Vector((0,thickness,0)))])
    for j in range(len(points)-1):
        a=j*4; b=(j+1)*4
        faces.extend([(a,a+1,b+1,b),(a+2,b+2,b+3,a+3),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)])
    faces.extend([(0,1,3,2),tuple((len(points)-1)*4+i for i in (0,1,3,2))])
    return mesh_obj(name,verts,faces,mat,False)

def curve(name, pts, radius, mat):
    cu=bpy.data.curves.new(name,"CURVE"); cu.dimensions="3D"; cu.resolution_u=16
    cu.bevel_depth=radius; cu.bevel_resolution=3
    sp=cu.splines.new("BEZIER"); sp.bezier_points.add(len(pts)-1)
    for bp,p in zip(sp.bezier_points,pts):
        bp.co=p; bp.handle_left_type="AUTO"; bp.handle_right_type="AUTO"
    ob=bpy.data.objects.new(name,cu); bpy.context.collection.objects.link(ob); ob.data.materials.append(mat)
    return ob

# Proportions: tall, narrow, deliberately delicate silhouette. Character faces -Y.
# Legs and strapped boots.
for side,x in (("L",-0.135),("R",0.135)):
    tapered_surface("Long narrow leg "+side,[(x,0,0.12),(x,0,0.34),(x,0,0.58)],[(0.055,0.06),(0.061,0.065),(0.072,0.075)],INK,12)
    tapered_surface("Boot "+side,[(x,-0.045,0.035),(x,-0.025,0.13),(x,0,0.24)],[(0.082,0.13),(0.075,0.105),(0.072,0.075)],CLOTH,12)
    for z in (0.23,0.34,0.45):
        curve("Boot strap "+side+str(z),[(x-0.065,-0.079,z),(x,-0.095,z),(x+0.065,-0.079,z)],0.009,METAL)
        ellipsoid("Buckle "+side+str(z),(x,-0.105,z),(0.018,0.009,0.018),EDGE,12,8)

# A-line poncho shell, flaring from narrow shoulders to an uneven hem.
levels=[(0.52,0.31,0.205),(0.62,0.37,0.235),(0.82,0.43,0.265),(1.08,0.39,0.245),(1.29,0.31,0.205),(1.42,0.255,0.18)]
verts=[]; faces=[]; n=32
for j,(z,rx,ry) in enumerate(levels):
    for i in range(n):
        a=2*math.pi*i/n
        hem=0.045*math.sin(3*a+0.5) if j<2 else 0
        verts.append((math.cos(a)*rx,math.sin(a)*ry,z+hem))
for j in range(len(levels)-1):
    for i in range(n):
        q=j*n+i; qn=j*n+(i+1)%n
        faces.append((q,qn,qn+n,q+n))
faces.append(tuple(range(n-1,-1,-1)))
coat=mesh_obj("Continuous flared poncho coat",verts,faces,INK,False)
solid=coat.modifiers.new("Cloth thickness","SOLIDIFY"); solid.thickness=0.018
bev=coat.modifiers.new("Soft tailored edges","BEVEL"); bev.width=0.008; bev.segments=2

# Broad sleeve volumes, angled down and outward, with a narrow cuff.
for side,s in (("L",-1),("R",1)):
    tapered_surface("Draped sleeve "+side,[(s*0.25,0,1.31),(s*0.34,-0.005,1.15),(s*0.42,-0.018,0.94)],[(0.15,0.16),(0.17,0.16),(0.105,0.11)],INK,16)
    tapered_surface("Sleeve cuff "+side,[(s*0.42,-0.018,0.95),(s*0.435,-0.025,0.86)],[(0.105,0.11),(0.09,0.095)],CLOTH,16)
    tapered_surface("Forearm "+side,[(s*0.435,-0.03,0.86),(s*0.45,-0.04,0.70)],[(0.066,0.07),(0.052,0.055)],SKIN,12)
    ellipsoid("Hand "+side,(s*0.45,-0.055,0.65),(0.052,0.035,0.075),SKIN)
    for k in range(4):
        fx=s*0.45+(k-1.5)*0.024
        curve("Finger "+side+str(k),[(fx,-0.07,0.63),(fx+s*0.004,-0.075,0.57),(fx+s*0.008,-0.07,0.535)],0.009,SKIN)
    curve("Thumb "+side,[(s*0.40,-0.07,0.66),(s*0.37,-0.08,0.61),(s*0.37,-0.075,0.57)],0.011,SKIN)
    curve("Pale cuff trim "+side,[(s*0.35,-0.03,0.89),(s*0.435,-0.12,0.89),(s*0.51,-0.03,0.89)],0.012,PAPER)

# Neck, shaped head and facial planes.
ellipsoid("Neck",(0,0,1.47),(0.085,0.085,0.16),SKIN)
ellipsoid("Soft anime face",(0,-0.012,1.73),(0.178,0.16,0.255),SKIN,40,28)
# Narrow chin and cheek planes soften the silhouette.
ellipsoid("Chin",(0,-0.105,1.585),(0.105,0.075,0.085),SKIN,24,16)
for s in (-1,1):
    ellipsoid("Cheek "+str(s),(s*0.105,-0.132,1.68),(0.055,0.035,0.06),SKIN,20,12)
    ellipsoid("Eye socket "+str(s),(s*0.071,-0.157,1.765),(0.052,0.018,0.034),SKIN_DARK,24,12)
    ellipsoid("Iris "+str(s),(s*0.071,-0.174,1.765),(0.025,0.012,0.026),EYE,20,12)
    ellipsoid("Pupil "+str(s),(s*0.071,-0.184,1.765),(0.010,0.006,0.017),INK,16,10)
    curve("Upper eyelid "+str(s),[(s*0.02,-0.178,1.78),(s*0.07,-0.18,1.80),(s*0.12,-0.17,1.78)],0.006,HAIR)
ellipsoid("Nose bridge",(0,-0.17,1.70),(0.018,0.025,0.06),SKIN,16,10)
ellipsoid("Nose tip",(0,-0.192,1.665),(0.022,0.018,0.018),SKIN,16,10)
curve("Mouth",[(-0.025,-0.17,1.625),(0,-0.179,1.621),(0.025,-0.17,1.625)],0.004,SKIN_DARK)

# Tall collar wraps the neck, leaving the face visible above it.
tapered_surface("High sculpted collar",[(0,-0.015,1.34),(0,-0.015,1.47),(0,-0.015,1.60)],[(0.225,0.17),(0.205,0.16),(0.18,0.145)],INK,32)
# Collar front bib with a sloped top edge.
ribbon("Collar front panel",[(0,-0.183,1.37),(0,-0.185,1.48),(0,-0.16,1.58)],[0.40,0.39,0.31],INK,0.012)

# Sculpted hair cap and layered flat locks.
ellipsoid("Hair cap",(0,0.005,1.94),(0.205,0.18,0.135),HAIR,32,20)
# Back locks cascade to shoulders.
for i in range(11):
    x=-0.19+i*0.038
    sway=0.025*math.sin(i*1.7)
    ribbon("Rear hair lock %02d"%i,[(x,0.105,1.96),(x+sway,0.17,1.78),(x+sway*1.5,0.12,1.53-0.018*(i%3))],[0.055,0.045,0.004],HAIR if i%3 else HAIR_LIGHT,0.018)
# Face-framing fringe, irregular lengths and pointed tips.
for i in range(13):
    x=-0.17+i*0.028
    end=1.69-0.055*(i%4)
    ribbon("Fringe lock %02d"%i,[(x*0.6,-0.13,1.99),(x,-0.18,1.88),(x*1.12,-0.155,end)],[0.045,0.035,0.002],HAIR if i%4 else HAIR_LIGHT,0.014)
for s in (-1,1):
    for j in range(4):
        x=s*(0.15+0.018*j)
        ribbon("Side lock "+str(s)+" "+str(j),[(s*0.13,0.015,1.96),(x,-0.07,1.79),(s*(0.19+0.015*j),-0.045,1.52-0.035*j)],[0.05,0.035,0.003],HAIR,0.016)

# Distinctive twin arched head ornaments with paper talismans.
for s in (-1,1):
    pts=[(s*0.09,0.035,2.01),(s*0.15,0.045,2.16),(s*0.29,0.04,2.22),(s*0.41,0.02,2.12),(s*0.45,-0.005,1.94),(s*0.43,-0.02,1.82)]
    curve("Arched head ornament "+str(s),pts,0.034,HAIR_LIGHT)
    for j in range(3):
        x=s*(0.425+0.016*j)
        ribbon("Paper streamer "+str(s)+" "+str(j),[(x,-0.02,1.91-0.04*j),(x+s*0.006,-0.025,1.79-0.045*j),(x-s*0.004,-0.02,1.70-0.045*j)],[0.027,0.024,0.002],PAPER,0.006)

# Minimal embroidered mark and shoulder seam accents.
for s in (-1,1):
    curve("Shoulder seam "+str(s),[(s*0.19,-0.17,1.31),(s*0.28,-0.18,1.18),(s*0.35,-0.16,0.98)],0.006,EDGE)
for i in range(3):
    curve("Chest sigil "+str(i),[(0.075+i*0.03,-0.218,1.32-i*0.035),(0.105+i*0.03,-0.222,1.28-i*0.035)],0.008,PAPER)

# Studio setup: orthographic three-quarter view and soft contrast.
floor_mat=material("Studio charcoal",(0.025,0.023,0.029))
bpy.ops.mesh.primitive_plane_add(size=200, location=(0,0,-0.02))
floor=bpy.context.object; floor.name="Preview floor"; floor.data.materials.append(floor_mat)
bpy.ops.object.camera_add(location=(3.1,-7.2,2.55))
cam=bpy.context.object; cam.name="Preview camera"
target=Vector((0,0,1.10)); cam.rotation_euler=(target-cam.location).to_track_quat("-Z","Y").to_euler()
cam.data.type="ORTHO"; cam.data.ortho_scale=2.75
scene=bpy.context.scene; scene.camera=cam
for name,loc,power,size,color in [
    ("Key",(-3,-4,4.5),500,4.0,(0.78,0.81,1.0)),
    ("Rim",(2,2,3.8),700,3.0,(0.58,0.62,0.82)),
    ("Fill",(4,-2,2),220,3.0,(1.0,0.84,0.75))]:
    bpy.ops.object.light_add(type="AREA",location=loc)
    light=bpy.context.object; light.name=name; light.data.energy=power; light.data.shape="DISK"; light.data.size=size; light.data.color=color
    light.rotation_euler=(Vector((0,0,1.1))-light.location).to_track_quat("-Z","Y").to_euler()
scene.render.engine="BLENDER_EEVEE_NEXT" if hasattr(bpy.types,"BLENDER_EEVEE_NEXT") else "BLENDER_EEVEE"
scene.render.resolution_x=900; scene.render.resolution_y=1200; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.render.filepath=os.path.join(OUT,"protagonist_preview_v02.png")
scene.render.film_transparent=False
scene.world.color=(0.025,0.025,0.03)
scene.view_settings.view_transform="Standard"; scene.view_settings.look="Medium High Contrast"
scene.view_settings.exposure=0; scene.view_settings.gamma=1
bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist_v02.blend"))
print("CHARACTER_V02_PREVIEW_OK", os.listdir(OUT))
