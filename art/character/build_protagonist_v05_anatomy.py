import bpy, math, os
from mathutils import Vector

OUT=os.path.abspath("build/character"); os.makedirs(OUT,exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)

clay=bpy.data.materials.new("Clay | anatomy study"); clay.diffuse_color=(.42,.43,.46,1); clay.use_nodes=True
clay.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.42,.43,.46,1)
clay.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value=.92
floor_mat=bpy.data.materials.new("Studio charcoal"); floor_mat.diffuse_color=(.035,.04,.05,1); floor_mat.use_nodes=True
floor_mat.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=(.035,.04,.05,1)

def mesh(name,verts,faces,mat=clay,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.materials.append(mat); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons:p.use_smooth=smooth
    return ob

def vertical_loft(name,rings,n=40):
    # z, half width, half depth, x center, y center
    v=[]; f=[]
    for z,rx,ry,cx,cy in rings:
        for i in range(n):
            a=2*math.pi*i/n
            v.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n;f.append((a,b,b+n,a+n))
    f.extend([tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))])
    return mesh(name,v,f)

def limb_loft(name, centers, radii, sides=24, depth_ratio=.86):
    # Smooth continuous limb surface along a polyline. No spherical joint caps.
    points=[Vector(p) for p in centers]; verts=[]; faces=[]
    for k,p in enumerate(points):
        tangent=(points[min(k+1,len(points)-1)]-points[max(0,k-1)]).normalized()
        ref=Vector((0,1,0))
        u=tangent.cross(ref)
        if u.length<.001:u=tangent.cross(Vector((1,0,0)))
        u.normalize(); v=tangent.cross(u).normalized()
        rx,ry=radii[k]
        for i in range(sides):
            a=2*math.pi*i/sides
            q=p+u*(math.cos(a)*rx)+v*(math.sin(a)*ry*depth_ratio)
            verts.append(tuple(q))
    for j in range(len(points)-1):
        for i in range(sides):
            a=j*sides+i;b=j*sides+(i+1)%sides
            faces.append((a,b,b+sides,a+sides))
    faces += [tuple(range(sides-1,-1,-1)),tuple((len(points)-1)*sides+i for i in range(sides))]
    return mesh(name,verts,faces)

def ellipsoid(name,loc,scale):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=1,location=loc)
    ob=bpy.context.object; ob.name=name; ob.scale=scale; ob.data.materials.append(clay)
    for p in ob.data.polygons:p.use_smooth=True
    return ob

# Full-body anatomy blockout, about 2.2 units tall. Front faces -Y.
# One continuous torso/pelvis silhouette with waist indentation and ribcage flare.
vertical_loft("Torso and pelvis | continuous body mass",[
(.91,.135,.095,0,.005),(.96,.17,.105,0,.005),(1.02,.185,.11,0,0),
(1.09,.16,.10,0,0),(1.16,.145,.095,0,0),(1.24,.155,.10,0,0),
(1.34,.18,.112,0,0),(1.45,.205,.12,0,0),(1.53,.225,.115,0,0),
(1.59,.195,.10,0,0),(1.64,.14,.085,0,0)
],48)

# Neck flows into the head; shoulders are integrated visually by overlap, not ball joints.
vertical_loft("Neck",[(1.57,.055,.06,0,0),(1.66,.06,.062,0,0),(1.75,.058,.06,0,0)],32)
# More human head silhouette: narrow chin, jaw widening into cheekbones, rounded cranium.
vertical_loft("Head | shaped skull and jaw",[
(1.70,.035,.055,0,-.018),(1.73,.065,.075,0,-.018),(1.78,.087,.085,0,-.012),
(1.84,.103,.096,0,0),(1.92,.112,.103,0,.006),(2.00,.108,.10,0,.008),
(2.065,.082,.08,0,.008),(2.09,.035,.04,0,.008)
],40)

for s,side in [(-1,"L"),(1,"R")]:
    # Arms are single tapered surfaces from shoulder to wrist, with subtle elbow contour.
    limb_loft("Arm "+side,[
        (s*.17,0,1.56),(s*.25,0,1.55),(s*.34,-.005,1.49),
        (s*.43,-.012,1.41),(s*.49,-.018,1.34),(s*.56,-.025,1.26),
        (s*.61,-.03,1.20)
    ],[(.095,.095),(.092,.09),(.078,.078),(.067,.068),(.063,.064),(.052,.055),(.043,.047)],28)
    # Palm is elongated and narrow; fingers are distinct, tapered, and modestly spread.
    ellipsoid("Palm "+side,(s*.64,-.035,1.155),(.052,.033,.075))
    for i in range(4):
        fan=(i-1.5)*.020
        x=s*(.64+fan)
        start=(x,-.045,1.11)
        end=(x+s*(.008+abs(i-1.5)*.004),-.05,1.035+(.012 if i in (0,3) else 0))
        limb_loft("Finger %d %s"%(i+1,side),[start,((start[0]+end[0])/2,-.048,1.075),end],[(.011,.012),(.009,.009),(.005,.006)],12)
    limb_loft("Thumb "+side,[(s*.60,-.04,1.18),(s*.575,-.05,1.13),(s*.58,-.052,1.085)],[(.018,.018),(.014,.014),(.007,.008)],14)

    # Continuous thigh-to-calf silhouette, with knee defined by radius change, not a sphere.
    limb_loft("Leg "+side,[
        (s*.105,0,.98),(s*.11,0,.90),(s*.115,0,.78),(s*.12,-.002,.66),
        (s*.12,-.004,.59),(s*.12,-.006,.54),(s*.12,-.01,.43),
        (s*.125,-.012,.29),(s*.13,-.018,.14)
    ],[(.105,.105),(.10,.10),(.09,.092),(.078,.08),(.072,.075),(.068,.071),
       (.063,.066),(.052,.055),(.041,.045)],32)
    # Foot has a real forward volume and slight heel, not a ball at the ankle.
    vertical_loft("Foot ankle transition "+side,[
        (.045,.045,.055,s*.13,-.055),(.065,.065,.12,s*.13,-.095),
        (.09,.068,.15,s*.13,-.10),(.12,.05,.10,s*.13,-.035)
    ],24)

# Simple studio.
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.006))
bpy.context.object.name="Ground"; bpy.context.object.data.materials.append(floor_mat)
scene=bpy.context.scene; scene.render.engine="BLENDER_EEVEE_NEXT"
scene.render.resolution_x=900; scene.render.resolution_y=1100; scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG"; scene.view_settings.view_transform="Standard"
scene.view_settings.look="Medium High Contrast"; scene.world.color=(.03,.03,.035)
for name,loc,power,size,color in [
("Key",(-3,-4,4),500,3.5,(.80,.86,1)),("Fill",(3,-3,2.4),240,3,(1,.88,.78)),
("Rim",(2,2,3.2),620,2.5,(.60,.69,1))]:
    bpy.ops.object.light_add(type="AREA",location=loc); l=bpy.context.object
    l.name=name; l.data.energy=power; l.data.shape="DISK"; l.data.size=size; l.data.color=color
    l.rotation_euler=(Vector((0,0,1.05))-l.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(0,-7,2.1)); cam=bpy.context.object
cam.name="Orthographic review camera"; cam.data.type="ORTHO"; cam.data.ortho_scale=2.40; scene.camera=cam
for label,loc in [("front",(0,-7,2.1)),("side",(7,0,2.1)),("back",(0,7,2.1)),("threequarter",(4.8,-6.2,2.1))]:
    cam.location=loc; cam.rotation_euler=(Vector((0,0,1.04))-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=os.path.join(OUT,"protagonist_v05_"+label+".png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist_v05_anatomy_blockout.blend"))
print("CHARACTER_V05_ANATOMY_BLOCKOUT_OK",os.listdir(OUT))
