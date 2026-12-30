# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""座布団。引数: <出力の .glb> <色の名前（COLORS）>。ふくらんだ綿入り・縁の縫い目・中央のとじ・四隅の房"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *
import bmesh
from mathutils import Vector
t0 = time.time()
ARGS = sys.argv[sys.argv.index("--") + 1:]
# 色ちがい（色ちがいの希望）。値は布の色（リニア）と、糸・房の色
ECRU = (0.62, 0.55, 0.42)
COLORS = {
    "ai": ((0.028, 0.055, 0.160), ECRU),  # 藍（採用。座椅子と同じ値）
    "karashi": ((0.26, 0.115, 0.022), ECRU),  # 芥子
    "matsuba": ((0.040, 0.085, 0.036), ECRU),  # 松葉
    "enji": ((0.150, 0.016, 0.020), ECRU),  # 臙脂
    "sumi": ((0.028, 0.028, 0.032), ECRU),  # 墨
    "kinari": ((0.50, 0.42, 0.30), (0.028, 0.055, 0.160)),  # 生成り（糸は藍）
}
cl.clear_scene()
cloth = pm.mat_fabric("zabuton_cloth", color=COLORS[ARGS[1]][0], weave="canvas", seed=11.0)
cord = pm.mat_fabric("zabuton_cord", color=COLORS[ARGS[1]][1], weave="canvas", seed=19.0)
HX, HY, TOP, LOW, SEAM = 0.275, 0.295, 0.082, 0.046, 0.046  # 半分の幅・奥行き、縫い目から上と下のふくらみ、縫い目の高さ
N = 22


def outline(u, v):
    """縁の中ほどが少し引っ込み、角がとがる"""
    return u * HX * (1 - 0.045 * (1 - v * v)), v * HY * (1 - 0.045 * (1 - u * u))


def puff(u, v):
    return max(0.0, (1 - abs(u) ** 2.6) * (1 - abs(v) ** 2.6)) ** 0.40


def crease(u, v):
    """とじと四隅から走る、浅いしわ"""
    r = math.hypot(u, v)
    a = math.atan2(v, u)
    c = 0.0050 * math.cos(a * 8 + 0.7 * math.sin(a * 3)) * math.exp(-((r - 0.24) / 0.15) ** 2)
    d = (1 - abs(u)) + (1 - abs(v))
    return c + 0.0070 * math.cos((abs(u) - abs(v)) * 17) * math.exp(-(d / 0.34) ** 2) * min(1.0, d * 8)


def top_z(u, v):
    r = math.hypot(u, v)
    return SEAM + TOP * puff(u, v) - 0.034 * math.exp(-(r / 0.16) ** 2) + crease(u, v)


bm = bmesh.new()
ticks = [math.sin((2 * i / N - 1) * math.pi / 2) * 0.55 + (2 * i / N - 1) * 0.45 for i in range(N + 1)]
up, dn = {}, {}
for i, u in enumerate(ticks):
    for j, v in enumerate(ticks):
        x, y = outline(u, v)
        edge = i in (0, N) or j in (0, N)
        up[i, j] = bm.verts.new((x, y, SEAM if edge else top_z(u, v)))
        dn[i, j] = up[i, j] if edge else bm.verts.new((x, y, max(0.0, SEAM - 1.5 * LOW * puff(u, v))))
for i in range(N):
    for j in range(N):
        bm.faces.new((up[i, j], up[i + 1, j], up[i + 1, j + 1], up[i, j + 1]))
        bm.faces.new((dn[i, j], dn[i, j + 1], dn[i + 1, j + 1], dn[i + 1, j]))
parts = [cl.new_mesh_object("pad", bm, mat=cloth, auto_smooth_deg=80.0)]
# 縁の縫い目（共布の細い玉縁）
for tag, pts in {"s": [(t, -1) for t in ticks], "n": [(t, 1) for t in ticks], "w": [(-1, t) for t in ticks], "e": [(1, t) for t in ticks]}.items():
    parts.append(cl.make_swept_tube("piping_" + tag, [(*outline(u, v), SEAM) for u, v in pts[::2]], 0.0052, ring_segs=6, mat=cord if ARGS[1] == "kinari" else cloth))  # 生成りは縁も藍（畳に沈まない）
# 中央のとじ（座椅子と同じ、生成りの十字）
zc = top_z(0, 0)
for turn in (45, -45):
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    path = []
    for r in (-0.026, -0.019, -0.009, 0.0, 0.009, 0.019, 0.026):
        z = top_z(r * c / HX, r * s / HY)
        path.append((r * c, r * s, z + (0.0062 if abs(r) < 0.022 else -0.001) + (0.0012 if turn < 0 else 0)))
    parts.append(cl.make_swept_tube("tuft_%d" % turn, path, 0.0026, ring_segs=6, mat=cord))
# 四隅の房
for sx in (-1, 1):
    for sy in (-1, 1):
        p = Vector((*outline(sx, sy), SEAM))
        d = Vector((sx, sy, 0)).normalized()
        q = Vector((-d.y, d.x, 0))
        parts.append(cl.make_swept_tube("knot", [p - d * 0.004, p + d * 0.004, p + d * 0.010, p + d * 0.016], [0.004, 0.0085, 0.0085, 0.005], ring_segs=8, mat=cord))
        for k in range(6):
            a = (k - 2.5) / 2.5
            side = q * (a * 0.013)
            ln = 0.050 + 0.004 * math.sin(k * 2.1 + sx + 2 * sy)
            pts = [p + d * 0.013 + q * a * 0.003, p + d * 0.028 + side * 0.6 + Vector((0, 0, -0.012)), p + d * (0.013 + ln * 0.75) + side + Vector((0, 0, -0.034)), p + d * (0.013 + ln) + side * 1.25 + Vector((0, 0, -0.0425))]
            parts.append(cl.make_swept_tube("tassel", [tuple(x) for x in pts], [0.0028, 0.0034, 0.0032, 0.0022], ring_segs=5, mat=cord))
finish(parts, "zabuton", ARGS[0], color_px=int(os.environ.get("COLOR_PX", "1024")))  # 部屋の家具は 512
print("TOTAL %.1fs" % (time.time() - t0))
