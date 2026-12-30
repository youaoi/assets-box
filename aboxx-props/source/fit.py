# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""部屋ごとの扉・扉の枠・額の縁・全身鏡（TOP の部屋。計画は 本体の計画）。1 部屋分を 1 つの GLB・1 枚の絵にまとめる（描く回数と画像を増やさない）。
使い方: blender -b --factory-startup -P fit.py -- <出力フォルダ> [部屋[:焼くときの色の画像の辺],...]（環境変数 CC0_PROPS_SRC。propkit.py の説明）
部品の名前と原点（TopRoom が名前で取り出す）:
  Leaf   扉板。原点は蝶番の軸（床の高さ）。x 0..0.98 が蝶番→取っ手の縁、正面 -Y が部屋の側
  Casing 扉の枠。原点は Leaf と同じ
  Handle 取っ手の位置の印（形は Leaf に入っている）
  Frame  額の縁。原点は白い板の中心・壁の面。白い板とロゴはコードのまま
  Mirror 全身鏡。原点は床
  Shine  鏡の面の形（押したときの光の筋を重ねる所。UV は面の外形で 0..1）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *
import door

AWAY = 4.0
ORDER = ["Leaf", "Casing", "Frame", "Mirror"]
LW, LH = 0.98, 2.10                  # 扉板
CX0, CX1, CH = -0.17, 1.15, 2.38     # 扉の枠の外形（扉の動く範囲 0..0.98 の外側に立てる）
FY, WALL = -0.07, 0.07               # 枠の表と、壁の面
RX = (math.radians(90), 0, 0)        # 旋盤の形を手前（-Y）へ向ける


# ---- 材質 ----

def flat(name, h, rough=0.6, metal=0.0):
    mat, _, bsdf, _ = pm._init_mat(name)
    bsdf.inputs["Base Color"].default_value = (*lin(h), 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return mat


def pane(name, lo, hi, z0, z1, x=0.0, streak=0.0, rough=0.14, bar=(0.40, 0.58)):
    """鏡・窓ガラス（どちらも不透明の絵）。下から上への濃淡と、斜めの光の帯。x = 焼くときにずらした分"""
    mat, nt, bsdf, _ = pm._init_mat(name)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def m(op, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def ramp(f, stops):
        n = nt.nodes.new("ShaderNodeValToRGB")
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for k, (p, c) in zip(e, stops):
            k.position, k.color = p, (*c, 1)
        nt.links.new(f, n.inputs[0])
        return n.outputs[0]
    zz = m("DIVIDE", m("SUBTRACT", sep.outputs["Z"], z0), z1 - z0)
    col = ramp(zz, [(0.05, lin(lo)), (0.95, lin(hi))])
    if streak:
        d = m("ADD", m("MULTIPLY", m("SUBTRACT", sep.outputs["X"], x), 0.9 * 0.8 / (z1 - z0) * 1.6), m("MULTIPLY", zz, 0.8))
        a, b = bar
        band = ramp(d, [(a, (0, 0, 0)), (a + 0.04, (1, 1, 1)), (b - 0.04, (1, 1, 1)), (b, (0, 0, 0)), (b + 0.03, (0, 0, 0)), (b + 0.05, (1, 1, 1)), (b + 0.075, (1, 1, 1)), (b + 0.095, (0, 0, 0))])
        col = pm._mix_color(nt, m("MULTIPLY", band, streak), col, (0.86, 0.90, 0.90, 1))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    return mat


def mirror_glass(z0, z1):
    return pane("mirror", "a1aaac", "d0d6d7", z0, z1, AWAY * ORDER.index("Mirror"), 0.45)


# ---- 形 ----

def poly_rect(w, h, r=0.0, n=4, arch=0.0, cz=0.0):
    """角丸の四角（arch = 上を半円に近づける高さ。0 で平ら）。中心 (0, cz)、反時計回りの (x, z)"""
    o = []
    if arch:
        k = 16
        top = h / 2 - arch
        o += [(w / 2 * math.cos(math.pi * i / k), cz + top + arch * math.sin(math.pi * i / k)) for i in range(k + 1)]
        q = ((-1, -1, 180), (1, -1, 270))
    else:
        q = ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270))
    for sx, sz, a0 in q:
        if r <= 0:
            o.append((sx * w / 2, cz + sz * h / 2))
            continue
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            o.append((sx * (w / 2 - r) + r * math.cos(a), cz + sz * (h / 2 - r) + r * math.sin(a)))
    return o


def poly_oval(rx, rz, cz, n=36):
    return [(rx * math.cos(2 * math.pi * i / n), cz + rz * math.sin(2 * math.pi * i / n)) for i in range(n)]


def inset(pts, d):
    """輪郭を内側へ d だけ寄せる（角は留め継ぎ）"""
    n, o = len(pts), []  # d は角丸の半径より小さく。超えると角が裏返り、面が抜ける
    for i in range(n):
        p, a, b = Vector(pts[i]), Vector(pts[i - 1]), Vector(pts[(i + 1) % n])
        e0, e1 = (p - a).normalized(), (b - p).normalized()
        n0, n1 = Vector((-e0.y, e0.x)), Vector((-e1.y, e1.x))
        m = (n0 + n1).normalized()
        o.append(tuple(p + m * (d / max(0.35, m.dot(n0)))))
    return o


def ring(pts, prof, mat, mat2=None, name="ring", smooth=35.0):
    """輪郭に沿う縁。prof = [(外形からの引っ込み, y), ...]。mat2 = 横の辺の材質（木目の向き）"""
    bm = bmesh.new()
    loops = [[bm.verts.new((x, y, z)) for x, z in (inset(pts, d) if abs(d) > 1e-6 else pts)] for d, y in prof]
    n = len(pts)
    for a, b in zip(loops, loops[1:]):
        for i in range(n):
            f = bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
            e = Vector(pts[(i + 1) % n]) - Vector(pts[i])
            f.material_index = 1 if mat2 and abs(e.x) > abs(e.y) else 0
    ob = cl.new_mesh_object(name, bm, auto_smooth_deg=smooth)
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    if mat2:
        ob.data.materials.append(mat2)
    return ob


def face(pts, y, mat, name="face"):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x, y, z)) for x, z in pts])
    bm.normal_update()
    if f.normal.y > 0:
        f.normal_flip()
    bmesh.ops.triangulate(bm, faces=[f])
    ob = cl.new_mesh_object(name, bm, mat=mat, weighted_normal=False)
    if ob.data.polygons[0].normal.y > 0:  # 作るときに向きが直されることがある。必ず手前へ
        ob.data.flip_normals()
    return ob


def knob(x, z, y, mat, r=0.036, seg=14):
    """丸い取っ手（座金つき）"""
    return [cl.make_lathe("rose", [(r * 1.15, 0), (r * 1.15, 0.006), (r * 0.8, 0.012), (r * 0.36, 0.016), (r * 0.36, 0.040), (r * 0.8, 0.050), (r, 0.066), (r * 0.86, 0.084), (r * 0.4, 0.092), (0, 0.093)], segments=seg, center=(x, y, z), rotation=RX, mat=mat)]


def lever(x, z, y, mat):
    return [bx((0.075, 0.018, 0.30), (x, y - 0.007, z), mat, 0.006),
            cl.make_lathe("neck", [(0.022, 0), (0.016, 0.012), (0.016, 0.055)], segments=10, center=(x, y - 0.014, z + 0.03), rotation=RX, mat=mat),
            loft([(x + 0.016, y - 0.066, z + 0.03), (x - 0.10, y - 0.070, z + 0.032), (x - 0.19, y - 0.062, z + 0.026)], [(0.030, 0.024), (0.026, 0.020), (0.022, 0.016)], mat, 0.25, up=(0, 1, 0))]


def pull(x, z0, z1, y, mat, r=0.014):
    """縦の長い引き手（丸棒）"""
    o = [cl.make_cylinder_detailed("bar", r, z1 - z0, segments=10, bevel=0.003, center_bottom=(x, y - 0.062, z0), mat=mat)]
    return o + [bx((0.020, 0.060, 0.020), (x, y - 0.030, z), mat, 0) for z in (z0 + 0.07, z1 - 0.07)]


def slab(w, z0, z1, stile, rails, back, front=-0.045, core=(0.010, 0.040), bev=0.006, x0=0.0, x1=LW):
    """框組みの扉板: 芯の板・左右の縦框・横框 [(下端, 上端), ...]"""
    o = [bx((x1 - x0 - 0.004, core[1] - core[0], z1 - z0 - 0.004), ((x0 + x1) / 2, sum(core) / 2, (z0 + z1) / 2), back, 0)]
    yc, d = (front + core[0]) / 2, core[0] - front
    for s in (x0 + stile / 2, x1 - stile / 2):
        o.append(bx((stile, d, z1 - z0), (s, yc, (z0 + z1) / 2), w["z"], bev))
    for a, b in rails:
        o.append(bx((x1 - x0 - 2 * stile, d - 0.004, b - a), ((x0 + x1) / 2, yc + 0.002, (a + b) / 2), w["x"], bev))
    return o


def casing(w, post=0.165, head=0.27, front=FY, bev=0.010, z=None):
    """扉の枠: 柱 2 本とまぐさ"""
    d, y = WALL - front, (WALL + front) / 2
    top = CH if z is None else z
    head = top - LH - 0.006
    stop = [bx((0.045, 0.022, LH + 0.02), (x, 0.056, LH / 2), w["z"], 0) for x in (0.012, LW - 0.012)] + [bx((LW, 0.022, 0.05), (LW / 2, 0.056, LH - 0.005), w["x"], 0)]  # 戸当たり（扉のまわりのすき間から壁を見せない）
    return stop + [bx((post, d, top - head), (CX0 + post / 2, y, (top - head) / 2), w["z"], bev), bx((post, d, top - head), (CX1 - post / 2, y, (top - head) / 2), w["z"], bev),
            bx((CX1 - CX0, d, head), ((CX0 + CX1) / 2, y, top - head / 2), w["x"], bev)]


FRAME = poly_rect(2.10, 1.20)


def sign(prof, w, *_):
    """額の縁。外形 2.10×1.20 は今と同じ。内側は白い板に 2cm だけ掛ける"""
    return [ring(FRAME, prof, w["z"], w["x"], "frame", 30.0)]


def hook(mat, y=-0.10):
    return [cl.make_lathe("hook", [(0.034, 0), (0.034, 0.010), (0.020, 0.026), (0, 0.032)], segments=12, center=(0, y, 0.572), rotation=RX, mat=mat)]


TILT, CZ = -6.0, 0.86


def glass_set(pts, prof, w, z0, z1, lip, tilt=TILT, cz=CZ, frame2=None, extra=()):
    """鏡の枠と面。tilt = 上を後ろへ倒す（度）。Shine（光の筋の形）も同じだけ倒す"""
    rot = Matrix.Translation((0, 0, cz)) @ Matrix.Rotation(math.radians(tilt), 4, "X") @ Matrix.Translation((0, 0, -cz))
    in_ = inset(pts, lip)
    o = [ring(pts, prof, w["z"] if isinstance(w, Wood) else w, frame2 or (w["x"] if isinstance(w, Wood) else None)), face(in_, prof[-1][1], mirror_glass(z0, z1), "glass")] + list(extra)
    for q in o:
        q.data.transform(rot)
    sh = face(in_, prof[-1][1] - 0.006, None, "Shine")
    uv = sh.data.uv_layers.new(name="UVMap")
    xs, zs = [p[0] for p in in_], [p[1] for p in in_]
    for lp in sh.data.loops:
        c = sh.data.vertices[lp.vertex_index].co
        uv.data[lp.index].uv = ((c.x - min(xs)) / (max(xs) - min(xs)), (c.z - min(zs)) / (max(zs) - min(zs)))
    sh.data.transform(rot)
    return o, sh


# ---- 部屋ごと ----

def ash():
    """明るい木の喫茶: オーク。扉は上半分が窓、鏡は上がアーチ形"""
    w, dk = Wood("cda877", "a98050", seed=4), Wood("b58d5c", "8f6a40", seed=9)
    br = pm.mat_metal("brass", kind="brass", color=lin("b8924e"), roughness=0.38)
    g = pane("window", "e2c896", "f0dfb8", 1.0, 2.0, rough=0.4)
    leaf = slab(w, 0, LH, 0.115, [(0, 0.20), (0.92, 1.06), (1.98, LH)], w["z"])
    leaf.append(face(poly_rect(0.75, 0.92, cz=1.52), 0.004, g))
    leaf[-1].data.transform(Matrix.Translation((LW / 2, 0, 0)))
    leaf += [bx((0.024, 0.034, 0.92), (LW / 2, -0.014, 1.52), w["z"], 0), bx((0.75, 0.030, 0.024), (LW / 2, -0.012, 1.52), w["x"], 0)]
    leaf.append(bx((0.61, 0.024, 0.58), (LW / 2, -0.004, 0.56), dk["z"], 0.012))
    leaf += [bx((0.070, 0.012, 0.26), (0.918, -0.050, 1.14), br, 0.004)] + knob(0.918, 1.16, -0.054, br, 0.040)
    cas = casing(w, 0.165, 0.26, bev=0.014)
    cas.append(bx((CX1 - CX0, 0.150, 0.045), (LW / 2, -0.005, CH - 0.0225), dk["x"], 0.010))
    fr = sign([(0, 0), (0, -0.085), (0.012, -0.112), (0.058, -0.118), (0.072, -0.102)], w) + hook(br, -0.112)
    pts = poly_rect(0.47, 1.44, 0.055, arch=0.235, cz=CZ)
    o, sh = glass_set(pts, [(0, 0.016), (0, -0.012), (0.006, -0.018), (0.032, -0.018), (0.038, -0.004)], w, 0.2, 1.6, 0.038)
    for s in (-1, 1):
        o.append(loft([(s * 0.262, 0, 0.03), (s * 0.262, 0, 1.02)], (0.030, 0.034), w["z"], 0.3))
        o.append(loft([(s * 0.262, -0.21, 0.014), (s * 0.262, 0, 0.046), (s * 0.262, 0.21, 0.014)], [(0.034, 0.026), (0.034, 0.042), (0.034, 0.026)], w["y"], 0.25, up=(1, 0, 0)))
        o.append(cl.make_lathe("pin", [(0.016, 0), (0.016, 0.010), (0, 0.016)], segments=10, center=(s * 0.277, 0, CZ), rotation=(0, s * math.pi / 2, 0), mat=br))
    o.append(bx((0.50, 0.020, 0.030), (0, 0, 0.13), w["x"], 0.005))
    return leaf, cas, fr, o, sh, (0.918, 1.16)


def charcoal():
    """暗い木の喫茶: 黒い鉄枠に縦長の窓、真鍮の長い引き手"""
    ir = pm.mat_metal("iron", kind="dark_steel", color=lin("2b2c2e"), roughness=0.52, seed=3.0)
    w = {"x": ir, "y": ir, "z": ir}
    br = pm.mat_metal("brass", kind="brass", color=lin("b98f4a"), roughness=0.36)
    wd = Wood("5b3a28", "38221a", seed=6)
    g = pane("window", "bd9c62", "dabf8b", 0.5, 2.0, rough=0.4)
    leaf = slab(w, 0, LH, 0.085, [(0, 0.085), (0.50, 0.57), (2.015, LH)], ir, bev=0.004)
    p = face(poly_rect(0.81, 1.445, cz=1.2925), 0.004, g)
    p.data.transform(Matrix.Translation((LW / 2, 0, 0)))
    leaf.append(p)
    for i in (1, 2, 3):
        leaf.append(bx((0.022, 0.036, 1.445), (0.085 + 0.81 * i / 4, -0.014, 1.2925), ir, 0))
    leaf.append(bx((0.81, 0.032, 0.022), (LW / 2, -0.012, 1.76), ir, 0))
    leaf.append(bx((0.79, 0.020, 0.40), (LW / 2, 0.0, 0.2925), wd["x"], 0.008))
    leaf += pull(0.932, 0.80, 1.40, -0.045, br)
    cas = casing(wd, 0.165, 0.26, bev=0.006)
    cas += [bx((0.020, 0.150, 2.12), (x, -0.004, 1.06), ir, 0) for x in (-0.012, LW + 0.012)] + [bx((1.02, 0.150, 0.020), (LW / 2, -0.004, 2.122), ir, 0)]
    fr = [ring(FRAME, [(0, 0), (0, -0.105), (0.006, -0.112), (0.044, -0.112)], ir), ring(inset(FRAME, 0.044), [(0, -0.112), (0, -0.122), (0.020, -0.122), (0.026, -0.102)], br)] + hook(br, -0.110)
    pts = poly_rect(0.47, 1.46, cz=CZ)
    o, sh = glass_set(pts, [(0, 0.014), (0, -0.014), (0.016, -0.014)], ir, 0.2, 1.6, 0.032, extra=[ring(inset(pts, 0.016), [(0, -0.014), (0, -0.022), (0.013, -0.022), (0.016, -0.004)], br)])
    for s in (-1, 1):
        o.append(bx((0.020, 0.024, 1.02), (s * 0.262, 0, 0.51), ir, 0.003))
        o.append(bx((0.024, 0.42, 0.022), (s * 0.262, 0, 0.011), ir, 0.004))
        o.append(cl.make_lathe("pin", [(0.020, 0), (0.020, 0.012), (0.012, 0.018), (0, 0.020)], segments=12, center=(s * 0.272, 0, CZ), rotation=(0, s * math.pi / 2, 0), mat=br))
    o.append(bx((0.50, 0.016, 0.020), (0, 0, 0.12), ir, 0))
    return leaf, cas, fr, o, sh, (0.932, 1.10)


def fuji():
    """大正の洋館: 扉の上に扇形の色ガラス、鏡は扇形の頭、額は段の縁に金の線"""
    w, dk = Wood("5a3626", "331c12", seed=7), Wood("6a4230", "402517", seed=25)
    br = pm.mat_metal("brass", kind="aged_brass", color=lin("a5803f"), roughness=0.45, seed=2.0)
    lead = flat("lead", "2c2624", 0.5)
    gl = [flat("g%d" % i, h, 0.28) for i, h in enumerate(("8d78a6", "b98a45", "6f8d74", "cbbb8c"))]
    leaf = slab(w, 0, LH, 0.115, [(0, 0.20), (0.92, 1.04), (1.48, 1.60), (2.02, LH)], w["z"])
    # 扇の窓（まん中の札より上）
    cx, cz, r0, r1, n = LW / 2, 1.60, 0.135, 0.365, 7
    arc = lambda r, a: (cx + r * math.cos(a), cz + r * math.sin(a))
    leaf.append(bx((0.75, 0.020, 0.42), (cx, 0.010, 1.81), dk["z"], 0))
    A = [math.pi * i / n for i in range(n + 1)]
    for i in range(n):
        m_ = (A[i] + A[i + 1]) / 2
        leaf.append(face([arc(r0, A[i]), arc(r1, A[i]), arc(r1, m_), arc(r1, A[i + 1]), arc(r0, A[i + 1])], -0.006, gl[(i + (i > 3)) % 3 if i != 3 else 3]))
    leaf.append(face([arc(r0, math.pi * i / 10) for i in range(11)], -0.006, gl[1]))
    for a in A[1:-1]:
        leaf.append(loft([(arc(r0, a)[0], -0.010, arc(r0, a)[1]), (arc(r1, a)[0], -0.010, arc(r1, a)[1])], (0.012, 0.012), lead, 0.1))
    for r, t in ((r0, 0.014), (r1, 0.026)):
        leaf.append(loft([(arc(r, math.pi * i / 14)[0], -0.014, arc(r, math.pi * i / 14)[1]) for i in range(15)], (t, 0.020), lead if r == r0 else w["x"], 0.15))
    for z0, z1 in ((0.20, 0.92), (1.04, 1.48)):
        leaf.append(bx((0.75, 0.012, z1 - z0), (cx, 0.006, (z0 + z1) / 2), dk["z"], 0))
        leaf.append(bx((0.61, 0.028, z1 - z0 - 0.14), (cx, -0.008, (z0 + z1) / 2), dk["z"], 0.012))
    leaf += knob(0.922, 1.16, -0.054, br, 0.040) + [bx((0.070, 0.012, 0.26), (0.922, -0.050, 1.14), br, 0.004)]
    cas = casing(w, 0.165, 0.27, bev=0.010)
    for k, (a, h) in enumerate(((0.10, 0.045), (0.05, 0.040))):  # まぐさの段
        cas.append(bx((CX1 - CX0 - 2 * a, 0.026, 0.27 - 2 * h - 0.03 * k), (LW / 2, FY - 0.010 - 0.008 * k, CH - 0.135), w["x"], 0.006))
    cas += [bx((0.045, 0.024, 2.02), (x, FY - 0.010, 1.03), dk["z"], 0.006) for x in (CX0 + 0.0825, CX1 - 0.0825)]
    fr = [ring(FRAME, [(0, 0), (0, -0.070), (0.016, -0.070), (0.016, -0.096), (0.034, -0.096)], w["z"], w["x"]), ring(inset(FRAME, 0.034), [(0, -0.096), (0, -0.106), (0.009, -0.106), (0.009, -0.098)], br),
          ring(inset(FRAME, 0.043), [(0, -0.098), (0, -0.120), (0.022, -0.120), (0.028, -0.102)], w["z"], w["x"])] + hook(br, -0.110)
    # 鏡: 肩が 3 段に上がる枠。頭に小さな扇
    hw, zb, zt = 0.235, 0.15, 1.57
    half = [(hw, 1.39), (hw - 0.045, 1.39), (hw - 0.045, 1.49), (hw - 0.100, 1.49), (hw - 0.100, zt)]
    pts = [(-hw, zb), (hw, zb)] + half + [(-x, z) for x, z in half[::-1]]
    o, sh = glass_set(pts, [(0, 0.016), (0, -0.014), (0.008, -0.014), (0.008, -0.024), (0.024, -0.024), (0.032, -0.004)], w, 0.2, 1.6, 0.032, extra=[ring(inset(pts, 0.024), [(0, -0.024), (0, -0.030), (0.008, -0.030), (0.008, -0.004)], br)])
    for s in (-1, 1):
        o.append(bx((0.030, 0.034, 1.05), (s * 0.262, 0, 0.525), w["z"], 0.004))
        o.append(bx((0.040, 0.044, 0.030), (s * 0.262, 0, 1.055), br, 0.005))
        o += [bx((0.034, 0.42, 0.024), (s * 0.262, 0, 0.012), w["y"], 0.004), bx((0.032, 0.26, 0.026), (s * 0.262, 0, 0.036), w["y"], 0.004)]
        o.append(cl.make_lathe("pin", [(0.018, 0), (0.018, 0.012), (0, 0.018)], segments=10, center=(s * 0.277, 0, CZ), rotation=(0, s * math.pi / 2, 0), mat=br))
    o.append(bx((0.50, 0.020, 0.030), (0, 0, 0.10), w["x"], 0.004))
    return leaf, cas, fr, o, sh, (0.922, 1.16)


def posts(w, br, x=0.262, h=1.0, t=0.032, foot=0.21):
    """姿見の両側の柱・足・軸の飾り"""
    o = []
    for s in (-1, 1):
        o.append(bx((t, t + 0.004, h), (s * x, 0, h / 2), w["z"], 0.004))
        o.append(loft([(s * x, -foot, 0.014), (s * x, 0, 0.046), (s * x, foot, 0.014)], [(t + 0.004, 0.026), (t + 0.004, 0.042), (t + 0.004, 0.026)], w["y"], 0.25, up=(1, 0, 0)))
        o.append(cl.make_lathe("pin", [(0.018, 0), (0.018, 0.012), (0, 0.018)], segments=10, center=(s * (x + t / 2), 0, CZ), rotation=(0, s * math.pi / 2, 0), mat=br))
    return o + [bx((2 * x - t, 0.020, 0.030), (0, 0, 0.12), w["x"], 0.004)]


def shift(o, x=0.0, y=0.0, z=0.0):
    o.data.transform(Matrix.Translation((x, y, z)))
    return o


def porcelain():
    """標準: 中くらいの濃さの木の板戸に、小さな磨りガラスの窓（白い壁に溶けない濃さ）"""
    w, dk = Wood("9c7048", "74502f", seed=4), Wood("8a6040", "644228", seed=9)
    br = pm.mat_metal("brass", kind="brass", color=lin("c49a50"), roughness=0.36)
    g = pane("window", "efe0bd", "f7edd4", 1.6, 2.0, rough=0.5)
    leaf = slab(w, 0, LH, 0.105, [(0, 0.17), (0.86, 0.98), (1.56, 1.66), (2.00, LH)], w["z"])
    leaf.append(shift(face(poly_rect(0.77, 0.34, cz=1.83), 0.004, g), LW / 2))
    leaf.append(bx((0.030, 0.034, 0.34), (LW / 2, -0.012, 1.83), w["z"], 0))
    for z0, z1 in ((0.17, 0.86), (0.98, 1.56)):  # 幅の広い板を 3 枚（細い桟は、斜めから見ると潰れる）
        for i in range(3):
            leaf.append(bx((0.244, 0.030, z1 - z0 - 0.012), (0.105 + 0.77 * (i + 0.5) / 3, -0.006, (z0 + z1) / 2), dk["z"], 0.010))
    leaf += [bx((0.070, 0.012, 0.26), (0.922, -0.050, 1.16), br, 0.004)] + knob(0.922, 1.18, -0.054, br, 0.040)
    cas = casing(w, 0.165, 0.25, bev=0.016)
    fr = sign([(0, 0), (0, -0.090), (0.014, -0.114), (0.052, -0.114), (0.070, -0.102)], w) + hook(br, -0.110)
    o, sh = glass_set(poly_rect(0.47, 1.46, 0.075, 5, cz=CZ), [(0, 0.016), (0, -0.012), (0.008, -0.019), (0.030, -0.019), (0.038, -0.004)], w, 0.2, 1.6, 0.038)
    return leaf, cas, fr, o + posts(w, br), sh, (0.922, 1.18)


def sage():
    """和の書斎: 胡桃。横に区切った板と、横長の小窓"""
    w, dk = Wood("6d4a32", "482f1f", seed=5), Wood("85603f", "5f4129", seed=11)
    br = pm.mat_metal("brass", kind="brass", color=lin("b8904c"), roughness=0.38)
    g = pane("window", "e0c48e", "efdcae", 0.9, 2.0, rough=0.4)
    leaf = slab(w, 0, LH, 0.095, [(0, 0.15), (1.99, LH)], w["z"])
    n, z0, z1 = 5, 0.15, 1.99
    h = (z1 - z0) / n
    for i in range(n):
        z = z0 + (i + 0.5) * h
        if i:
            leaf.append(bx((0.79, 0.050, 0.058), (LW / 2, -0.016, z0 + i * h), w["x"], 0.005))
        if i in (2, 4):  # 横長の窓は 2 段だけ
            leaf.append(shift(face(poly_rect(0.79, h, cz=z), 0.004, g), LW / 2))
        else:
            leaf.append(bx((0.79, 0.024, h), (LW / 2, 0.0, z), dk["x"], 0))
    leaf += pull(0.932, 0.98, 1.40, -0.045, br, 0.015)
    cas = casing(w, 0.165, 0.25, bev=0.006)
    fr = [ring(FRAME, [(0, 0), (0, -0.130), (0.010, -0.136), (0.026, -0.136), (0.036, -0.120), (0.070, -0.102)], w["z"], w["x"])] + hook(br, -0.128)
    o, sh = glass_set(poly_rect(0.47, 1.46, 0.030, 3, cz=CZ), [(0, 0.022), (0, -0.022), (0.006, -0.026), (0.016, -0.026), (0.024, -0.004)], w, 0.2, 1.6, 0.024)
    for s in (-1, 1):  # 先の細い脚が外へ開く
        o.append(loft([(s * 0.258, 0, 1.02), (s * 0.262, 0, 0.55), (s * 0.268, 0, 0.30)], [(0.022, 0.026), (0.030, 0.034), (0.030, 0.034)], w["z"], 0.3))
        for q in (-1, 1):
            o.append(loft([(s * 0.268, 0, 0.34), (s * 0.272, q * 0.20, 0.0)], [(0.030, 0.030), (0.018, 0.018)], w["z"], 0.3))
        o.append(cl.make_lathe("pin", [(0.018, 0), (0.018, 0.012), (0, 0.018)], segments=10, center=(s * 0.272, 0, CZ), rotation=(0, s * math.pi / 2, 0), mat=br))
    o.append(bx((0.52, 0.018, 0.026), (0, 0, 0.32), w["x"], 0.004))
    return leaf, cas, fr, o, sh, (0.932, 1.19)


def hinoki():
    """日本の座敷: 障子の引き戸（黒漆の框。組子は少なく、横を主に）。扉板は枠の柱より手前を滑る"""
    w, kj = Wood("3a251a", "20120c", seed=3), Wood("a77a4b", "7d5734", seed=8)
    br = pm.mat_metal("brass", kind="aged_brass", color=lin("b48a3e"), roughness=0.42, seed=2.0)
    iron = flat("hollow", "1c1410", 0.7)
    g = pane("paper", "f0dfb6", "f8eed2", 0.6, 2.0, rough=0.95)
    leaf = slab(w, 0.012, LH, 0.075, [(0.012, 0.10), (0.56, 0.64), (2.03, LH)], w["z"], front=-0.048, core=(-0.012, 0.006), bev=0.004)
    leaf.append(shift(face(poly_rect(0.83, 1.39, cz=1.335), -0.016, g), LW / 2))
    for i in range(1, 5):
        leaf.append(bx((0.83, 0.016, 0.020), (LW / 2, -0.026, 0.64 + 1.39 * i / 5), kj["x"], 0))
    leaf.append(bx((0.022, 0.018, 1.39), (LW / 2, -0.024, 1.335), kj["z"], 0))
    leaf.append(bx((0.83, 0.014, 0.46), (LW / 2, -0.020, 0.33), kj["x"], 0))
    leaf.append(bx((0.83, 0.016, 0.020), (LW / 2, -0.030, 0.33), w["x"], 0))
    # 丸い引手: 真鍮の輪と、くぼみ
    leaf.append(cl.make_lathe("hikite", [(0.050, 0), (0.050, 0.010), (0.040, 0.014), (0.036, 0.004)], segments=20, center=(0.925, -0.046, 1.12), rotation=RX, mat=br))
    leaf.append(shift(face(poly_oval(0.038, 0.038, 1.12, 16), -0.0505, iron), 0.925))
    # 枠: 柱は壁ぎわに薄く、鴨居は戸の手前に掛かり、戸の滑る奥まで伸びる
    cas = [bx((0.150, 0.050, CH - 0.24), (x, 0.045, (CH - 0.24) / 2), w["z"], 0.006) for x in (CX0 + 0.075, CX1 - 0.075)]
    cas.append(bx((0.050, 0.128, CH - 0.24), (LW + 0.027, 0.006, (CH - 0.24) / 2), w["z"], 0.004))  # 引手側の戸当たり（閉じたとき、奥の光る面を見せない）
    cas.append(bx((CX1 - CX0, 0.160, 0.17), (LW / 2, -0.010, CH - 0.085), w["x"], 0.008))
    cas.append(bx((CX1 - CX0 + 0.62, 0.150, 0.055), ((CX0 - 0.62 + CX1) / 2, -0.005, CH - 0.2275), w["x"], 0.006))
    cas += [cl.make_cylinder_detailed("kugi", 0.030, 0.012, segments=14, bevel=0.003, center_bottom=(x, -0.088, CH - 0.085), rotation=RX, mat=br) for x in (CX0 + 0.09, CX1 - 0.09)]
    fr = [ring(FRAME, [(0, 0), (0, -0.100), (0.010, -0.116), (0.050, -0.116), (0.056, -0.108)], w["z"], w["x"]), ring(inset(FRAME, 0.056), [(0, -0.108), (0, -0.114), (0.010, -0.114), (0.014, -0.102)], br)]
    for sx in (-1, 1):  # 角の金具
        for sz in (-1, 1):
            fr += [bx((0.150, 0.010, 0.054), (sx * 0.975, -0.115, sz * 0.573), br, 0), bx((0.054, 0.010, 0.150), (sx * 1.023, -0.1155, sz * 0.525), br, 0)]
    fr += hook(br, -0.112)
    # 鏡: 引き出しの付いた低い台に立つ、縦長の姿見
    o, sh = glass_set(poly_rect(0.45, 1.20, 0.045, 3, cz=0.99), [(0, 0.016), (0, -0.016), (0.006, -0.020), (0.026, -0.020), (0.032, -0.004)], w, 0.35, 1.6, 0.032, cz=0.99)
    o += [bx((0.56, 0.36, 0.030), (0, 0, 0.325), w["x"], 0.006), bx((0.52, 0.32, 0.270), (0, 0, 0.175), kj["x"], 0.004), bx((0.56, 0.36, 0.040), (0, 0, 0.020), w["x"], 0.006)]
    for z in (0.110, 0.240):
        o.append(bx((0.47, 0.016, 0.112), (0, -0.162, z), kj["x"], 0.005))
        o.append(cl.make_lathe("pull", [(0.020, 0), (0.020, 0.006), (0.008, 0.010), (0.013, 0.024), (0, 0.028)], segments=10, center=(0, -0.170, z), rotation=RX, mat=br))
    for s in (-1, 1):
        o.append(bx((0.030, 0.034, 0.80), (s * 0.252, 0, 0.73), w["z"], 0.004))
        o.append(cl.make_lathe("pin", [(0.018, 0), (0.018, 0.012), (0, 0.018)], segments=10, center=(s * 0.267, 0, 0.99), rotation=(0, s * math.pi / 2, 0), mat=br))
    return leaf, cas, fr, o, sh, (0.925, 1.12)


def lantern():
    """中国の茶館: 朱に寄せた赤い格子戸（格子は太く、横の段を主に）。鏡は頭に丸い透かし"""
    w, dk = Wood("8a2f22", "5a1b13", seed=4), Wood("4a2018", "2a100b", seed=15)
    br = pm.mat_metal("brass", kind="aged_brass", color=lin("c09440"), roughness=0.40, seed=2.0)
    g = pane("silk", "dcb478", "efd19a", 0.8, 2.0, rough=0.9)
    leaf = slab(w, 0, LH, 0.095, [(0, 0.10), (0.70, 0.80), (1.56, 1.65), (2.00, LH)], w["z"])
    for a, b in ((0.80, 1.56), (1.65, 2.00)):
        leaf.append(shift(face(poly_rect(0.79, b - a, cz=(a + b) / 2), 0.004, g), LW / 2))
    # 組子: 入れ子の四角（太さ 26mm）
    t, d, y = 0.026, 0.030, -0.012
    for a, b, k in ((0.80, 1.56, 0.17), (1.65, 2.00, 0.10)):
        cz, hh, hw = (a + b) / 2, (b - a) / 2, 0.395
        for s in (-1, 1):
            leaf.append(bx((2 * (hw - k) + t, d, t), (LW / 2, y, cz + s * (hh - k)), w["x"], 0))
            leaf.append(bx((t, d, 2 * (hh - k) - t), (LW / 2 + s * (hw - k), y, cz), w["z"], 0))
            leaf.append(bx((k, d, t), (LW / 2 + s * (hw - k / 2), y, cz), w["x"], 0))
            leaf.append(bx((t, d, k), (LW / 2, y, cz + s * (hh - k / 2)), w["z"], 0))
    leaf.append(bx((0.79, 0.014, 0.60), (LW / 2, 0.004, 0.40), dk["x"], 0))
    leaf.append(bx((0.63, 0.030, 0.42), (LW / 2, -0.008, 0.40), w["x"], 0.014))
    # 輪の取っ手: 丸い座金と輪
    leaf.append(cl.make_lathe("plate", [(0.062, 0), (0.062, 0.006), (0.046, 0.012), (0.020, 0.016), (0.016, 0.028), (0, 0.032)], segments=18, center=(0.905, -0.045, 1.22), rotation=RX, mat=br))
    leaf.append(cl.make_swept_tube("ring", [(0.905 + 0.052 * math.sin(2 * math.pi * k / 16), -0.074, 1.168 + 0.052 * math.cos(2 * math.pi * k / 16)) for k in range(17)], 0.0085, ring_segs=6, cap_ends=False, mat=br))
    cas = casing(dk, 0.165, 0.27, bev=0.008)
    cas.append(bx((1.10, 0.018, 0.150), (LW / 2, FY - 0.006, CH - 0.135), w["x"], 0.008))
    for x in (0.23, 0.75):
        cas.append(cl.make_lathe("boss", [(0.040, 0), (0.040, 0.010), (0.022, 0.024), (0, 0.030)], segments=14, center=(x, FY - 0.014, CH - 0.135), rotation=RX, mat=br))
    fr = [ring(FRAME, [(0, 0), (0, -0.104), (0.008, -0.114), (0.050, -0.114), (0.070, -0.102)], dk["z"], dk["x"])]
    for sx in (-1, 1):  # 角の雷文（真鍮の太い線）
        for sz in (-1, 1):
            for (px, pz), (lx, lz) in (((0.905, 0.580), (0.250, 0.018)), ((1.030, 0.480), (0.018, 0.200)), ((0.800, 0.565), (0.018, 0.030)), ((1.015, 0.390), (0.030, 0.018))):
                fr.append(bx((lx, 0.010, lz), (sx * px, -0.116, sz * pz), br, 0))
    fr += hook(br, -0.112)
    # 鏡: 縦長の面の上に、丸い透かし（月の窓）
    top = 1.18
    o, sh = glass_set(poly_rect(0.46, top - 0.13, cz=(0.13 + top) / 2), [(0, 0.016), (0, -0.016), (0.006, -0.020), (0.026, -0.020), (0.032, -0.004)], dk, 0.15, 1.2, 0.032)
    head = [ring(poly_rect(0.46, 0.41, cz=1.380), [(0, 0.014), (0, -0.016), (0.022, -0.016), (0.022, 0.014)], dk["z"], dk["x"]),
            ring(poly_oval(0.172, 0.172, 1.385, 24), [(0, 0.012), (0, -0.018), (0.024, -0.018), (0.024, 0.012), (0, 0.012)], br)]
    head += [bx((0.040, 0.020, 0.022), (s * 0.189, -0.004, 1.385), dk["x"], 0) for s in (-1, 1)] + [bx((0.022, 0.020, 0.030), (0, -0.004, 1.385 + s * 0.175), dk["z"], 0) for s in (-1, 1)]
    rot = Matrix.Translation((0, 0, CZ)) @ Matrix.Rotation(math.radians(TILT), 4, "X") @ Matrix.Translation((0, 0, -CZ))
    for q in head:
        q.data.transform(rot)
    return leaf, cas, fr, o + head + posts(dk, br), sh, (0.905, 1.19)


def navy_base():
    w, dk = Wood("5c3722", "38200f", seed=5), Wood("6b412a", "44281a", seed=19)
    gd = pm.mat_metal("gold", kind="brass", color=lin("c79a48"), roughness=0.34, seed=2.0)
    leaf = slab(w, 0, LH, 0.115, [(0, 0.20), (0.90, 1.04), (1.96, LH)], w["z"])
    for z0, z1 in ((0.20, 0.90), (1.04, 1.96)):
        c = (z0 + z1) / 2
        leaf.append(bx((0.75, 0.012, z1 - z0), (LW / 2, 0.006, c), dk["z"], 0))
        leaf.append(shift(ring(poly_rect(0.75, z1 - z0, cz=c), [(0, -0.030), (0.010, -0.036), (0.026, -0.030), (0.030, 0.0)], gd, None, "line"), LW / 2))
        leaf.append(bx((0.55, 0.030, z1 - z0 - 0.20), (LW / 2, -0.010, c), dk["z"], 0.016))
    leaf += knob(0.922, 1.16, -0.054, gd, 0.044, 16) + [bx((0.072, 0.012, 0.28), (0.922, -0.050, 1.14), gd, 0.005)]
    cas = casing(w, 0.165, 0.27, bev=0.012)
    cas += [bx((CX1 - CX0, 0.170, 0.050), (LW / 2, 0.0 - 0.015, CH - 0.025), w["x"], 0.012), bx((CX1 - CX0 - 0.06, 0.155, 0.022), (LW / 2, -0.010, CH - 0.066), gd, 0.004)]
    cas += [bx((0.022, 0.012, 1.90), (x, FY - 0.004, 1.06), gd, 0) for x in (CX0 + 0.0825, CX1 - 0.0825)]
    fr = [ring(FRAME, [(0, 0), (0, -0.078), (0.010, -0.100), (0.026, -0.122), (0.040, -0.122), (0.050, -0.106), (0.058, -0.112), (0.070, -0.102)], gd)]
    for sx in (-1, 1):  # 角の彫り（葉のうねりを、丸みのある 3 つの玉で）
        for sz in (-1, 1):
            for px, pz, r in ((1.003, 0.553, 0.050), (0.905, 0.566, 0.034), (1.016, 0.455, 0.034)):
                fr.append(cl.make_lathe("leaf", [(r, 0), (r * 0.86, r * 0.35), (r * 0.45, r * 0.62), (0, r * 0.70)], segments=10, center=(sx * px, -0.108, sz * pz), rotation=RX, mat=gd))
    return w, gd, leaf, cas, fr + hook(gd, -0.118)


NPROF = [(0, 0.018), (0, -0.010), (0.010, -0.026), (0.024, -0.026), (0.030, -0.014), (0.036, -0.018), (0.042, -0.004)]


def navy():
    """洋の書斎 A: 金の線の入った鏡板の扉、縦長の楕円の金縁の鏡"""
    w, gd, leaf, cas, fr = navy_base()
    o, sh = glass_set(poly_oval(0.240, 0.720, CZ + 0.02), NPROF, gd, 0.2, 1.6, 0.042, extra=[cl.make_lathe("crest", [(0.040, 0), (0.036, 0.014), (0.016, 0.026), (0, 0.030)], segments=12, center=(0, -0.014, 1.575), rotation=RX, mat=gd)])
    return leaf, cas, fr, o + posts(w, gd, 0.270, 0.96), sh, (0.922, 1.16)


def navy_b():
    """洋の書斎 B: 鏡だけ、上の縁が山なりの角形"""
    w, gd, leaf, cas, fr = navy_base()
    pts = [(-0.235, 0.14), (0.235, 0.14)] + [(0.235 - 0.47 * i / 14, 1.44 + 0.15 * math.sin(math.pi * i / 14) ** 1.6) for i in range(15)]
    o, sh = glass_set(pts, NPROF, gd, 0.2, 1.6, 0.042)
    return leaf, cas, fr, o + posts(w, gd), sh, (0.922, 1.16)


ROOMS = {"porcelain": porcelain, "ash": ash, "sage": sage, "charcoal": charcoal, "hinoki": hinoki, "lantern": lantern, "navy": navy, "navy-b": navy_b, "fuji": fuji}


def cull(o, part):
    """見えない面を落とす: 壁の側・床に着く面・扉板の芯の表（框と板の裏）"""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bm.normal_update()
    kill = [f for f in bm.faces if (f.normal.y > 0.98 and (part != "Leaf" or f.calc_center_median().y < 0.03)) or (f.normal.z < -0.98 and f.calc_center_median().z < 0.01 and part != "Frame")]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data)
    bm.free()


def slim(ob, px=512):
    """焼いた絵を縮め、凹凸の絵を外す（実際の画面で 1024px・凹凸ありと見比べて、違いが見えなかった。本体の計画 §3）"""
    nt = ob.data.materials[0].node_tree
    for n in list(nt.nodes):
        if n.type == "NORMAL_MAP" or (n.type == "TEX_IMAGE" and n.image.name.startswith("normal")):
            nt.nodes.remove(n)
        elif n.type == "TEX_IMAGE" and n.image.size[0] > px:
            n.image.scale(px, px)
            n.image.pack()


def make(room, px):
    *parts, shine, handle = ROOMS[room]()
    objs = []
    for i, (k, ps) in enumerate(zip(ORDER, parts)):
        for o in ps:
            o.data.transform(o.matrix_world)
            o.matrix_world = Matrix.Identity(4)
            cull(o, k)
            if not o.data.polygons:
                continue
            o.data.transform(Matrix.Translation((AWAY * i, 0, 0)))
            objs.append(o)
    cl.unwrap_prop_uvs(objs, island_margin=0.002)
    shine.location.x = -20.0  # 焼く間だけ遠ざける（原点に残すと、扉板の蝶番側に影が焼き付く）
    bpy.context.view_layer.update()
    ob = bake(objs, room, px, max(px // 2, 256))
    shine.location.x = 0.0
    slim(ob)
    out_ = []
    for i, k in enumerate(ORDER):
        c = ob.copy()
        c.data = ob.data.copy()
        bpy.context.scene.collection.objects.link(c)
        bm = bmesh.new()
        bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if round((v.co.x - 0.2) / AWAY) != i], context="VERTS")
        bm.to_mesh(c.data)
        bm.free()
        c.data.transform(Matrix.Translation((-AWAY * i, 0, 0)))
        c.name = c.data.name = k
        out_.append(c)
        print("TRIS", room, k, cl.count_triangles([c]), "SIZE_M", [round(v, 3) for v in c.dimensions])
    bpy.data.objects.remove(ob)
    shine.name = shine.data.name = "Shine"
    h = bpy.data.objects.new("Handle", None)
    bpy.context.scene.collection.objects.link(h)
    h.location = (handle[0], -0.05, handle[1])
    out_ += [shine, h]
    print("TRIS", room, "ALL", cl.count_triangles(out_[:5]))
    bpy.ops.object.select_all(action="DESELECT")
    for c in out_:
        c.select_set(True)
    name = "fit-" + room
    bpy.ops.export_scene.gltf(filepath=out(name), export_format="GLB", use_selection=True, export_apply=True, export_tangents=False, export_animations=False, export_extras=False)
    door.add(out(name))  # 開ける動きと閉める動き
    print("GLB", name, px, os.path.getsize(out(name)))


for a in (ARGS[1].split(",") if len(ARGS) > 1 else list(ROOMS)):
    n, _, px = a.partition(":")
    cl.clear_scene()
    for m in list(bpy.data.materials) + list(bpy.data.images):
        (bpy.data.materials if isinstance(m, bpy.types.Material) else bpy.data.images).remove(m)
    make(n, int(px or 1024))
