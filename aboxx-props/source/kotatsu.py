# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""コタツ（胡桃の天板・綿入りの布団）。引数: <出力の .glb> <kotatsu.sculta から出した .glb> <布団の色の名前>
布団は、角の丸い四角を外へ広げながら床まで垂らし、角と辺に折れ山、全体に縫い目の升のふくらみを付ける"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *
import bmesh
from mathutils import Vector
t0 = time.time()
ARGS = sys.argv[sys.argv.index("--") + 1:]
COLORS = {"enji": (0.135, 0.022, 0.020), "ai": (0.028, 0.055, 0.160), "matsuba": (0.040, 0.085, 0.036), "karashi": (0.26, 0.115, 0.022)}
HEM_COLOR = (0.060, 0.046, 0.036)  # 縁の帯（こげ茶。机の胡桃に合わせる）
HALF, R0 = 0.40, 0.06
# 断面（布団の道のり s 0〜1 → 外への張り出し・高さ）。天板の下 → 肩 → 垂れ → 床 → 縁の丸み → 裏
PATH = [(-0.10, 0.350), (-0.02, 0.350), (0.015, 0.343), (0.045, 0.318), (0.068, 0.275), (0.088, 0.225), (0.108, 0.172), (0.130, 0.122), (0.160, 0.080), (0.198, 0.054), (0.240, 0.044), (0.275, 0.042), (0.305, 0.041), (0.330, 0.036), (0.342, 0.022), (0.335, 0.007), (0.300, 0.001)]
TOP_Z = 0.388
NS, NC = 22, 10  # 辺と角の分割
HEM = 0.86  # 縁の帯が始まる所（断面の道のり 0〜1）
CELLS_U, CELLS_V = 7, 5  # 升目の数（1 辺と角 1 つぶん・天板の縁から帯まで）


def outline(d):
    """張り出し d の輪郭。[(位置, 外向き, 辺の上の位置 -1..1（角は ±1 の外）, 角の度合い 0..1)]"""
    r, h, out = R0 + max(d, -0.03) * 0.95, HALF + d, []
    for q in range(4):
        a0 = math.radians(90 * q)
        ex, ey = Vector((math.cos(a0), math.sin(a0))), Vector((-math.sin(a0), math.cos(a0)))
        L = h - r
        for i in range(NS):
            t = -1 + 2 * i / NS
            out.append((ex * h + ey * L * t, ex, q + (t + 1) / 2 * 0.76, 0.0 if abs(t) < 0.999 else 0.0))
        for i in range(NC):
            a = math.pi / 2 * i / NC
            n = ex * math.cos(a) + ey * math.sin(a)
            out.append(((ex + ey) * L + n * r, n, q + 0.76 + 0.24 * i / NC, math.sin(math.pi * i / NC)))
    return out


def fold(u, corner, s):
    """折れ山。床に近いほど大きく。角は 1 つ大きく張る。波は 1 山に 6 点以上当たる細かさまで（細かいと縁がとがって見える）"""
    a = 2 * math.pi * u / 4
    w = math.sin(a * 11 + 0.9) + 0.45 * math.sin(a * 15 + 2.3) + 0.6 * math.sin(a * 6 + 4.0)
    side = (0.5 + w / 4.1) ** 1.6 - 0.35
    grow = max(0.0, min(1.0, (s - 0.12) / 0.40))
    return 0.036 * side * grow * (1 - 0.7 * corner) + 0.034 * corner ** 2 * grow


def mat_futon(color):
    """綿入りの布団の布。属性 quilt（x＝周の升目・y＝縦の升目・z＝断面の道のり 0〜1）で、縫い目のくぼみと縁の帯を付ける"""
    mat = pm.mat_fabric("futon", color=color, weave="canvas", seed=21.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")

    def m(op, a, b=0.0):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "quilt"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(at.outputs["Vector"], sep.inputs[0])
    lines = m("MULTIPLY", m("ABSOLUTE", m("SINE", m("MULTIPLY", sep.outputs["X"], math.pi))), m("ABSOLUTE", m("SINE", m("MULTIPLY", sep.outputs["Y"], math.pi))))
    hem = m("GREATER_THAN", sep.outputs["Z"], HEM)
    edge = m("LESS_THAN", m("ABSOLUTE", m("SUBTRACT", sep.outputs["Z"], HEM)), 0.006)  # 帯との境の縫い目
    puff = m("MULTIPLY", m("MAXIMUM", m("POWER", lines, 0.38), hem), m("SUBTRACT", 1.0, edge))
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.85
    bump.inputs["Distance"].default_value = 0.012
    nt.links.new(puff, bump.inputs["Height"])
    if bsdf.inputs["Normal"].links:
        nt.links.new(bsdf.inputs["Normal"].links[0].from_socket, bump.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    base = bsdf.inputs["Base Color"].links[0].from_socket
    shade = m("ADD", 0.62, m("MULTIPLY", m("MINIMUM", m("MULTIPLY", puff, 1.7), 1.0), 0.38))
    grey = nt.nodes.new("ShaderNodeCombineXYZ")
    for i in range(3):
        nt.links.new(shade, grey.inputs[i])
    col = pm._mix_color(nt, 1.0, base, grey.outputs[0], "MULTIPLY")
    col = pm._mix_color(nt, m("MULTIPLY", hem, 0.88), col, (*HEM_COLOR, 1))
    nt.links.new(col, bsdf.inputs["Base Color"])
    return mat


def unwrap(objs):
    """布団は 4 辺を帯に開いて 2×2 に、天板は表と木口をひと続きに置く（自動の割り付けだと、縫い目の途中に継ぎ目が来てギザギザになる）"""
    for o in objs:
        me = o.data
        uv = me.uv_layers.new(name="UVMap")
        if o.name == "futon":
            q = me.attributes["quilt"].data
            for p in me.polygons:
                us = [q[li].vector[0] / CELLS_U for li in p.loop_indices]
                k = min(3, int(sum(us) / len(us)))
                for li, u in zip(p.loop_indices, us):
                    uv.data[li].uv = (0.006 + (k % 2) * 0.5 + (u - k) * 0.488, 0.006 + (k // 2) * 0.305 + q[li].vector[2] * 0.293)
        else:
            for p in me.polygons:
                for li, vi in zip(p.loop_indices, p.vertices):
                    c, n = me.vertices[vi].co, p.normal
                    if n.z < -0.5:  # 裏は見えないので小さく
                        uv.data[li].uv = (0.52 + c.x * 0.15, 0.80 + c.y * 0.15)
                    else:
                        h = Vector((c.x, c.y)).normalized() * (TOP_Z - c.z)
                        uv.data[li].uv = (0.20 + (c.x + h.x) * 0.41, 0.805 + (c.y + h.y) * 0.41)


cl.clear_scene()
cloth = mat_futon(COLORS[ARGS[2]])
wood = pm.mat_wood("wood", species="walnut", grain_axis="X", seed=13.0)
length = [0.0]
for a, b in zip(PATH, PATH[1:]):
    length.append(length[-1] + math.dist(a, b))
bm = bmesh.new()
rings = []
for k, (d, z) in enumerate(PATH):
    s = length[k] / length[-1]
    ring = []
    for pos, n, u, corner in outline(d):
        f = fold(u, corner, s)
        lift = max(0.0, f) * 0.55 if z < 0.09 and k < 14 else 0.0  # 床の上では、折れ山が少し持ち上がる
        xy = pos + n * f
        ring.append(bm.verts.new((xy.x, xy.y, z + lift)))
    rings.append(ring)
quilt = bm.loops.layers.float_vector.new("quilt")
us = [o[2] for o in outline(0.0)] + [4.0]
for k, (a, b) in enumerate(zip(rings, rings[1:])):
    N = len(a)
    s0, s1 = length[k] / length[-1], length[k + 1] / length[-1]
    for i in range(N):
        f = bm.faces.new((a[i], a[(i + 1) % N], b[(i + 1) % N], b[i]))
        for lp, (u, v) in zip(f.loops, ((us[i], s0), (us[i + 1], s0), (us[i + 1], s1), (us[i], s1))):
            lp[quilt] = (u * CELLS_U, (v - 0.10) / (HEM - 0.10) * CELLS_V, v)
parts = load_shape(ARGS[1])
parts[0].data.materials.append(wood)
parts.append(cl.new_mesh_object("futon", bm, mat=cloth, auto_smooth_deg=80.0))
finish(parts, "kotatsu", ARGS[0], unwrap)
print("TOTAL %.1fs" % (time.time() - t0))
