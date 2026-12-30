# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""スタンドライト（三脚・リネンのかさ）。引数: <出力の .glb> <standlamp.sculta から出した .glb>
光る面は発光の画像に焼く。TOP の点灯⇄消灯（TopRoom._lamp。発光の画像 × 色）にそのまま使える形"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from propkit import *
t0 = time.time()
ARGS = sys.argv[sys.argv.index("--") + 1:]
Z0, Z1, R0, R1 = 1.09, 1.42, 0.205, 0.165  # かさの下と上の高さ・半径


def mat_shade(name, strength):
    """リネンのかさ。電球に近い中ほどが明るく、上下の縁へ暗くなる光を、発光の画像に焼く"""
    mat = pm.mat_fabric(name, color=(0.66, 0.57, 0.42), weave="linen", seed=5.0)
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], sep.inputs[0])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value, mr.inputs["From Max"].default_value = Z0, Z1
    nt.links.new(sep.outputs["Z"], mr.inputs["Value"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    for p in (0.4, 0.75):
        e.new(p)
    for k, (p, v) in zip(e, [(0.0, 0.42), (0.36, 1.0), (0.62, 0.86), (1.0, 0.36)]):
        k.position, k.color = p, (v, v * 0.90, v * 0.74, 1)
    nt.links.new(mr.outputs[0], ramp.inputs[0])
    base = bsdf.inputs["Base Color"].links[0].from_socket  # 布の織り目を、光にも薄く残す
    mix = pm._mix_color(nt, 0.55, ramp.outputs[0], base, "MULTIPLY")
    gain = pm._mix_color(nt, 1.0, mix, (strength, strength, strength, 1), "MULTIPLY")
    nt.links.new(gain, bsdf.inputs["Emission Color"])
    bsdf.inputs["Emission Strength"].default_value = 1.0
    return mat


cl.clear_scene()
wood = pm.mat_wood("wood", species="walnut", grain_axis="Z", seed=7.0)
brass = pm.mat_metal("brass", kind="brushed_steel", color=(0.62, 0.42, 0.17), roughness=0.34)
trim = pm.mat_fabric("trim", color=(0.50, 0.40, 0.26), weave="canvas", seed=9.0)
parts = load_shape(ARGS[1])
for o in parts:
    o.data.materials.append(wood if o.name in ("leg", "hub") else brass)
t = 0.004
parts.append(cl.make_lathe("shade", [(R0, Z0), (R1, Z1), (R1 - t, Z1), (R0 - t, Z0), (R0, Z0)], segments=40, mat=mat_shade("shade", 1.5), auto_smooth_deg=50))
for z, r in ((Z0, R0), (Z1, R1)):  # 縁の布テープ
    parts.append(cl.make_lathe("trim", [(r + 0.002, z - 0.005), (r + 0.002, z + 0.007), (r - t - 0.001, z + 0.007), (r - t - 0.001, z - 0.005), (r + 0.002, z - 0.005)], segments=40, mat=trim))
parts.append(cl.make_lathe("bulb", [(0, 1.18), (0.018, 1.185), (0.032, 1.21), (0.034, 1.235), (0.022, 1.262), (0, 1.27)], segments=16, mat=mat_shade("bulb", 2.2)))
for a in (0, 120, 240):  # かさを支える細い線
    c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
    r = R0 + (R1 - R0) * 0.9 - t
    parts.append(cl.make_swept_tube("wire", [(0.004 * c, 0.004 * s, 1.24), (0.05 * c, 0.05 * s, Z1 - 0.035), (r * c, r * s, Z1 - 0.034)], 0.0022, ring_segs=5, mat=brass))
finish(parts, "stand-lamp", ARGS[0], color_px=int(os.environ.get("COLOR_PX", 1024)), keep_xy=True)
print("TOTAL %.1fs" % (time.time() - t0))
