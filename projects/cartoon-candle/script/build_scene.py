# Build "Nhật ký một que nến" — cute cartoon 30s, 16:9, EEVEE
# Toàn bộ scene dựng bằng bpy script. Không render (user render sau).

import bpy, math, os
from mathutils import Vector

FPS = 24
DUR = 30
END = FPS * DUR  # 720 frames
OUT = os.path.dirname(bpy.path.abspath(__file__))
BLEND = os.path.join(OUT, "..", "cartoon.blend")

# ---------- helpers ----------

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.ops.wm.read_factory_settings(use_empty=True)  # noqa

def set_mat(name, color, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*color, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m

def make_all_mats():
    return dict(
        wax=set_mat("wax", (1.0, 0.87, 0.72), rough=0.55),
        wax2=set_mat("wax2", (0.99, 0.78, 0.68), rough=0.55),
        eye=set_mat("eye", (0.06, 0.05, 0.07), rough=0.2),
        hi=set_mat("highlight", (1,1,1), rough=0.1, emit=1.5),
        blush=set_mat("blush", (0.99, 0.55, 0.55), rough=0.7),
        mouth=set_mat("mouth", (0.55, 0.20, 0.22), rough=0.5),
        wick=set_mat("wick", (0.15, 0.12, 0.10)),
        flame=set_mat("flame", (1.0, 0.40, 0.06), emit=1.2),
        flame2=set_mat("flame2", (1.0, 0.62, 0.18), emit=1.7),
        ground=set_mat("ground", (0.86, 0.54, 0.41), rough=0.9),
        bg=set_mat("bg", (0.92, 0.66, 0.48), rough=1.0),
        star=set_mat("star", (1.0, 0.9, 0.6), emit=3.0),
        table=set_mat("table", (0.74, 0.44, 0.32), rough=0.8),
    )

def obj_of(name, data, parent=None):
    o = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(o)
    if parent:
        o.parent = parent
    return o

def empty(name, parent=None):
    return obj_of(name, None, parent)

def finish(o, name, mat, parent, loc, scale):
    bpy.ops.object.shade_smooth()
    if mat: o.data.materials.append(mat)
    o.name = name
    o.parent = parent
    o.location = loc
    o.scale = scale
    return o

def uv_sphere(name, r=1, parent=None, loc=(0,0,0), scale=(1,1,1), mat=None, segs=24, rings=16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=r, location=(0,0,0))
    return finish(bpy.context.active_object, name, mat, parent, loc, scale)

def cyl(name, r=1, depth=1, parent=None, loc=(0,0,0), scale=(1,1,1), mat=None, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth)
    return finish(bpy.context.active_object, name, mat, parent, loc, scale)

def cone(name, r=1, depth=1, parent=None, loc=(0,0,0), mat=None, verts=24):
    bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=0, depth=depth)
    return finish(bpy.context.active_object, name, mat, parent, loc, (1,1,1))

def key(o, path, idx, frame, value):
    # keyframe_insert records the CURRENT property value -> set it first
    if path in ("scale", "location", "rotation_euler"):
        getattr(o, path)[idx] = value
        o.keyframe_insert(path, index=idx, frame=frame)
    elif path == "key_blocks":  # (o, "key_blocks", name, frame, value)
        sk = o.data.shape_keys
        kb = sk.key_blocks[idx]
        kb.value = value
        kb.keyframe_insert("value", frame=frame)
    else:
        setattr(o, path, value)
        o.keyframe_insert(path, frame=frame)
    if o.animation_data and o.animation_data.action:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = 'BEZIER'

# ---------- scene ----------

reset()
scn = bpy.context.scene
mats = make_all_mats()
m_wax, m_wax2 = mats["wax"], mats["wax2"]
m_eye, m_hi, m_blush, m_mouth = mats["eye"], mats["hi"], mats["blush"], mats["mouth"]
m_wick, m_flame, m_flame2 = mats["wick"], mats["flame"], mats["flame2"]
m_ground, m_bg, m_star, m_table = mats["ground"], mats["bg"], mats["star"], mats["table"]

scn.render.fps = FPS
scn.frame_start = 1
scn.frame_end = END
scn.render.engine = 'BLENDER_EEVEE_NEXT'
scn.eevee.taa_render_samples = 64
scn.render.resolution_x = 1920
scn.render.resolution_y = 1080
scn.render.resolution_percentage = 100
scn.view_settings.look = 'AgX - Medium High Contrast'
scn.world = bpy.data.worlds.new("w")
scn.world.use_nodes = True
scn.world.node_tree.nodes["Background"].inputs[0].default_value = (0.99, 0.82, 0.66, 1)

# ground & backdrop
g = uv_sphere("ground", r=14, loc=(0,0,-0.2), scale=(1,1,0.12), mat=m_ground, segs=32)
bd = uv_sphere("backdrop", r=16, loc=(0,10,2), scale=(1.4,0.15,1), mat=m_bg, segs=24)
# little table / stage for candle
cyl("stage", r=0.8, depth=0.25, loc=(0,0,0.12), mat=m_table, verts=32)

# ---------- candle character ----------

candle = empty("candle")          # root for whole-character animation
cyl("body", r=0.55, depth=1.7, parent=candle, loc=(0,0,0.98), mat=m_wax, verts=28)
# drips
for i,(x,z,s) in enumerate([(0.5,1.6,1),(0.52,0.7,0.7),(0.5,1.15,0.6)]):
    uv_sphere(f"drip{i}", r=0.09, parent=candle, loc=(x,-0.02,z), scale=(0.6,0.6,1.6), mat=m_wax2)
# face group (for expression changes)
face = empty("face", candle)
face.location = (0,-0.52,1.25)
# eyes
eyes = []
for sx,name in [(-0.22,"eyeL"),(0.22,"eyeR")]:
    e = uv_sphere(name, r=0.11, parent=face, loc=(sx,-0.02,0.05), scale=(1,1.25,1.1), mat=m_eye)
    eyes.append(e)
    uv_sphere(name+"hi", r=0.045, parent=e, loc=(sx*0.3,-0.09,0.04), scale=(1,1,1), mat=m_hi, segs=12, rings=8)
# blush
blush = []
for sx,name in [(-0.34,"blushL"),(0.34,"blushR")]:
    b = uv_sphere(name, r=0.07, parent=face, loc=(sx,-0.03,-0.08), scale=(1.3,0.5,0.9), mat=m_blush)
    blush.append(b)
# mouth (default: happy arc via torus slice -> use small squashed sphere)
mouth = uv_sphere("mouth", r=0.055, parent=face, loc=(0,-0.06,-0.16), scale=(1.4,0.5,0.9), mat=m_mouth)
# arms
arms = []
for sx,name in [(-0.58,"armL"),(0.58,"armR")]:
    a = cyl(name, r=0.05, depth=0.42, parent=candle, loc=(sx,0,1.0), mat=m_wax2, verts=12)
    arms.append(a)
# legs + feet
legs=[]
for sx,name in [(-0.22,"legL"),(0.22,"legR")]:
    l = cyl(name, r=0.07, depth=0.3, parent=candle, loc=(sx,0,0.28), mat=m_wax2, verts=12)
    legs.append(l)
    uv_sphere(name+"f", r=0.11, parent=candle, loc=(sx,-0.07,0.10), scale=(1,1.4,0.8), mat=m_wax2)
# wick
wick = cyl("wick", r=0.03, depth=0.16, parent=candle, loc=(0,0,1.9), mat=m_wick, verts=10)

# flame group
flame = empty("flameG", candle)
flame.location = (0,0,2.05)
flame.scale = (0.001,0.001,0.001)  # hidden until lit
flameOuter = uv_sphere("flameOuter", r=0.16, parent=flame, loc=(0,0,0.22), scale=(1,1,2.4), mat=m_flame)
flameInner = uv_sphere("flameInner", r=0.10, parent=flame, loc=(0,0,0.20), scale=(1,1,2.0), mat=m_flame2)
flameOuter.data.materials.clear()
flameOuter.data.materials.append(bpy.data.materials.new("m_flame_heart"))


def make_heart_key(obj, halfw, depth):
    """shape key 'heart': squashed heart-ish blob from a UV sphere.
    Sphere radius here is ~0.16 (t = co.z/R in -1..1)."""
    R = max(v.co.z for v in obj.data.vertices) or 1.0  # sphere radius
    obj.shape_key_add(name="Basis", from_mix=False)
    hb = obj.shape_key_add(name="heart", from_mix=False)
    for i, v in enumerate(obj.data.shape_keys.key_blocks[0].data):
        co = v.co
        t = co.z / R  # -1..1 along the flame axis
        # widen near middle/bottom -> plump heart body
        w = 1 + (halfw - 1) * (1 - abs(t))
        nx = co.x * w
        nz = co.z
        if nz > 0:
            # two top lobes raised outward, dip (cleft) in the middle;
            # lobe bump scales with height so the top rim stays curved
            lobe = (0.78 * R * halfw) * max(0.0, t) ** 2 * min(1.0, (abs(nx) / (0.55 * R)) ** 2)
            nz = 0.68 * nz + lobe
        else:
            nz = nz * 1.08  # rounded bottom tip
        hb.data[i].co = (nx, co.y * depth, nz)
    return hb

make_heart_key(flameOuter, 1.9, 0.8)
make_heart_key(flameInner, 2.0, 0.85)
# dedicated rose material so the heart morph doesn't wash out to white
mh = bpy.data.materials["m_flame_heart"]
mh.use_nodes = True
nt = mh.node_tree
nt.nodes.clear()
out = nt.nodes.new("ShaderNodeOutputMaterial")
em = nt.nodes.new("ShaderNodeEmission")
em.inputs["Color"].default_value = (1.0, 0.55, 0.62, 1)
em.inputs["Strength"].default_value = 1.6
nt.links.new(em.outputs[0], out.inputs[0])
# flame light
ld = bpy.data.lights.new("flameLight", 'POINT')
ld.energy = 0; ld.color = (1,0.6,0.25); ld.shadow_soft_size = 0.4
lo = obj_of("flameLight", ld, flame); lo.location=(0,0,0.3)

# ---------- environment deco ----------
# floating stars
import random
random.seed(7)
stars=[]
for i in range(7):
    s = uv_sphere(f"star{i}", r=random.uniform(0.05,0.10),
                  loc=(random.uniform(-3,3), random.uniform(2,4), random.uniform(1.6,3.4)),
                  mat=m_star, segs=6, rings=6)
    s.scale=(1,1,1)
    stars.append(s)

# ---------- lighting ----------
kd = bpy.data.lights.new("key",'AREA'); kd.energy=600; kd.size=6; kd.color=(1,0.97,0.92)
ko = obj_of("key",kd); ko.location=(4,-5,6); ko.rotation_euler=(math.radians(35),0,math.radians(35))
fd = bpy.data.lights.new("fill",'AREA'); fd.energy=220; fd.size=8; fd.color=(0.85,0.88,1)
fo = obj_of("fill",fd); fo.location=(-5,-3,4); fo.rotation_euler=(math.radians(40),0,math.radians(-45))
rd = bpy.data.lights.new("rim",'AREA'); rd.energy=500; rd.size=4; rd.color=(1,0.8,0.7)
ro = obj_of("rim",rd); ro.location=(0,6,5); ro.rotation_euler=(math.radians(-40),0,0)

# ---------- camera ----------
cd = bpy.data.cameras.new("cam"); cd.lens=45
cam = obj_of("cam", cd); scn.camera = cam
# aim at candle chest, slightly above horizon for cuter framing
cam.location = (0,-4.2,1.6)
dirv = Vector((0,0,1.2)) - Vector(cam.location)
cam.rotation_euler = dirv.to_track_quat('-Z','Y').to_euler()

# ---------- animation ----------
# Shot A (1-144): candle sleeps, wakes up, looks around
# Shot B (144-260): candles tries to light itself wick -> fails -> tries harder
# Shot C (260-380): flame lights up, celebrates, dances
# Shot D (380-520): wind blows, flame dies, candle sad
# Shot E (520-720): candle relights itself, happy ending, heart flame

# Shot A: candle asleep, eyes closed (scale eyes Z->0.05), slowly wakes
for e in eyes:
    key(e,"scale",2,1,0.05); key(e,"scale",2,60,0.05)
    key(e,"scale",2,84,1.1)   # eyes pop open
# head tilt / look around: rotate candle root
key(candle,"rotation_euler",1,1,math.radians(-4))
key(candle,"rotation_euler",1,60,math.radians(-4))
key(candle,"rotation_euler",1,110,math.radians(3))
key(candle,"rotation_euler",1,144,0)
# sleepy wobble
key(candle,"location",2,1,0); key(candle,"location",2,72,0.04); key(candle,"location",2,144,0)
# arm sleep tuck -> stretch wake
key(arms[0],"rotation_euler",1,1,math.radians(-95))
key(arms[0],"rotation_euler",1,84,math.radians(-95))
key(arms[0],"rotation_euler",1,110,math.radians(-40))
key(arms[0],"rotation_euler",1,144,math.radians(-70))
key(arms[1],"rotation_euler",1,1,math.radians(95))
key(arms[1],"rotation_euler",1,84,math.radians(95))
key(arms[1],"rotation_euler",1,110,math.radians(40))
key(arms[1],"rotation_euler",1,144,math.radians(70))

# Shot B: try to light wick (arms up to head, squash & stretch hop)
hop = lambda f0,f1: [ (key(candle,"location",2,f0,0), key(candle,"location",2,f0+8,0.25), key(candle,"location",2,f1,0)) ]
key(arms[0],"rotation_euler",1,144,math.radians(-70)); key(arms[0],"rotation_euler",1,180,math.radians(-150))
key(arms[1],"rotation_euler",1,144,math.radians(70));  key(arms[1],"rotation_euler",1,180,math.radians(150))
hop(180,200); hop(210,228)
# squash on landing
key(candle,"scale",2,180,1); key(candle,"scale",2,192,0.8); key(candle,"scale",2,204,1)
key(candle,"scale",0,180,1); key(candle,"scale",0,192,1.15); key(candle,"scale",0,204,1)
key(candle,"scale",2,210,1); key(candle,"scale",2,222,0.8); key(candle,"scale",2,232,1)
key(candle,"scale",0,210,1); key(candle,"scale",0,222,1.15); key(candle,"scale",0,232,1)
# worried eyes (small) then determined
for e in eyes:
    key(e,"scale",2,180,0.7); key(e,"scale",2,240,0.9)
# mouth worried
key(mouth,"scale",0,180,1.0); key(mouth,"scale",0,240,0.6)
key(mouth,"scale",2,180,0.9); key(mouth,"scale",2,240,1.4)

# Shot C: flame lights at 260!
key(flame,"scale",0,255,0.001); key(flame,"scale",1,255,0.001); key(flame,"scale",2,255,0.001)
key(flame,"scale",0,270,1.3);   key(flame,"scale",1,270,1.3);   key(flame,"scale",2,270,1.3)
key(flame,"scale",0,284,1);     key(flame,"scale",1,284,1);     key(flame,"scale",2,284,1)
# flame flicker
flick_start = 284
for i,f in enumerate(range(284, 400, 10)):
    s = 1 + 0.06*math.sin(i*1.7)
    key(flame,"scale",0,f,s); key(flame,"scale",2,f,s*(1+0.05*math.cos(i)))
    key(flame,"rotation_euler",1,f,math.radians(3*math.sin(i*2.1)))
# flame light energy up
key(lo.data,"energy",None,255,0); key(lo.data,"energy",None,275,120); key(lo.data,"energy",None,290,80)
# flame light flicker
for i,f in enumerate(range(284,400,10)):
    key(lo.data,"energy",None,f, 70+25*math.sin(i*2.3))
# big smile eyes
for e in eyes:
    key(e,"scale",2,260,0.9); key(e,"scale",2,284,1.15)
key(mouth,"scale",0,270,1.6); key(mouth,"scale",2,270,1.6)
# dance: hops + arm waves + rotate
for f0 in [300, 320, 340, 360]:
    hop(f0, f0+16)
    key(candle,"rotation_euler",2,f0,0)
    key(candle,"rotation_euler",2,f0+8,math.radians(10))
    key(candle,"rotation_euler",2,f0+16,0)
key(arms[0],"rotation_euler",1,300,math.radians(-150)); key(arms[0],"rotation_euler",1,310,math.radians(-170)); key(arms[0],"rotation_euler",1,320,math.radians(-140))
key(arms[0],"rotation_euler",1,340,math.radians(-170)); key(arms[0],"rotation_euler",1,350,math.radians(-140)); key(arms[0],"rotation_euler",1,360,math.radians(-170))
key(arms[1],"rotation_euler",1,300,math.radians(150));  key(arms[1],"rotation_euler",1,310,math.radians(170)); key(arms[1],"rotation_euler",1,320,math.radians(140))
key(arms[1],"rotation_euler",1,340,math.radians(170));  key(arms[1],"rotation_euler",1,350,math.radians(140)); key(arms[1],"rotation_euler",1,360,math.radians(170))
key(arms[0],"rotation_euler",1,375,math.radians(-70))
key(arms[1],"rotation_euler",1,375,math.radians(70))
# stars spin during celebration
for s in stars:
    s0 = s.location.x
    key(s,"location",2,300,s.location.z); key(s,"location",2,360,s.location.z+0.6); key(s,"location",2,420,s.location.z)
    key(s,"rotation_euler",2,300,0); key(s,"rotation_euler",2,420,math.radians(180))

# Shot D: wind at 400. flame shrinks, candle leans, flame out at 460
key(candle,"rotation_euler",1,395,0); key(candle,"rotation_euler",1,430,math.radians(-18))
key(candle,"rotation_euler",1,455,math.radians(-18)); key(candle,"rotation_euler",1,470,math.radians(4))
key(candle,"rotation_euler",1,520,0)
key(arms[0],"rotation_euler",1,400,math.radians(-160)); key(arms[0],"rotation_euler",1,430,math.radians(-120))
key(arms[1],"rotation_euler",1,400,math.radians(160));  key(arms[1],"rotation_euler",1,430,math.radians(120))
# flame panics then dies (flicker keys already exist until f400; wind shrinks it out)
key(flame,"scale",0,430,1); key(flame,"scale",1,430,1); key(flame,"scale",2,430,1)
key(flame,"scale",0,445,0.5); key(flame,"scale",1,445,0.5); key(flame,"scale",2,445,0.35)
key(flame,"scale",0,460,0.001); key(flame,"scale",1,460,0.001); key(flame,"scale",2,460,0.001)
key(lo.data,"energy",None,440,80); key(lo.data,"energy",None,460,0)
key(lo.data,"energy",None,600,0); key(lo.data,"energy",None,620,100); key(lo.data,"energy",None,640,80)
for i,f in enumerate(range(620,720,10)):
    key(lo.data,"energy",None,f, 70+25*math.sin(i*2.3))
# sad face 460-600
for e in eyes:
    key(e,"scale",2,460,1.15); key(e,"scale",2,500,0.6)
key(mouth,"scale",0,470,1.6); key(mouth,"scale",2,470,1.6)
key(mouth,"scale",2,500,0.5); key(mouth,"scale",0,500,0.8)
key(mouth,"location",1,500,-0.19)
# droop
key(candle,"location",2,470,0); key(candle,"location",2,520,-0.06); key(candle,"location",2,600,-0.06)
key(candle,"location",2,640,0)
key(arms[0],"rotation_euler",1,500,math.radians(-30)); key(arms[0],"rotation_euler",1,600,math.radians(-20))
key(arms[1],"rotation_euler",1,500,math.radians(30));  key(arms[1],"rotation_euler",1,600,math.radians(20))
key(arms[0],"rotation_euler",1,640,math.radians(-70)); key(arms[1],"rotation_euler",1,640,math.radians(70))

# Shot E: relight at 600, heart flame + happy finale
key(flame,"scale",0,595,0.001); key(flame,"scale",1,595,0.001); key(flame,"scale",2,595,0.001)
key(flame,"scale",0,615,1.2); key(flame,"scale",1,615,1.2); key(flame,"scale",2,615,1.2)
key(flame,"scale",0,630,1); key(flame,"scale",1,630,1); key(flame,"scale",2,630,1)
# heart flame: morph shape-key basis -> heart, then crossfade outer->inner
# NOTE: key scale keys FIRST, then shape keys. Blender 4.5 quirk —
# keying shape keys replaces the object's OB action, so scale fcurves
# inserted before the first KE insert would be dropped.
key(flameOuter,"scale",0,630,1); key(flameOuter,"scale",1,630,1); key(flameOuter,"scale",2,630,2.4)
key(flameOuter,"scale",0,650,0.8); key(flameOuter,"scale",1,650,0.8); key(flameOuter,"scale",2,650,1.3)
key(flameOuter,"scale",0,668,0.001)
key(flameOuter,"scale",1,668,0.001); key(flameOuter,"scale",2,668,0.001)
# outer flame morphs to a heart then shrinks away; inner flame takes over
key(flameOuter,"key_blocks","heart",630,0)
key(flameOuter,"key_blocks","heart",650,1)
key(flameOuter,"key_blocks","heart",710,1)
key(flameInner,"scale",0,630,1); key(flameInner,"scale",1,630,1); key(flameInner,"scale",2,630,2.0)
key(flameInner,"scale",0,660,1.5); key(flameInner,"scale",1,660,1.5); key(flameInner,"scale",2,660,3.0)
key(flameInner,"scale",0,668,1.5); key(flameInner,"scale",1,668,1.5); key(flameInner,"scale",2,668,3.0)
key(flameInner,"key_blocks","heart",652,0)
key(flameInner,"key_blocks","heart",668,1)
key(flameInner,"key_blocks","heart",710,1)
# happy face
for e in eyes:
    key(e,"scale",2,600,0.6); key(e,"scale",2,630,1.2)
key(mouth,"scale",0,610,0.8); key(mouth,"scale",2,610,0.5); key(mouth,"location",1,610,-0.19)
key(mouth,"scale",0,640,1.7); key(mouth,"scale",2,640,1.7); key(mouth,"location",1,640,-0.16)
# final jumps
for f0 in [640, 664, 688]:
    hop(f0, f0+16)
key(arms[0],"rotation_euler",1,650,math.radians(-170)); key(arms[0],"rotation_euler",1,700,math.radians(-150))
key(arms[1],"rotation_euler",1,650,math.radians(170));  key(arms[1],"rotation_euler",1,700,math.radians(150))

# camera: slow push-in during celebration + pull back at sad
key(cam,"location",1,1,-4.2); key(cam,"location",1,300,-3.6); key(cam,"location",1,460,-4.0)
key(cam,"location",1,600,-3.3); key(cam,"location",1,720,-3.8)
key(cam,"location",2,1,1.6); key(cam,"location",2,600,1.45); key(cam,"location",2,720,1.5)
# keep camera aimed at the candle chest as it moves (Track-To constraint)
tgt = empty("camTarget")
tgt.location = (0,0,1.2)
tr = cam.constraints.new('TRACK_TO')
tr.target = tgt
tr.track_axis = 'TRACK_NEGATIVE_Z'
tr.up_axis = 'UP_Y'
# raise aim while flame is lit so flame never clips top of frame
key(tgt,"location",2,1,1.2); key(tgt,"location",2,250,1.2)
key(tgt,"location",2,270,1.55); key(tgt,"location",2,395,1.55)
key(tgt,"location",2,420,1.3); key(tgt,"location",2,530,1.3)
key(tgt,"location",2,560,1.55); key(tgt,"location",2,610,1.6)
key(tgt,"location",2,630,1.75); key(tgt,"location",2,720,1.75)

# soft glow (bloom) via compositor glare
try:
    scn.use_nodes = True
    nt = scn.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    rl = nt.nodes.new("CompositorNodeRLayers")
    gl = nt.nodes.new("CompositorNodeGlare")
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'HIGH'
    gl.threshold = 0.9
    gl.size = 7
    cp = nt.nodes.new("CompositorNodeComposite")
    nt.links.new(rl.outputs["Image"], gl.inputs["Image"])
    nt.links.new(gl.outputs["Image"], cp.inputs["Image"])
except Exception as e:
    print("glare skip:", e)

# save
bpy.ops.wm.save_as_mainfile(filepath=BLEND)
print(f"OK: saved {BLEND}, {END} frames @ {FPS}fps")
