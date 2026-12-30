# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""全身鏡（枠を 2 本の柱で支える姿見）。引数: <出力の .glb> [<Sculta で作った形の .glb>]
形は 2 通り: 引数 1 つ＝ここで Blender で作る／2 つ＝mirror.sculta から出した GLB を読む。材質・傾き・焼き込みは共通。
寸法（m）は mirror.sculta と同じ: 枠 0.46×1.42・見付け 0.036・厚み 0.032／柱 0.03×0.034×1.0／足 0.42／軸の高さ 0.86"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *
import bmesh
from mathutils import Matrix, Vector
t0 = time.time()
ARGS = sys.argv[sys.argv.index("--") + 1:]
W, H, LIP, D = 0.46, 1.42, 0.036, 0.032
CZ, PX, TILT = 0.86, 0.262, -6.0  # 軸の高さ・柱の中心の横位置・枠の傾き（度。上が後ろ）


def rounded(w, h, r, n=5):
    out = []
    for cx, cz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            out.append((cx * (w / 2 - r) + r * math.cos(a), cz * (h / 2 - r) + r * math.sin(a)))
    return out


def ring(name, prof, z0):
    """角丸の輪。prof = [(外形からの引っ込み, y), ...] を断面として一周つなぐ"""
    bm = bmesh.new()
    loops = [[bm.verts.new((x, y, z + z0)) for x, z in rounded(W - 2 * d, H - 2 * d, max(0.045 - d, 0.012))] for d, y in prof]
    n = len(loops[0])
    for k in range(len(loops)):
        a, b = loops[k], loops[(k + 1) % len(loops)]
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    return cl.new_mesh_object(name, bm)


def plate(name, inset, y0, y1):
    bm = bmesh.new()
    pts = rounded(W - 2 * inset, H - 2 * inset, 0.014)
    f = bm.faces.new([bm.verts.new((x, y0, z + CZ)) for x, z in pts])
    g = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
    return cl.new_mesh_object(name, bm)


FOOT = [(-0.21, 0.0), (-0.15, 0.0), (-0.09, 0.016), (0.09, 0.016), (0.15, 0.0), (0.21, 0.0), (0.21, 0.014), (0.05, 0.05), (-0.05, 0.05), (-0.21, 0.014)]


def foot(name, x):
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x - 0.017, y, z)) for y, z in FOOT])
    g = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0.034, 0, 0), verts=[v for v in g["geom"] if isinstance(v, bmesh.types.BMVert)])
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.0035, offset_type="OFFSET", segments=2, profile=0.5, affect="EDGES", clamp_overlap=True)
    return cl.new_mesh_object(name, bm)


def build():
    b = 0.004
    h = D / 2
    out = [ring("frame", [(0, h - b), (b, h), (LIP - b, h), (LIP, h - b), (LIP, -h + b), (LIP - b, -h), (b, -h), (0, -h + b)], CZ),
           plate("glass", LIP - 0.006, -0.004, 0.002), plate("back", LIP - 0.010, 0.004, 0.010)]
    for tag, s in (("l", -1), ("r", 1)):
        out.append(cl.make_beveled_box("post_" + tag, (0.030, 0.034, 1.0), (s * PX, 0, 0.045 + 0.5), bevel=0.005, segments=2))
        out.append(foot("foot_" + tag, s * PX))
        out.append(cl.make_lathe("knob_" + tag, [(0, 0), (0.013, 0), (0.015, 0.003), (0.015, 0.012), (0.012, 0.016), (0, 0.017)], segments=20, center=(s * (PX + 0.015), 0, CZ), rotation=(0, s * math.pi / 2, 0)))
        out.append(cl.make_lathe("pin_" + tag, [(0, -0.012), (0.007, -0.012), (0.007, 0.012), (0, 0.012)], segments=12, center=(s * 0.2395, 0, CZ), rotation=(0, math.pi / 2, 0)))
    out.append(cl.make_lathe("bar", [(0, -0.25), (0.011, -0.25), (0.011, 0.25), (0, 0.25)], segments=14, center=(0, 0, 0.10), rotation=(0, math.pi / 2, 0)))
    return out


def mat_mirror():
    """鏡。部屋は映らないので、空気の濃淡と、斜めの光の帯を絵で描く"""
    mat, nt, bsdf, _ = pm._init_mat("mirror")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])

    def math_(op, a, b):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = op
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]

    def ramp(fac, stops):
        n = nt.nodes.new("ShaderNodeValToRGB")
        e = n.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for k, (p, c) in zip(e, stops):
            k.position = p
            k.color = (*c, 1)
        nt.links.new(fac, n.inputs[0])
        return n.outputs[0]
    base = ramp(math_("DIVIDE", sep.outputs["Z"], 1.6), [(0.1, (0.36, 0.41, 0.42)), (0.55, (0.50, 0.56, 0.57)), (1.0, (0.62, 0.68, 0.69))])
    diag = math_("ADD", math_("MULTIPLY", sep.outputs["X"], 0.9), math_("MULTIPLY", sep.outputs["Z"], 0.5))
    band = ramp(diag, [(0.40, (0, 0, 0)), (0.44, (1, 1, 1)), (0.54, (1, 1, 1)), (0.58, (0, 0, 0)), (0.61, (0, 0, 0)), (0.63, (1, 1, 1)), (0.655, (1, 1, 1)), (0.675, (0, 0, 0))])
    col = pm._mix_color(nt, math_("MULTIPLY", band, 0.45), base, (0.86, 0.90, 0.90, 1))
    nt.links.new(col, bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = 0.14
    bsdf.inputs["Metallic"].default_value = 0.0
    return mat


cl.clear_scene()
parts = load_shape(ARGS[1]) if len(ARGS) > 1 else build()
print("SHAPE %.2fs" % (time.time() - t0))
wood = {a: pm.mat_wood("wood_" + a, species="walnut", grain_axis=a, seed=3.0) for a in "XYZ"}
brass = pm.mat_metal("brass", kind="brushed_steel", color=(0.62, 0.42, 0.17), roughness=0.34)
glass = mat_mirror()
pivot = Matrix.Translation((0, 0, CZ)) @ Matrix.Rotation(math.radians(TILT), 4, "X") @ Matrix.Translation((0, 0, -CZ))
for o in parts:
    kind = o.name.split("_")[0]
    print("PART", o.name, cl.count_triangles([o]))
    o.data.materials.clear()
    if kind == "frame":  # 木目は、縦の枠は縦・横の枠は横（角は留め継ぎ）
        for a in "ZX":
            o.data.materials.append(wood[a])
        for p in o.data.polygons:
            p.material_index = 0 if W / 2 - abs(p.center.x) < H / 2 - abs(p.center.z - CZ) else 1
    else:
        o.data.materials.append({"glass": glass, "back": wood["Z"], "post": wood["Z"], "foot": wood["Y"], "bar": wood["X"]}.get(kind, brass))
    if kind in ("frame", "glass", "back"):
        o.data.transform(pivot)
finish(parts, "standing-mirror", ARGS[0], color_px=int(os.environ.get("COLOR_PX", 1024)))
print("TOTAL %.1fs" % (time.time() - t0))
