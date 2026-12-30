# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""フジの部屋（洋・大正ふうの洋間）の家具。使い方: blender -b --factory-startup -P fuji.py -- <出力フォルダ> [名前,...]（環境変数 CC0_PROPS_SRC。propkit.py の説明）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *

EBO = ("5a3626", "331c12")  # 黒みの栗色。棚・台・椅子
WIS, AMB, PIN = "8a78a8", "c39a55", "6f8f7a"  # 色ガラス: 藤・琥珀・松葉


def shelf_stained():
    """色ガラスの欄間が載った棚の枠。棚板の高さは TopRoom の棚と同じ"""
    w = Wood(*EBO, seed=7)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    lead = pm.mat_metal("lead", kind="dark_steel", color=lin("2c2624"), roughness=0.5, seed=4.0)
    gl = [pm.mat_ceramic("glass%d" % i, color=lin(h), glaze="glossy", seed=3.0 + i) for i, h in enumerate(("5f5262", "80634a", "56604f", "9a8a70"))]  # 光る灯りより目立たない、木に寄せた色
    o = []
    for s in (-1, 1):
        o.append(bx((0.09, 0.44, 2.90), (s * 1.405, 0, 1.45), w["z"], 0.010))
        o.append(cl.make_lathe("ball", [(0.030, 2.955), (0.018, 2.970), (0.036, 2.995), (0.040, 3.020), (0.026, 3.048), (0.004, 3.060)], segments=14, center=(s * 1.405, -0.16, 0), mat=br))
    o.append(bx((3.08, 0.53, 0.060), (0, -0.02, 2.925), w["x"], 0.016, 2))
    o.append(bx((2.96, 0.48, 0.055), (0, -0.01, 2.565), w["x"], 0.010))
    for z in (0.46, 1.2, 1.94):
        o.append(bx((2.74, 0.44, 0.07), (0, 0, z), w["x"], 0.012, 2))
    # 欄間: 9 つの窓。まん中に円、まわりを 4 つに割る
    z0, z1, yg = 2.594, 2.894, -0.200
    o.append(bx((2.74, 0.02, 0.32), (0, 0.10, (z0 + z1) / 2), w["x"], 0))
    n, step_ = 9, 2.72 / 9
    for i in range(n + 1):
        o.append(bx((0.020, 0.030, z1 - z0), (-1.36 + i * step_, yg, (z0 + z1) / 2), w["z"], 0))
    for i in range(n):
        cx, cz, hw, hh = -1.36 + (i + 0.5) * step_, (z0 + z1) / 2, step_ / 2 - 0.010, (z1 - z0) / 2
        r = 0.082
        for q, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            arc = [(cx + r * math.cos(math.radians(90 * q + 90 * k / 5)), cz + r * math.sin(math.radians(90 * q + 90 * k / 5))) for k in range(6)]
            cor = [(cx, cz + sz * hh), (cx + sx * hw, cz + sz * hh), (cx + sx * hw, cz)] if q % 2 == 0 else [(cx + sx * hw, cz), (cx + sx * hw, cz + sz * hh), (cx, cz + sz * hh)]
            pts = arc + cor
            area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1]))
            o.append(extrude(pts if area > 0 else pts[::-1], yg, yg + 0.006, gl[(i + q) % 3], "g"))
        o.append(cl.make_cylinder_detailed("c", r, 0.010, segments=20, bevel=0.0, center_bottom=(cx, yg + 0.004, cz), rotation=(math.radians(90), 0, 0), mat=gl[3 if i % 2 else 1]))
        o.append(cl.make_swept_tube("l", [(cx + r * math.cos(2 * math.pi * k / 20), yg - 0.005, cz + r * math.sin(2 * math.pi * k / 20)) for k in range(21)], 0.0055, ring_segs=5, cap_ends=False, mat=lead))
        for s in (-1, 1):
            o.append(bx((0.008, 0.012, hh - r), (cx, yg - 0.004, cz + s * (hh + r) / 2), lead, 0))
            o.append(bx((hw - r, 0.012, 0.008), (cx + s * (hw + r) / 2, yg - 0.004, cz), lead, 0))
    # 台: 丸みのある扉 3 枚、縦の真鍮の取っ手
    yf = -0.245
    o.append(bx((3.02, 0.49, 0.060), (0, -0.012, 0.03), w["x"], 0.010))
    o.append(bx((3.00, 0.49, 0.040), (0, -0.012, 0.44), w["x"], 0.014, 2))
    o.append(bx((2.92, 0.02, 0.36), (0, yf + 0.03, 0.24), w["x"], 0))
    for i in range(3):
        x = (i - 1) * 0.95
        o.append(bx((0.91, 0.028, 0.33), (x, yf + 0.006, 0.24), w["x"], 0.012, 2))
        for k in range(3):
            o.append(bx((0.80, 0.012, 0.014), (x, yf - 0.010, 0.155 + k * 0.085), w["x"], 0.004))
        o.append(bx((0.030, 0.022, 0.20), (x, yf - 0.014, 0.24), br, 0.006, 2))
    done(o, "shelf-stained", unwrap=lambda q: cl.unwrap_prop_uvs(q, island_margin=0.003))


def velvet_chair():
    """貝の形の背のビロードの椅子（松葉色）。縦に割った背、黒みの脚に真鍮の先"""
    w = Wood(*EBO, seed=12)
    cloth = pm.mat_fabric("velvet", color=lin("3f6148"), weave="linen", seed=9.0)
    br = pm.mat_metal("brass", kind="brass", seed=2.0)
    HS, R = 0.33, 0.225
    o = [cl.make_lathe("seat", [(0.0, HS - 0.040), (R - 0.020, HS - 0.040), (R, HS - 0.028), (R + 0.004, HS + 0.005), (R - 0.004, HS + 0.040), (R - 0.040, HS + 0.062), (R - 0.10, HS + 0.070), (0.0, HS + 0.072)], segments=40, mat=cloth, auto_smooth_deg=80)]
    o.append(cl.make_lathe("rim", [(R - 0.02, HS - 0.062), (R + 0.002, HS - 0.060), (R + 0.004, HS - 0.044), (R - 0.02, HS - 0.040)], segments=40, close_bottom=True, mat=br, auto_smooth_deg=40))
    # 背: 7 枚の縦の筒を扇に開く。背のまん中ほど高い
    N = 7
    for i in range(N):
        t = (i - (N - 1) / 2) / ((N - 1) / 2)
        a = math.radians(90 - t * 62)
        top = 0.775 - 0.135 * t * t
        d = Vector((math.cos(a), math.sin(a), 0))
        path = [d * 0.178 + Vector((0, 0, HS - 0.02)), d * 0.200 + Vector((0, 0, HS + 0.11)), d * 0.226 + Vector((0, 0, HS + (top - HS) * 0.60)), d * 0.243 + Vector((0, 0, top - 0.045)), d * 0.248 + Vector((0, 0, top - 0.010)), d * 0.249 + Vector((0, 0, top))]
        k = [0.062, 0.076, 0.092, 0.098, 0.078, 0.040]
        o.append(loft(path, [(v, 0.052 if j < 4 else (0.042 if j == 4 else 0.022)) for j, v in enumerate(k)], cloth, 0.40, up=tuple(d), name="ch", smooth=80))
    for s in (-1, 1):
        for q, sy in ((-0.150, -1), (0.150, 1)):
            x0, x1 = s * 0.140, s * 0.185
            y0, y1 = q, q * 1.28
            f = 0.20
            o.append(loft([(x0, y0, HS - 0.045), (x0 + (x1 - x0) * (1 - f), y0 + (y1 - y0) * (1 - f), HS * f)], [(0.034, 0.034), (0.022, 0.022)], w["z"], 0.3))
            o.append(loft([(x0 + (x1 - x0) * (1 - f), y0 + (y1 - y0) * (1 - f), HS * f), (x1, y1, 0)], [(0.0235, 0.0235), (0.018, 0.018)], br, 0.3))
    done(o, "velvet-chair", 512)


def gramophone_cabinet():
    """蓄音機と台。無地の真鍮のらっぱ（商標・文字なし）"""
    w = Wood(*EBO, seed=15)
    f = Wood("6a4230", "402517", seed=25)
    br = pm.mat_metal("brass", kind="aged_brass", color=lin("8a6c3a"), roughness=0.52, seed=2.0)  # 飾りなので、つやを落とす
    blk = pm.mat_ceramic("shellac", color=(0.012, 0.012, 0.014), glaze="glossy", seed=1.0)
    lab = pm.mat_paper("label", color=lin("8a3a3c"), seed=2.0)
    cream = pm.mat_fabric("grille", color=lin("b9a57c"), weave="canvas", seed=5.0)
    o = []
    W, D, H = 0.62, 0.44, 0.40
    # 台: 足・胴・両開きの扉（下は組子の布張り）
    o.append(bx((W + 0.03, D + 0.03, 0.034), (0, 0, H - 0.017), w["x"], 0.010, 2))
    o.append(bx((W, D, H - 0.12), (0, 0, 0.09 + (H - 0.12) / 2), w["z"], 0.010, 2))
    o.append(bx((W + 0.02, D + 0.02, 0.030), (0, 0, 0.095), w["x"], 0.008, 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(loft([(sx * (W / 2 - 0.035), sy * (D / 2 - 0.035), 0.09), (sx * (W / 2 - 0.022), sy * (D / 2 - 0.022), 0.0)], [(0.046, 0.046), (0.030, 0.030)], w["z"], 0.25))
        x, y = sx * 0.142, -D / 2 - 0.004
        o.append(bx((0.262, 0.020, 0.215), (x, y, 0.232), f["z"], 0.006, 2))
        o.append(bx((0.196, 0.006, 0.145), (x, y - 0.010, 0.232), cream, 0))
        for k in range(3):
            o.append(bx((0.008, 0.010, 0.145), (x + (k - 1) * 0.049, y - 0.013, 0.232), w["z"], 0))
        for z in (0.232,):
            o.append(bx((0.196, 0.010, 0.008), (x, y - 0.013, z), w["x"], 0))
        o.append(cl.make_lathe("knob", [(0.003, 0.024), (0.011, 0.020), (0.012, 0.013), (0.005, 0.006), (0.008, 0.0)], segments=10, center=(sx * 0.022, y - 0.010, 0.232), rotation=(math.radians(90), 0, 0), mat=br))
    # 本体
    o.append(bx((0.42, 0.36, 0.022), (0, 0, H + 0.011), w["x"], 0.007, 2))
    o.append(bx((0.38, 0.32, 0.105), (0, 0, H + 0.072), f["x"], 0.006, 2))
    o.append(bx((0.42, 0.36, 0.020), (0, 0, H + 0.134), w["x"], 0.007, 2))
    for sx in (-1, 1):
        for sy in (-1, 1):
            o.append(cl.make_cylinder_detailed("post", 0.013, 0.105, segments=10, bevel=0.002, center_bottom=(sx * 0.185, sy * 0.155, H + 0.021), mat=br))
    z = H + 0.144
    o.append(cl.make_lathe("disc", [(0.140, z + 0.004), (0.143, z + 0.008), (0.140, z + 0.012), (0.050, z + 0.0115)], segments=40, close_bottom=True, mat=blk, auto_smooth_deg=40))
    o.append(cl.make_lathe("label", [(0.050, z + 0.012), (0.0, z + 0.0125)], segments=24, mat=lab))
    o.append(cl.make_lathe("pin", [(0.005, z + 0.012), (0.004, z + 0.024), (0.0, z + 0.026)], segments=8, mat=br))
    # 腕とらっぱ
    b = Vector((0.135, 0.150, z))
    o.append(cl.make_cylinder_detailed("socket", 0.024, 0.05, segments=14, bevel=0.004, center_bottom=tuple(b), mat=br))
    arm = [b + Vector((0, 0, 0.04)), b + Vector((-0.005, 0.0, 0.085)), b + Vector((-0.030, -0.045, 0.105)), b + Vector((-0.060, -0.100, 0.085)), b + Vector((-0.075, -0.130, 0.035))]
    o.append(cl.make_swept_tube("tonearm", [tuple(p) for p in cl.catmull_rom_chain(arm, 4)], 0.0085, ring_segs=8, mat=br))
    o.append(cl.make_cylinder_detailed("head", 0.022, 0.014, segments=14, bevel=0.003, center_bottom=(b.x - 0.082, b.y - 0.130, z + 0.036), rotation=(0, math.radians(90), 0), mat=br))
    neck = [b + Vector((0, 0.0, 0.04)), b + Vector((0.010, 0.030, 0.13)), b + Vector((0.0, 0.035, 0.23)), b + Vector((-0.045, -0.005, 0.315)), b + Vector((-0.105, -0.075, 0.365))]
    o.append(cl.make_swept_tube("neck", [tuple(p) for p in cl.catmull_rom_chain(neck, 4)], [0.014 + 0.012 * k / 16 for k in range(len(cl.catmull_rom_chain(neck, 4)))], ring_segs=10, mat=br))
    # らっぱ: 花びらのように 9 つに波打つ口（幾何の波）
    S0 = neck[-1]
    d = Vector((-0.42, -0.86, 0.30)).normalized()
    u = d.cross(Vector((0, 0, 1))).normalized()
    v = u.cross(d)
    bm = bmesh.new()
    K, seg = [(0.0, 0.026), (0.06, 0.036), (0.12, 0.054), (0.17, 0.082), (0.205, 0.118), (0.228, 0.160), (0.238, 0.198)], 54
    for flip in (0, 1):  # 外と内
        rings = []
        for j, (l, r) in enumerate(K):
            wv = (j / (len(K) - 1)) ** 2.2
            rings.append([])
            for i in range(seg):
                a = 2 * math.pi * i / seg
                c = abs(math.cos(a * 4.5))
                rr = (r - 0.004 * flip) * (1 + 0.10 * wv * (c - 0.6))
                p = S0 + d * (l - 0.020 * wv * (1 - c) + 0.0 * flip) + u * rr * math.cos(a) + v * rr * math.sin(a)
                rings[-1].append(bm.verts.new(p))
        for p, q in zip(rings, rings[1:]):
            for i in range(seg):
                k = (p[i], p[(i + 1) % seg], q[(i + 1) % seg], q[i])
                bm.faces.new(k if not flip else k[::-1])
    o.append(cl.new_mesh_object("horn", bm, mat=br, auto_smooth_deg=60, weighted_normal=False))
    # 横の回し手
    o.append(cl.make_swept_tube("crank", [(0.205, -0.02, H + 0.075), (0.262, -0.02, H + 0.075), (0.266, -0.02, H + 0.070), (0.266, -0.02, H + 0.010), (0.270, -0.02, H + 0.004), (0.290, -0.02, H + 0.004)], 0.0055, ring_segs=6, mat=br))
    o.append(cl.make_lathe("grip", [(0.007, 0.0), (0.012, 0.012), (0.011, 0.034), (0.006, 0.044)], segments=10, center=(0.285, -0.02, H + 0.004), rotation=(0, math.radians(90), 0), close_bottom=True, close_top=True, mat=w["x"]))
    done(o, "gramophone-cabinet")


def stained_lamp():
    """色ガラスのかさの灯り。藤・琥珀・松葉の升を、鉛の線でつなぐ（幾何の割り付け）。灯りの中心は 1.33 m"""
    br = pm.mat_metal("bronze", kind="aged_brass", color=lin("6d5233"), seed=2.0)
    lead = pm.mat_metal("lead", kind="dark_steel", color=lin("2c2624"), roughness=0.5, seed=4.0)
    Z0, Z1 = 1.215, 1.50
    prof = [(0.285, Z0), (0.284, Z0 + 0.045), (0.262, Z0 + 0.115), (0.218, Z0 + 0.180), (0.150, Z0 + 0.235), (0.070, Z0 + 0.275)]
    stops = ((0.0, 0.62), (0.45, 1.0), (1.0, 0.72))
    gl = [paper_glow("glass_" + h, Z0, Z1, None, g, stops, base=pm.mat_ceramic("glass_" + h, color=lin(h), glaze="glossy", seed=5.0 + i)) for i, (h, g) in enumerate((("6f58a0", 0.95), ("d08a2c", 0.80), ("3f8058", 0.90), ("e0b868", 0.70)))]
    N = 16
    rows = ((2, 1, 2, 1), (0, 0, 1, 0), (1, 0, 3, 0), (3, 3, 0, 3), (1, 1, 1, 1))
    bm = [bmesh.new() for _ in gl]
    P = lambda j, i: (prof[j][0] * math.cos(2 * math.pi * i / (2 * N)), prof[j][0] * math.sin(2 * math.pi * i / (2 * N)), prof[j][1])
    for j in range(5):
        for i in range(N):
            b = bm[rows[j][i % 4]]
            q = [b.verts.new(P(*k)) for k in ((j, 2 * i), (j, 2 * i + 1), (j, 2 * i + 2), (j + 1, 2 * i + 2), (j + 1, 2 * i + 1), (j + 1, 2 * i))]
            b.faces.new((q[0], q[1], q[4], q[5]))
            b.faces.new((q[1], q[2], q[3], q[4]))
    o = [cl.new_mesh_object("glass", b, mat=m, auto_smooth_deg=40, weighted_normal=False) for b, m in zip(bm, gl)]
    for i in range(N):
        o.append(cl.make_swept_tube("rib", [P(j, 2 * i) for j in range(6)], 0.0040, ring_segs=5, mat=lead))
    for j in range(6):
        o.append(cl.make_swept_tube("ring", [P(j, i) for i in range(2 * N + 1)], 0.0085 if j == 0 else 0.0040, ring_segs=6 if j == 0 else 5, cap_ends=False, mat=lead))
    o.append(cl.make_lathe("cap", [(0.074, Z1 - 0.012), (0.066, Z1 + 0.004), (0.030, Z1 + 0.014), (0.012, Z1 + 0.024), (0.018, Z1 + 0.040), (0.012, Z1 + 0.056), (0.002, Z1 + 0.066)], segments=20, mat=br))
    o.append(cl.make_lathe("base", [(0.165, 0.0), (0.170, 0.012), (0.158, 0.026), (0.110, 0.036), (0.090, 0.052), (0.050, 0.070), (0.028, 0.105), (0.022, 0.150)], segments=36, close_bottom=True, mat=br, auto_smooth_deg=40))
    for k in range(12):
        a = 2 * math.pi * k / 12
        o.append(loft([(0.150 * math.cos(a), 0.150 * math.sin(a), 0.028), (0.090 * math.cos(a), 0.090 * math.sin(a), 0.056), (0.040 * math.cos(a), 0.040 * math.sin(a), 0.090)], [(0.020, 0.010), (0.014, 0.010), (0.008, 0.008)], br, 0.3, up=(-math.sin(a), math.cos(a), 0)))
    o.append(cl.make_lathe("pole", [(0.022, 0.140), (0.028, 0.155), (0.014, 0.175), (0.013, 0.55), (0.022, 0.570), (0.028, 0.60), (0.022, 0.630), (0.013, 0.650), (0.012, 1.08), (0.020, 1.10), (0.026, 1.125), (0.014, 1.15), (0.010, 1.48)], segments=14, mat=br, auto_smooth_deg=40))
    for k in range(2):
        s = 1 if k else -1
        o.append(cl.make_swept_tube("pull", [(s * 0.085, -0.05, Z0 + 0.03), (s * 0.085, -0.05, Z0 - 0.065)], 0.0022, ring_segs=5, mat=br))
        o.append(cl.make_lathe("drop", [(0.002, 0.014), (0.007, 0.006), (0.006, 0.0), (0.001, -0.004)], segments=8, center=(s * 0.085, -0.05, Z0 - 0.078), mat=br))
    done(o, "stained-lamp", 512)


def rug_deco():
    """丸い敷物。墨の地に、生成りの扇の重なり（アールデコの幾何）"""
    R, px = 1.75, 1024
    x, y = rug_grid(px, R, R)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    n = noise(px, px, 48, 9, 3)
    ink, ki, am, wi = rgb("35353b"), rgb("d8cfbd"), rgb("b98f55"), rgb("7d6c9a")
    col = np.broadcast_to(ink, (px, px, 3)).copy()
    h = np.zeros((px, px), np.float32)

    def lay(c, m):
        nonlocal col, h
        col = mix(col, c, m.astype(np.float32))
        h = np.maximum(h, m.astype(np.float32))
    aa = 0.0035
    thin = lambda d, w: step(w / 2 + aa, w / 2 - aa, np.abs(d))
    # 扇の輪を 3 段（外から内へ。1/4 に 5・4・3 枚。鏡写しの継ぎ目は扇の切れ目に合わせる）
    for r0, r1, k in ((1.10, 1.58, 5), (0.66, 1.06, 4), (0.26, 0.62, 3)):
        u = np.mod(a / (math.pi / 2) * k, 1) - 0.5
        wdt = (math.pi / 2) / k
        X, Y = r * np.sin(u * wdt), r * np.cos(u * wdt) - r0
        d = np.hypot(X, Y)
        L = r1 - r0
        ha = r0 * wdt / 2
        body = (r > r0) & (r < r1)
        ang = np.arctan2(X, np.maximum(Y, 1e-4))
        fan = body & (d < L)
        for f, c, w in ((0.985, ki, 0.014), (0.80, ki, 0.008), (0.52, am, 0.010)):
            lay(c, thin(d - L * f, w) * body)
        ray = np.abs(np.mod(ang / math.radians(24) + 0.5, 1) - 0.5) * math.radians(24) * d
        lay(ki, thin(ray, 0.009) * fan * (d > L * 0.52) * (d < L * 0.80))
        lay(wi, step(L * 0.30 + aa, L * 0.30 - aa, d) * body * 0.8)
        lay(am, thin(d - L * 0.30, 0.008) * body)
        edge = np.abs(np.abs(u) - 0.5) * wdt * r
        lay(ki, thin(edge, 0.010) * body)
    for c, w in ((1.62, 0.016), (1.665, 0.008), (1.08, 0.012), (0.64, 0.012), (0.24, 0.012)):
        lay(ki, thin(r - c, w))
    ray = np.abs(np.mod(a / (math.pi / 2) * 6 + 0.5, 1) - 0.5) * (math.pi / 12) * r
    lay(am, thin(ray, 0.010) * (r < 0.20) * (r > 0.07))
    f = 2 * math.pi / 0.016
    weave = np.sin(x * f) * np.sin(y * f)
    col = col * (1 + 0.06 * weave[..., None] + 0.22 * (n - 0.5)[..., None])
    hem = step(1.700, 1.705, r)
    col = calm(mix(col, rgb("232328"), hem), 0.60, "4b4552")
    painted(rug_mesh(R, R, rnd=64), "rug-deco", col.astype(np.float32), (0.5 + 0.16 * weave + 0.22 * h).astype(np.float32), rough=0.95, depth=1.6, data_div=4)


def wall_stained_window():
    """奥の壁の、扇の形の色ガラスの窓。藤・琥珀・松葉の 3 色だけ。床から 2.02 m より上で、灯りの後ろは無地。絵は扇だけ（まわりは壁の色）"""
    CX, CZ, R, PW, PH = -0.05, 2.02, 1.72, 2048, 1024
    E_, Z1 = R + 0.10, CZ + R + 0.10
    Z0 = CZ - 0.10
    zz, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    x, z = (xx + 0.5) / PW * 2 * E_ - E_ + CX, Z1 - (zz + 0.5) / PH * (Z1 - Z0)
    n1, n2, n3 = noise(PH, PW, 7, 5, 5), noise(PH, PW, 50, 6, 3), noise(PH, PW, (40, 9), 7, 3)
    r, a = np.hypot(x - CX, z - CZ), np.arctan2(z - CZ, x - CX)
    cs = [rgb("9a85bd"), rgb("d8a955"), rgb("7fa58c")]
    pale = [rgb("c9bcdc"), rgb("efd9a6"), rgb("b9cfbd")]
    col = np.zeros((PH, PW, 3), np.float32) + rgb("d9c79c")
    lead = np.zeros((PH, PW), np.float32)
    aa = 0.0022
    thin = lambda d, w: step(w / 2 + aa, w / 2 - aa, np.abs(d))
    edges = (0.20, 0.52, 0.98, 1.48, 1.72)
    counts = (6, 12, 12, 24)
    for j, (r0, r1, k) in enumerate(zip(edges, edges[1:], counts)):
        t = np.clip(a / math.pi, 0, 0.99999) * k
        idx, u = np.floor(t).astype(int), np.mod(t, 1) - 0.5
        band = (r >= r0) & (r < r1)
        rnd = np.random.default_rng(30 + j).random(k).astype(np.float32)
        base = np.stack([cs[(i + j) % 3] for i in range(k)])[idx]
        alt = np.stack([pale[(i + j + 1) % 3] for i in range(k)])[idx]
        v = (r - r0) / (r1 - r0)
        c = base
        if j in (1, 2):  # 花びらではなく、山形の割り: 上のとがった弧の外は淡い色
            arc = v - (1 - (np.abs(u) * 2) ** 1.8) * 0.86
            c = np.where((arc > 0)[..., None], alt, base)
            lead = np.maximum(lead, thin(arc * (r1 - r0) * 0.62, 0.013) * band)
            inner = v - (1 - (np.abs(u) * 2) ** 1.8) * 0.45
            if j == 2:
                c = np.where((inner < 0)[..., None], alt, c)
                lead = np.maximum(lead, thin(inner * (r1 - r0) * 0.8, 0.010) * band)
        c = c * (0.86 + 0.28 * rnd[idx])[..., None]
        col = np.where(band[..., None], c, col)
        lead = np.maximum(lead, thin((np.abs(u) - 0.5) * math.pi / k * r, 0.014) * band)
    for q, w in zip(edges, (0.030, 0.018, 0.022, 0.022, 0.030)):
        lead = np.maximum(lead, thin(r - q, w))
    core = r < edges[0]
    col = np.where(core[..., None], rgb("f1d48c"), col)
    # ガラスのむら: 流れる筋と、気泡
    col = col * (0.80 + 0.34 * n1 + 0.16 * (n3 - 0.5) + 0.10 * (n2 - 0.5))[..., None]
    glow = np.clip(1.08 - 0.30 * r / R, 0, 1.2)  # 下のまん中ほど明るい（外の光）
    lc = rgb("2a1f1e") * (0.9 + 0.3 * n2)[..., None]
    col = np.clip(col, 0, 1)
    glass = 1 - lead
    em = col * (glass * glow * 0.20)[..., None]
    col = col * 0.66 * glass[..., None] + lc * lead[..., None]
    # 枠の木（外側と下の台）
    wood = mix(np.broadcast_to(rgb("4a3022"), (PH, PW, 3)).copy(), rgb("35201a"), noise(PH, PW, (60, 5), 11, 4))
    fr = np.maximum(step(R - 0.002, R + 0.002, r), step(CZ + 0.002, CZ - 0.002, z))
    col = col * (1 - fr[..., None]) + wood * fr[..., None]
    em = em * (1 - fr)[..., None]
    lead = lead * (1 - fr)
    # 形: 半円の面・弧の枠・下の台
    N = 48
    pts = [(CX + (R + 0.02) * math.cos(math.pi * k / N), CZ + (R + 0.02) * math.sin(math.pi * k / N)) for k in range(N + 1)]
    o = [extrude(pts, -0.012, 0.0, None, "glass")]
    bm = bmesh.new()
    prof = ((R - 0.030, -0.010), (R - 0.030, -0.040), (R - 0.018, -0.052), (R + 0.066, -0.052), (R + 0.078, -0.040), (R + 0.078, 0.0))
    rings = [[bm.verts.new((CX + q * math.cos(math.pi * k / N), y, CZ + q * math.sin(math.pi * k / N))) for q, y in prof] for k in range(N + 1)]
    for p, q in zip(rings, rings[1:]):
        for k in range(5):
            bm.faces.new((p[k], q[k], q[k + 1], p[k + 1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o.append(cl.new_mesh_object("arch", bm, auto_smooth_deg=30, weighted_normal=False))
    o.append(bx((2 * (R + 0.095), 0.085, 0.075), (CX, -0.0425, CZ - 0.030), None, 0.010, 2))
    ob = join(o)
    planar_uv(ob, CX - E_, CX + E_, Z0, Z1)
    # 枠の内側の面（ガラスの上に張り出す所）は、枠の木の色を見る
    uv = ob.data.uv_layers[0]
    for p in ob.data.polygons:
        if min(ob.data.vertices[i].co.y for i in p.vertices) < -0.013:
            for li, vi in zip(p.loop_indices, p.vertices):
                c = ob.data.vertices[vi].co
                d = math.hypot(c.x - CX, c.z - CZ)
                if c.z > CZ - 0.001 and d < R + 0.012:
                    k = (R + 0.014) / max(d, 1e-4)
                    uv.data[li].uv = ((CX + (c.x - CX) * k - (CX - E_)) / (2 * E_), (CZ + (c.z - CZ) * k - Z0) / (Z1 - Z0)) if d > 1.0 else (0.5, 0.02)
    em2 = em.reshape(PH // 2, 2, PW // 2, 2, 3).mean((1, 3))
    painted(ob, "wall-stained-window", col.astype(np.float32), (0.5 + 0.35 * lead + 0.12 * n1 * glass).astype(np.float32), rough=(0.66 - 0.04 * np.maximum(lead, fr)).astype(np.float32), metal=0.0, depth=1.6, data_div=4, emit=em2.astype(np.float32))


run({"shelf-stained": shelf_stained, "velvet-chair": velvet_chair, "gramophone-cabinet": gramophone_cabinet, "stained-lamp": stained_lamp, "rug-deco": rug_deco, "wall-stained-window": wall_stained_window})
