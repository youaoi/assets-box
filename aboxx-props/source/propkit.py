# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""自作の家具: cc0-props（CC0。8ff0085）の形づくり craft_lib と材質 pbr_materials を使い、焼き込みと GLB 書き出しは自前で行う。
使い方: 素材集（8ff008500de2a44dc28acbfc744adc57cdae3e16 の版）は vendor/cc0-props/ に写してある（無改変。vendor/cc0-props/README.md）。
  環境変数 CC0_PROPS_SRC があればその場所（pipeline/ を持つ dir）を使い、無ければ vendor/cc0-props を使う。
  blender -b --factory-startup -P aboxx-props/source/zabuton.py -- <出力の .glb の絶対パス> ai
（Blender 5.3.0 で確認。計画書 本体の計画 §9）"""
import sys, types, time, os
import numpy as np
SRC = os.environ.get("CC0_PROPS_SRC") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor", "cc0-props")
sys.path.insert(0, SRC)
sys.modules.setdefault("PIL", types.SimpleNamespace(Image=None))  # 素材集の焼き込み（PIL が要る）は使わない
import bmesh
import bpy
from mathutils import Matrix
from pipeline import craft_lib as cl, pbr_materials as pm


def bake(objs, name, color_px=1024, data_px=512):
    """1 枚の UV にまとめ、色・凹凸・AO/粗さ/金属（必要なら発光）を焼いて、GLB 用の材質 1 つに替える"""
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    ob = bpy.context.view_layer.objects.active
    ob.name = name
    while len(ob.data.uv_layers) > 1:
        ob.data.uv_layers.remove(ob.data.uv_layers[-1])
    mats = [s.material for s in ob.material_slots]
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    sc.render.bake.margin = 8
    raw = {}

    def one(key, px, kind, samples, channel=None, space="Non-Color"):
        t = time.time()
        img = bpy.data.images.new(key, px, px, alpha=False)  # Godot が <GLB の名前>_<この名前>.png で取り出す
        img.colorspace_settings.name = space
        tg = pm._attach_bake_target(mats, img)
        rw = [(m, *pm._rewire_for_emit_channel(m, channel)) for m in mats] if channel else []
        sc.cycles.samples = samples
        bpy.ops.object.bake(type=kind)
        for m, e, s in rw:
            pm._restore_surface(m, e, s)
        pm._detach_bake_target(tg)
        a = np.empty(px * px * 4, np.float32)
        img.pixels.foreach_get(a)
        raw[key] = a.reshape(px, px, 4)
        print("BAKE %s %.1fs" % (key, time.time() - t))
        return img

    albedo = one("albedo", color_px, "EMIT", 8, "Base Color", "sRGB")
    normal = one("normal", data_px, "NORMAL", 8)
    rough = one("rough", data_px, "EMIT", 4, "Roughness")
    metal = one("metal", data_px, "EMIT", 4, "Metallic")
    ao = one("ao", data_px, "AO", 64)
    orm = bpy.data.images.new("ao-roughness-metallic", data_px, data_px, alpha=False)
    orm.colorspace_settings.name = "Non-Color"
    px = np.ones((data_px, data_px, 4), np.float32)
    px[..., 0], px[..., 1], px[..., 2] = raw["ao"][..., 0], raw["rough"][..., 0], raw["metal"][..., 0]
    orm.pixels.foreach_set(px.ravel())
    has_e = pm._has_emission(mats)
    emi = one("emission", color_px, "EMIT", 4, "Emission", "sRGB") if has_e else None
    for im in [albedo, normal, orm] + ([emi] if emi else []):
        im.pack()
    mat, nt, bsdf, _ = pm._init_mat(name)

    def tex(im):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = im
        return n
    nt.links.new(tex(albedo).outputs["Color"], bsdf.inputs["Base Color"])
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(tex(orm).outputs["Color"], sep.inputs[0])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    nt.links.new(sep.outputs["Blue"], bsdf.inputs["Metallic"])
    g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
    g.interface.new_socket(name="Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = g
    nt.links.new(sep.outputs["Red"], gn.inputs["Occlusion"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex(normal).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    if emi:
        nt.links.new(tex(emi).outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = 1.0
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.material_index = 0
    return ob


def finish(objs, name, out, unwrap=None, color_px=1024, keep_xy=False):
    """床に置いた原点へそろえ、UV を開き、焼いて GLB に出す。正面は Blender の -Y（Godot の +Z）。unwrap = 継ぎ目を自分で決めるときの割り付け（無ければ自動）。color_px = 色の画像の辺（ほかはその半分）。keep_xy = 作ったときの中心を原点のまま使う（三脚のように、外形のまん中と軸がずれる物）"""
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    mid = [(min(p[i] for p in pts) + max(p[i] for p in pts)) / 2 for i in (0, 1)]
    lo, hi = cl.normalize_prop(objs, name)
    if keep_xy:
        for o in objs:
            o.data.transform(Matrix.Translation((mid[0], mid[1], 0)))
    if unwrap:
        unwrap(objs)
    else:
        cl.unwrap_prop_uvs(objs, island_margin=0.006)
    print("TRIS", cl.count_triangles(objs), "SIZE_M", [round(v, 3) for v in (hi - lo)])
    ob = bake(objs, name, color_px, color_px // 2)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=True, export_apply=True, export_tangents=False, export_animations=False, export_extras=False)
    print("GLB", os.path.getsize(out))


def load_shape(path):
    """Sculta などで作った形の GLB を読み、部品ごとの物体にする（名前は部品名。材質は外す）"""
    bpy.ops.import_scene.gltf(filepath=path)
    out = []
    for o in [o for o in bpy.data.objects if o.type == "MESH"]:
        o.name = o.name.split(".")[0]
        w = o.matrix_world.copy()
        o.parent = None
        o.data.transform(w)
        o.matrix_world = Matrix.Identity(4)
        o.data.materials.clear()
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)  # glTF は面ごとに頂点が分かれているので、つなぎ直す
        bm.to_mesh(o.data)
        bm.free()
        cl.apply_smooth_by_angle(o)
        out.append(o)
    return out
