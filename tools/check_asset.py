#!/usr/bin/env python3
"""素材 1 件ごとの検査（標準ライブラリだけ。Blender は要らない。再生成はしない）。
使い方:
  python3 tools/check_asset.py                    # 全部（置いた素材すべて）
  python3 tools/check_asset.py fit-ash zabuton-ai # 名前で指定（素材 dir のパスでもよい）
  python3 tools/check_asset.py --style aboxx-props --warn-as-error
見る物（スタイルの決まりは <スタイル>/style.json）:
  ① glb の形式: 先頭 'glTF'・版 2・長さが実ファイルと一致・JSON と BIN の 2 つの chunk・buffer の長さ
  ② 形: 三角形だけ・三角形数が meta と一致し上限以内・材質 1 つ・skin/animation/拡張なし・外形の大きさ
  ③ 画像: glb に埋め込まれた画像が必須の名前を持つ・PNG・2 の冪の大きさ・正方形（例外の種類を除く）・色より大きい画像がない・meta と一致
  ④ 同名の PNG（Godot が取り出した写し）が埋め込みと同じ中身か
  ⑤ 容量: glb 単体と素材全体の上限・meta の files/bytes と実物の一致
  ⑥ 原点: 床に置く種類（家具・灯り・敷物・棚の枠）は、足元が y=0・横の中心が x=0 付近（警告）
  ⑦ 版の組（style.json に variants があるスタイルだけ）: ファイルが全部そろう・通常版と作家性版の形と骨と動きが同じ・動きの名前が決まりどおり
  ⑧ meta.json: 必須の項目・名前が dir 名と同じ・分け方のフォルダが style.json の categories にある（決めているスタイルだけ）・種類がスタイルの一覧にある・生成スクリプトがスタイルの中にある
  ⑨ カタログサイトに載せるスタイル（style.json に web がある）: 日本語の名前がある・Web 表示用（web/）が元と組になっている
終了コード: 失敗（NG）があれば 1。警告（WARN）は --warn-as-error のときだけ失敗にする。"""
import argparse
import json
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import action  # noqa: E402
from _common import ROOT, styles, metas, read_glb, triangles, embedded_images, png_size, geometry, asset_files, web_problem  # noqa: E402

REQUIRED_META = ["name", "kind", "rooms", "slot", "created", "generator", "triangles", "images", "files", "bytes",
                 "adoption_cards", "app_status", "app_paths", "ledger", "origin"]
PNG_SIG = b"\x89PNG\r\n\x1a\n"


def glb_header(b, errs):
    if len(b) < 20 or b[:4] != b"glTF":
        errs.append("glb の先頭が 'glTF' でない")
        return None
    ver, total = struct.unpack("<II", b[4:12])
    if ver != 2:
        errs.append(f"glb の版が 2 でない: {ver}")
    if total != len(b):
        errs.append(f"glb の長さが実ファイルと違う: ヘッダ {total} / 実際 {len(b)}")
    n0, t0 = struct.unpack("<II", b[12:20])
    if t0 != 0x4E4F534A:
        errs.append("最初の chunk が JSON でない")
        return None
    o = 20 + n0
    if o + 8 > len(b):
        errs.append("BIN chunk がない")
        return None
    n1, t1 = struct.unpack("<II", b[o:o + 8])
    if t1 != 0x004E4942:
        errs.append("2 つめの chunk が BIN でない")
    if o + 8 + n1 > len(b):
        errs.append("BIN chunk が glb の長さを超える")
    return json.loads(b[20:20 + n0]), n1


def check_one(dp, meta, style, errs, warns):
    rel = os.path.relpath(dp, ROOT)
    lim, im, org = style["limits"], style["images"], style["origin"]
    kind = meta.get("kind")
    for k in REQUIRED_META:
        if k not in meta:
            errs.append(f"meta に {k} がない")
    if errs:
        return
    if meta["name"] != os.path.basename(dp):
        errs.append(f"meta.name {meta['name']!r} が dir 名 {os.path.basename(dp)!r} と違う")
    if style.get("categories") and (len(rel.split(os.sep)) != 4 or rel.split(os.sep)[2] not in style["categories"]):
        errs.append("置き場所が toys/<分け方のフォルダ>/<素材名>/ でないか、フォルダが style.json の categories にない")
    if kind not in style["kinds"]:
        errs.append(f"種類 {kind!r} がスタイルの一覧にない")
    script = meta["generator"].get("script")
    if script and not os.path.isfile(os.path.join(ROOT, rel.split(os.sep)[0], script)):
        errs.append(f"生成スクリプトがスタイルの中にない: {script}")
    # ⑤ files・bytes
    on_disk = set(asset_files(dp))
    if on_disk != set(meta["files"]):
        errs.append(f"ファイルの一覧が meta と違う: {sorted(on_disk ^ set(meta['files']))}")
    for fn, sz in meta["files"].items():
        p = os.path.join(dp, fn)
        if os.path.isfile(p) and os.path.getsize(p) != sz:
            errs.append(f"{fn}: 大きさが meta と違う")
    total = sum(os.path.getsize(os.path.join(dp, f)) for f in meta["files"] if os.path.isfile(os.path.join(dp, f)))
    if total != meta["bytes"]:
        errs.append(f"bytes が実物の合計と違う: meta {meta['bytes']} / 実際 {total}")
    if total > lim["asset_bytes_max"]:
        errs.append(f"素材全体 {total / 1048576:.2f} MB が上限 {lim['asset_bytes_max'] / 1048576:.2f} MB を超える")
    glbs = [f for f in meta["files"] if f.endswith(".glb")]
    if style.get("web"):                    # カタログサイトに載せるスタイル
        if meta["kind"] == "toy" and "categories" in style and not (meta.get("tokucho") and meta.get("level")):
            errs.append("meta.json に tokucho（見分ける特徴）と level（ぽってりレベル）がない（題材の一覧に出る。tools/init_toy.py が設計データから入れる）")
        if not meta.get("title"):
            errs.append("日本語の名前（meta.json の title）がない")
        if web_problem(dp):
            errs.append(web_problem(dp) + "（tools/refresh_meta.py で作り直せる）")
    if style.get("variants"):
        check_pair(dp, meta, style, glbs, errs)
    if not glbs:
        # 画像だけの素材（テクスチャ）
        for fn in meta["files"]:
            if fn.endswith(".png"):
                b = open(os.path.join(dp, fn), "rb").read()
                if b[:8] != PNG_SIG:
                    errs.append(f"{fn}: PNG でない")
                    continue
                w, h = png_size(b)
                for s in (w, h):
                    if s not in im["sizes_allowed"]:
                        errs.append(f"{fn}: 辺 {s}px は許す大きさ {im['sizes_allowed']} にない")
        return
    for g in glbs:
        check_glb(dp, g, meta, style, errs, warns)


def check_pair(dp, meta, style, glbs, errs):
    """通常版と作家性版の組。色替えの絵と値は両方の版に要る。"""
    n = meta["name"]
    lost = [n + v + e for v in style["variants"] for e in ("_base.png", "_zone.png", "_iro.json") if n + v + e not in meta["files"]]
    if n + ".glb" not in glbs or lost:
        errs.append(f"ファイルが足りない: {lost or n + '.glb'}")
        return
    got = [read_glb(os.path.join(dp, g)) for g in glbs if os.path.isfile(os.path.join(dp, g))]
    if len(got) > 1 and any(geometry(*g) != geometry(*got[0]) for g in got[1:]):
        errs.append("通常版と作家性版の形・UV・骨・動きが違う")
    clips = sorted(a["name"] for a in got[0][0].get("animations", [])) if got else []
    if clips != sorted(style.get("clips", [])):
        errs.append(f"動きの名前が決まりと違う: {sorted(set(clips) ^ set(style.get('clips', [])))}")
    if clips != sorted(meta.get("clips", [])):
        errs.append("動きの名前が meta と違う")


def folder_of(name):
    return next((d for st in styles() for d, m in metas(st) if m["name"] == name), None)


def check_glb(dp, glb, meta, style, errs, warns):
    """glb 1 本の検査。1 素材に版違いの glb が複数あるスタイルでは、版ごとに呼ぶ。"""
    lim, im, org, kind = style["limits"], style["images"], style["origin"], meta["kind"]
    gp = os.path.join(dp, glb)
    b = open(gp, "rb").read()
    if len(b) > lim["glb_bytes_max"]:
        errs.append(f"glb {len(b) / 1048576:.2f} MB が上限 {lim['glb_bytes_max'] / 1048576:.2f} MB を超える")
    hd = glb_header(b, errs)
    if not hd:
        return
    j, binlen = hd
    # buffer の長さ
    for bf in j.get("buffers", []):
        if bf["byteLength"] > binlen:
            errs.append("buffer の長さが BIN chunk より大きい")
    # ② 形
    tri = triangles(j)
    for me in j.get("meshes", []):
        for p in me["primitives"]:
            if p.get("mode", 4) != 4:
                errs.append("三角形以外の primitive がある")
    if tri != meta["triangles"]:
        errs.append(f"三角形数が meta と違う: glb {tri} / meta {meta['triangles']}")
    if tri > lim["triangles_max"]:
        errs.append(f"三角形 {tri} が上限 {lim['triangles_max']} を超える")
    if len(j.get("materials", [])) != lim["materials"]:
        errs.append(f"材質が {len(j.get('materials', []))} 個（決まりは {lim['materials']} 個）")
    if len(j.get("skins", [])) > lim["skins"]:
        errs.append("skin がある")
    ugoki, yoi = sorted(x.get("name", "") for x in j.get("animations", [])), lim.get("animations_only_for", {}).get(meta["name"])
    if yoi is not None:                         # 動きを持ってよいと決めた素材は、決めた名前の動きが全部あって、ほかにないこと
        if ugoki != sorted(yoi):
            errs.append(f"動きが決まりと違う: glb {ugoki} / 決まり {sorted(yoi)}")
    elif len(ugoki) > lim["animations"]:
        errs.append("animation がある")
    if "categories" not in style:
        errs.extend(action.problems(dp, ROOT, j, folder_of))
        if ugoki and not os.path.isfile(os.path.join(dp, "action.json")):
            warns.append("動きがあるのに action.json がない（サイトで動かせない。aboxx-props/ACTIONS.md）")
    ext = set(j.get("extensionsUsed", [])) - set(lim["extensions_used"])
    if ext:
        errs.append(f"許していない拡張: {sorted(ext)}")
    mn, mx = [1e9] * 3, [-1e9] * 3
    oki = {j["nodes"][i]["mesh"]: j["nodes"][i].get("translation", [0, 0, 0])     # 部品の置き場。部品ごとの原点を持つ素材（ガチャの台など）で要る
           for i in j["scenes"][j.get("scene", 0)]["nodes"] if "mesh" in j["nodes"][i]}
    for k, me in enumerate(j["meshes"]):
        for p in me["primitives"]:
            a, t = j["accessors"][p["attributes"]["POSITION"]], oki.get(k, [0, 0, 0])
            for i in range(3):
                mn[i], mx[i] = min(mn[i], a["min"][i] + t[i]), max(mx[i], a["max"][i] + t[i])
    ext_m = max(mx[i] - mn[i] for i in range(3))
    if ext_m > lim["extent_max_m"]:
        errs.append(f"外形の最大 {ext_m:.2f} m が上限 {lim['extent_max_m']} m を超える")
    if kind in org["floor_kinds"]:
        if abs(mn[1]) > org["floor_min_y_tolerance_m"]:
            warns.append(f"足元が y=0 でない（最小 y = {mn[1]:+.3f} m）")
        if abs((mn[0] + mx[0]) / 2) > org["center_x_tolerance_m"]:
            warns.append(f"横の中心が x=0 からずれている（{(mn[0] + mx[0]) / 2:+.3f} m）")
    # ③ 画像
    emb = embedded_images(j, b[20 + struct.unpack('<I', b[12:16])[0] + 8:])
    names = set(emb)
    if im.get("embedded_any_name"):
        # 絵の名前を決めず、枚数と大きさだけを見るスタイル。横に置く絵は meta の images と tools/check.py で見る
        if len(emb) != im["embedded_count"]:
            errs.append(f"{glb}: 埋め込みの画像が {len(emb)} 枚（決まりは {im['embedded_count']} 枚）")
        for n, data in emb.items():
            if data[:8] != PNG_SIG or "%dx%d" % png_size(data) != meta["images"].get("glb"):
                errs.append(f"{glb}: 画像 {n} の形式か大きさが meta と違う")
        for n, size in meta["images"].items():
            w, h = map(int, size.split("x"))
            if w not in im["sizes_allowed"] or h not in im["sizes_allowed"]:
                errs.append(f"画像 {n} の {size} は許す大きさ {im['sizes_allowed']} にない")
            if w != h and kind not in im["square_required_except_kinds"]:
                errs.append(f"画像 {n} が正方形でない（{size}）")
        return
    for r in im["required"]:
        if r not in names:
            errs.append(f"必須の画像 {r} が glb にない")
    for n in names - set(im["required"]) - set(im["optional"]):
        errs.append(f"決まりにない画像 {n}")
    if "emission" in names and kind not in im["emission_only_kinds"]:
        errs.append(f"発光の画像は {im['emission_only_kinds']} だけ（この素材は {kind}）")
    sizes = {}
    for n, data in emb.items():
        if data[:8] != PNG_SIG:
            errs.append(f"画像 {n} が PNG でない")
            continue
        w, h = png_size(data)
        sizes[n] = (w, h)
        for s in (w, h):
            if s not in im["sizes_allowed"]:
                errs.append(f"画像 {n} の辺 {s}px は許す大きさ {im['sizes_allowed']} にない")
        if w != h and kind not in im["square_required_except_kinds"]:
            errs.append(f"画像 {n} が正方形でない（{w}x{h}）")
        if f"{w}x{h}" != meta["images"].get(n):
            errs.append(f"画像 {n} の大きさが meta と違う: glb {w}x{h} / meta {meta['images'].get(n)}")
    if "albedo" in sizes and im["data_not_larger_than_albedo"]:
        for n, (w, h) in sizes.items():
            if n != "albedo" and (w > sizes["albedo"][0] or h > sizes["albedo"][1]):
                errs.append(f"画像 {n}（{w}x{h}）が色（{sizes['albedo'][0]}x{sizes['albedo'][1]}）より大きい")
    # ④ 同名 PNG が埋め込みと同じか
    stem = glb[:-4]
    for n, data in emb.items():
        side = os.path.join(dp, f"{stem}_{n}.png")
        if os.path.isfile(side) and open(side, "rb").read() != data:
            errs.append(f"{stem}_{n}.png が glb の埋め込みと違う")
        if not os.path.isfile(side):
            warns.append(f"{stem}_{n}.png（Godot が取り出す写し）が無い")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("names", nargs="*")
    ap.add_argument("--style", default=None)
    ap.add_argument("--warn-as-error", action="store_true")
    a = ap.parse_args()
    sts = [a.style] if a.style else styles()
    if not sts:
        sys.exit("スタイル（直下に style.json を持つ dir）がありません")
    total = ng = wn = 0
    for st in sts:
        with open(os.path.join(ROOT, st, "style.json"), encoding="utf-8") as f:
            style = json.load(f)
        for dp, meta in metas(st):
            nm = os.path.basename(dp)
            if a.names and nm not in a.names and os.path.abspath(dp) not in [os.path.abspath(x) for x in a.names]:
                continue
            errs, warns = [], []
            check_one(dp, meta, style, errs, warns)
            total += 1
            for e in errs:
                print(f"NG   {os.path.relpath(dp, ROOT)}: {e}")
            for w in warns:
                print(f"WARN {os.path.relpath(dp, ROOT)}: {w}")
            ng += bool(errs)
            wn += len(warns)
    if a.names and total == 0:
        sys.exit("指定した素材が見つかりません: " + ", ".join(a.names))
    print(f"検査 {total} 件、NG {ng} 件、WARN {wn} 件")
    sys.exit(1 if ng or (a.warn_as_error and wn) else 0)


if __name__ == "__main__":
    main()
