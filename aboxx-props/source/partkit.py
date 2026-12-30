# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""新しい部屋 4 種（本体の計画）の家具で共通に使う形と、絵を直に描く面。propkit の上に載せる。単位 m、正面は Blender の -Y、上は +Z"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *
from mathutils import Vector

ARGS = sys.argv[sys.argv.index("--") + 1:]
OUTDIR = ARGS[0]
bpy.context.scene.render.threads_mode, bpy.context.scene.render.threads = "FIXED", 4  # ほかの検査の邪魔をしない


def lin(h):
    """16 進の色 → リニア"""
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c)


class Wood:
    """1 種類の木を、木目の向き（x・y・z）ごとに。light・dark は 16 進"""
    def __init__(self, light, dark, finish="satin", seed=3.0):
        self.m = {a: pm.mat_wood("wood_%s_%s" % (light, a), finish=finish, grain_axis=a.upper(), color_override=(lin(light), lin(dark)), seed=seed + i * 5) for i, a in enumerate("xyz")}

    def __getitem__(self, a):
        return self.m[a]


def bx(size, pos, mat, bevel=0.004, seg=1, rot=(0, 0, 0), name="b"):
    return cl.make_beveled_box(name, size, pos, bevel=bevel, segments=seg, rotation=tuple(math.radians(v) for v in rot), mat=mat)


def loft(path, sizes, mat, chamfer=0.22, up=(0, 1, 0), name="loft", smooth=40.0):
    """角を落とした四角い断面（幅, 奥行き）を、道に沿って通す。脚・ひじ掛け・背の枠など。sizes は 1 つか、道の点ごと"""
    P = [Vector(p) for p in path]
    if not isinstance(sizes, list):
        sizes = [sizes] * len(P)
    bm = bmesh.new()
    rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = Vector(up)
        a = u.cross(t)
        a = a.normalized() if a.length > 1e-4 else Vector((1, 0, 0))
        b = t.cross(a).normalized()
        w, d = sizes[i][0] / 2, sizes[i][1] / 2
        c = min(w, d) * chamfer * 2
        rings.append([bm.verts.new(p + a * x + b * y) for x, y in ((w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c), (-w + c, -d), (w - c, -d))])
    for r0, r1 in zip(rings, rings[1:]):
        for k in range(8):
            bm.faces.new((r0[k], r0[(k + 1) % 8], r1[(k + 1) % 8], r1[k]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    return cl.new_mesh_object(name, bm, mat=mat, auto_smooth_deg=smooth)


def extrude(pts, y0, y1, mat, name="cut", smooth=30.0):
    """正面（x, z）の輪郭を、奥行きに押し出す。くり抜いた幕板・飾りなど（輪郭は反時計回り）"""
    bm = bmesh.new()
    a = [bm.verts.new((x, y0, z)) for x, z in pts]
    b = [bm.verts.new((x, y1, z)) for x, z in pts]
    fs = [bm.faces.new(a), bm.faces.new(b[::-1])]
    n = len(pts)
    for i in range(n):
        bm.faces.new((a[(i + 1) % n], a[i], b[i], b[(i + 1) % n]))
    bm.normal_update()  # 向きが無いと、へこんだ輪郭を埋めてしまう
    bmesh.ops.triangulate(bm, faces=fs)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return cl.new_mesh_object(name, bm, mat=mat, auto_smooth_deg=smooth, weighted_normal=False)


def soft(ob, width, seg=3, angle=35):
    """角をふっくら丸める（張りぐるみの椅子など）"""
    bpy.context.view_layer.objects.active = ob
    b = ob.modifiers.new("soft", "BEVEL")
    b.width, b.segments, b.limit_method, b.angle_limit = width, seg, "ANGLE", math.radians(angle)
    ob.modifiers.move(len(ob.modifiers) - 1, 0)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.object.modifier_apply(modifier=b.name)
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def put(ob, pos=(0, 0, 0), rz=0.0, rx=0.0, ry=0.0):
    """作った物を、回してから置く（度）"""
    r = lambda a, ax: Matrix.Rotation(math.radians(a), 4, ax)
    ob.data.transform(Matrix.Translation(pos) @ r(rz, "Z") @ r(rx, "X") @ r(ry, "Y"))
    return ob


def paper_glow(name, z0, z1, color, strength, stops=((0.0, 0.55), (0.45, 1.0), (1.0, 0.5)), base=None):
    """灯りの紙・布。光を発光の画像に焼く（TOP の点灯⇄消灯がこの画像に色を掛ける）"""
    mat = base or pm.mat_paper(name, color=color, seed=4.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = z0, z1
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    while len(e) < len(stops):
        e.new(0.5)
    for k, (p, v) in zip(e, stops):
        k.position, k.color = p, (v, v * 0.90, v * 0.74, 1)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    src = bsdf.inputs["Base Color"].links[0].from_socket
    mix = pm._mix_color(nt, 0.5, ramp.outputs[0], src, "MULTIPLY")
    gain = pm._mix_color(nt, 1.0, mix, (strength,) * 3 + (1,), "MULTIPLY")
    nt.links.new(gain, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat


def out(name):
    return os.path.join(OUTDIR, name + ".glb")


def done(objs, name, color_px=1024, unwrap=None):
    finish(objs, name, out(name), unwrap, color_px, keep_xy=True)


# ---- 絵を直に描く面（敷物・壁の絵）。色は sRGB 0..1、縦の 0 行目が上 ----

def noise(h, w, cells, seed=0, octaves=4, gain=0.5):
    """なめらかな雑音 0..1"""
    r = np.random.default_rng(seed)
    out_, amp, tot = np.zeros((h, w), np.float32), 1.0, 0.0
    cy, cx = cells if isinstance(cells, tuple) else (cells, max(1, int(cells * w / h)))
    for _ in range(octaves):
        g = r.random((cy + 2, cx + 2)).astype(np.float32)
        y, x = np.linspace(0, cy, h, endpoint=False), np.linspace(0, cx, w, endpoint=False)
        yi, xi = y.astype(int), x.astype(int)
        fy, fx = (y - yi)[:, None], (x - xi)[None, :]
        fy, fx = fy * fy * (3 - 2 * fy), fx * fx * (3 - 2 * fx)
        a, b = g[yi][:, xi], g[yi][:, xi + 1]
        c, d = g[yi + 1][:, xi], g[yi + 1][:, xi + 1]
        out_ += amp * ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy)
        tot += amp
        amp *= gain
        cy, cx = cy * 2, cx * 2
    return out_ / tot


def rgb(h):
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)


def mix(a, b, t):
    t = np.clip(t, 0, 1)
    return a + (b - a) * (t[..., None] if getattr(t, "ndim", 0) == 2 else t)


def step(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def calm(col, k, tone=None):
    """柄の明暗差を k 倍に落とす（敷物が、机・椅子・札より目立たないように）。tone = 寄せる色（無ければ全体の平均）"""
    m = rgb(tone) if tone else col.reshape(-1, 3).mean(0)
    return m + (col - m) * k


def painted(ob, name, color, height=None, rough=0.9, metal=0.0, depth=2.0, data_div=2, emit=None):
    """描いた絵を材質にして GLB へ。height = 凹凸（0..1）、depth = その強さ。UV は呼ぶ側で作っておく"""
    H, W = color.shape[:2]

    def img(key, a, space):
        im = bpy.data.images.new(key, a.shape[1], a.shape[0], alpha=False)
        im.colorspace_settings.name = space
        q = np.ones((*a.shape[:2], 4), np.float32)
        q[..., :3] = np.clip(a, 0, 1)
        im.pixels.foreach_set(q[::-1].ravel())
        im.pack()
        return im

    def half(a):
        k = data_div
        return a[:H // k * k, :W // k * k].reshape(H // k, k, W // k, k, -1).mean((1, 3))
    hh = half((height if height is not None else np.zeros((H, W), np.float32))[..., None])[..., 0]
    gx, gy = np.gradient(hh, axis=1) * depth, np.gradient(hh, axis=0) * depth
    n = np.dstack([-gx, gy, np.ones_like(hh)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    full = lambda v: half((v if isinstance(v, np.ndarray) else np.full((H, W), v, np.float32))[..., None])[..., 0]
    orm = np.dstack([np.ones_like(hh), full(rough), full(metal)])
    ims = [img("albedo", color, "sRGB"), img("normal", n * 0.5 + 0.5, "Non-Color"), img("ao-roughness-metallic", orm, "Non-Color")]
    mat, nt, bsdf, _ = pm._init_mat(name)

    def tex(im):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        return t
    nt.links.new(tex(ims[0]).outputs["Color"], bsdf.inputs["Base Color"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(ims[1]).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(ims[2]).outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    if emit is not None:
        nt.links.new(tex(img("emission", emit, "sRGB")).outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    ob.name = name
    print("TRIS", cl.count_triangles([ob]), "SIZE_M", [round(v, 3) for v in ob.dimensions])
    bpy.ops.export_scene.gltf(filepath=out(name), export_format="GLB", use_selection=True, export_apply=True, export_tangents=False, export_animations=False, export_extras=False)
    print("GLB", name, os.path.getsize(out(name)))


def join(objs):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    return bpy.context.view_layer.objects.active


def rug_mesh(hw, hd, t=0.014, rnd=0):
    """敷物。上の面は 4 つに分け、絵の 4 分の 1 を鏡写しにする（u・v は中心 0 → 縁 1）。rnd = 円にするときの角の数"""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("UVMap")
    if rnd:
        ring = [(hw * math.cos(2 * math.pi * i / rnd), hd * math.sin(2 * math.pi * i / rnd)) for i in range(rnd)]
    else:
        ring = [(hw, -hd), (hw, 0), (hw, hd), (0, hd), (-hw, hd), (-hw, 0), (-hw, -hd), (0, -hd)]
    e = 0.006
    top = [bm.verts.new((x * (1 - e / hw), y * (1 - e / hd), t)) for x, y in ring]
    mid = [bm.verts.new((x, y, t * 0.6)) for x, y in ring]
    low = [bm.verts.new((x, y, 0)) for x, y in ring]
    c = bm.verts.new((0, 0, t))
    n = len(ring)
    for i in range(n):
        j = (i + 1) % n
        for f in ((c, top[i], top[j]), (top[i], mid[i], mid[j], top[j]), (mid[i], low[i], low[j], mid[j])):
            fc = bm.faces.new(f)
            for lp in fc.loops:
                x, y = lp.vert.co.x, lp.vert.co.y
                lp[uv].uv = (min(abs(x) / hw, 0.997), min(abs(y) / hd, 0.997))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return cl.new_mesh_object("rug", bm, auto_smooth_deg=30.0, weighted_normal=False)


def rug_grid(px, hw, hd):
    """敷物の 4 分の 1 の絵の、各点の位置（中心からの m）。上の行が縁（v = 1）"""
    y, x = np.mgrid[0:px, 0:px].astype(np.float32)
    return (x + 0.5) / px * hw, (px - y - 0.5) / px * hd


def planar_uv(ob, x0, x1, z0, z1):
    """正面からの投影で UV を付ける（壁の絵。枠も掛け軸も、同じ 1 枚の絵を見る）"""
    me = ob.data
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    uv = me.uv_layers.new(name="UVMap")
    for p in me.polygons:
        for li, vi in zip(p.loop_indices, p.vertices):
            # 枠の横の面は、奥行きの分だけ内側の色を見る（面積 0 の UV は接線が壊れ、縁に白い点が出る）
            c, d = me.vertices[vi].co, 0.004 + 0.15 * abs(me.vertices[vi].co.y)
            sx, sz = (n * d if abs(n) > 0.3 else 0.0 for n in (p.normal.x, p.normal.z))
            uv.data[li].uv = ((c.x - sx - x0) / (x1 - x0), (c.z - sz - z0) / (z1 - z0))


def run(parts):
    """引数: <出力フォルダ> <部品の名前,...>（省略で全部）"""
    for n in (ARGS[1].split(",") if len(ARGS) > 1 else parts):
        cl.clear_scene()
        for m in list(bpy.data.materials) + list(bpy.data.images):
            (bpy.data.materials if isinstance(m, bpy.types.Material) else bpy.data.images).remove(m)
        t = time.time()
        print("== ", n)
        parts[n]()
        print("TOTAL %s %.1fs" % (n, time.time() - t))
