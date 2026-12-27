import bpy, math, os
from mathutils import Vector

OUT = os.path.abspath("build/character")
os.makedirs(OUT, exist_ok=True)
bpy.ops.object.select_all(action="SELECT"); bpy.ops.object.delete(use_global=False)

def mat(name, color, rough=.9, metallic=0):
    m=bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    p=m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value=(*color,1); p.inputs["Roughness"].default_value=rough; p.inputs["Metallic"].default_value=metallic
    return m
skin=mat("Porcelain | cool pale skin",(.66,.59,.58))
shadow=mat("Face shadow",(.16,.14,.17)); iris=mat("Ash grey eyes",(.29,.34,.38))
hair=mat("Blue black hair",(.012,.016,.027)); hair_hi=mat("Hair edge planes",(.055,.065,.09))
cloth=mat("Ink black cloth",(.018,.017,.024)); cloth2=mat("Charcoal cloth",(.055,.052,.065))
paper=mat("Old talisman paper",(.72,.67,.56)); metal=mat("Dark silver",(.25,.27,.31),.35,.55)

def mesh(name, v, f, material, smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.materials.append(material); me.update()
    ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons:p.use_smooth=smooth
    return ob

def loft(name, rings, material, n=32, front_shape=None):
    # rings: z, half-width, front-depth, back-depth, center-y
    v=[]; f=[]
    for z,w,fd,bd,cy in rings:
        for i in range(n):
            a=2*math.pi*i/n
            x=w*math.sin(a); c=math.cos(a)
            y=cy-(fd if c<0 else bd)*abs(c)
            if front_shape and c<-.45: y += front_shape(x,z)
            v.append((x,y,z))
    for j in range(len(rings)-1):
        for i in range(n):
            a=j*n+i;b=j*n+(i+1)%n
            f.append((a,b,b+n,a+n))
    f += [tuple(range(n-1,-1,-1)),tuple((len(rings)-1)*n+i for i in range(n))]
    return mesh(name,v,f,material)

def ribbon(name, pts, widths, material, depth=.012):
    v=[];f=[]
    for i,p in enumerate(pts):
        q=Vector(p); tangent=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(0,i-1)])).normalized()
        side=tangent.cross(Vector((0,1,0)))
        if side.length<.01: side=Vector((1,0,0))
        side.normalize(); w=widths[i]
        v += [tuple(q-side*w/2),tuple(q+side*w/2),tuple(q-side*w/2+Vector((0,depth,0))),tuple(q+side*w/2+Vector((0,depth,0)))]
    for i in range(len(pts)-1):
        a=i*4;b=(i+1)*4
        f += [(a,a+1,b+1,b),(a+2,b+2,b+3,a+3),(a,a+2,b+2,b),(a+1,b+1,b+3,a+3)]
    f += [(0,1,3,2),tuple((len(pts)-1)*4+j for j in (0,1,3,2))]
    return mesh(name,v,f,material,False)

def tube(name, points, radius, material):
    cu=bpy.data.curves.new(name,"CURVE");cu.dimensions="3D";cu.resolution_u=24;cu.bevel_depth=radius;cu.bevel_resolution=4
    s=cu.splines.new("BEZIER");s.bezier_points.add(len(points)-1)
    for b,p in zip(s.bezier_points,points):b.co=p;b.handle_left_type="AUTO";b.handle_right_type="AUTO"
    ob=bpy.data.objects.new(name,cu);bpy.context.collection.objects.link(ob);ob.data.materials.append(material);return ob

# Bust proportions: narrow shoulders, elongated neck, tapered jaw; face points toward -Y.
loft("Sculpted face | jaw to temples",[
(1.48,.018,.025,.025,-.005),(1.51,.055,.07,.07,-.005),(1.56,.095,.105,.10,-.005),
(1.63,.132,.125,.12,0),(1.72,.151,.132,.125,0),(1.82,.158,.13,.12,.005),
(1.91,.145,.12,.115,.012),(1.98,.105,.09,.09,.02),(2.02,.025,.025,.025,.02)
],skin,48,lambda x,z: .018*math.exp(-((abs(x)-.085)/.035)**2)*math.exp(-((z-1.68)/.06)**2))
# Eye sockets, almond-shaped lids and restrained irises.
for s in (-1,1):
    x=s*.064
    tube("Upper eyelid",[(x-s*.045,-.112,1.775),(x,-.145,1.792),(x+s*.045,-.112,1.775)],.007,hair)
    tube("Lower eyelid",[(x-s*.04,-.11,1.768),(x,-.137,1.755),(x+s*.04,-.11,1.768)],.004,shadow)
    # flattened iris discs oriented toward front
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=1,location=(x,-.139,1.775))
    o=bpy.context.object;o.name="Muted grey iris";o.scale=(.018,.008,.021);o.data.materials.append(iris)
    for p in o.data.polygons:p.use_smooth=True
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=10,radius=1,location=(x,-.146,1.775))
    o=bpy.context.object;o.name="Pupil";o.scale=(.006,.004,.014);o.data.materials.append(hair)
# Nose bridge and tip as connected tapered profile rather than a ball.
loft("Nose bridge",[(1.635,.008,.018,.012,-.132),(1.67,.012,.035,.012,-.132),(1.705,.009,.02,.01,-.12)],skin,16)
tube("Mouth | quiet neutral line",[(-.022,-.13,1.595),(0,-.139,1.592),(.022,-.13,1.595)],.0035,shadow)

# Neck and shoulders, underlayer visible only as a narrow dark wedge.
loft("Neck",[(1.22,.065,.07,.07,0),(1.38,.068,.07,.07,0),(1.53,.06,.06,.06,0)],skin,24)
loft("Shoulder mantle",[(.72,.19,.16,.13,0),(.88,.29,.19,.16,0),(1.06,.34,.18,.16,0),(1.22,.25,.14,.13,0),(1.34,.12,.10,.10,0)],cloth,40)
# Sculptural high collar: asymmetrical, front edge lower so it frames rather than hides the face.
loft("High folded collar",[(1.19,.18,.16,.15,0),(1.30,.20,.17,.16,0),(1.42,.17,.15,.14,0),(1.53,.135,.12,.12,0)],cloth2,40)
ribbon("Collar front fold",[(0,-.17,1.22),(0,-.18,1.34),(0,-.16,1.47)],[.24,.22,.17],cloth,.012)
# Layered mantle panels, shaped as broad curved cloth sheets with pointed hems.
for s in (-1,1):
    ribbon("Outer mantle panel",[(s*.09,.02,1.27),(s*.23,-.12,1.08),(s*.31,-.16,.83),(s*.28,-.12,.62)],[.18,.32,.38,.015],cloth,.025)
    ribbon("Inner mantle fold",[(s*.06,-.13,1.25),(s*.15,-.19,1.08),(s*.19,-.20,.88),(s*.23,-.16,.72)],[.07,.10,.12,.002],cloth2,.014)
    tube("Shoulder seam",[(s*.12,-.16,1.25),(s*.23,-.19,1.10),(s*.29,-.17,.91)],.004,metal)

# Hair cap as a shaped loft, not a sphere. It overhangs temples and back of skull.
loft("Hair crown",[(1.82,.14,.10,.13,.02),(1.90,.17,.13,.15,.02),(1.98,.16,.12,.14,.02),(2.04,.12,.09,.11,.025),(2.07,.04,.03,.04,.03)],hair,40)
# Back hair: individually tapered curved locks with varied lengths and slight outward sweep.
for i in range(13):
    x=-.17+i*.028
    sway=.025*math.sin(i*1.35)
    ribbon("Back hair strand %02d"%i,[(x,.105,1.99),(x+sway,.17,1.78),(x+sway*1.4,.13,1.48-.035*(i%4))],[.038,.033,.0015],hair_hi if i%4==0 else hair,.016)
# Bangs: irregular pointed sections follow the forehead curve, leaving eyes legible.
for i in range(9):
    x=-.14+i*.035
    tip=1.70-.035*(i%3)
    ribbon("Fringe %02d"%i,[(x*.65,-.105,2.025),(x,-.151,1.91),(x*1.08,-.14,tip)],[.042,.035,.001],hair_hi if i in (1,6) else hair,.012)
# Long side locks frame the face and fall over chest.
for s in (-1,1):
    for j in range(3):
        x=s*(.135+.018*j)
        ribbon("Face framing lock",[(s*.11,-.04,1.99),(x,-.12,1.78),(s*(.17+.018*j),-.13,1.54-.055*j)],[.045,.036,.001],hair,.016)

# Twin arched ornaments, deliberately thin and angular, with hanging paper strips.
for s in (-1,1):
    tube("Crescent arch",[(s*.075,.02,2.00),(s*.13,.035,2.15),(s*.27,.025,2.20),(s*.39,-.005,2.10),(s*.40,-.025,1.91)],.018,hair_hi)
    ribbon("Long paper talisman",[(s*.385,-.035,1.94),(s*.40,-.045,1.78),(s*.39,-.04,1.61)],[.035,.032,.002],paper,.005)
    ribbon("Short paper talisman",[(s*.34,-.03,1.99),(s*.35,-.045,1.84),(s*.34,-.04,1.73)],[.024,.022,.001],paper,.005)

# Small sigil on chest, kept subtle.
tube("Chest talisman mark",[(0,-.205,1.12),(.025,-.212,1.08),(0,-.214,1.04),(-.025,-.21,1.08),(0,-.205,1.12)],.006,paper)

# Studio floor and three camera renders for proportion review.
floor_mat=mat("Studio background",(.022,.021,.028))
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,-.03));bpy.context.object.data.materials.append(floor_mat)
scene=bpy.context.scene
for name,loc,power,size,color in [("Key",(-3,-4,4),450,3.5,(.78,.82,1)),("Rim",(2,2,3.4),650,3,(.58,.65,1)),("Fill",(3,-2,2),180,2.5,(1,.84,.76))]:
    bpy.ops.object.light_add(type="AREA",location=loc);l=bpy.context.object;l.name=name;l.data.energy=power;l.data.shape="DISK";l.data.size=size;l.data.color=color
    l.rotation_euler=(Vector((0,0,1.1))-l.location).to_track_quat("-Z","Y").to_euler()
bpy.ops.object.camera_add(location=(2.7,-6.8,2.15));cam=bpy.context.object
cam.rotation_euler=(Vector((0,0,1.12))-cam.location).to_track_quat("-Z","Y").to_euler();cam.data.type="ORTHO";cam.data.ortho_scale=2.35
scene.camera=cam;scene.render.engine="BLENDER_EEVEE_NEXT";scene.render.resolution_x=900;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.render.image_settings.file_format="PNG";scene.view_settings.view_transform="Standard";scene.view_settings.look="Medium High Contrast"
scene.world.color=(.025,.025,.03)
for label,location in [("threequarter",(2.7,-6.8,2.15)),("front",(0,-7.5,2.15)),("profile",(7.5,0,2.15))]:
    cam.location=location;cam.rotation_euler=(Vector((0,0,1.12))-cam.location).to_track_quat("-Z","Y").to_euler()
    scene.render.filepath=os.path.join(OUT,"protagonist_v03_"+label+".png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT,"white_casino_protagonist_v03.blend"))
print("CHARACTER_V03_OK",os.listdir(OUT))
