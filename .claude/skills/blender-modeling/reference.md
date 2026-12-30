# 共通コードの早見表（`aboxx-props/source/`）

事実はコードから読み取った。詳しい引数・既定値は各ファイルの定義を見る。

## `vendor/cc0-props/pipeline/craft_lib.py`（`cl`。CC0 1.0）

規約: 単位 m、Blender の上は +Z・正面は −Y、原点は底の中心（`normalize_prop` が min_z=0・中心 0 にそろえる）。

| 関数 | 用途 |
|---|---|
| `clear_scene()` | 空のメートル法のシーンにする（Cycles） |
| `make_beveled_box(name, size, center, bevel, segments, rotation, mat)` | 面取りの箱（板・桟・本体） |
| `make_lathe(name, profile_rz, segments, center, rotation, ...)` | (半径, 高さ) の断面を回す（器・轆轤脚・球） |
| `make_swept_tube(name, points, radii, ring_segs, smooth_steps, oval_scale, ...)` | 道に沿って円（楕円）断面を通す（脚・支柱・取っ手） |
| `make_cylinder_detailed`・`make_bolt_or_rivet`・`make_cushion`・`make_panel_with_frame`・`make_mortise_member`・`make_curved_leaf` | 円柱・鋲・膨らんだ座・框と鏡板・ほぞ付きの部材・葉 |
| `boolean_cut(target, cutter)` | 厳密な差分（窓・溝。切り抜く物は削除される） |
| `apply_smooth_by_angle`・`clean_mesh`・`recalc_normals_outward`・`apply_all_modifiers` | 仕上げ |
| `normalize_prop(objs, prop_id)` | 変形を焼き込み、底の中心を原点へ |
| `unwrap_prop_uvs(objs, island_margin)` | UV0（`UVMap`）を開く。2 枚目 `UVMap_Lightmap` も作る（`propkit.bake` が 2 枚目を消す） |
| `count_triangles(objs)`・`get_world_bbox(objs)` | 三角形数・外形 |
| `generate_lod1`・`generate_collider` | LOD・当たり（ここでは使わない） |

## `vendor/cc0-props/pipeline/pbr_materials.py`（`pm`）

材質の工場（手続きの材質。外部画像なし）: `mat_wood(name, species, finish, grain_axis, color_override, seed)`（`finish` = matte／satin／lacquer。`grain_axis` = X／Y／Z）・`mat_metal(kind)`（brass・aged_brass・brushed_steel・cast_iron・copper など）・`mat_ceramic`・`mat_fabric(weave)`（linen・canvas・tatami・washi・velvet・knit）・`mat_leather`・`mat_stone`・`mat_plastic`・`mat_rubber`・`mat_paper`・`mat_foliage`・`mat_soil`・`mat_food`・`mat_emissive`・`mat_glass`、`mat_relief`（絵と高さから）。`seed` で模様をずらす。内部の `_init_mat`・`_mix_color`・`_attach_bake_target` などは `propkit.bake` が使う。**`bake_prop_pbr` は PIL が要るので使わない。**

## `propkit.py`（自作の焼き込みと書き出し）

| 名前 | 用途 |
|---|---|
| `bake(objs, name, color_px, data_px)` | 1 つに結合して焼く（色 8・凹凸 8・粗さ 4・金属 4・AO 64・発光 4 サンプル）。`ao-roughness-metallic` に束ね、画像を pack、材質 1 つに |
| `finish(objs, name, out, unwrap=None, color_px=1024, keep_xy=False)` | 原点そろえ → UV → 焼き込み → GLB 書き出し。`TRIS`・`SIZE_M`・`GLB` を表示 |
| `load_shape(path)` | Sculta などの形の GLB を、部品ごとの物体として読む（頂点をつなぎ直す） |

## `partkit.py`（部屋の家具で共通。`from partkit import *`）

`lin(hex)`（16 進→リニア）・`Wood(light, dark, finish, seed)`（`w["x"]`/`["y"]`/`["z"]` で木目の向きごとの材質）・`bx(size, pos, mat, bevel, seg, rot, name)`・`loft(path, sizes, mat, chamfer, up, ...)`（角を落とした四角い断面を道に沿って通す）・`extrude(pts, y0, y1, mat)`・`soft(ob, width, seg, angle)`・`put(ob, pos, rz, rx, ry)`・`paper_glow(name, z0, z1, color, strength, stops)`（光る紙・笠）・`out(name)`・`done(objs, name, color_px, unwrap)`・`noise`・`rgb`・`mix`・`step`・`calm`・`painted(ob, name, color, height, rough, metal, depth, data_div, emit)`（描いた絵を材質に）・`join`・`rug_mesh(hw, hd, ...)`・`rug_grid`・`planar_uv(ob, x0, x1, z0, z1)`・`run(parts)`（`<出力フォルダ> <部品名,…>` を読んで 1 部品ずつ作る）。

## 新しい部屋のテーマ（既存の様式）

各テーマのスクリプトは「1 素材 = 1 関数」で、末尾の `run({"素材名": 関数, …})` に登録する。新しい素材は、近いテーマのスクリプトの関数をひな形にする。
