# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""「遊ぶ」棚のモデルの試作（本体の計画）。A = 形はほぼ今のまま、質感だけ／B = 木の台・枠まで付ける。見た目と、画像の大きさの見比べ用で、アプリの素材はまだ出していない。
使い方: CC0_PROPS_SRC=<素材集の版 8ff0085> blender -b --factory-startup -P shelf_toys.py -- <出力フォルダ> shot|furniture <絵柄のフォルダ> [assets/props]
        同 -- <出力フォルダ> bake stand:512（tray・reversi・peg、512・1024）／同 -- <出力フォルダ> sizes
絵柄のフォルダには、札（c_54.png＝裏・c_0・c_13）と牌（mj_32・mj_33・mj_13。assets/mahjong/skins/default の写し）を置く。
aboxx-props/source/ の partkit.py を使う。
分かっている欠け: bake の reversi は、盤面の線の割り付けが作り直されて 8×8 にならない（本番では盤面を別の面にする）。
単位はアプリの棚と同じ（1 = 100px）。正面は -Y、上は +Z"""
import sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "..", "aboxx-props", "source"))
from partkit import *
MODE = ARGS[1]; ART = HERE if MODE == "bake" or len(ARGS) < 3 else ARGS[2]
sc = bpy.context.scene

def img_mat(name, path, rough=0.55):
    mat, nt, bsdf, _ = pm._init_mat(name)
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path)
    nt.links.new(t.outputs["Color"], bsdf.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], bsdf.inputs["Alpha"])
    bsdf.inputs["Roughness"].default_value = rough
    return mat

def flat(name, h, rough=0.55, metal=0.0, coat=0.0):
    mat, nt, bsdf, _ = pm._init_mat(name)
    bsdf.inputs["Base Color"].default_value = (*lin(h), 1); bsdf.inputs["Roughness"].default_value = rough; bsdf.inputs["Metallic"].default_value = metal
    bsdf.inputs["Coat Weight"].default_value = coat; bsdf.inputs["Coat Roughness"].default_value = 0.25
    return mat

def rounded(w, h, r, n=6):
    out_ = []
    for cx, cz, a0 in ((w/2-r, h-r, 0), (-w/2+r, h-r, 90), (-w/2+r, r, 180), (w/2-r, r, 270)):
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n); out_.append((cx + r*math.cos(a), cz + r*math.sin(a)))
    return out_

def face(w, h, z0, y, mat):
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap")
    vs = [bm.verts.new(p) for p in ((-w/2, y, z0), (w/2, y, z0), (w/2, y, z0+h), (-w/2, y, z0+h))]
    f = bm.faces.new(vs)
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    return cl.new_mesh_object("face", bm, mat=mat)

class M:
    """使う木・布・金具。家具（胡桃・真鍮・生成り）と同じ色域"""
    def __init__(s):
        s.walnut = Wood("8c6848", "533a27", seed=3.0); s.oak = Wood("c79a63", "9a6c3c", seed=9.0); s.maple = Wood("dcb27a", "bb8a52", seed=15.0)
        s.honey = Wood("e0a050", "c07e34", seed=21.0)
        s.brass = pm.mat_metal("brass", kind="brass" if "brass" in pm.METAL_PRESETS else "brushed_steel", color=lin("c9a050"), roughness=0.35)
        s.ivory = pm.mat_ceramic("ivory", base_color=lin("f3ead2")) if "base_color" in pm.mat_ceramic.__code__.co_varnames else flat("ivory", "f3ead2", 0.4, coat=0.3)
        s.jade = flat("jade", "2f6f54", 0.42, coat=0.3); s.jade_a = flat("jade_a", "2f8a63", 0.5, coat=0.2)
        s.paper = flat("paper", "efe5cd", 0.8)
        s.black = flat("black", "1b1a1a", 0.36, coat=0.4); s.white = flat("white", "ece3cf", 0.42, coat=0.3)
        s.hole = flat("hole", "2a1a10", 0.9); s.line = flat("line", "d8b57c", 0.6)

def cards(m, stand):
    o = []; th = 0.026 if stand else 0.034; lift = 0.055 if stand else 0.0
    for i, c in enumerate(("c_54", "c_0", "c_13")):
        lean = (16, 0, -16)[i]; g = 0.05
        b = extrude(rounded(0.4, 0.56, 0.032), -th/2, th/2, m.paper, "card")
        f = face(0.394, 0.552, 0.004, -th/2 - 0.0015, img_mat(c, os.path.join(ART, c + ".png"), 0.7))
        for q in (b, f): put(q, ((i-1)*0.26, -(i-1)*g, lift), ry=lean*-1)
        o += [b, f]
    if stand:  # 札立て: 胡桃の台に溝。真鍮の留め
        o += [bx((0.98, 0.10, 0.115), (0, -0.115, 0.0575), m.walnut["x"], 0.014, 2), bx((0.98, 0.14, 0.15), (0, 0.13, 0.075), m.walnut["x"], 0.014, 2), bx((0.95, 0.16, 0.05), (0, 0, 0.025), m.walnut["x"], 0.004)]
        for x in (-0.44, 0.44): o.append(put(cl.make_lathe("pin", [(0, 0), (0.021, 0), (0.021, 0.008), (0.012, 0.014), (0, 0.015)], 16, mat=m.brass), (x, -0.165, 0.058), rx=90))
    return o

def tiles(m, stand):
    o = []; lift = 0.075 if stand else 0
    for i, k in enumerate(("mj_32", "mj_33", "mj_13")):
        s = 1.15 if i == 1 else 1.0; w, h, d = 0.3*s, 0.4*s, 0.22*s
        fr = 0.62 if stand else 0.38
        iv = bx((w, d*fr, h), (0, -d/2 + d*fr/2, h/2), m.ivory, 0.030*s if stand else 0.045*s, 3); gr = bx((w, d*(1-fr), h), (0, d/2 - d*(1-fr)/2, h/2), m.jade if stand else m.jade_a, 0.030*s if stand else 0.045*s, 3)
        # 合わせ目は丸めず、ぴったり付ける
        f = face(w*0.86, h*0.86, h*0.07, -d/2 - 0.002, img_mat(k, os.path.join(ART, k + ".png"), 0.4))
        for q in (iv, gr, f): put(q, ((i-1)*0.36, -0.06 if i == 1 else 0.05, lift), ry=(-8, 0, 8)[i] * (0.5 if stand else 1), rz=0)
        o += [iv, gr, f]
    if stand:  # 牌の台: 胡桃の浅い盆と、真鍮の細い線
        o += [bx((1.2, 0.46, 0.075), (0, 0, 0.0375), m.walnut["x"], 0.016, 2), bx((1.12, 0.004, 0.009), (0, -0.231, 0.04), m.brass, 0.001)]
    return o

def felt_mat(h):
    p = os.path.join(OUTDIR, "felt_%s.png" % h); n = 512
    base = rgb(h); a = mix(base * 0.86, base * 1.1, noise(n, n, 90, 4, 3)); g = np.abs(((np.arange(n) + 0.5) / n * 8 + 0.5) % 1 - 0.5) * n / 8
    ln = np.maximum(step(3.0, 1.6, g)[None, :], step(3.0, 1.6, g)[:, None]); a = mix(a, base * 0.45, ln)
    im = bpy.data.images.new("felt", n, n); q = np.ones((n, n, 4), np.float32); q[..., :3] = a; im.pixels.foreach_set(q[::-1].ravel()); im.filepath_raw = p; im.file_format = "PNG"; im.save()
    return img_mat("felt", p, 0.95)

def stone(top, bottom, r=0.17, t=0.085):
    b = 0.022; arc = [(r - b + b*math.sin(a), t/2 - b + b*math.cos(a)) for a in (0, 0.52, 1.05, 1.57)]
    up = cl.make_lathe("s", [(0, t/2 + 0.004)] + arc + [(r, 0)], 40, mat=top); dn = cl.make_lathe("s", [(r, 0)] + [(x, -z) for x, z in arc[::-1]] + [(0, -t/2)], 40, mat=bottom)
    return [up, dn]

def reversi(m, wood):
    o = []; t = 0.12
    if wood:  # 胡桃の額縁＋明るい木の細い線＋織り目のある緑
        W, B = 1.0, 0.1
        for s in (-1, 1):
            o += [bx((W, B, t), (0, s*(W-B)/2, t/2), m.walnut["x"], 0.012, 2), bx((B, W - 2*B, t), (s*(W-B)/2, 0, t/2), m.walnut["y"], 0.012, 2)]
            o += [bx((0.8, 0.010, 0.006), (0, s*0.403, t - 0.006), m.line, 0), bx((0.010, 0.8, 0.006), (s*0.403, 0, t - 0.006), m.line, 0)]
        o.append(bx((0.82, 0.82, 0.09), (0, 0, 0.05), m.hole, 0)); top = t - 0.012; k = 0.8; c = "2f6b4a"
    else:
        o.append(bx((0.96, 0.96, t), (0, 0, t/2), flat("edge", "1f4a33", 0.8), 0.03, 3)); top = t; k = 0.864; c = "2f6b4a"
    bm = bmesh.new(); uv = bm.loops.layers.uv.new("UVMap"); f = bm.faces.new([bm.verts.new((x*k/2, y*k/2, top + 0.002)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for lp, q in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = q
    o.append(cl.new_mesh_object("felt", bm, mat=felt_mat(c)))
    for tp, bt, x, y in ((m.black, m.white, -0.16, -0.1), (m.white, m.black, 0.18, 0.1)): o += [put(s, (x, y, top + 0.045)) for s in stone(tp, bt, 0.165)]
    return o

def peg(m, rich):
    o = []; w, p = (m.walnut, m.maple) if rich else (m.oak, m.honey); prof = [(0, 0), (0.47, 0), (0.5, 0.02), (0.515, 0.05), (0.51, 0.085), (0.495, 0.1)] + ([(0.468, 0.104), (0.462, 0.096), (0.452, 0.096), (0.446, 0.104)] if rich else []) + [(0, 0.104)]
    o.append(cl.make_lathe("board", prof, 64, mat=w["x"]))
    pr = [(0, 0), (0.042, 0), (0.05, 0.03), (0.043, 0.075), (0.034, 0.092)] + [(0.056*math.sin(a), 0.135 - 0.056*math.cos(a)) for a in (0.75, 1.2, 1.7, 2.2, 2.7)] + [(0, 0.191)] if rich else [(0, 0), (0.058, 0), (0.06, 0.09)] + [(0.06*math.cos(a), 0.1 + 0.06*math.sin(a)) for a in (0.3, 0.7, 1.1)] + [(0, 0.16)]
    for gy in range(-2, 3):
        for gx in range(-2, 3):
            if abs(gx) == 2 and abs(gy) == 2: continue
            c = (gx*0.172, gy*0.172, 0.104)
            o.append(put(cl.make_lathe("hole", [(0.056, 0.0012), (0.044, 0.0016), (0, 0.0012)], 10, mat=m.hole), c))
            if gx or gy: o.append(put(cl.make_lathe("peg", pr, 10, mat=p["z"]), c))
    return o

def shot():
    sc = bpy.context.scene
    m = M(); sets = [[f(m, v) for f in (cards, tiles, reversi, peg)] for v in (False, True)]
    for r, row in enumerate(sets):
        zb = -r * 2.0
        for i, objs in enumerate(row):
            print("TRIS", "AB"[r], ("cards", "tiles", "reversi", "peg")[i], cl.count_triangles(objs))
            R = Matrix.Rotation(math.radians(-12), 4, "Z") @ Matrix.Rotation(math.radians(30), 4, "X")
            bpy.context.view_layer.update()
            zmin = min((R @ o.matrix_world @ v.co).z for o in objs for v in o.data.vertices); S = 1.18
            for o in objs: o.matrix_world = Matrix.Translation((-2.55 + 1.7*i, -1.2, zb - zmin*S)) @ Matrix.Scale(S, 4) @ R @ o.matrix_world
        dk = Wood("5a3d2c", "3a2519", seed=33.0)
        bx((7.4, 0.1, 0.42), (0, -0.1, zb - 0.25), dk["x"], 0.004); bx((7.4, 0.12, 0.05), (0, -0.12, zb - 0.02), flat("edge%d" % r, "a08a80", 0.7), 0.0)
        bx((7.4, 0.05, 1.7), (0, 0.6, zb + 0.75), flat("back%d" % r, "2b1c14", 0.95), 0.0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 0.92, 0.8, 1); bg.inputs[1].default_value = 0.62
    l = bpy.data.lights.new("s", "SUN"); l.energy = 2.4; l.angle = 0.3; l.color = (1, 0.97, 0.92); lo = bpy.data.objects.new("s", l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(40), 0, math.radians(18))
    l.use_shadow = False  # 棚の光は影を落とさない。暗がりは環境光の遮りだけ
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 6.9; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = (0, -20, -0.42); co.rotation_euler = (math.pi/2, 0, 0)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 20; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = 1800, 1010; sc.render.filepath = os.path.join(OUTDIR, "ab.png"); bpy.ops.render.render(write_still=True)

def static_parts(m, name):
    # 絵柄（札・牌の面）と、動く石は焼かない。台・盤・駒だけ
    if name == "stand": return cards(m, True)[6:]
    if name == "tray": return tiles(m, True)[9:]
    if name == "reversi": return reversi(m, True)[:-4]
    if name == "peg": return peg(m, True)

def bake_one():
    name, px = ARGS[2].split(":"); objs = static_parts(M(), name)
    keep = {id(o) for o in objs}
    for o in [o for o in bpy.data.objects if o not in objs]: bpy.data.objects.remove(o)
    finish(objs, "%s_%s" % (name, px), out("%s_%s" % (name, px)), None, int(px), keep_xy=True)

def furniture():
    # 採用済みの家具（サイドボード・急須・マグ・本）と並べる。棚のおもちゃは実物の大きさ（1 単位 = 0.34 m）
    sc = bpy.context.scene; m = M(); P = ARGS[3]; K = 0.31
    for i, f in enumerate((cards, tiles, reversi, peg)):
        T = Matrix.Translation((-0.4 + 0.355*i, -0.02 if i < 2 else -0.04, TOP)) @ Matrix.Scale(K, 4) @ Matrix.Rotation(math.radians(-8), 4, "Z")
        for o in f(m, True): o.matrix_world = T @ o.matrix_world
    def g(n, loc, rz, k=1.0):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(P, n + ".glb")); r = bpy.data.objects.new("r", None); sc.collection.objects.link(r)
        for o in set(bpy.data.objects) - old - {r}:
            if o.parent is None: o.parent = r
        r.location = loc; r.rotation_euler.z = math.radians(rz); r.scale = (k,)*3
    g("midcentury-sideboard", (0, 0, 0), 0, 1.15); g("porcelain-teapot", (-0.68, -0.02, TOP), 160, 0.8); g("lounge-armchair-linen", (-1.75, -0.35, 0), 35)
    bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(flat("floor", "8a7f70", 0.8)); bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 0.5, 0), rotation=(math.pi/2, 0, 0)); bpy.context.object.data.materials.append(flat("wall", "6f7f6c", 0.95))
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (1, 0.95, 0.88, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 0.5
    l = bpy.data.lights.new("k", "AREA"); l.energy = 90; l.size = 1.8; l.color = (1, .93, .84); lo = bpy.data.objects.new("k", l); lo.location = (-1.6, -2.0, 2.6); sc.collection.objects.link(lo); lo.rotation_euler = (Vector((0, 0, 0.7)) - lo.location).to_track_quat("-Z", "Y").to_euler()
    c = bpy.data.cameras.new("c"); c.lens = 46; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = (-0.12, -2.75, 1.55); co.rotation_euler = (Vector((-0.12, 0, 0.72)) - co.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 16; sc.cycles.use_denoising = True; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1500, 800; sc.render.filepath = os.path.join(OUTDIR, "furniture.png"); bpy.ops.render.render(write_still=True)

def sizes():
    # 焼いた物を、遊び 1 つの画面の大きさ（幅 約 860px）で並べる。左 512px、右 1024px
    sc = bpy.context.scene; R = Matrix.Rotation(math.radians(-12), 4, "Z") @ Matrix.Rotation(math.radians(30), 4, "X")
    for r, n in enumerate(("reversi", "peg")):
        for c, px in enumerate((512, 1024)):
            old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=out("%s_%d" % (n, px)))
            for o in set(bpy.data.objects) - old:
                if o.type == "MESH": o.matrix_world = Matrix.Translation((c*1.25, 0, -r*0.95)) @ R @ o.matrix_world
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (1, 0.95, 0.88, 1); bg.inputs[1].default_value = 0.6
    l = bpy.data.lights.new("s", "SUN"); l.energy = 2.4; l.use_shadow = False; lo = bpy.data.objects.new("s", l); sc.collection.objects.link(lo); lo.rotation_euler = (math.radians(40), 0, math.radians(18))
    c = bpy.data.cameras.new("c"); c.type = "ORTHO"; c.ortho_scale = 2.6; co = bpy.data.objects.new("c", c); sc.collection.objects.link(co); sc.camera = co; co.location = (0.625, -20, -0.42); co.rotation_euler = (math.pi/2, 0, 0)
    sc.render.engine = "CYCLES"; sc.cycles.device = "CPU"; sc.cycles.samples = 8; sc.cycles.use_denoising = False; sc.view_settings.view_transform = "Standard"; sc.render.resolution_x, sc.render.resolution_y = 1900, 1390; sc.render.filepath = os.path.join(OUTDIR, "sizes.png"); bpy.ops.render.render(write_still=True)

cl.clear_scene()
if MODE == "bake": bake_one()
if MODE == "sizes": sizes()
if MODE == "furniture":
    import json, struct
    b = open(os.path.join(ARGS[3], "midcentury-sideboard.glb"), "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20+n]); a = j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]; print("SIDEBOARD", a["min"], a["max"]); TOP = a["max"][1] * 1.15
    furniture()
if MODE == "shot": shot()
