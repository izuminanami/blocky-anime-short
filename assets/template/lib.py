# Blender用：キャラ・小道具・場所・アニメ補助（Blender 4.1 / EEVEE）
import bpy, bmesh, math, os, random
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
TEX = os.path.join(HERE, "tex")
FPS = 30
R = math.radians

# ====================================================================== scene
def reset(res=(1080, 1920), samples=32):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.fps = FPS
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.engine = 'BLENDER_EEVEE'
    ee = sc.eevee
    ee.taa_render_samples = samples
    ee.use_gtao = True; ee.gtao_distance = 0.8
    ee.use_soft_shadows = True
    ee.shadow_cube_size = '1024'; ee.shadow_cascade_size = '2048'
    ee.use_bloom = True; ee.bloom_intensity = 0.04; ee.bloom_threshold = 1.0
    ee.use_ssr = True
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'Medium Contrast'
    sc.render.image_settings.file_format = 'PNG'
    return sc

def coll():
    return bpy.context.scene.collection

# ====================================================================== materials
_M = {}
def mat(name, rgb, rough=0.55, metal=0.0, emit=0.0, bump=0.0, bump_scale=40.0, image=None, alpha=1.0):
    key = name
    if key in _M:
        return _M[key]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    if image:
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = bpy.data.images.load(os.path.join(TEX, image), check_existing=True)
        nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
        if emit:
            nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
    if bump:
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = bump_scale
        bp = nt.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = bump
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
        nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
        m.blend_method = 'BLEND'
        m.shadow_method = 'NONE'
    _M[key] = m
    return m

def glass(name, tint=(0.8, 0.9, 1.0)):
    if name in _M:
        return _M[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Roughness"].default_value = 0.05
    b.inputs["Alpha"].default_value = 0.25
    m.blend_method = 'BLEND'; m.shadow_method = 'NONE'; m.use_screen_refraction = False
    _M[name] = m
    return m

# ====================================================================== primitives
def _link(o, m, parent, loc):
    coll().objects.link(o)
    if m is not None:
        o.data.materials.append(m)
    o.parent = parent
    o.location = loc
    return o

def box(name, dims, m, parent=None, loc=(0, 0, 0), offset=(0, 0, 0), bevel=0.03, seg=2, uv_top=False):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    for v in bm.verts:
        v.co = Vector((v.co.x * dims[0] + offset[0], v.co.y * dims[1] + offset[1], v.co.z * dims[2] + offset[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    _link(o, m, parent, loc)
    if bevel:
        bv = o.modifiers.new("bev", 'BEVEL')
        bv.width = bevel; bv.segments = seg; bv.limit_method = 'NONE'
    return o

def plane(name, w, h, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """画像を貼る板。+Zが表"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([(-w/2, -h/2, 0), (w/2, -h/2, 0), (w/2, h/2, 0), (-w/2, h/2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]):
        uv.data[i].uv = c
    o = bpy.data.objects.new(name, me)
    _link(o, m, parent, loc)
    o.rotation_euler = rot
    return o

def sphere(name, r, m, parent=None, loc=(0, 0, 0), scale=(1, 1, 1), seg=20):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(8, seg // 2), radius=r)
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    _link(o, m, parent, loc)
    o.scale = scale
    return o

def cyl(name, r, h, m, parent=None, loc=(0, 0, 0), seg=20, r2=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
    for v in bm.verts:
        v.co.z += h / 2
    if smooth:
        for f in bm.faces:
            if len(f.verts) == 4:
                f.smooth = True
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me)
    return _link(o, m, parent, loc)

def empty(name, parent=None, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, None)
    return _link(o, None, parent, loc)

def arc(name, m, parent, loc, w=0.1, depth=0.06, thick=0.018):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'; cu.bevel_depth = thick; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY')
    n = 9
    sp.points.add(n - 1)
    for i in range(n):
        t = -1 + 2 * i / (n - 1)
        sp.points[i].co = (w * t, 0, depth * t * t, 1)
    o = bpy.data.objects.new(name, cu)
    return _link(o, m, parent, loc)

# ====================================================================== keyframes
def key(o, path, frame, value, interp=None):
    setattr(o, path, value)
    o.keyframe_insert(path, frame=frame)
    if interp:
        for fc in o.animation_data.action.fcurves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if abs(kp.co.x - frame) < 0.01:
                        kp.interpolation = interp

def keyi(o, path, idx, frame, value):
    getattr(o, path)[idx] = value
    o.keyframe_insert(path, index=idx, frame=frame)

def F(t):
    """秒→フレーム（1始まり）"""
    return int(round(t * FPS)) + 1

TINY = (0.0001, 0.0001, 0.0001)

def show(o, frame, visible):
    key(o, "scale", frame, (1, 1, 1) if visible else TINY, 'CONSTANT')

# ====================================================================== character
BLACK = None
def _basic_mats():
    global BLACK
    BLACK = mat("black", (0.01, 0.01, 0.012), 0.3)
    mat("white", (1, 1, 1), 0.2)

SKINS = {"light": (0.95, 0.78, 0.62), "mid": (0.85, 0.64, 0.46), "tan": (0.68, 0.48, 0.32), "yellow": (0.98, 0.85, 0.3)}

def character(name, shirt=(0.2, 0.4, 0.8), pants=(0.15, 0.15, 0.2), hair=(0.08, 0.05, 0.03), style="boy",
              skin="light", extras=(), loc=(0, 0, 0), rotz=0.0, simple=False, scale=1.0):
    """R6風キャラ。戻り値は部位の辞書"""
    if BLACK is None:
        _basic_mats()
    bev = 0 if simple else 0.04
    root = empty(name, loc=loc)
    root.rotation_euler.z = R(rotz)
    root.scale = (scale, scale, scale)
    sk = mat("skin_" + skin, SKINS[skin], 0.45)
    ms = mat(name + "_shirt", shirt, 0.8, bump=0.0 if simple else 0.05, bump_scale=300)
    mp = mat(name + "_pants", pants, 0.8, bump=0.0 if simple else 0.05, bump_scale=300)
    mh = mat(name + "_hair", hair, 0.5)
    c = {"root": root, "name": name}
    c["torso"] = box(name + "_torso", (1.0, 0.5, 1.0), ms, root, (0, 0, 1.5), bevel=bev)
    for side, sx in (("R", -1), ("L", 1)):
        c["leg" + side] = box(name + "_leg" + side, (0.49, 0.5, 1.0), mp, root, (0.25 * sx, 0, 1.0), (0, 0, -0.5), bevel=bev)
        c["arm" + side] = box(name + "_arm" + side, (0.48, 0.48, 1.0), ms, root, (0.75 * sx, 0, 1.98), (0, 0, -0.5), bevel=bev)
        c["hand" + side] = box(name + "_hand" + side, (0.46, 0.46, 0.26), sk, c["arm" + side], (0, 0, -0.89), bevel=bev)   # 袖の先と同一面にするとちらつくので少し出す
    neck = empty(name + "_neck", root, (0, 0, 2.0))
    c["neck"] = neck
    c["head"] = box(name + "_head", (0.64, 0.6, 0.6), sk, neck, (0, 0, 0.32), bevel=0 if simple else 0.16, seg=4)
    # face (front = -Y)
    c["eyes"] = []
    for sx in (-1, 1):
        e = sphere(name + "_eye", 0.045, BLACK, neck, (0.11 * sx, -0.3, 0.38), (1, 0.35, 1.35), seg=12)
        c["eyes"].append(e)
        if not simple:
            sphere(name + "_hl", 0.014, mat("white", (1, 1, 1)), neck, (0.11 * sx + 0.014, -0.318, 0.405), seg=8)
    c["brows"] = []
    if not simple:
        for sx in (-1, 1):
            b = box(name + "_brow", (0.11, 0.02, 0.022), BLACK, neck, (0.11 * sx, -0.305, 0.48), bevel=0)
            c["brows"].append(b)
    mouth_y = -0.305
    c["m_smile"] = arc(name + "_smile", BLACK, neck, (0, mouth_y, 0.22))
    c["m_frown"] = arc(name + "_frown", BLACK, neck, (0, mouth_y, 0.2), depth=-0.045)
    c["m_flat"] = box(name + "_flat", (0.12, 0.02, 0.022), BLACK, neck, (0, mouth_y, 0.23), bevel=0)
    c["m_open"] = sphere(name + "_open", 0.06, BLACK, neck, (0, -0.29, 0.22), (1, 0.4, 1.2), seg=12)
    for k in ("m_frown", "m_flat", "m_open"):
        c[k].scale = TINY
    c["mouth"] = "smile"
    # hair
    H = lambda n, d, l, bv=0.05: box(name + "_" + n, d, mh, neck, l, bevel=0 if simple else bv)
    if style == "boy":
        H("hairTop", (0.72, 0.68, 0.2), (0, 0.01, 0.63)); H("hairBack", (0.7, 0.16, 0.42), (0, 0.27, 0.45))
        H("fringe", (0.6, 0.1, 0.12), (0.04, -0.3, 0.57), 0.04)
    elif style == "bob":
        H("hairTop", (0.74, 0.7, 0.22), (0, 0.01, 0.63), 0.07); H("hairBack", (0.76, 0.2, 0.62), (0, 0.3, 0.36), 0.07)
        for sx in (-1, 1):
            H("side", (0.12, 0.5, 0.55), (0.37 * sx, -0.02, 0.36))
        H("fringe", (0.66, 0.1, 0.16), (0, -0.31, 0.56), 0.04)
    elif style == "pony":
        H("hairTop", (0.74, 0.7, 0.2), (0, 0.01, 0.63), 0.07); H("hairBack", (0.7, 0.18, 0.4), (0, 0.29, 0.45))
        H("tail", (0.22, 0.22, 0.6), (0, 0.42, 0.25), 0.08); H("fringe", (0.62, 0.1, 0.12), (0, -0.31, 0.57), 0.04)
    elif style == "spiky":
        H("hairTop", (0.72, 0.68, 0.18), (0, 0.01, 0.63))
        for i, (x, z) in enumerate([(-0.22, 0.75), (0, 0.8), (0.22, 0.75)]):
            s = H(f"spike{i}", (0.18, 0.4, 0.22), (x, 0.0, z)); s.rotation_euler = (0, R(20 * (i - 1)), 0)
        H("hairBack", (0.7, 0.16, 0.42), (0, 0.27, 0.45))
    elif style == "slick":
        H("hairTop", (0.7, 0.66, 0.14), (0, 0.03, 0.64), 0.06); H("hairBack", (0.68, 0.14, 0.32), (0, 0.27, 0.5))
    elif style == "cap":
        capm = mat(name + "_cap", hair, 0.6)
        box(name + "_cap", (0.72, 0.68, 0.2), capm, neck, (0, 0.01, 0.66), bevel=0.06)
        box(name + "_brim", (0.6, 0.3, 0.04), capm, neck, (0, -0.38, 0.58), bevel=0.02)
    elif style == "bun":
        H("hairTop", (0.72, 0.68, 0.2), (0, 0.02, 0.63), 0.07); H("hairBack", (0.7, 0.18, 0.45), (0, 0.29, 0.45))
        sphere(name + "_bun", 0.17, mh, neck, (0, 0.28, 0.78))
    # extras
    if "sunglasses" in extras:
        c["glasses"] = box(name + "_glasses", (0.6, 0.05, 0.12), mat("shades", (0.02, 0.02, 0.02), 0.05, metal=0.5),
                           neck, (0, -0.33, 0.38), bevel=0.02)
    if "apron" in extras:
        box(name + "_apron", (0.86, 0.05, 1.1), mat("apron", (0.95, 0.92, 0.85), 0.8), root, (0, -0.27, 1.32), bevel=0.02)
    if "tie" in extras:
        box(name + "_tie", (0.14, 0.04, 0.6), mat("tie", (0.75, 0.1, 0.12), 0.5), root, (0, -0.27, 1.62), bevel=0.01)
    if "cardigan" in extras:
        box(name + "_cardi", (1.04, 0.54, 0.8), mat(name + "_cardi", (0.98, 0.78, 0.25), 0.85, bump=0.08, bump_scale=200),
            root, (0, 0, 1.55), bevel=0.04)
        box(name + "_collar", (0.4, 0.04, 0.25), mat("white", (1, 1, 1)), root, (0, -0.27, 1.88), bevel=0.01)
    if "goldhood" in extras:
        box(name + "_hood", (0.9, 0.3, 0.3), mat(name + "_shirt", shirt), root, (0, 0.28, 1.95), bevel=0.06)
        chain = mat("gold", (1.0, 0.78, 0.2), 0.25, metal=1.0)
        cyl(name + "_chain", 0.18, 0.03, chain, root, (0, -0.24, 1.6)).rotation_euler.x = R(90)
    if "wristband" in extras:
        band = mat("band", (0.12, 0.13, 0.16), 0.3, metal=0.4)
        c["band"] = box(name + "_band", (0.52, 0.52, 0.14), band, c["armL"], (0, 0, -0.68), bevel=0.02)
        c["band_screen"] = box(name + "_bandscreen", (0.3, 0.02, 0.1), mat("bandscreen", (0.2, 0.9, 1.0), 0.2, emit=4.0),
                               c["band"], (0, -0.265, 0), bevel=0)
    c["base_mouth"] = "smile"
    return c

def mouth(c, frame, kind):
    """kind: smile / frown / flat / open"""
    for k in ("smile", "frown", "flat", "open"):
        o = c["m_" + k]
        if k == "open":
            key(o, "scale", frame, (1, 0.4, 1.2) if kind == k else TINY, 'CONSTANT')
        else:
            key(o, "scale", frame, (1, 1, 1) if kind == k else TINY, 'CONSTANT')

def brows(c, frame, kind):
    """kind: normal / angry / sad / up"""
    if not c["brows"]:
        return
    for b, sx in zip(c["brows"], (-1, 1)):
        z, rot = 0.48, 0.0
        if kind == "angry": rot, z = R(-18) * sx, 0.46
        if kind == "sad": rot, z = R(15) * sx, 0.47
        if kind == "up": z = 0.53
        key(b, "rotation_euler", frame, (0, rot, 0))
        key(b, "location", frame, (b.location.x, b.location.y, z))

def talk(c, t0, t1, base=None, rate=4, seed=0):
    """t0〜t1秒の間、口をパクパクさせる"""
    rnd = random.Random(seed)
    base = base or c.get("base_mouth", "smile")
    f, f1 = F(t0), F(t1)
    mouth(c, max(1, f - 1), base)
    open_ = True
    while f < f1:
        mouth(c, f, "open" if open_ else "flat")
        open_ = not open_
        f += rate + rnd.randint(0, 2)
    mouth(c, f1, base)

def blink(c, t0, t1, every=3.2, seed=1):
    rnd = random.Random(seed)
    t = t0 + rnd.uniform(0.3, 1.5)
    while t < t1:
        f = F(t)
        for e in c["eyes"]:
            key(e, "scale", f - 1, (1, 0.35, 1.35)); key(e, "scale", f + 1, (1, 0.35, 0.15)); key(e, "scale", f + 3, (1, 0.35, 1.35))
        t += every + rnd.uniform(-0.8, 0.8)

def pose(c, frame, **parts):
    """pose(c, f, armR=(x,y,z), neck=(x,y,z), ...) 角度は度"""
    for p, v in parts.items():
        key(c[p], "rotation_euler", frame, tuple(R(a) for a in v))

def place(c, frame, loc=None, rotz=None):
    if loc is not None:
        key(c["root"], "location", frame, loc)
    if rotz is not None:
        keyi(c["root"], "rotation_euler", 2, frame, R(rotz))

def walk(c, t0, t1, p0, p1, step=0.28, swing=30):
    """t0〜t1秒で p0→p1 へ歩く"""
    f0, f1 = F(t0), F(t1)
    place(c, f0, p0); place(c, f1, p1)
    n = max(1, int((f1 - f0) / (step * FPS)))
    for i in range(n + 1):
        f = f0 + int(i * (f1 - f0) / n)
        s = swing if i % 2 == 0 else -swing
        if i == n: s = 0
        pose(c, f, legR=(s, 0, 0), legL=(-s, 0, 0), armR=(-s * 0.7, 0, 0), armL=(s * 0.7, 0, 0))
    for fc in c["root"].animation_data.action.fcurves:
        if fc.data_path == "location":
            for kp in fc.keyframe_points:
                if f0 <= kp.co.x <= f1:
                    kp.interpolation = 'LINEAR'

def sit(c, frame, seat_z=0.55):
    """椅子に座る（足を前に出す）"""
    pose(c, frame, legR=(-90, 0, 0), legL=(-90, 0, 0))
    loc = c["root"].location.copy()
    key(c["root"], "location", frame, (loc.x, loc.y, seat_z - 0.45 + 0.0))

# ====================================================================== props
def notebook(name, parent, loc=(0, 0, 0), page_img="note_blank.png", size=(0.7, 0.95)):
    """開いたノート（+Zが表）。親に付けて持たせる"""
    root = empty(name, parent, loc)
    box(name + "_cover", (size[0] + 0.04, size[1] + 0.04, 0.03), mat("note_cover", (0.95, 0.75, 0.2), 0.7), root, (0, 0, -0.02), bevel=0.01)
    pg = plane(name + "_page", size[0], size[1], mat("page_" + page_img, (1, 1, 1), 0.8, image=page_img), root, (0, 0, 0.001))
    return root, pg

def light(kind, name, loc, energy, color=(1, 1, 1), rot=(0, 0, 0), size=1.0, angle=3):
    d = bpy.data.lights.new(name, kind)
    d.energy = energy; d.color = color
    if kind == 'AREA':
        d.size = size
    if kind == 'SUN':
        d.angle = R(angle)
    if kind in ('POINT', 'SPOT'):
        d.shadow_soft_size = size
    o = bpy.data.objects.new(name, d)
    coll().objects.link(o)
    o.location = loc; o.rotation_euler = tuple(R(a) for a in rot)
    return o

def world(color, strength=1.0):
    w = bpy.data.worlds.new("world")
    bpy.context.scene.world = w
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (*color, 1)
    bg.inputs["Strength"].default_value = strength

def camera(p0, t0, p1=None, t1=None, f0=1, f1=None, lens=40, fstop=2.8, shake=0.0):
    tgt = empty("camTarget", None, t0)
    cd = bpy.data.cameras.new("cam")
    cd.lens = lens
    cd.dof.use_dof = fstop is not None
    if fstop:
        cd.dof.focus_object = tgt; cd.dof.aperture_fstop = fstop
    cam = bpy.data.objects.new("cam", cd)
    coll().objects.link(cam)
    bpy.context.scene.camera = cam
    tc = cam.constraints.new('TRACK_TO'); tc.target = tgt; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
    key(cam, "location", f0, p0); key(tgt, "location", f0, t0)
    if p1 is not None and f1:
        key(cam, "location", f1, p1); key(tgt, "location", f1, t1 if t1 is not None else t0)
    if shake:
        for fc in cam.animation_data.action.fcurves:
            mod = fc.modifiers.new('NOISE'); mod.scale = 30; mod.strength = shake; mod.phase = random.uniform(0, 50)
    return cam, tgt

def ease_all(obj, kind='BEZIER'):
    if obj.animation_data and obj.animation_data.action:
        for fc in obj.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                if kp.interpolation != 'CONSTANT':
                    kp.interpolation = kind

# ====================================================================== locations
def loc_street(seed=4):
    rnd = random.Random(seed)
    world((0.55, 0.72, 0.95), 0.45)
    light('SUN', "sun", (0, 0, 10), 2.4, (1.0, 0.96, 0.9), rot=(50, 10, -30), angle=3)
    box("road", (12, 80, 0.1), mat("road", (0.33, 0.31, 0.3), 0.9, bump=0.2, bump_scale=60), None, (0, 10, -0.05), bevel=0)
    for x in (-5.5, 5.5):
        box("walk", (3, 80, 0.16), mat("walk", (0.68, 0.64, 0.58), 0.85, bump=0.15, bump_scale=30), None, (x, 10, 0.0), bevel=0.02)
    for i in range(-12, 40, 2):
        box("tile", (12, 0.04, 0.012), mat("tileline", (0.25, 0.24, 0.24), 0.9), None, (0, i, 0.006), bevel=0)
    walls = [(0.92, 0.85, 0.72), (0.78, 0.55, 0.42), (0.9, 0.9, 0.86), (0.6, 0.7, 0.75), (0.85, 0.72, 0.55), (0.7, 0.62, 0.7)]
    awn = [(0.85, 0.2, 0.2), (0.2, 0.55, 0.3), (0.95, 0.7, 0.15), (0.2, 0.4, 0.75), (0.9, 0.45, 0.6)]
    signs = ["sign_pan.png", "sign_hon.png", "sign_kissa.png"]
    y = -6
    k = 0
    while y < 40:
        w = rnd.uniform(4.5, 6.5)
        for side in (-1, 1):
            h = rnd.uniform(5, 8)
            x = side * 9.5
            box("bld", (5, w - 0.2, h), mat("wall%d" % (k % 6), walls[k % 6], 0.85, bump=0.15, bump_scale=8), None, (x, y + w / 2, h / 2), bevel=0.05)
            # awning
            am = mat("awn%d" % (k % 5), awn[k % 5], 0.7)
            a = box("awn", (1.4, w - 0.6, 0.12), am, None, (x - side * 3.0, y + w / 2, 3.0), bevel=0.02)
            a.rotation_euler.y = R(-18) * side
            # windows / shop glass
            box("shopglass", (0.05, w - 1.4, 1.8), mat("shopglass", (0.15, 0.2, 0.25), 0.05, metal=0.6), None, (x - side * 2.52, y + w / 2, 1.4), bevel=0)
            for wz in (4.5, 6.2):
                if wz < h - 0.6:
                    box("win", (0.06, 1.0, 1.0), mat("win", (0.2, 0.26, 0.35), 0.1, metal=0.5), None, (x - side * 2.52, y + w / 2, wz), bevel=0)
            if k % 2 == 0:
                plane("sign", 1.8, 0.45, mat(signs[k % 3], (1, 1, 1), 0.6, image=signs[k % 3]), None,
                      (x - side * 2.53, y + w / 2, 3.6), rot=(R(90), 0, R(-90) * side))
            k += 1
        y += w
    for y in range(-4, 40, 7):
        for side in (-1, 1):
            cyl("lamp", 0.06, 3.6, mat("lamppost", (0.15, 0.15, 0.17), 0.4, metal=0.8), None, (side * 4.3, y, 0))
            sphere("lampbulb", 0.2, mat("lampbulb", (1, 0.95, 0.8), 0.3, emit=1.5), None, (side * 4.3, y, 3.75))

def yaoya(loc=(-3.6, 4.0, 0)):
    """八百屋の台"""
    x, y, z = loc
    wood = mat("wood", (0.55, 0.36, 0.2), 0.7, bump=0.2, bump_scale=15)
    box("stall", (1.6, 3.2, 0.9), wood, None, (x, y, 0.45), bevel=0.03)
    fruit = [(0.85, 0.08, 0.06), (1.0, 0.55, 0.05), (0.4, 0.7, 0.2), (0.95, 0.85, 0.2), (0.5, 0.15, 0.5)]
    for i in range(4):
        cy = y - 1.2 + i * 0.8
        box("crate", (1.3, 0.7, 0.25), wood, None, (x, cy, 1.02), bevel=0.02)
        fm = mat("fruit%d" % i, fruit[i], 0.35)
        for j in range(7):
            sphere("fr", 0.11, fm, None, (x - 0.45 + (j % 4) * 0.3 + (0.15 if j > 3 else 0), cy - 0.15 + (0.3 if j > 3 else 0), 1.2), seg=12)
    plane("yaoya_sign", 1.6, 0.4, mat("sign_yaoya.png", (1, 1, 1), 0.6, image="sign_yaoya.png"), None, (x - 0.5, y, 3.2),
          rot=(R(90), 0, R(90)))
    for dy in (-1.5, 1.5):
        cyl("pole", 0.04, 2.4, wood, None, (x + 0.6, y + dy, 0))

def gold_car(loc, rotz=0):
    root = empty("car", None, loc)
    root.rotation_euler.z = R(rotz)
    gold = mat("gold_car", (1.0, 0.76, 0.2), 0.2, metal=1.0)
    box("carbody", (2.0, 4.4, 0.8), gold, root, (0, 0, 0.75), bevel=0.2, seg=3)
    box("carcab", (1.8, 2.2, 0.7), mat("cabglass", (0.1, 0.12, 0.15), 0.05, metal=0.6), root, (0, 0.3, 1.45), bevel=0.15, seg=3)
    for x in (-0.95, 0.95):
        for y in (-1.4, 1.4):
            w = cyl("wheel", 0.38, 0.3, mat("tire", (0.03, 0.03, 0.03), 0.8), root, (x - 0.15 * (1 if x < 0 else -1), y, 0.38))
            w.rotation_euler.y = R(90)
    return root

def loc_home():
    """家：食卓（原点付近）、机（x=5）、玄関（x=-5）"""
    world((0.25, 0.22, 0.2), 0.4)
    floor = mat("floor", (0.55, 0.38, 0.24), 0.5, bump=0.1, bump_scale=6)
    box("floor", (20, 14, 0.1), floor, None, (0, 2, -0.05), bevel=0)
    wallm = mat("homewall", (0.9, 0.86, 0.78), 0.9, bump=0.05, bump_scale=20)
    box("wallback", (20, 0.2, 5), wallm, None, (0, 5.5, 2.5), bevel=0)
    box("wallL", (0.2, 14, 5), wallm, None, (-9, 2, 2.5), bevel=0)
    box("wallR", (0.2, 14, 5), wallm, None, (9, 2, 2.5), bevel=0)
    # window with evening sky
    box("winframe", (2.6, 0.12, 1.8), mat("frame", (0.95, 0.95, 0.95), 0.5), None, (0, 5.4, 2.6), bevel=0.02)
    box("winsky", (2.3, 0.13, 1.5), mat("eveningsky", (1.0, 0.55, 0.3), 0.5, emit=2.5), None, (0, 5.4, 2.6), bevel=0)
    # dining table + chairs
    tw = mat("tablewood", (0.62, 0.42, 0.25), 0.45, bump=0.1, bump_scale=8)
    box("tabletop", (2.4, 1.4, 0.1), tw, None, (0, 1.5, 1.05), bevel=0.02)
    for x in (-1.0, 1.0):
        for y in (0.95, 2.05):
            box("tleg", (0.1, 0.1, 1.0), tw, None, (x, y, 0.5), bevel=0)
    for y, rz in ((0.2, 0), (2.8, 180)):
        ch = empty("chair", None, (0, y, 0)); ch.rotation_euler.z = R(rz)
        box("seat", (0.9, 0.8, 0.1), tw, ch, (0, 0, 0.6), bevel=0.02)
        box("back", (0.9, 0.1, 1.0), tw, ch, (0, -0.38, 1.1), bevel=0.02)
        for x in (-0.38, 0.38):
            for yy in (-0.33, 0.33):
                box("cleg", (0.08, 0.08, 0.6), tw, ch, (x, yy, 0.3), bevel=0)
    bowl = mat("bowl", (0.95, 0.95, 0.92), 0.2)
    for y in (1.0, 2.0):
        cyl("bowl", 0.18, 0.12, bowl, None, (0.3, y, 1.1), r2=0.22)
        sphere("rice", 0.17, mat("rice", (1, 1, 0.97), 0.6), None, (0.3, y, 1.22), (1, 1, 0.5), seg=12)
        cyl("soup", 0.16, 0.1, mat("soupbowl", (0.5, 0.15, 0.1), 0.3), None, (-0.3, y, 1.1), r2=0.2)
    light('AREA', "winlight", (0, 4.8, 2.6), 300, (1.0, 0.65, 0.4), rot=(-90, 0, 0), size=2.5)
    light('POINT', "ceiling", (0, 1.5, 4.5), 250, (1.0, 0.85, 0.65), size=0.5)
    # desk area (x = 6)
    box("desk", (2.2, 1.0, 0.08), tw, None, (6, 4.6, 1.2), bevel=0.02)
    for x in (5.0, 7.0):
        box("dleg", (0.08, 0.9, 1.2), tw, None, (x, 4.6, 0.6), bevel=0)
    cyl("lampbase", 0.15, 0.05, mat("lampm", (0.2, 0.2, 0.22), 0.4, metal=0.6), None, (6.8, 4.8, 1.24))
    cyl("lamparm", 0.03, 0.6, mat("lampm", (0.2, 0.2, 0.22)), None, (6.8, 4.8, 1.24))
    cyl("lampshade", 0.05, 0.25, mat("lampshade", (1, 0.9, 0.6), 0.5, emit=3), None, (6.7, 4.7, 1.8), r2=0.2).rotation_euler.x = R(160)
    for i in range(3):
        box("book", (0.5, 0.7, 0.1), mat("book%d" % i, [(0.6, 0.2, 0.2), (0.2, 0.3, 0.6), (0.3, 0.5, 0.3)][i], 0.6), None, (5.4, 4.7, 1.29 + 0.1 * i), bevel=0.01)
    # entrance (x = -6)
    box("door", (1.4, 0.15, 2.8), mat("door", (0.45, 0.3, 0.2), 0.5), None, (-6, 5.4, 1.4), bevel=0.03)
    sphere("knob", 0.06, mat("gold", (1.0, 0.78, 0.2), 0.25, metal=1.0), None, (-5.5, 5.3, 1.3))
    box("genkan", (3, 2, 0.05), mat("genkan", (0.4, 0.4, 0.42), 0.8), None, (-6, 4.4, 0.0), bevel=0)
    box("shoebox", (1.2, 0.5, 1.0), tw, None, (-7.8, 4.9, 0.5), bevel=0.02)

def loc_hall(seed=9):
    """集会場：舞台は y=10、客席は y=0〜7（客は+Y=舞台の方を向く）"""
    world((0.18, 0.16, 0.15), 0.6)
    floor = mat("hallfloor", (0.5, 0.33, 0.2), 0.4, bump=0.1, bump_scale=6)
    box("floor", (30, 40, 0.1), floor, None, (0, 5, -0.05), bevel=0)
    wallm = mat("hallwall", (0.75, 0.68, 0.58), 0.9, bump=0.05, bump_scale=10)
    box("wallB", (30, 0.3, 12), wallm, None, (0, 15, 6), bevel=0)
    for x in (-13, 13):
        box("wallS", (0.3, 40, 12), wallm, None, (x, 5, 6), bevel=0)
    box("stage", (16, 5, 1.2), mat("stage", (0.45, 0.28, 0.16), 0.4, bump=0.1, bump_scale=6), None, (0, 12.0, 0.6), bevel=0.03)
    box("curtain", (16, 0.3, 9), mat("curtain", (0.55, 0.06, 0.1), 0.8, bump=0.3, bump_scale=3), None, (0, 14.7, 5.5), bevel=0)
    plane("banner", 9, 1.1, mat("banner_hall.png", (1, 1, 1), 0.6, image="banner_hall.png"), None, (0, 14.5, 8.2), rot=(R(90), 0, 0))
    box("podium", (1.4, 0.9, 1.3), mat("podium", (0.3, 0.18, 0.1), 0.4), None, (0, 11.2, 1.85), bevel=0.04)
    light('SPOT', "stagespot", (0, 6, 9), 2500, (1, 0.95, 0.85), rot=(35, 0, 0), size=0.6)
    light('AREA', "hallfill", (0, 2, 9), 900, (1, 0.9, 0.8), rot=(0, 0, 0), size=12)
    light('AREA', "backfill", (0, -6, 6), 500, (0.8, 0.85, 1.0), rot=(-70, 0, 0), size=10)

def loc_office():
    world((0.02, 0.02, 0.04), 0.3)
    box("floor", (14, 14, 0.1), mat("officefloor", (0.18, 0.1, 0.08), 0.3), None, (0, 2, -0.05), bevel=0)
    box("wall", (14, 0.2, 6), mat("officewall", (0.12, 0.1, 0.12), 0.8), None, (0, 4.5, 3), bevel=0)
    shelfm = mat("shelf", (0.25, 0.15, 0.08), 0.5)
    jars = []
    for row, z in enumerate((0.8, 1.9, 3.0, 4.1)):
        box("shelfboard", (8, 0.8, 0.08), shelfm, None, (0, 4.0, z), bevel=0.01)
        for i in range(9):
            x = -3.6 + i * 0.9
            hue = [(0.4, 0.8, 1.0), (1.0, 0.7, 0.3), (0.7, 0.5, 1.0), (0.5, 1.0, 0.6)][(i + row) % 4]
            j = empty("jar", None, (x, 3.9, z + 0.04))
            cyl("jarglass", 0.24, 0.62, glass("jarglass"), j, (0, 0, 0), seg=24)
            cyl("jarlid", 0.26, 0.08, mat("jarlid", (0.6, 0.45, 0.2), 0.3, metal=0.8), j, (0, 0, 0.62))
            sphere("voice", 0.14, mat("voice%d" % ((i + row) % 4), hue, 0.3, emit=6.0), j, (0, 0, 0.3), seg=14)
            jars.append(j)
    for x in (-4.1, 4.1):
        box("shelfside", (0.1, 0.8, 4.4), shelfm, None, (x, 4.0, 2.2), bevel=0)
    box("officedesk", (3, 1.4, 0.12), mat("deskdark", (0.2, 0.1, 0.06), 0.3), None, (0, 0.5, 1.1), bevel=0.03)
    light('AREA', "rim", (3, 1, 4), 200, (0.6, 0.7, 1.0), rot=(-40, 30, 0), size=3)
    light('POINT', "jarglow", (0, 3.0, 2.4), 150, (0.6, 0.8, 1.0), size=2)
    return jars

# ====================================================================== mob
MOB_SHIRTS = [(0.55, 0.5, 0.45), (0.4, 0.45, 0.5), (0.5, 0.42, 0.38), (0.35, 0.4, 0.35), (0.55, 0.45, 0.5),
              (0.45, 0.4, 0.55), (0.6, 0.55, 0.45), (0.3, 0.33, 0.4)]
MOB_HAIR = [(0.05, 0.04, 0.03), (0.3, 0.2, 0.1), (0.5, 0.5, 0.5), (0.15, 0.1, 0.05), (0.6, 0.45, 0.25)]
STYLES = ["boy", "bob", "slick", "cap", "bun", "pony"]

def mob(name, loc, rotz=0, seed=0, simple=True, band=False):
    rnd = random.Random(seed)
    return character(name, shirt=rnd.choice(MOB_SHIRTS), pants=(rnd.uniform(0.1, 0.3),) * 3,
                     hair=rnd.choice(MOB_HAIR), style=rnd.choice(STYLES), skin=rnd.choice(["light", "light", "mid", "tan"]),
                     extras=("wristband",) if band else (), loc=loc, rotz=rotz, simple=simple)

# ====================================================================== cast
def koto(loc=(0, 0, 0), rotz=0):
    return character("koto", shirt=(0.95, 0.95, 0.95), pants=(0.12, 0.15, 0.3), hair=(0.03, 0.03, 0.04), style="bob",
                     extras=("cardigan", "wristband"), loc=loc, rotz=rotz)

def mother(loc=(0, 0, 0), rotz=0):
    return character("mother", shirt=(0.62, 0.42, 0.48), pants=(0.3, 0.25, 0.25), hair=(0.25, 0.15, 0.08), style="bun",
                     extras=("apron", "wristband"), loc=loc, rotz=rotz)

def leo(loc=(0, 0, 0), rotz=0):
    return character("leo", shirt=(1.0, 0.75, 0.15), pants=(0.95, 0.95, 0.95), hair=(0.95, 0.5, 0.1), style="spiky",
                     extras=("goldhood", "sunglasses", "wristband"), loc=loc, rotz=rotz)

def crony(loc=(0, 0, 0), rotz=0):
    return character("crony", shirt=(0.45, 0.35, 0.6), pants=(0.15, 0.15, 0.2), hair=(0.15, 0.15, 0.17), style="cap",
                     extras=("wristband",), loc=loc, rotz=rotz)

def mayor(loc=(0, 0, 0), rotz=0):
    return character("mayor", shirt=(0.93, 0.93, 0.9), pants=(0.9, 0.9, 0.88), hair=(0.25, 0.25, 0.27), style="slick",
                     skin="mid", extras=("tie", "wristband"), loc=loc, rotz=rotz)

def grocer(loc=(0, 0, 0), rotz=0):
    return character("grocer", shirt=(0.3, 0.55, 0.3), pants=(0.25, 0.22, 0.2), hair=(0.9, 0.9, 0.9), style="cap",
                     skin="tan", extras=("apron", "wristband"), loc=loc, rotz=rotz)
