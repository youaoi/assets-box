# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""ランタンの部屋（中国・茶館）の家具。使い方: blender -b --factory-startup -P lantern.py -- <出力フォルダ> [名前,...]（環境変数 CC0_PROPS_SRC。propkit.py の説明）"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from partkit import *

ROSE = ("6e2f22", "421710")  # 紫檀の赤み。棚
ROSE2 = ("54241b", "2f110c")  # 机・椅子は一段暗く（朱の壁・棚の引き出しと見分ける）
KEY = ["11111110", "10000010", "10111010", "10101010", "10100010", "10111110", "10000000", "11111111"]  # 雷文の 1 升（幾何模様）


def fret(x0, x1, y, z0, z1, mat, t=0.012, d=0.012, cols=1):
    """組子: 四角の中に四角を入れ子にした、直線の飾り格子"""
    o, w = [], (x1 - x0) / cols
    for c in range(cols):
        a, b = x0 + c * w, x0 + (c + 1) * w
        cx, cz, hw, hh = (a + b) / 2, (z0 + z1) / 2, w / 2, (z1 - z0) / 2
        k = min(hw, hh) * 0.42
        for s in (-1, 1):
            o.append(bx((2 * (hw - k), d, t), (cx, y, cz + s * (hh - k)), mat["x"], 0))
            o.append(bx((t, d, 2 * (hh - k)), (cx + s * (hw - k), y, cz), mat["z"], 0))
            o.append(bx((t, d, k), (cx, y, cz + s * (hh - k / 2)), mat["z"], 0))
            o.append(bx((k, d, t), (cx + s * (hw - k / 2), y, cz), mat["x"], 0))
        if c:
            o.append(bx((t, d, z1 - z0), (a, y, cz), mat["z"], 0))
    return o


def shelf_duobaoge():
    """多宝格ふうの棚の枠。棚板の高さは TopRoom の棚と同じ。両端の反った笠木、棚の角の組子、台は真鍮の座金の引き出し"""
    w = Wood(*ROSE, seed=4)
    f = Wood("7d3a2a", "4e1f16", seed=17)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    o = []
    for s in (-1, 1):
        o.append(bx((0.09, 0.44, 2.55), (s * 1.405, 0, 1.275), w["z"], 0.010))
    # 笠木: まん中は平ら、両端が上へ反る
    n = 24
    top, bot = [], []
    for i in range(n + 1):
        u = 2 * i / n - 1
        lift = 0.13 * max(0.0, (abs(u) - 0.62) / 0.38) ** 2
        top.append((u * 1.62, 2.645 + lift))
        bot.append((u * (1.62 - 0.02), 2.58 + lift * 0.86))
    o.append(extrude(bot + top[::-1], -0.295, 0.235, w["x"], "cap"))
    o.append(bx((2.98, 0.48, 0.045), (0, -0.01, 2.56), w["x"], 0.008))
    for z in (0.46, 1.2, 1.94):
        o.append(bx((2.74, 0.44, 0.07), (0, 0, z), w["x"], 0.009))
    yf = -0.245
    # 棚の上の角の組子（箱の邪魔をしない、細い持ち送り）
    for z in (1.165, 1.905, 2.54):
        for s in (-1, 1):
            for k, (a, b) in enumerate(((0.105, 0.035), (0.070, 0.070), (0.035, 0.105))):
                o.append(bx((a, 0.016, 0.014), (s * (1.36 - a / 2), -0.205, z - b), w["x"], 0))
                o.append(bx((0.012, 0.016, 0.035), (s * (1.36 - a + 0.006), -0.205, z - b + 0.0175), w["z"], 0))
    # 台: 引き出し 4 つ
    o.append(bx((2.98, 0.47, 0.06), (0, -0.015, 0.03), w["x"], 0.010))
    o.append(bx((2.98, 0.05, 0.05), (0, yf + 0.012, 0.40), w["x"], 0.008))
    o.append(bx((2.86, 0.02, 0.34), (0, yf + 0.04, 0.22), w["x"], 0))
    for i in range(5):
        o.append(bx((0.055, 0.055, 0.40), (-1.44 + i * 0.72, yf + 0.016, 0.21), w["z"], 0.006))
    for i in range(4):
        x = -1.08 + i * 0.72
        o.append(bx((0.62, 0.02, 0.27), (x, yf + 0.026, 0.2175), f["x"], 0.004))
        o.append(bx((0.52, 0.014, 0.18), (x, yf + 0.014, 0.2175), f["x"], 0.006))
        o.append(cl.make_cylinder_detailed("plate", 0.052, 0.006, segments=20, bevel=0.002, center_bottom=(x, yf + 0.009, 0.2175), rotation=(math.radians(90), 0, 0), mat=br))
        for s in (-1, 1):
            o.append(loft([(x + s * 0.016, yf - 0.002, 0.226), (x + s * 0.016, yf - 0.006, 0.150)], [(0.020, 0.005), (0.026, 0.005)], br, 0.2, name="pull"))
    done(o, "shelf-duobaoge", unwrap=lambda q: cl.unwrap_prop_uvs(q, island_margin=0.003))


def baxian_table():
    """八仙卓。枠に板をはめた天板、くびれ、組子の幕板、内へ返る馬の蹄の脚"""
    w = Wood(*ROSE2, seed=6)
    W, D, H = 0.98, 0.82, 0.54
    o = []
    for s in (-1, 1):
        o.append(bx((W, 0.10, 0.034), (0, s * (D / 2 - 0.05), H - 0.017), w["x"], 0.004, 2))
        o.append(bx((0.10, D - 0.20, 0.034), (s * (W / 2 - 0.05), 0, H - 0.017), w["y"], 0.004, 2))
    o.append(bx((W - 0.19, D - 0.19, 0.022), (0, 0, H - 0.0135), w["x"], 0.002))
    o.append(bx((W - 0.09, D - 0.09, 0.030), (0, 0, H - 0.048), w["x"], 0.004))  # くびれ
    for s in (-1, 1):
        o.append(bx((W - 0.05, 0.026, 0.060), (0, s * (D / 2 - 0.034), H - 0.090), w["x"], 0.006, 2))
        o.append(bx((0.026, D - 0.05, 0.060), (s * (W / 2 - 0.034), 0, H - 0.090), w["y"], 0.006, 2))
        for q in (-1, 1):
            leg = [(0.0, H - 0.062, 0.066), (0.0, H - 0.13, 0.062), (0.004, 0.20, 0.050), (0.006, 0.085, 0.048), (0.004, 0.040, 0.054), (0.013, 0.014, 0.066), (0.015, 0.0, 0.060)]
            o.append(loft([(s * (W / 2 - 0.052 - a), q * (D / 2 - 0.052 - a), z) for a, z, _ in leg], [(t, t) for *_, t in leg], w["z"], 0.10))
        o += [m for m in fret(-W / 2 + 0.085, W / 2 - 0.085, s * (D / 2 - 0.040), H - 0.185, H - 0.120, w, 0.011, 0.012, 6)]
        for q in (-1, 1):  # 角の持ち送り
            x = q * (W / 2 - 0.085)
            o.append(bx((0.012, 0.012, 0.13), (x, s * (D / 2 - 0.040), H - 0.185), w["z"], 0))
            o.append(bx((0.075, 0.012, 0.011), (x - q * 0.037, s * (D / 2 - 0.040), H - 0.215), w["x"], 0))
    done(o, "baxian-table")


def quanyi_chair():
    """圏椅。背からひじへ 1 本でつながる丸い笠木、反った背板、芥子の座ぶとん"""
    w = Wood(*ROSE2, seed=9)
    cloth = pm.mat_fabric("seat", color=(0.34, 0.155, 0.030), weave="canvas", seed=11.0)
    cord = pm.mat_fabric("cord", color=(0.62, 0.55, 0.42), weave="canvas", seed=19.0)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    HS, SW, SD = 0.34, 0.25, 0.20
    o = []

    def crest(a):
        """笠木の道。a = 0 が右のひじの先、180 が左の先、90 が背のまん中（奥 +Y）"""
        r = math.radians(a)
        s = max(0.0, math.sin(r))
        return Vector((0.262 * math.cos(r), 0.215 * math.sin(r) - 0.005, 0.535 + 0.205 * s ** 1.3))
    pts = [crest(a) for a in range(-32, 213, 7)]
    head = lambda s: [Vector((s * 0.272, -0.165, 0.534)), Vector((s * 0.262, -0.143, 0.534))]
    path = [head(1)[0]] + pts + [head(-1)[0]]
    n = len(path)
    o.append(cl.make_swept_tube("crest", [tuple(p) for p in path], [0.0185 if i in (0, n - 1) else 0.0145 + 0.004 * math.sin(math.pi * i / (n - 1)) for i in range(n)], ring_segs=10, mat=w["x"]))
    # 座の枠と脚
    for s in (-1, 1):
        o.append(bx((2 * SW, 0.050, 0.036), (0, s * (SD - 0.025), HS), w["x"], 0.007, 2))
        o.append(bx((0.050, 2 * SD - 0.09, 0.036), (s * (SW - 0.025), 0, HS), w["y"], 0.007, 2))
        o.append(loft([(s * (SW - 0.012), -SD + 0.012, 0), (s * (SW - 0.022), -SD + 0.022, HS)], (0.036, 0.036), w["z"], 0.25))
        o.append(loft([(s * (SW - 0.012), SD - 0.008, 0), (s * (SW - 0.022), SD - 0.022, HS), (s * (SW - 0.034), SD - 0.012, HS + 0.12), (s * 0.192, 0.142, 0.672)], [(0.036, 0.036), (0.034, 0.034), (0.028, 0.028), (0.024, 0.024)], w["z"], 0.28))
        # ひじの前の柱（手前へ反る）
        o.append(loft([(s * (SW - 0.022), -SD + 0.022, HS), (s * (SW - 0.004), -SD + 0.052, HS + 0.08), (s * (SW + 0.008), -SD + 0.072, HS + 0.15), (s * 0.256, -0.100, 0.532)], (0.024, 0.024), w["z"], 0.28))
        o.append(loft([(s * (SW - 0.018), 0.015, HS), (s * (SW - 0.004), 0.020, HS + 0.09), (s * 0.2605, 0.008, 0.548)], [(0.024, 0.024), (0.020, 0.020), (0.016, 0.016)], w["z"], 0.3))
        o.append(bx((0.020, 2 * SD - 0.04, 0.030), (s * (SW - 0.015), 0, 0.105), w["y"], 0.004))
        # 座の下の持ち送り
        for q in (-1, 1):
            o.append(extrude([(s * (SW - 0.03), HS - 0.018), (s * (SW - 0.03) - s * 0.11, HS - 0.018), (s * (SW - 0.03) - s * 0.085, HS - 0.036), (s * (SW - 0.03) - s * 0.030, HS - 0.045), (s * (SW - 0.03), HS - 0.10)][::-s], q * (SD - 0.024) - 0.007, q * (SD - 0.024) + 0.007, w["x"], "bracket"))
    o.append(bx((2 * SW - 0.03, 0.034, 0.022), (0, -SD + 0.010, 0.070), w["x"], 0.004))
    o.append(bx((2 * SW - 0.03, 0.020, 0.028), (0, SD - 0.014, 0.125), w["x"], 0.004))
    o.append(bx((2 * SW - 0.08, 2 * SD - 0.08, 0.012), (0, 0, HS), w["x"], 0))
    # 背板: S の字に反る。まん中に丸い真鍮の飾り
    o.append(loft([(0, SD - 0.022, HS + 0.01), (0, SD - 0.030, HS + 0.10), (0, SD - 0.012, HS + 0.21), (0, SD + 0.004, HS + 0.31), (0, 0.208, 0.735)], (0.092, 0.013), w["z"], 0.2))
    o.append(cl.make_cylinder_detailed("disc", 0.027, 0.006, segments=20, bevel=0.002, center_bottom=(0, SD - 0.022, HS + 0.255), rotation=(math.radians(83), 0, 0), mat=br))
    # 座ぶとん
    o.append(cl.make_cushion("cushion", (2 * SW - 0.020, 2 * SD - 0.030, 0.060), (0, -0.010, HS + 0.048), crown=0.018, divs=(10, 10, 4), corner_round=0.14, mat=cloth))
    for s in (-1, 1):
        for q in (-1, 1):
            p = Vector((s * (SW - 0.028), q * (SD - 0.034), HS + 0.042))
            d = Vector((s, q, 0)).normalized()
            o.append(cl.make_swept_tube("tassel", [tuple(p), tuple(p + d * 0.018 + Vector((0, 0, -0.004))), tuple(p + d * 0.022 + Vector((0, 0, -0.050)))], [0.005, 0.006, 0.004], ring_segs=6, mat=cord))
    done(o, "quanyi-chair", 512)


def folding_screen():
    """三つ折りの衝立。上は絹の面と丸い組子、下は組子の格子。高さ 0.86 m（額の下に収まる）"""
    w = Wood("5a2a20", "35150f", seed=13)
    silk = pm.mat_fabric("silk", color=lin("dcc9a2"), weave="linen", seed=5.0)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    PW, H = 0.34, 0.86
    o = []
    piv = Vector((-1.5 * PW * math.cos(math.radians(22)), 0.06, 0))
    for i, yaw in enumerate((-22, 22, -22)):
        q = []
        for s in (-1, 1):
            q.append(bx((0.026, 0.026, H), (s * (PW / 2 - 0.013), 0, H / 2), w["z"], 0.004))
        for z, h in ((H - 0.02, 0.026), (0.335, 0.022), (0.265, 0.022), (0.075, 0.024)):
            q.append(bx((PW - 0.05, 0.022, h), (0, 0, z), w["x"], 0.003))
        q.append(bx((PW - 0.05, 0.010, 0.05), (0, 0, 0.30), w["x"], 0))
        q.append(bx((PW - 0.05, 0.005, H - 0.375), (0, 0.002, 0.346 + (H - 0.38) / 2), silk, 0))
        # 丸い組子: 輪と、上下左右の短い桟
        cz, R = 0.59, 0.105
        ring = [(R * math.cos(2 * math.pi * k / 28), -0.006, cz + R * math.sin(2 * math.pi * k / 28)) for k in range(29)]
        q.append(cl.make_swept_tube("ring", ring, 0.0065, ring_segs=6, cap_ends=False, mat=w["x"]))
        for s in (-1, 1):
            q.append(bx((0.008, 0.009, 0.838 - (cz + R) if s > 0 else (cz - R) - 0.345), (0, -0.006, ((0.838 + cz + R) if s > 0 else (cz - R + 0.345)) / 2), w["z"], 0))
            q.append(bx((PW / 2 - 0.026 - R, 0.009, 0.008), (s * (PW / 2 - 0.026 + R) / 2, -0.006, cz), w["x"], 0))
            for d in (0.045,):
                q.append(bx((0.007, 0.009, 2 * math.sqrt(R * R - d * d)), (s * d, -0.006, cz), w["z"], 0))
                q.append(bx((2 * math.sqrt(R * R - d * d), 0.009, 0.007), (0, -0.006, cz + s * d), w["x"], 0))
        q += fret(-PW / 2 + 0.026, PW / 2 - 0.026, 0, 0.087, 0.254, w, 0.009, 0.010, 1)
        M = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(yaw), 4, "Z") @ Matrix.Translation((PW / 2, 0, 0))
        for m in q:
            m.data.transform(M)
        piv = piv + Matrix.Rotation(math.radians(yaw), 3, "Z") @ Vector((PW, 0, 0))
        o += q
        if i < 2:
            for z in (0.17, 0.72):
                o.append(cl.make_cylinder_detailed("hinge", 0.007, 0.04, segments=8, bevel=0.001, center_bottom=(piv.x, piv.y - 0.012, z), mat=br))
    done(o, "folding-screen")


def palace_lantern():
    """六角の宮灯。鉤の柱から下げる。原点の真上が灯りの中心（高さ 1.32 m）"""
    w = Wood("4a2018", "2a100b", seed=15)
    br = pm.mat_metal("brass", kind="aged_brass", seed=2.0)
    red = pm.mat_fabric("tassel", color=lin("a8281e"), weave="linen", seed=6.0)
    Z0, Z1, R = 1.13, 1.51, 0.160
    glow = paper_glow("silk", Z0, Z1, (0.93, 0.50, 0.17), 1.25, ((0.0, 0.46), (0.45, 1.0), (1.0, 0.46)))
    o = []
    hexp = lambda r, k, z: (r * math.cos(math.radians(60 * k + 30)), r * math.sin(math.radians(60 * k + 30)), z)
    o.append(cl.make_lathe("paper", [(R - 0.006, Z0), (R - 0.006, Z1)], segments=6, rotation=(0, 0, math.radians(30)), mat=glow, auto_smooth_deg=20))
    for k in range(6):
        a, b = hexp(R, k, 0), hexp(R, k + 1, 0)
        o.append(loft([(a[0], a[1], Z0 - 0.02), (a[0], a[1], Z1 + 0.02)], (0.018, 0.018), w["z"], 0.2))
        mx, my, yaw = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 60 * k + 60 + 90
        for z, h in ((Z0, 0.026), (Z1, 0.026), (Z0 + 0.075, 0.009), (Z1 - 0.075, 0.009)):
            o.append(bx((R * 0.98, 0.014, h), (mx, my, z), w["x"], 0, rot=(0, 0, yaw)))
        for s in (-1, 1):
            o.append(bx((0.008, 0.010, 0.066), (mx + s * 0.030 * math.cos(math.radians(yaw)), my + s * 0.030 * math.sin(math.radians(yaw)), Z0 + 0.043), w["z"], 0, rot=(0, 0, yaw)))
            o.append(bx((0.008, 0.010, 0.066), (mx + s * 0.030 * math.cos(math.radians(yaw)), my + s * 0.030 * math.sin(math.radians(yaw)), Z1 - 0.043), w["z"], 0, rot=(0, 0, yaw)))
        # 上の、外へ反る角
        o.append(loft([hexp(0.10, k, Z1 + 0.050), hexp(0.175, k, Z1 + 0.030), hexp(0.215, k, Z1 + 0.042), hexp(0.240, k, Z1 + 0.078)], [(0.018, 0.018), (0.018, 0.018), (0.014, 0.014), (0.008, 0.008)], w["x"], 0.2, up=(0, 0, 1)))
        p = hexp(0.232, k, Z1 + 0.060)
        o.append(cl.make_swept_tube("t", [p, (p[0], p[1], p[2] - 0.05), (p[0], p[1], p[2] - 0.13)], [0.003, 0.006, 0.004], ring_segs=5, mat=red))
    for z0, z1, r0, r1 in ((Z1 + 0.012, Z1 + 0.032, 0.180, 0.172), (Z1 + 0.032, Z1 + 0.075, 0.125, 0.040), (Z0 - 0.034, Z0 - 0.012, 0.150, 0.172)):
        o.append(cl.make_lathe("cap", [(r0, z0), (r1, z1)], segments=6, rotation=(0, 0, math.radians(30)), close_bottom=True, close_top=True, mat=w["x"], auto_smooth_deg=20))
    o.append(cl.make_lathe("knob", [(0.004, Z0 - 0.090), (0.018, Z0 - 0.075), (0.022, Z0 - 0.058), (0.012, Z0 - 0.034)], segments=12, mat=br))
    o.append(cl.make_swept_tube("tassel", [(0, 0, Z0 - 0.085), (0, 0, Z0 - 0.105), (0, 0, Z0 - 0.125), (0, 0, Z0 - 0.29)], [0.006, 0.016, 0.017, 0.022], ring_segs=10, mat=red))
    # 柱・鉤・台
    px, py, TOP = 0.215, 0.09, 1.80
    o.append(loft([(px, py, 0.03), (px, py, TOP)], [(0.034, 0.034), (0.026, 0.026)], w["z"], 0.25))
    arm = [(px, py, TOP - 0.13), (px - 0.03, py - 0.013, TOP - 0.02), (px - 0.10, py - 0.042, TOP + 0.03), (px - 0.18, py - 0.076, TOP + 0.015), (0.0, 0.0, TOP - 0.045)]
    o.append(cl.make_swept_tube("arm", [tuple(p) for p in cl.catmull_rom_chain([Vector(p) for p in arm], 4)], 0.012, ring_segs=8, mat=w["x"]))
    o.append(cl.make_swept_tube("cord", [(0, 0, TOP - 0.045), (0, 0, Z1 + 0.07)], 0.0045, ring_segs=6, mat=br))
    o.append(cl.make_lathe("finial", [(0.018, TOP), (0.024, TOP + 0.012), (0.014, TOP + 0.030), (0.003, TOP + 0.045)], segments=12, center=(px, py, 0), close_top=True, mat=br))
    for q in range(4):  # 十字の足
        a = math.radians(45 + 90 * q)
        d = Vector((math.cos(a), math.sin(a), 0))
        c = Vector((px, py, 0))
        o.append(loft([c + Vector((0, 0, 0.17)) + d * 0.012, c + Vector((0, 0, 0.075)) + d * 0.045, c + Vector((0, 0, 0.030)) + d * 0.12, c + Vector((0, 0, 0.012)) + d * 0.19], [(0.020, 0.020), (0.026, 0.026), (0.028, 0.026), (0.030, 0.022)], w["x"], 0.2, up=(0, 0, 1)))
    done(o, "palace-lantern", 512)


def rug_leiwen():
    """丸い敷物。藍の地に、生成りの雷文の帯"""
    R, px = 1.75, 1024
    x, y = rug_grid(px, R, R)
    r, a = np.hypot(x, y), np.arctan2(y, x)
    n = noise(px, px, 48, 6, 3)
    ai, ki = rgb("2f4560"), rgb("d9c49a")
    m = np.zeros((px, px), np.float32)
    key = np.array([[int(c) for c in row] for row in KEY], np.float32)

    def band(r0, r1, cells):
        """雷文を円に沿って並べる（4 分の 1 に cells 個。鏡写しの継ぎ目で升が切れない）"""
        u = np.clip(a / (math.pi / 2), 0, 0.99999) * cells * 8
        v = (r1 - r) / (r1 - r0) * 8
        inside = (v >= 0) & (v < 8)
        k = key[np.clip(v, 0, 7).astype(int), np.mod(u, 8).astype(int)]
        return np.where(inside, k, 0)
    m = np.maximum(m, band(1.36, 1.60, 9))
    for c, h in ((1.665, 0.010), (1.30, 0.009), (0.665, 0.008), (0.30, 0.007)):
        m = np.maximum(m, step(h + 0.004, h, np.abs(r - c)))
    # 中央: 円と四角の幾何の飾り
    q = np.maximum(x, y)
    m = np.maximum(m, step(0.011, 0.007, np.abs(q - 0.20)) * (r < 0.60))
    d = np.abs(x + y - 0.50) / math.sqrt(2)
    m = np.maximum(m, step(0.011, 0.007, d) * (r < 0.60))
    m = np.maximum(m, band(0.48, 0.62, 4) * 0.9)
    col = mix(np.broadcast_to(ai, (px, px, 3)).copy(), ki, m)
    f = 2 * math.pi / 0.016
    weave = np.sin(x * f) * np.sin(y * f)
    col = col * (1 + 0.06 * weave[..., None] + 0.22 * (n - 0.5)[..., None])
    hem = step(1.695, 1.700, r)
    col = calm(mix(col, rgb("22344a"), hem), 0.66, "3d4d60")
    painted(rug_mesh(R, R, rnd=64), "rug-leiwen", col.astype(np.float32), (0.5 + 0.16 * weave + 0.25 * m).astype(np.float32), rough=0.95, depth=1.6, data_div=4)


def wall_moon_gate():
    """奥の壁の月洞門。丸い門の向こうの夜: 月・霞・瓦の屋根・提灯。絵は円板だけ（まわりの漆喰は壁の色）。原点は壁の床の中央"""
    C, R, PAD, PX = (-0.05, 1.5), 1.62, 0.20, 1024
    E_ = R + PAD
    py, px_ = np.mgrid[0:PX, 0:PX].astype(np.float32)
    x, z = (px_ + 0.5) / PX * 2 * E_ - E_ + C[0], E_ - (py + 0.5) / PX * 2 * E_ + C[1]
    n1, n2 = noise(PX, PX, 5, 1, 5), noise(PX, PX, 60, 2, 3)
    t = np.clip((z - 0.3) / 2.8, 0, 1)
    sky = mix(np.broadcast_to(rgb("3f5c86"), (PX, PX, 3)).copy(), rgb("14213f"), t ** 0.8)
    em = np.zeros((PX, PX, 3), np.float32)
    # 星（小さく、少なく）
    rnd = np.random.default_rng(12)
    for _ in range(46):
        sx, sz = rnd.uniform(-1.6, 1.5), rnd.uniform(1.9, 3.1)
        sky = mix(sky, rgb("dfe6f2"), step(0.012, 0.004, np.hypot(x - sx, z - sz)) * rnd.uniform(0.35, 0.8))
    # 月と、にじみ
    mx, mz, mr = -0.02, 2.19, 0.185  # 額と棚の間に、まるごと見える高さ
    dm = np.hypot(x - mx, z - mz)
    sky = mix(sky, rgb("6f86ab"), np.exp(-np.maximum(dm - mr, 0) / 0.26) * 0.62)
    disc = step(mr + 0.006, mr - 0.004, dm)
    moon = mix(np.broadcast_to(rgb("a99f80"), (PX, PX, 3)).copy(), rgb("958863"), step(0.50, 0.66, noise(PX, PX, 14, 8, 4)) * 0.7)
    sky = sky * (1 - disc[..., None]) + moon * disc[..., None]
    em += (moon * 0.16) * disc[..., None]
    # 霞
    for hz, th, k in ((2.02, 0.05, 0.34), (1.55, 0.09, 0.42), (1.05, 0.12, 0.5)):
        wob = (noise(1, PX, (1, 5), int(hz * 10), 4)[0] - 0.5) * 0.22
        sky = mix(sky, rgb("7d93b4"), np.exp(-(((z - hz - wob[None, :]) / th) ** 2)) * k * (0.5 + n1))

    def roof(cx, zb, w, h, c, lit=None, seed=0):
        """反りのある瓦屋根と、その下の壁"""
        nonlocal sky, em
        u = np.abs(x - cx) / w
        top = zb + h * np.clip(1 - u * 1.18, 0, 1) ** 1.7 + 0.16 * h * np.clip(u, 0, 1) ** 7
        low = zb - 0.035 + 0.16 * h * np.clip(u, 0, 1) ** 7
        rf = step(-0.004, 0.004, top - z) * step(-0.004, 0.004, z - low) * (u <= 1)
        ridge = step(0.016, 0.010, np.abs(z - (zb + h + 0.012))) * (u < 0.10)
        body = ((u < 0.72) & (z < zb) & (z > zb - 2.5)).astype(np.float32)
        a = np.maximum(np.maximum(rf, body), ridge)
        tile = 0.5 + 0.5 * np.sin((x - cx) * 2 * math.pi / 0.045)
        cc = mix(np.broadcast_to(rgb(c), (PX, PX, 3)).copy(), rgb("33476b"), (tile * 0.38 * rf))
        cc = mix(cc, rgb("5d749b"), step(0.014, 0.004, np.abs(z - top)) * rf * 0.8)
        sky = sky * (1 - a[..., None]) + cc * a[..., None]
        if lit:  # 窓明かり
            for i in range(-lit, lit + 1):
                wx = cx + i * w * 0.26
                win = ((np.abs(x - wx) < w * 0.085) & (np.abs(z - (zb - 0.17)) < 0.085)).astype(np.float32)
                bar = ((np.abs(np.mod(x - wx, w * 0.0567) - w * 0.028) < 0.004) | (np.abs(np.mod(z - zb, 0.057) - 0.028) < 0.004)).astype(np.float32)
                g = win * (1 - 0.65 * bar)
                sky = mix(sky, rgb("e6a552"), g * 0.9)
                em += rgb("e6a552") * (g * 0.30)[..., None]
    # 楼と屋根は、額の上（左）と棚の上（右）だけ。灯りの後ろは空と霞（灯りを見分けやすく）
    roof(-0.80, 2.30, 0.24, 0.20, "2b3d63")
    roof(-0.80, 2.08, 0.33, 0.17, "2b3d63")
    roof(-0.80, 1.82, 0.42, 0.17, "26375c", 1)
    roof(0.86, 2.06, 0.42, 0.20, "2b3d63")
    for cx, w in ((-1.25, 0.6), (1.3, 0.6)):
        roof(cx, 1.62, w, 0.26, "26375c", 1)
    sky = mix(sky, rgb("6f86ab"), np.exp(-(((z - 0.98) / 0.10) ** 2)) * 0.45 * (0.5 + n1))
    # 手前は、瓦を載せた低い塀（端まで続くので、額と灯りの間で切れ端に見えない）
    wall_ = step(0.444, 0.436, z)
    sky = mix(sky, rgb("1a2947"), wall_)
    cap = step(0.476, 0.468, z) * step(0.394, 0.402, z)
    sky = mix(sky, mix(np.broadcast_to(rgb("0f1a31"), (PX, PX, 3)).copy(), rgb("3a5078"), 0.5 + 0.5 * np.sin(x * 2 * math.pi / 0.07)), cap)
    sky = mix(sky, rgb("5d749b"), step(0.010, 0.003, np.abs(z - 0.472)) * 0.8)
    # 提灯（門の上から下がる 2 列。光らせない。光るのは押せる宮灯だけ）
    for lx, lz, s in ((-1.05, 2.66, 0.115), (-1.30, 2.16, 0.10), (0.98, 2.62, 0.115), (1.22, 2.16, 0.10)):
        sky = mix(sky, rgb("0c1426"), step(0.006, 0.003, np.abs(x - lx)) * (z > lz))
        d = np.hypot((x - lx) / (s * 1.08), (z - lz) / (s * 0.92))
        body = step(1.03, 0.98, d)
        rib = 0.72 + 0.28 * np.abs(np.cos((x - lx) / s * 5.2))
        cc = mix(np.broadcast_to(rgb("8f3a28"), (PX, PX, 3)).copy(), rgb("c0693f"), np.clip(1 - d, 0, 1) ** 0.7) * rib[..., None]
        sky = sky * (1 - body[..., None]) + cc * body[..., None]
        for dz in (0.95, -0.95):
            cap = (np.abs(x - lx) < s * 0.42) & (np.abs(z - lz - dz * s) < s * 0.10)
            sky = mix(sky, rgb("c79a45"), cap.astype(np.float32))
        tas = (np.abs(x - lx) < s * 0.13) & (z < lz - s) & (z > lz - s * 2.1)
        sky = mix(sky, rgb("a83228"), tas.astype(np.float32))
    # 門の枠（円の外側に、枠の色を描いておく）
    rr = np.hypot(x - C[0], z - C[1])
    stone = rgb("dcc69a") * (1 + 0.16 * (n2 - 0.5) + 0.10 * (n1 - 0.5))[..., None]
    ang = np.arctan2(z - C[1], x - C[0])
    joint = step(0.006, 0.002, np.abs(np.mod(ang, math.pi / 12) - math.pi / 24) * R)
    stone = stone * (1 - 0.35 * joint[..., None])
    out_ = step(R - 0.055, R - 0.050, rr)
    sky = sky * (1 - out_[..., None]) + stone * out_[..., None]
    gold = step(R + 0.088, R + 0.092, rr)
    sky = mix(sky, rgb("b98a3e"), gold)
    shade = step(R - 0.05, R - 0.22, rr) * 0.45 + 0.55  # 門の厚みの影
    sky = sky * (shade * (1 - out_) + out_)[..., None]
    em = em * (1 - out_)[..., None]
    c0 = (C[0], 0, C[1])
    o = [cl.make_cylinder_detailed("night", R - 0.02, 0.008, segments=72, bevel=0.0, center_bottom=(C[0], 0.0, C[1]), rotation=(math.radians(90), 0, 0))]

    def hoop(r0, r1, dep, seg=72):
        """床から上だけの、平たい輪（門の枠）"""
        bm = bmesh.new()
        prof = ((r0, 0.0), (r0, -dep + 0.010), (r0 + 0.010, -dep), (r1 - 0.010, -dep), (r1, -dep + 0.010), (r1, 0.0))
        rings = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            rings.append([bm.verts.new((C[0] + r * math.cos(a), y, C[1] + r * math.sin(a))) for r, y in prof])
        for i in range(seg):
            p, q = rings[i], rings[(i + 1) % seg]
            for k in range(5):
                bm.faces.new((p[k], q[k], q[k + 1], p[k + 1]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return cl.new_mesh_object("hoop", bm, auto_smooth_deg=30, weighted_normal=False)
    o += [hoop(R - 0.05, R + 0.09, 0.055), hoop(R + 0.13, R + 0.16, 0.020)]
    ob = join(o)
    # 床より下は切る
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, 0.0), plane_no=(0, 0, 1), clear_inner=True)
    bm.to_mesh(ob.data)
    bm.free()
    planar_uv(ob, C[0] - E_, C[0] + E_, C[1] - E_, C[1] + E_)
    k = 2
    em2 = em.reshape(PX // k, k, PX // k, k, 3).mean((1, 3))
    painted(ob, "wall-moon-gate", sky.astype(np.float32), (0.5 + 0.2 * out_ * (1 - joint)).astype(np.float32), rough=(0.85 - 0.45 * gold).astype(np.float32), metal=(0.8 * gold).astype(np.float32), depth=1.5, data_div=4, emit=em2.astype(np.float32))


run({"shelf-duobaoge": shelf_duobaoge, "baxian-table": baxian_table, "quanyi-chair": quanyi_chair, "folding-screen": folding_screen, "palace-lantern": palace_lantern, "rug-leiwen": rug_leiwen, "wall-moon-gate": wall_moon_gate})
