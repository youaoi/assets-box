# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""ヒノキの部屋（日本・茶の間）の家具。使い方: blender -b --factory-startup -P hinoki.py -- <出力フォルダ> [名前,...]（環境変数 CC0_PROPS_SRC。propkit.py の説明）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *

KEYAKI = ("8a5630", "633a20")  # 棚・座卓（壁に溶けない濃さ）
KIRI = ("946339", "6d4526")  # 箪笥


def shelf_koshi():
    """棚の枠。TopRoom の棚と同じ寸法（幅 2.9・高さ 2.55・奥行き 0.44、棚板 0.46／1.2／1.94）。台は格子の引き戸"""
    w = Wood("7a4a2a", "432613", seed=3)
    dark = pm.mat_wood("inner", finish="matte", grain_axis="X", color_override=(lin("3a271b"), lin("241710")), seed=9)
    o = []
    for s in (-1, 1):
        o.append(bx((0.09, 0.44, 2.55), (s * 1.405, 0, 1.275), w["z"], 0.008))
    o.append(bx((3.10, 0.53, 0.075), (0, -0.02, 2.6125), w["x"], 0.016, 2))  # 天板（わずかに張り出す）
    o.append(bx((2.96, 0.47, 0.03), (0, -0.01, 2.565), w["x"], 0.004))
    for z in (0.46, 1.2, 1.94):
        o.append(bx((2.74, 0.44, 0.07), (0, 0, z), w["x"], 0.007))
    yf = -0.245
    o.append(bx((2.96, 0.45, 0.05), (0, -0.02, 0.025), w["x"], 0.006))
    o.append(bx((2.96, 0.05, 0.05), (0, yf + 0.012, 0.40), w["x"], 0.006))
    o.append(bx((2.86, 0.02, 0.34), (0, yf + 0.045, 0.21), dark, 0))
    for s in (-1, 1):
        o.append(bx((0.07, 0.07, 0.42), (s * 1.445, yf + 0.02, 0.21), w["z"], 0.006))
    for d in (-1, 1):  # 引き戸 2 枚（手前と奥）
        cx, y = d * 0.69, yf + (0.018 if d > 0 else 0.030)
        for s in (-1, 1):
            o.append(bx((0.05, 0.022, 0.325), (cx + s * 0.675, y, 0.2125), w["z"], 0.003))
        for z in (0.07, 0.355):
            o.append(bx((1.30, 0.022, 0.04), (cx, y, z), w["x"], 0.003))
        o.append(bx((1.30, 0.010, 0.012), (cx, y + 0.004, 0.2125), w["x"], 0))
        for i in range(25):
            o.append(bx((0.018, 0.016, 0.25), (cx - 0.625 + i * 1.25 / 24, y, 0.2125), w["z"], 0))
    done(o, "shelf-koshi", unwrap=lambda q: cl.unwrap_prop_uvs(q, island_margin=0.003))


def zataku_table():
    """座卓。角の丸い一枚板の天板、内へ反る太い脚"""
    w = Wood(*KEYAKI, seed=5)
    W, D, H = 1.24, 0.76, 0.40
    bm = bmesh.new()  # 天板: 角を丸め、木口は下へ少し絞る
    r, N, rings = 0.06, 5, []
    for z, k in ((H, 0.007), (H - 0.006, 0.0), (H - 0.022, 0.0), (H - 0.046, 0.016)):
        ring = []
        for q, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            for i in range(N + 1):
                a = math.radians(90 * q + 90 * i / N)
                ring.append(bm.verts.new((sx * (W / 2 - r) + (r - k) * math.cos(a), sy * (D / 2 - r) + (r - k) * math.sin(a), z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i], b[i], b[(i + 1) % len(a)], a[(i + 1) % len(a)]))
    bm.faces.new(rings[0])
    bm.faces.new(rings[-1][::-1])
    o = [cl.new_mesh_object("top", bm, mat=w["x"], auto_smooth_deg=40)]
    for sy in (-1, 1):  # 幕板（下の縁が、ゆるい弓なり）
        n, x0 = 16, W / 2 - 0.13
        low = [(-x0 + 2 * x0 * i / n, H - 0.135 + 0.045 * math.sin(math.pi * i / n) ** 0.6) for i in range(n + 1)]
        o.append(extrude(low + [(x0, H - 0.044), (-x0, H - 0.044)], sy * (D / 2 - 0.075) - 0.012, sy * (D / 2 - 0.075) + 0.012, w["x"], "apron"))
    for sx in (-1, 1):
        o.append(bx((0.024, D - 0.24, 0.085), (sx * (W / 2 - 0.085), 0, H - 0.087), w["y"], 0.003))
        for sy in (-1, 1):
            p = [(0.0, H - 0.042, 0.098), (0.004, H - 0.10, 0.094), (0.008, 0.24, 0.074), (0.002, 0.14, 0.062), (-0.010, 0.06, 0.062), (-0.016, 0.022, 0.074), (-0.016, 0.0, 0.070)]
            o.append(loft([(sx * (W / 2 - 0.088 + a), sy * (D / 2 - 0.078 + a), z) for a, z, _ in p], [(s, s) for *_, s in p], w["z"], 0.16))
    done(o, "zataku-table")


def kyosoku_armrest():
    """脇息。布張りのひじ当て、くり抜きのある 2 枚の脚"""
    w = Wood("5f3b22", "38210f", seed=8)
    cloth = pm.mat_fabric("pad", color=lin("5b4535"), weave="canvas", seed=7.0)
    W, D, H = 0.46, 0.20, 0.29
    n = 10
    arc = [(-W / 2 + W * i / n, 0.018 * (1 - (2 * i / n - 1) ** 2) * -1) for i in range(n + 1)]
    o = [loft([(x, 0, H - 0.058 + z) for x, z in arc], (0.018, D * 0.92), w["x"], 0.1, up=(0, 1, 0))]
    pad = [(x * 0.97, 0, H - 0.028 + z) for x, z in arc]
    sz = [(0.030, D * 0.82)] + [(0.052, D * 0.98)] * (n - 1) + [(0.030, D * 0.82)]
    o.append(loft(pad, sz, cloth, 0.42, name="pad", smooth=80))
    for s in (-1, 1):
        prof = [(-0.085, 0), (-0.045, 0), (-0.035, 0.022), (0.035, 0.022), (0.045, 0), (0.085, 0), (0.082, 0.05), (0.062, 0.09), (0.058, 0.15), (0.075, 0.222), (-0.075, 0.222), (-0.058, 0.15), (-0.062, 0.09), (-0.082, 0.05)]
        leg = extrude(prof, -0.011, 0.011, w["z"], "leg")
        leg.data.transform(Matrix.Translation((s * 0.155, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z"))
        o.append(leg)
    o.append(bx((0.29, 0.026, 0.030), (0, 0, 0.085), w["x"], 0.004))
    done(o, "kyosoku-armrest", 512)


def kaidan_dansu():
    """階段箪笥（低め。額に掛からない高さ 0.60）。引き出し 5・引き戸 1、鉄の金具"""
    w = Wood(*KIRI, seed=12)
    f = Wood("9c6f42", "815730", seed=21)
    iron = pm.mat_metal("iron", kind="forged_iron", seed=3.0)
    D, SW, hs = 0.36, 0.31, (0.215, 0.405, 0.60)
    o = []
    for c, h in enumerate(hs):
        x = (c - 1) * SW
        o.append(bx((SW + (0.024 if c < 2 else 0.03), D + 0.026, 0.020), (x, -0.004, h - 0.010), w["x"], 0.005, 2))
        o.append(bx((SW, 0.014, h - 0.03), (x, D / 2 - 0.01, h / 2), w["z"], 0))
        for s in (-1, 1):
            o.append(bx((0.018, D, h - 0.02), (x + s * (SW / 2 - 0.009), 0, (h - 0.02) / 2), w["z"], 0.003))
        n = c + 1
        cell = (h - 0.020 - 0.028) / n
        for k in range(n + 1):
            o.append(bx((SW - 0.03, D - 0.01, 0.014), (x, 0.004, 0.021 + k * cell), w["x"], 0.002))
        for k in range(n):
            z, dw, dh = 0.028 + (k + 0.5) * cell, SW - 0.044, cell - 0.020
            y = -D / 2 + 0.010
            if c == 1 and k == 0:  # 縦桟の引き戸
                o.append(bx((dw, 0.012, dh), (x, y + 0.012, z), f["z"], 0))
                for i in range(9):
                    o.append(bx((0.010, 0.012, dh), (x - dw / 2 + 0.008 + i * (dw - 0.016) / 8, y, z), w["z"], 0.001))
                for s in (-1, 1):
                    o.append(bx((dw, 0.014, 0.016), (x, y - 0.001, z + s * (dh / 2 - 0.008)), w["x"], 0.002))
                continue
            o.append(bx((dw, 0.022, dh), (x, y, z), f["x"], 0.004, 2))
            yy = y - 0.012
            for s in (-1, 1):  # 手掛け: 丸い座金と、下がる環
                o.append(cl.make_cylinder_detailed("plate", 0.009, 0.004, segments=12, bevel=0.0012, center_bottom=(x + s * 0.034, yy + 0.001, z + 0.014), rotation=(math.radians(90), 0, 0), mat=iron))
            o.append(cl.make_swept_tube("ring", [(x - 0.034, yy - 0.006, z + 0.014), (x - 0.032, yy - 0.010, z - 0.006), (x - 0.018, yy - 0.011, z - 0.017), (x + 0.018, yy - 0.011, z - 0.017), (x + 0.032, yy - 0.010, z - 0.006), (x + 0.034, yy - 0.006, z + 0.014)], 0.0032, ring_segs=6, mat=iron))
            for sx in (-1, 1):  # 角の鉄
                for sz in (-1, 1):
                    o.append(bx((0.016, 0.004, 0.016), (x + sx * (dw / 2 - 0.008), yy + 0.0005, z + sz * (dh / 2 - 0.008)), iron, 0))
    done(o, "kaidan-dansu")


def kaku_andon():
    """角行灯。黒みのある木の四本柱、和紙、細い桟"""
    w = Wood("4a2f20", "2a1a11", seed=14)
    A, Z0, Z1, H = 0.165, 0.30, 0.93, 1.02
    glow = paper_glow("washi", Z0, Z1, (0.80, 0.72, 0.56), 1.35, ((0.0, 0.50), (0.42, 1.0), (1.0, 0.46)))
    o = []
    for q in range(4):
        a = math.radians(90 * q)
        c, s = math.cos(a), math.sin(a)
        r = lambda x, y, z: (x * c - y * s, x * s + y * c, z)
        rot = (0, 0, 90 * q)
        o.append(bx((0.030, 0.030, H), r(-A, -A, H / 2), w["z"], 0.005))
        for z, h in ((Z0, 0.030), (Z1, 0.030), (0.10, 0.022)):
            o.append(bx((2 * A - 0.026, 0.022, h), r(0, -A, z), w["x"], 0.003, rot=rot))
        o.append(bx((2 * A - 0.026, 0.003, Z1 - Z0 - 0.02), r(0, -A + 0.006, (Z0 + Z1) / 2), glow, 0, rot=rot, name="paper"))
        for x in (-A / 3, A / 3):
            o.append(bx((0.007, 0.010, Z1 - Z0 - 0.03), r(x, -A, (Z0 + Z1) / 2), w["z"], 0, rot=rot))
        for k in (1, 2, 3):
            o.append(bx((2 * A - 0.03, 0.009, 0.007), r(0, -A, Z0 + (Z1 - Z0) * k / 4), w["x"], 0, rot=rot))
    o.append(bx((2 * A + 0.02, 2 * A + 0.02, 0.014), (0, 0, 0.10), w["x"], 0.003))  # 下の台板
    o.append(bx((2 * A - 0.03, 2 * A - 0.03, 0.004), (0, 0, Z1 - 0.004), glow, 0, name="paper_top"))
    done(o, "kaku-andon", 512)


def rug_hanagoza():
    """い草の花ござ。市松に織り、こげ茶の布の縁"""
    HWm, HDm, px = 1.65, 1.15, 512
    x, y = rug_grid(px, HWm, HDm)
    cell = 0.235
    chk = ((np.floor(x / cell + 0.5) + np.floor(y / cell + 0.5)) % 2).astype(np.float32)
    n = noise(px, px, 40, 3, 3)
    a, b = rgb("ddcfa4"), rgb("bfae78")
    col = mix(np.broadcast_to(a, (px, px, 3)).copy(), b, chk)
    # い草の筋: 升ごとに向きが変わる
    f = 2 * math.pi / 0.0125
    reed = np.where(chk > 0.5, np.sin(x * f), np.sin(y * f))
    col = col * (1 + 0.055 * reed[..., None] + 0.13 * (n - 0.5)[..., None])
    red = step(0.0, 0.004, 0.010 - np.abs(np.maximum(x - (HWm - 0.17), y - (HDm - 0.17))))  # 縁の内側の、藍の細い線
    col = mix(col, rgb("41557a"), red * 0.85)
    d = np.minimum(HWm - x, HDm - y)
    hem = step(0.075, 0.070, d)
    cloth = rgb("5b4030") * (1 + 0.10 * np.sin((x + y) * 900)[..., None] + 0.16 * (n - 0.5)[..., None])
    col = col * (1 - hem[..., None]) + cloth * hem[..., None]
    h = 0.5 + 0.22 * reed * (1 - hem) + 0.35 * hem
    painted(rug_mesh(HWm, HDm), "rug-hanagoza", col.astype(np.float32), h.astype(np.float32), rough=0.93, depth=1.6)


def wall_gold_fusuma():
    """奥の壁の金の襖。箔の升・墨の山なみ・金の雲・黒漆の枠・額の裏の藍の布。絵は 1 枚（正面から投影）"""
    X, Z = 2.7, 3.8
    PW, PH = 2048, 1024
    zz, xx = np.mgrid[0:PH, 0:PW].astype(np.float32)
    x, z = (xx + 0.5) / PW * 2 * X - X, (PH - zz - 0.5) / PH * Z
    n1, n2 = noise(PH, PW, 5, 1, 5), noise(PH, PW, 60, 2, 3)
    # 箔: 18 cm の升。1 枚ごとに明るさが違い、重なりの筋が明るい
    g = 0.18
    ix, iz = np.floor((x + X) / g).astype(int), np.floor(z / g).astype(int)
    tone = np.random.default_rng(5).random((iz.max() + 1, ix.max() + 1)).astype(np.float32)[iz, ix]
    gold = mix(np.broadcast_to(rgb("b8903f"), (PH, PW, 3)).copy(), rgb("dcb964"), 0.25 + 0.42 * tone + 0.55 * (n1 - 0.35))
    fx, fz = np.mod(x + X, g), np.mod(z, g)
    seam = np.maximum(step(0.010, 0.002, fx), step(0.010, 0.002, fz))
    gold = mix(gold, rgb("ecd085"), seam * 0.38)
    gold = gold * (1 + 0.10 * (n2 - 0.5)[..., None])
    col = gold
    # 墨の山なみ（遠い順）。稜線が濃く、裾は金のかすみに消える
    u = np.linspace(-X, X, PW, dtype=np.float32)

    def ridge(seed, base, amp, peaks):
        r = noise(1, PW, (1, 9), seed, 6, 0.55)[0] - 0.5
        q = np.full(PW, base, np.float32)
        for cx, h, w in peaks:
            q = np.maximum(q, base + h * np.maximum(0, 1.06 - np.sqrt(((u - cx) / w) ** 2 + 0.0036)) ** 1.5)
        return q + amp * r

    for sd, base, amp, peaks, ink, a, fade in (
            (11, 1.25, 0.62, ((-2.0, 1.45, 1.5), (0.95, 1.25, 0.95), (2.3, 1.75, 1.3)), "8c7844", 0.62, 1.1),
            (23, 0.75, 0.55, ((-2.6, 1.55, 1.2), (1.35, 1.75, 1.05), (2.75, 1.1, 0.8)), "57503a", 0.74, 0.95),
            (37, 0.20, 0.45, ((-2.3, 0.9, 1.0), (2.1, 1.0, 1.1)), "2f2e2a", 0.86, 0.80)):
        r = ridge(sd, base, amp, peaks)[None, :]
        below = r - z
        body = step(-0.004, 0.010, below) * (0.30 + 0.70 * np.exp(-np.maximum(below, 0) / (fade * 0.5)))
        fold = noise(PH, PW, 14, sd + 1, 5, 0.6)
        body = body * (0.72 + 0.56 * fold)
        col = mix(col, rgb(ink), body * a)
        col = mix(col, rgb("f0d998"), step(0.012, 0.0, np.abs(below + 0.004)) * 0.18)
    # 金の雲（横にたなびく、丸い端の帯）
    cloud = np.zeros((PH, PW), np.float32)
    for cx, cz, hw_, hh_ in ((-0.1, 1.50, 0.62, 0.050), (0.28, 1.38, 0.50, 0.045), (-0.35, 0.98, 0.70, 0.050), (0.30, 0.86, 0.60, 0.045), (1.1, 2.42, 0.75, 0.050), (1.55, 2.30, 0.60, 0.045), (-1.5, 2.44, 0.80, 0.050), (-2.1, 2.32, 0.60, 0.045), (0.05, 0.42, 0.9, 0.055), (2.3, 1.2, 0.7, 0.05), (-2.5, 0.9, 0.7, 0.05)):
        dx = np.maximum(np.abs(x - cx) - (hw_ - hh_), 0)
        cloud = np.maximum(cloud, step(0.006, -0.006, np.hypot(dx, z - cz) - hh_))
    col = mix(col, gold * 1.06, cloud)
    edge = np.clip(cloud - np.roll(cloud, 3, 0), 0, 1)
    col = mix(col, rgb("8a6a2c"), edge * 0.55)
    metal = np.full((PH, PW), 0.12, np.float32)  # 灯りの後ろで白く飛ばない、にぶいつや
    rough = 0.62 + 0.10 * n2
    height = 0.5 + 0.05 * seam + 0.25 * cloud
    # 枠と、額の裏の布（形の場所に、その色を描いておく）
    lac = rgb("231613")
    posts = [(-2.665, 0.035), (-1.35, 0.025), (0.0, 0.025), (1.35, 0.025), (2.665, 0.035)]
    rails = [(0.045, 0.045), (2.50, 0.05), (3.74, 0.05)]
    m = np.zeros((PH, PW), np.float32)
    for c, h in posts:
        m = np.maximum(m, step(h + 0.012, h + 0.009, np.abs(x - c)))
    for c, h in rails:
        m = np.maximum(m, step(h + 0.012, h + 0.009, np.abs(z - c)))
    # 引手は付けない（まん中の 2 つが、灯りの上に耳のように見えた）
    col = mix(col, lac, m)
    kx, kz = np.abs(x + 1.47), z - 1.20
    cloth = step(1.150, 1.146, kx) * step(0.880, 0.876, np.abs(kz))
    s = 0.075  # 藍の布: 菱つなぎの地紋
    p1, p2 = np.abs(np.mod((x + z) / s, 1) - 0.5), np.abs(np.mod((x - z) / s, 1) - 0.5)
    ai = mix(np.broadcast_to(rgb("2b4168"), (PH, PW, 3)).copy(), rgb("4b6690"), np.maximum(step(0.44, 0.49, p1), step(0.44, 0.49, p2)) * 0.55) * (1 + 0.12 * (n2 - 0.5)[..., None])
    col = mix(col, ai, cloth)
    inner = step(1.075, 1.071, kx) * step(0.695, 0.691, np.abs(kz))
    col = mix(col, rgb("dfcfa6") * (1 + 0.07 * (n2 - 0.5)[..., None]), inner)
    col = mix(col, rgb("b8934a"), step(0.010, 0.006, np.abs(np.maximum(kx - 1.085, np.abs(kz) - 0.705))) * cloth)
    flat_ = np.maximum(m, cloth)
    metal, rough, height = metal * (1 - flat_), rough * (1 - flat_) + 0.62 * m * (1 - cloth) + 0.9 * cloth, height * (1 - flat_) + 0.5 * flat_
    o = [bx((2 * X, 0.012, Z), (0, 0, Z / 2), None, 0)]
    for c, h in posts:
        o.append(bx((2 * h, 0.045, Z), (c, -0.022, Z / 2), None, 0.006))
    for c, h in rails:
        o.append(bx((2 * X, 0.060, 2 * h), (0, -0.030, c), None, 0.008))
    o.append(bx((2.292, 0.012, 1.752), (-1.47, -0.054, 1.20), None, 0))
    ob = join(o)
    planar_uv(ob, -X, X, 0, Z)
    rod = join([cl.make_swept_tube("rod", [(-1.47 - 1.22, -0.066, zc), (-1.47 + 1.22, -0.066, zc)], r_, ring_segs=10) for zc, r_ in ((2.075, 0.020), (0.322, 0.028))])
    while rod.data.uv_layers:
        rod.data.uv_layers.remove(rod.data.uv_layers[0])
    uv = rod.data.uv_layers.new(name="UVMap")
    for d in uv.data:
        d.uv = (0.5, 2.50 / Z)  # 黒漆の所
    ob = join([ob, rod])
    painted(ob, "wall-gold-fusuma", col.astype(np.float32), height.astype(np.float32), rough=rough.astype(np.float32), metal=metal.astype(np.float32), depth=2.0)


run({"shelf-koshi": shelf_koshi, "zataku-table": zataku_table, "kyosoku-armrest": kyosoku_armrest, "kaidan-dansu": kaidan_dansu, "kaku-andon": kaku_andon, "rug-hanagoza": rug_hanagoza, "wall-gold-fusuma": wall_gold_fusuma})
