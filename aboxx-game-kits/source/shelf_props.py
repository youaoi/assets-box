# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""「遊ぶ」棚のモデルの素材 5 点（本体の計画）。assets/props/toys/ の GLB はこれで作る。
使い方: CC0_PROPS_SRC=<素材集の版 8ff0085> blender -b --factory-startup -P shelf_props.py -- <出力フォルダ> <名前[:色の画像の辺],...>（省略で全部・512）
aboxx-props/source/ の partkit.py を使う。単位はアプリの棚と同じ（1 = 100px）。正面は -Y、上は +Z。底の面は見えないので付けない。
動く物（駒・石・鉛筆）は、台と同じ画像を使う別の部品として出す（Godot 側は部品の名前で取り出す）。札・牌の絵柄と、リバーシのマス目は焼かない（アプリが実行時に貼る）"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "aboxx-props", "source"))
from partkit import *

AWAY = 3.0  # 焼くときだけ、別の部品を台から離しておく（重なりの影を付けない）


def flat(name, h, rough=0.55, coat=0.0):
    mat, _, bsdf, _ = pm._init_mat(name)
    bsdf.inputs["Base Color"].default_value = (*lin(h), 1)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Coat Weight"].default_value = coat
    return mat


def walnut():
    return Wood("8c6848", "533a27", seed=3.0)


def brass():
    return pm.mat_metal("brass", kind="brass", color=lin("c9a050"), roughness=0.35)


def stand():
    """札立て: 溝の前後の棒と底。札は溝の中（奥行き ±0.06）に立つ"""
    w = walnut()["x"]
    o = [bx((0.98, 0.10, 0.115), (0, -0.115, 0.0575), w, 0.014, 2), bx((0.98, 0.10, 0.15), (0, 0.115, 0.075), w, 0.014, 2), bx((0.95, 0.15, 0.012), (0, 0, 0.006), w, 0.0)]
    pin = [(0.024, 0), (0.024, 0.008), (0.014, 0.015), (0, 0.016)]
    return {"Stand": o + [put(cl.make_lathe("pin", pin, 16, mat=brass()), (x, -0.165, 0.058), rx=90) for x in (-0.43, 0.43)]}


def tray():
    """牌の盆: 縁の高さ 0.09、中の底 0.05"""
    w = walnut(); W, D, B = 1.16, 0.46, 0.032
    o = [bx((W - 0.02, D - 0.02, 0.05), (0, 0, 0.025), w["x"], 0.0)]
    for s in (-1, 1):
        o += [bx((W, B, 0.09), (0, s * (D - B) / 2, 0.045), w["x"], 0.012, 2), bx((B, D - 2 * B, 0.09), (s * (W - B) / 2, 0, 0.045), w["y"], 0.012, 2)]
    return {"Tray": o + [bx((W - 0.08, 0.006, 0.013), (0, -D / 2 - 0.001, 0.045), brass(), 0.0)]}


def reversi():
    """額縁（内のり 0.8）と石 1 つ（上が黒・下が白。白い石は裏返して使う）"""
    w, line = walnut(), flat("line", "b08a55", 0.7); W, B, t = 1.0, 0.1, 0.12; o = []
    for s in (-1, 1):
        o += [bx((W, B, t), (0, s * (W - B) / 2, t / 2), w["x"], 0.012, 2), bx((B, W - 2 * B, t), (s * (W - B) / 2, 0, t / 2), w["y"], 0.012, 2)]
        o += [bx((0.8, 0.012, 0.012), (0, s * 0.398, t - 0.009), line, 0.0), bx((0.012, 0.8, 0.012), (s * 0.398, 0, t - 0.009), line, 0.0)]
    r, h, b = 0.165, 0.09, 0.022
    arc = [(r - b + b * math.sin(a), h / 2 - b + b * math.cos(a)) for a in (0, 0.52, 1.05, 1.57)]
    up = cl.make_lathe("s", [(0, h / 2 + 0.003)] + arc + [(r, 0)], 40, mat=flat("black", "1d1b1a", 0.36, 0.4))
    dn = cl.make_lathe("s", [(r, 0)] + [(x, -z) for x, z in arc[::-1]] + [(0, -h / 2 - 0.003)], 40, mat=flat("white", "e0d7c2", 0.42, 0.3))
    return {"Frame": o, "Stone": [up, dn]}


def peg():
    """丸盤（空いた穴 2 つだけ形がある。ほかの穴は駒の下で見えない）と、首のある駒 1 本。
    穴は 1 手目を動かしたあとの並び（まん中から手前へ 1 つ目・2 つ目）。始めの並びだと、まん中の穴が手前の駒に隠れる。
    縁の明るさは盤の上の面と駒の間（駒と同じ明るさだと、穴より輪の印に見える。小川 2026-12-26）"""
    w, rim, hole = walnut(), Wood("aa8258", "8c6844", seed=15.0), flat("hole", "1a0f08", 0.95)
    top = Wood("9c7550", "60442e", seed=7.0)
    side = [(0.485, 0), (0.505, 0.02), (0.515, 0.05), (0.51, 0.085), (0.497, 0.1), (0.480, 0.104), (0.474, 0.096), (0.466, 0.096), (0.460, 0.104)]
    o = [cl.make_lathe("side", side, 64, mat=w["x"]), cl.make_lathe("top", [(0.460, 0.104), (0, 0.104)], 64, mat=top["x"])]
    for i in (1, 2):
        o.append(put(cl.make_lathe("rim", [(0.072, 0.104), (0.068, 0.110), (0.058, 0.110), (0.053, 0.105)], 28, mat=rim["x"]), (0, -0.175 * i, 0)))
        o.append(put(cl.make_lathe("hole", [(0.054, 0.1055), (0, 0.1055)], 28, mat=hole), (0, -0.175 * i, 0)))
    # 首のある駒（対局の駒は円柱に丸い頭のまま）
    p = [(0.042, 0), (0.05, 0.03), (0.043, 0.075), (0.034, 0.092)] + [(0.056 * math.sin(a), 0.135 - 0.056 * math.cos(a)) for a in (0.75, 1.2, 1.7, 2.2, 2.7)] + [(0, 0.191)]
    return {"Board": o, "Peg": [cl.make_lathe("peg", p, 16, mat=Wood("efcd98", "d3a567", seed=15.0)["z"])]}


def notebook():
    """布張りの表紙・生成りの紙の束・綴じの帯と、木軸の鉛筆。紙の面の絵はアプリが貼る（面は -Y へ 0.05）"""
    W, H = 0.66, 0.8
    cloth, page = pm.mat_fabric("cloth", lin("4b6268")) if "mat_fabric" in dir(pm) else flat("cloth", "4b6268", 0.95), flat("page", "eee3c8", 0.85)
    o = [bx((W + 0.03, 0.022, H + 0.025), (0, 0.05, (H + 0.025) / 2), cloth, 0.007, 2), bx((W, 0.09, H), (0.004, -0.005, H / 2 + 0.008), page, 0.008, 2), bx((0.055, 0.106, H + 0.025), (-W / 2 + 0.012, 0.002, (H + 0.025) / 2), cloth, 0.009, 2)]
    # 鉛筆: x 向き。左から消しゴム・金具・六角の軸・削った木・芯
    ax = lambda prof, seg, m: put(cl.make_lathe("p", prof, seg, mat=m), ry=90)
    body = Wood("d9a868", "b98348", seed=21.0)
    pen = [ax([(0, -0.365), (0.046, -0.363), (0.054, -0.350), (0.054, -0.31)], 18, flat("eraser", "c08a7c", 0.85)),
           ax([(0.058, -0.31), (0.058, -0.29), (0.053, -0.285), (0.058, -0.28), (0.058, -0.245)], 18, brass()),
           ax([(0.056, -0.245), (0.057, 0.28)], 6, body["x"]), ax([(0.057, -0.235), (0.0585, -0.235), (0.0585, -0.195), (0.057, -0.195)], 6, flat("band", "4b6268", 0.6)),
           ax([(0.056, 0.28), (0.016, 0.40)], 18, flat("cut", "ecd0a0", 0.8)), ax([(0.016, 0.40), (0, 0.45)], 12, flat("lead", "2a2623", 0.5))]
    return {"Notebook": o, "Pen": pen}


PARTS = {"toy-card-stand": stand, "toy-tile-tray": tray, "toy-reversi-board": reversi, "toy-peg-board": peg, "toy-notebook": notebook}


def make(name, px):
    parts = PARTS[name](); objs = []; order = list(parts)
    for i, k in enumerate(order):
        for o in parts[k]:
            o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
            if i == 0:  # 台の底の面を外す
                bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.99 and f.calc_center_median().z < 0.003], context="FACES"); bm.to_mesh(o.data); bm.free()
            o.data.transform(Matrix.Translation((AWAY * i, 0, 0))); objs.append(o)
    cl.unwrap_prop_uvs(objs, island_margin=0.006)
    ob = bake(objs, name, px, max(px // 2, 256))
    # 部品ごとに分ける（画像と材質は 1 つのまま）
    out_ = []
    for i, k in enumerate(order):
        c = ob.copy(); c.data = ob.data.copy(); bpy.context.scene.collection.objects.link(c)
        bm = bmesh.new(); bm.from_mesh(c.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if round(v.co.x / AWAY) != i], context="VERTS"); bm.to_mesh(c.data); bm.free()
        c.data.transform(Matrix.Translation((-AWAY * i, 0, 0))); out_.append(c)
    bpy.data.objects.remove(ob)
    for c, k in zip(out_, order):
        c.name = c.data.name = k; print("TRIS", name, k, cl.count_triangles([c]))
    bpy.ops.object.select_all(action="DESELECT")
    for c in out_: c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out(name), export_format="GLB", use_selection=True, export_apply=True, export_tangents=False, export_animations=False, export_extras=False)
    print("GLB", name, px, os.path.getsize(out(name)))


for a in (ARGS[1].split(",") if len(ARGS) > 1 else list(PARTS)):
    n, _, px = a.partition(":")
    cl.clear_scene()
    for m in list(bpy.data.materials) + list(bpy.data.images):
        (bpy.data.materials if isinstance(m, bpy.types.Material) else bpy.data.images).remove(m)
    make(n, int(px or 512))
