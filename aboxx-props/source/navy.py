# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""ネイビーの部屋（洋・書斎）の家具。使い方: blender -b --factory-startup -P navy.py -- <出力フォルダ> [名前,...]（環境変数 CC0_PROPS_SRC。propkit.py の説明）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *

MAHO = ("7a4526", "4b2614")  # マホガニー。棚・机・椅子


def shelf_cornice():
    """コーニスと付け柱の本棚の枠。棚板の高さは TopRoom の棚と同じ。台は鏡板の引き戸、真鍮のつまみ"""
    w = Wood(*MAHO, seed=5)
    f = Wood("87502e", "572f19", seed=19)
    br = pm.mat_metal("brass", kind="brass", seed=2.0)
    o = []
    for s in (-1, 1):
        o.append(bx((0.09, 0.44, 2.55), (s * 1.405, 0, 1.275), w["z"], 0.004))
        # 付け柱: 縦溝 3 本・柱頭・柱脚
        x = s * 1.392
        o.append(bx((0.135, 0.030, 2.06), (x, -0.232, 1.50), w["z"], 0.004))
        for k in range(4):
            o.append(bx((0.017, 0.016, 1.80), (x + (k - 1.5) * 0.032, -0.252, 1.49), w["z"], 0.006, 2))
        for z, a, h in ((2.475, 0.165, 0.05), (2.435, 0.150, 0.03), (0.515, 0.150, 0.03), (0.480, 0.165, 0.045)):
            o.append(bx((a, 0.056 + (a - 0.15) * 0.8, h), (x, -0.240, z), w["x"], 0.006))
    # コーニス: 段々に張り出す
    for a, d, z, h, b in ((2.98, 0.500, 2.575, 0.055, 0.006), (3.05, 0.530, 2.622, 0.045, 0.014), (3.14, 0.570, 2.668, 0.050, 0.020), (3.22, 0.610, 2.712, 0.040, 0.008)):
        o.append(bx((a, d, h), (0, -0.02, z), w["x"], b, 2))
    for i in range(37):  # 歯の飾り
        o.append(bx((0.042, 0.022, 0.030), (-1.44 + i * 0.08, -0.278, 2.584), w["z"], 0))
    for z in (0.46, 1.2, 1.94):
        o.append(bx((2.74, 0.44, 0.07), (0, 0, z), w["x"], 0.008))
        o.append(bx((2.72, 0.014, 0.018), (0, -0.224, z), f["x"], 0.004))
    yf = -0.245
    o.append(bx((3.04, 0.50, 0.075), (0, -0.015, 0.0375), w["x"], 0.012, 2))
    o.append(bx((3.02, 0.50, 0.040), (0, -0.015, 0.442), w["x"], 0.012, 2))
    o.append(bx((2.92, 0.03, 0.36), (0, yf + 0.03, 0.25), w["x"], 0))
    for i in range(4):  # 鏡板の扉
        x = -1.08 + i * 0.72
        for s in (-1, 1):
            o.append(bx((0.055, 0.024, 0.325), (x + s * 0.315, yf + 0.006, 0.248), w["z"], 0.004))
            o.append(bx((0.58, 0.024, 0.055), (x, yf + 0.006, 0.248 + s * 0.135), w["x"], 0.004))
        o.append(bx((0.50, 0.018, 0.155), (x, yf + 0.010, 0.248), f["x"], 0.012, 1))
        o.append(cl.make_lathe("knob", [(0.004, 0.030), (0.015, 0.026), (0.017, 0.018), (0.008, 0.010), (0.011, 0.0)], segments=12, center=(x + (0.315 if i % 2 == 0 else -0.315), yf - 0.006, 0.248), rotation=(math.radians(90), 0, 0), mat=br))
    done(o, "shelf-cornice", unwrap=lambda q: cl.unwrap_prop_uvs(q, island_margin=0.003))


def pedestal_table():
    """1 本脚の丸机。象眼の輪のある天板、ろくろの柱、猫脚 3 本"""
    w = Wood(*MAHO, seed=8)
    inlay = Wood("c79a5e", "a5763f", seed=23)
    H = 0.54
    o = [cl.make_lathe("top", [(0.44, H - 0.045), (0.500, H - 0.043), (0.520, H - 0.032), (0.522, H - 0.022), (0.512, H - 0.018), (0.532, H - 0.013), (0.540, H - 0.006), (0.535, H)], segments=64, close_bottom=True, close_top=True, mat=w["x"], auto_smooth_deg=30)]
    for r, t in ((0.462, 0.011), (0.436, 0.004)):
        o.append(cl.make_lathe("inlay", [(r - t, H + 0.0004), (r, H + 0.0006)], segments=64, mat=inlay["x"]))
    o.append(cl.make_lathe("column", [(0.15, H - 0.045), (0.150, H - 0.062), (0.075, H - 0.080), (0.046, H - 0.100), (0.058, H - 0.112), (0.044, H - 0.126), (0.036, 0.350), (0.040, 0.320), (0.062, 0.275), (0.072, 0.240), (0.064, 0.212), (0.044, 0.196), (0.062, 0.184), (0.062, 0.172), (0.054, 0.160), (0.058, 0.095), (0.040, 0.080), (0.012, 0.070)], segments=28, close_bottom=True, mat=w["z"], auto_smooth_deg=40))
    for k in range(3):
        a = math.radians(90 + 120 * k + 180)
        d = Vector((math.cos(a), math.sin(a), 0))
        q = [(0.040, 0.128, 0.050, 0.075), (0.110, 0.150, 0.046, 0.066), (0.180, 0.135, 0.040, 0.054), (0.250, 0.085, 0.034, 0.042), (0.310, 0.040, 0.032, 0.034), (0.355, 0.022, 0.046, 0.032), (0.385, 0.016, 0.044, 0.026)]
        side = Vector((-d.y, d.x, 0))
        o.append(loft([d * r + Vector((0, 0, z)) for r, z, *_ in q], [(b, h) for *_, h, b in [(r, z, h, b) for r, z, b, h in q]], w["x"], 0.28, up=tuple(side)))
    done(o, "pedestal-table")


def balloon_chair():
    """風船の形の背の椅子。臙脂の丸い座、前は猫脚"""
    w = Wood("a9714a", "7c4a2c", seed=11)  # 棚の台と同じ赤茶だと、背の輪が溶ける
    cloth = pm.mat_fabric("seat", color=(0.150, 0.016, 0.020), weave="canvas", seed=11.0)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    HS, R = 0.335, 0.245
    o = [cl.make_lathe("rail", [(R - 0.03, HS - 0.052), (R - 0.004, HS - 0.052), (R, HS - 0.044), (R - 0.004, HS - 0.028), (R + 0.004, HS - 0.010), (R + 0.002, HS), (R - 0.03, HS)], segments=40, close_bottom=True, close_top=True, mat=w["x"], auto_smooth_deg=40)]
    o.append(cl.make_lathe("seat", [(R - 0.006, HS - 0.004), (R + 0.002, HS + 0.014), (R - 0.008, HS + 0.036), (R - 0.040, HS + 0.054), (R - 0.10, HS + 0.066), (0.0, HS + 0.072)], segments=40, mat=cloth, auto_smooth_deg=80))
    o.append(cl.make_swept_tube("piping", [((R + 0.001) * math.cos(2 * math.pi * k / 40), (R + 0.001) * math.sin(2 * math.pi * k / 40), HS + 0.004) for k in range(41)], 0.0045, ring_segs=6, cap_ends=False, mat=br))
    for s in (-1, 1):
        # 前の猫脚
        d = Vector((s * 0.62, -0.78, 0))
        q = [(0.196, HS - 0.030, 0.050), (0.214, HS - 0.085, 0.050), (0.206, 0.170, 0.036), (0.196, 0.075, 0.026), (0.206, 0.030, 0.028), (0.222, 0.012, 0.040), (0.224, 0.0, 0.034)]
        o.append(loft([d * r + Vector((0, 0, z)) for r, z, _ in q], [(t, t) for *_, t in q], w["z"], 0.3))
        # 後ろの脚（外へ反る）から、背の輪へ
        o.append(loft([(s * 0.165, 0.205, 0.0), (s * 0.150, 0.178, 0.12), (s * 0.140, 0.165, HS - 0.02), (s * 0.115, 0.178, HS + 0.08), (s * 0.098, 0.186, HS + 0.13)], [(0.030, 0.030), (0.032, 0.032), (0.036, 0.034), (0.030, 0.026), (0.028, 0.024)], w["z"], 0.3))

    def hoop(a):
        r = math.radians(a)
        c, s = math.cos(r), math.sin(r)
        k = 1.0 + 0.10 * s  # 上が広い
        z = 0.605 + 0.180 * s
        return Vector((0.192 * c * k, 0.186 + (z - 0.42) * 0.16, z))
    pts = [hoop(a) for a in range(-90, 271, 9)]
    o.append(cl.make_swept_tube("hoop", [tuple(p) for p in pts], [0.0155 + 0.0065 * max(0.0, math.sin(math.radians(a))) ** 2 for a in range(-90, 271, 9)], ring_segs=8, cap_ends=False, mat=w["x"]))
    # まん中の横木: ゆるい弓なりの 2 本で、小さな楕円の輪をはさむ
    y = lambda z: 0.186 + (z - 0.42) * 0.16
    for z, up_ in ((0.640, 1), (0.560, -1)):
        x1 = 0.190 if up_ > 0 else 0.176
        q = [(-1 + 2 * k / 12) for k in range(13)]
        o.append(loft([(x1 * u, y(z), z + up_ * 0.022 * u * u) for u in q], [(0.013, 0.013 + 0.006 * (1 - u * u)) for u in q], w["x"], 0.25))
    ov = [(0.052 * math.cos(2 * math.pi * k / 24), y(0.60 + 0.036 * math.sin(2 * math.pi * k / 24)) - 0.002, 0.60 + 0.036 * math.sin(2 * math.pi * k / 24)) for k in range(25)]
    o.append(cl.make_swept_tube("oval", ov, 0.0065, ring_segs=6, cap_ends=False, mat=w["x"]))
    done(o, "balloon-chair", 512)


def wing_chair():
    """袖のある安楽椅子。深緑の張りぐるみ、背のボタン、臙脂の小さなクッション"""
    w = Wood("5a3018", "331a0c", seed=16)
    g = pm.mat_fabric("green", color=lin("44564b"), weave="canvas", seed=9.0)
    red = pm.mat_fabric("red", color=(0.150, 0.016, 0.020), weave="canvas", seed=11.0)
    cord = pm.mat_fabric("cord", color=(0.62, 0.55, 0.42), weave="canvas", seed=19.0)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    o = []
    o.append(soft(bx((0.58, 0.56, 0.15), (0, 0.02, 0.235), g, 0), 0.030, 3))
    o.append(cl.make_cushion("seat", (0.475, 0.50, 0.115), (0, -0.035, 0.365), crown=0.022, divs=(12, 12, 4), corner_round=0.10, mat=g))
    # 背: 上の角が丸い板を、少し寝かせる
    prof = [(-0.255, 0.0), (0.255, 0.0), (0.262, 0.42), (0.240, 0.500), (0.180, 0.545), (0.09, 0.568), (0.0, 0.574), (-0.09, 0.568), (-0.180, 0.545), (-0.240, 0.500), (-0.262, 0.42)]
    o.append(put(soft(extrude(prof, -0.055, 0.055, g, "back"), 0.034, 3), (0, 0.235, 0.30), rx=-9))
    for s in (-1, 1):
        # 袖: 横から見た形（前へ張り出して、ひじ掛けへ流れる）
        wing = [(-0.055, 0.0), (0.24, 0.0), (0.248, 0.50), (0.240, 0.560), (0.212, 0.598), (0.168, 0.610), (0.122, 0.594), (0.086, 0.555), (0.062, 0.495), (0.046, 0.42), (0.026, 0.345), (-0.008, 0.275), (-0.055, 0.225)]
        m = soft(extrude(wing, -0.030, 0.030, g, "wing"), 0.022, 3)
        o.append(put(m, (s * 0.300, 0.06, 0.24), rz=90 + s * 5))
        # ひじ掛け: 巻いた前
        o.append(soft(bx((0.075, 0.46, 0.26), (s * 0.305, -0.045, 0.345), g, 0), 0.020, 2))
        o.append(cl.make_swept_tube("roll", [(s * 0.312, -0.288, 0.480), (s * 0.312, -0.270, 0.480), (s * 0.312, 0.06, 0.482), (s * 0.306, 0.17, 0.486)], [0.046, 0.054, 0.052, 0.034], ring_segs=14, mat=g))
        o.append(cl.make_cylinder_detailed("boss", 0.012, 0.004, segments=12, bevel=0.0015, center_bottom=(s * 0.312, -0.290, 0.480), rotation=(math.radians(90), 0, 0), mat=br))
        # 脚
        q = [(0.0, 0.17, 0.054), (0.012, 0.12, 0.052), (0.004, 0.05, 0.032), (0.010, 0.018, 0.036), (0.014, 0.0, 0.042)]
        o.append(loft([(s * (0.250 + a), -0.215 - a, z) for a, z, _ in q], [(t, t) for *_, t in q], w["z"], 0.3))
        o.append(loft([(s * 0.235, 0.245, 0.17), (s * 0.240, 0.290, 0.0)], [(0.042, 0.042), (0.032, 0.032)], w["z"], 0.25))
        # 鋲
        for k in range(9):
            o.append(cl.make_cylinder_detailed("nail", 0.0055, 0.003, segments=6, bevel=0.0, center_bottom=(s * (0.03 + 0.058 * k) if k < 5 else s * 0.262, -0.2595, 0.176 if k < 5 else 0.176 + 0.03 * (k - 4)), rotation=(math.radians(90), 0, 0), mat=br))
    # 背のボタン
    for z, xs in ((0.56, (-0.12, 0.0, 0.12)), (0.68, (-0.06, 0.06)), (0.79, (-0.12, 0.0, 0.12))):
        for x in xs:
            y = 0.235 - 0.0565 + (z - 0.30) * math.sin(math.radians(9))
            o.append(cl.make_lathe("button", [(0.013, 0.0), (0.011, 0.006), (0.0, 0.009)], segments=10, center=(x, y, z), rotation=(math.radians(90 - 9), 0, 0), mat=g))
    # 臙脂の小さなクッション
    c = cl.make_cushion("small", (0.29, 0.29, 0.085), (0, 0, 0), crown=0.030, divs=(10, 10, 4), corner_round=0.06, mat=red)
    parts = [put(c, (0.03, 0.105, 0.545), rx=74, rz=0, ry=8)]
    o += parts
    done(o, "wing-chair")


def brass_floor_lamp():
    """真鍮の柱と、ひだのあるかさ。灯りの中心は 1.38 m"""
    br = pm.mat_metal("brass", kind="brass", seed=2.0)
    trim = pm.mat_fabric("trim", color=lin("b9935a"), weave="canvas", seed=7.0)
    Z0, Z1, R0, R1, N = 1.24, 1.53, 0.245, 0.135, 36
    glow = paper_glow("shade", Z0, Z1, (0.90, 0.80, 0.62), 1.25, ((0.0, 0.62), (0.5, 1.0), (1.0, 0.55)))
    bm = bmesh.new()
    rings = []
    for j in range(4):
        t = j / 3
        r = R0 + (R1 - R0) * t - 0.012 * math.sin(math.pi * t)
        rings.append([bm.verts.new(((r + (0.0045 if i % 2 else -0.0045)) * math.cos(math.pi * i / N), (r + (0.0045 if i % 2 else -0.0045)) * math.sin(math.pi * i / N), Z0 + (Z1 - Z0) * t)) for i in range(2 * N)])
    for a, b in zip(rings, rings[1:]):
        for i in range(2 * N):
            bm.faces.new((a[i], a[(i + 1) % (2 * N)], b[(i + 1) % (2 * N)], b[i]))
    o = [cl.new_mesh_object("shade", bm, mat=glow, auto_smooth_deg=20)]
    for z, r in ((Z0, R0), (Z1, R1)):
        o.append(cl.make_swept_tube("trim", [(r * math.cos(2 * math.pi * k / 36), r * math.sin(2 * math.pi * k / 36), z) for k in range(37)], 0.0085, ring_segs=6, cap_ends=False, mat=trim))
    o.append(cl.make_lathe("base", [(0.150, 0.0), (0.155, 0.010), (0.148, 0.022), (0.105, 0.030), (0.098, 0.040), (0.060, 0.052), (0.028, 0.080), (0.020, 0.110)], segments=40, close_bottom=True, mat=br, auto_smooth_deg=40))
    pole = [(0.020, 0.100), (0.026, 0.115), (0.013, 0.130), (0.0125, 0.62), (0.022, 0.635), (0.026, 0.655), (0.022, 0.675), (0.0125, 0.690), (0.0115, 1.17), (0.024, 1.185), (0.030, 1.205), (0.018, 1.225), (0.012, 1.24), (0.006, 1.56)]
    o.append(cl.make_lathe("pole", pole, segments=16, mat=br, auto_smooth_deg=40))
    o.append(cl.make_lathe("finial", [(0.008, Z1 + 0.015), (0.016, Z1 + 0.026), (0.018, Z1 + 0.038), (0.010, Z1 + 0.052), (0.002, Z1 + 0.066)], segments=12, mat=br))
    for k in range(3):
        a = math.radians(120 * k + 30)
        o.append(cl.make_swept_tube("spider", [(0.006 * math.cos(a), 0.006 * math.sin(a), Z1 + 0.012), (R1 * math.cos(a), R1 * math.sin(a), Z1 - 0.002)], 0.003, ring_segs=5, mat=br))
    o.append(cl.make_swept_tube("chain", [(0.10, -0.06, Z0 + 0.02), (0.10, -0.06, Z0 - 0.09)], 0.0022, ring_segs=5, mat=br))
    o.append(cl.make_lathe("drop", [(0.002, 0.018), (0.007, 0.008), (0.006, 0.0), (0.001, -0.004)], segments=8, center=(0.10, -0.06, Z0 - 0.105), mat=br))
    done(o, "brass-floor-lamp", 512)


def rug_medallion():
    """幾何模様の四角い敷物。段々の八角のまん中飾り・四隅・菱の縁"""
    W, D, px = 1.65, 1.15, 512
    x, y = rug_grid(px, W, D)
    n = noise(px, px, 40, 8, 3)
    iv, nv, rd, gd = rgb("cdbc96"), rgb("34506e"), rgb("8a3a3c"), rgb("b98f55")
    q = 0.013  # 織りの升。斜めの線はこの段で刻む
    X, Y = (np.floor(x / q) + 0.5) * q, (np.floor(y / q) + 0.5) * q
    col = np.broadcast_to(iv, (px, px, 3)).copy()
    put_ = lambda c, m: mix(col, c, m.astype(np.float32))
    oct_ = lambda kx: np.maximum(np.maximum(X / kx, Y), (X / kx + Y) * 0.72)
    # 地の小さな菱
    gx, gy = np.abs(np.mod(X + 0.13, 0.26) - 0.13), np.abs(np.mod(Y + 0.13, 0.26) - 0.13)
    col = put_(gd, (gx + gy < 0.05))
    # まん中飾り
    m = oct_(1.45)
    for r, c in ((0.66, nv), (0.60, iv), (0.575, rd), (0.42, gd), (0.40, nv), (0.27, iv), (0.245, rd), (0.12, iv), (0.075, nv)):
        col = put_(c, m < r)
    col = put_(iv, (np.abs(np.mod(X + Y, 0.156) - 0.078) < 0.018) & (m < 0.545) & (m > 0.45))
    col = put_(gd, (np.abs(np.mod(X - Y, 0.156) - 0.078) < 0.018) & (m < 0.36) & (m > 0.29))
    # 四隅
    k = (W - 0.24 - X) / 1.2 + (D - 0.24 - Y)
    for r, c in ((0.40, nv), (0.35, iv), (0.33, rd), (0.17, nv), (0.10, iv)):
        col = put_(c, k < r)
    # 縁: 角で折り返す、菱の帯
    e = np.minimum(W - X, D - Y)
    along = np.where(W - X < D - Y, Y, X)
    col = put_(nv, e < 0.235)
    b = np.abs(np.mod(along + 0.104, 0.208) - 0.104) + np.abs(e - 0.13)
    col = put_(iv, (b < 0.092) & (e < 0.235))
    col = put_(rd, (b < 0.060) & (e < 0.235))
    col = put_(gd, (b < 0.026) & (e < 0.235))
    col = put_(iv, ((np.abs(e - 0.234) < q * 1.1) | (np.abs(e - 0.026) < q * 1.1)))
    f = 2 * math.pi / 0.013
    weave = np.sin(x * f) * np.sin(y * f)
    col = col * (1 + 0.05 * weave[..., None] + 0.24 * (n - 0.5)[..., None])
    col = calm(col, 0.62, "7d6f62")
    painted(rug_mesh(W, D), "rug-medallion", col.astype(np.float32), (0.5 + 0.2 * weave).astype(np.float32), rough=0.95, depth=1.4)


def wall_star_chart():
    """奥の壁の星図。紺の地に、金の輪・目盛り・星をつなぐ線。灯りのまわりは無地。絵は腰壁の上だけ（床から 0.55〜3.8 m）"""
    X, Z0, Z1, PW, PH = 2.7, 0.55, 3.8, 2048, 1024
    zz, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    x, z = (xx + 0.5) / PW * 2 * X - X, Z1 - (zz + 0.5) / PH * (Z1 - Z0)
    n1, n2 = noise(PH, PW, 4, 3, 5), noise(PH, PW, 70, 4, 3)
    C = (-0.05, 2.55)
    r, a = np.hypot(x - C[0], z - C[1]), np.arctan2(z - C[1], x - C[0])
    base = rgb("17264a")
    col = np.broadcast_to(base, (PH, PW, 3)).copy()
    # 端は壁の色のまま（横の壁とつながる）。中ほどに、うすい天の川
    edge = step(2.7, 1.9, np.abs(x)) * step(3.8, 3.3, z) * step(0.55, 1.0, z)
    mw = np.exp(-((((z - 2.2) - 0.45 * (x + 0.2)) / 0.42) ** 2))
    col = mix(col, rgb("37497a"), mw * edge * (0.15 + 0.9 * n1) * 0.75)
    line = np.zeros((PH, PW), np.float32)
    aa = 0.0028  # 1 画素ぶんのぼかし（細い線のちらつき止め）
    thin = lambda d, w: step(w / 2 + aa, w / 2 - aa, np.abs(d))
    for q, w in ((0.40, 0.012), (0.43, 0.006), (0.86, 0.009), (1.34, 0.012), (1.38, 0.006), (1.86, 0.009), (2.42, 0.012), (2.46, 0.006), (3.0, 0.009)):
        line = np.maximum(line, thin(r - q, w))
    for k in range(12):  # 放射の線
        d = math.radians(30 * k + 15)
        off = np.abs(np.sin(a - d)) * r
        line = np.maximum(line, thin(off, 0.007) * (np.cos(a - d) > 0) * (r > 0.43) * (r < 3.0) * 0.8)
    for ra, rb, m in ((1.38, 1.43, 72), (2.46, 2.51, 144)):  # 目盛り
        t = np.abs(np.mod(a / (2 * math.pi) * m + 0.5, 1) - 0.5) / m * 2 * math.pi * r
        line = np.maximum(line, thin(t, 0.007) * (r > ra) * (r < rb))
    # 黄道のような、中心のずれた輪
    r2 = np.hypot(x - C[0] - 0.42, z - C[1] + 0.26)
    line = np.maximum(line, thin(r2 - 1.55, 0.009))
    # 月の満ち欠け（輪の上の 8 つ）
    fill = np.zeros((PH, PW), np.float32)
    for k in range(8):
        d = math.radians(45 * k + 90)
        cx, cz, q = C[0] + 1.10 * math.cos(d), C[1] + 1.10 * math.sin(d), 0.062
        dd = np.hypot(x - cx, z - cz)
        off = (k / 4 - 1) * 2 * q
        sh = np.hypot(x - cx - off, z - cz)
        fill = np.maximum(fill, step(q + aa, q - aa, dd) * step(q - aa, q + aa, sh))
        line = np.maximum(line, thin(dd - q, 0.007))
    # 太陽（中心の飾り）: 円と 16 の光
    ray = 0.5 + 0.5 * np.cos(a * 16)
    fill = np.maximum(fill, step(0.004, -0.004, r - (0.205 + 0.115 * ray ** 3)) * step(0.170, 0.178, r))
    fill = np.maximum(fill, step(0.150 + aa, 0.150 - aa, r))
    # 星と、それをつなぐ線（実在の星座の形・文字は使わない）
    rnd = np.random.default_rng(21)
    groups = (((-2.35, 3.05), (-2.05, 2.72), (-1.72, 2.86), (-1.42, 2.60), (-1.62, 2.28), (-2.02, 2.30)), ((-1.30, 3.30), (-0.98, 3.10), (-0.72, 3.38), (-1.00, 3.58)),
              ((0.62, 3.42), (0.95, 3.16), (1.32, 3.30), (1.30, 2.92), (1.70, 2.70)), ((1.85, 3.38), (2.14, 3.12), (2.40, 3.36), (2.30, 2.74), (2.05, 2.42)),
              ((-2.50, 1.90), (-2.20, 1.60), (-2.46, 1.24)), ((0.62, 2.12), (0.92, 2.36), (1.22, 2.16), (1.58, 2.30)))
    star = np.zeros((PH, PW), np.float32)

    def dot(cx, cz, s, spike=False):
        nonlocal star
        i0, i1 = max(0, int((cx - 0.16 + X) / (2 * X) * PW)), min(PW, int((cx + 0.16 + X) / (2 * X) * PW))
        j0, j1 = max(0, int((Z1 - cz - 0.16) / (Z1 - Z0) * PH)), min(PH, int((Z1 - cz + 0.16) / (Z1 - Z0) * PH))
        dx, dz = np.abs(x[j0:j1, i0:i1] - cx), np.abs(z[j0:j1, i0:i1] - cz)
        v = step(s + aa, s - aa, np.hypot(dx, dz))
        if spike:  # 四方の光
            L = s * 4.2
            v = np.maximum(v, step(0.0, -0.006, (np.sqrt(dx / L) + np.sqrt(dz / L) - 1) * s))
        star[j0:j1, i0:i1] = np.maximum(star[j0:j1, i0:i1], v)
    for g in groups:
        for p, q in zip(g, g[1:]):
            vx, vz = q[0] - p[0], q[1] - p[1]
            L2 = vx * vx + vz * vz
            t = np.clip(((x - p[0]) * vx + (z - p[1]) * vz) / L2, 0, 1)
            L = math.sqrt(L2)
            gap = (t * L > 0.055) & ((1 - t) * L > 0.055)
            line = np.maximum(line, thin(np.hypot(x - p[0] - t * vx, z - p[1] - t * vz), 0.009) * gap)
        for i, p in enumerate(g):
            dot(*p, 0.016, i % 2 == 0)
    for _ in range(150):
        cx, cz = rnd.uniform(-2.6, 2.6), rnd.uniform(0.7, 3.7)
        if math.hypot(cx - C[0], cz - C[1]) > 0.5:
            dot(cx, cz, rnd.choice((0.0055, 0.0075, 0.010)))
    # 灯りのまわり（床から 1.9 m まで）は無地に
    calm = 1 - step(0.52, 0.36, np.abs(x + 0.08)) * step(2.02, 1.86, z)
    line, fill, star = line * calm, fill * calm, star * calm
    gold = rgb("bd9a4e") * (1 + 0.05 * (n2 - 0.5) + 0.22 * (n1 - 0.5))[..., None]
    g = np.clip(line * 0.72 + fill, 0, 1)
    gold = gold * (1 - 0.34 * fill)[..., None]  # 塗りの面（太陽・月）は、押せる灯りより控える
    col = col * (1 + 0.10 * (n2 - 0.5)[..., None])
    col = col * (1 - g[..., None]) + gold * g[..., None]
    col = mix(col, rgb("f3e6b8"), star)
    em = (gold * (g * 0.10)[..., None] + rgb("f3e6b8") * (star * 0.42)[..., None])
    em2 = em.reshape(PH // 2, 2, PW // 2, 2, 3).mean((1, 3))
    ob = bx((2 * X, 0.006, Z1 - Z0), (0, 0, (Z0 + Z1) / 2), None, 0)
    planar_uv(ob, -X, X, Z0, Z1)
    painted(ob, "wall-star-chart", col.astype(np.float32), (0.5 + 0.2 * g).astype(np.float32), rough=(0.92 - 0.42 * g).astype(np.float32), metal=(0.20 * g).astype(np.float32), depth=1.0, data_div=4, emit=em2.astype(np.float32))


run({"shelf-cornice": shelf_cornice, "pedestal-table": pedestal_table, "balloon-chair": balloon_chair, "wing-chair": wing_chair, "brass-floor-lamp": brass_floor_lamp, "rug-medallion": rug_medallion, "wall-star-chart": wall_star_chart})
