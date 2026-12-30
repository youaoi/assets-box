#!/usr/bin/env python3
"""おもちゃ（通常版と作家性版の組）を取り込み、meta.json を作る（標準ライブラリだけ。Blender は要らない）。
使い方: python3 tools/init_toy.py --from <生成の出力フォルダ> --category <フォルダ> --sekkei skills/potteri-wood-toys/sekkei/<テーマ>.json <id>…      # 設計データで作った体。名前・特徴・骨タイプは設計から読む
        python3 tools/init_toy.py --from <生成の出力フォルダ> --category <フォルダ> --title <日本語の名前> --rig <骨タイプ> --tokucho <見分ける特徴> --level <レベル> --script skills/potteri-wood-toys/examples/<id>.py <id>      # スクリプトで作った体
  --category は toys/ の下の分け方。style.json の categories にある名前だけ（増やすときは先にそこへ足す）
  --style Potteri-wood-toys（既定）  --rig stand（骨タイプ。同じ値の id だけをまとめて渡す）  --note 文  --force（作り直した物で置き換える）
入力の 8 ファイル: <id>{,_sakka}{.glb,_base.png,_zone.png,_iro.json}。同じ版どうしで組にし、形が違えば止める。
Web 表示用の軽い版（web/）も一緒に作る（numpy と Pillow が要る。スキルの環境の python で動かすとそろっている）。元のファイルと同じコミットに入れる。
書いたあとに: python3 tools/check_asset.py <id> → python3 tools/make_catalog.py → python3 tools/check.py"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, metas, read_glb, triangles, embedded_images, png_size, geometry  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("ids", nargs="+")
ap.add_argument("--from", dest="src", required=True)
ap.add_argument("--script", default="", help="生成スクリプト（スタイルからの相対パス。{id} は素材名に置き換わる）")
ap.add_argument("--args", default="<出力先>")
ap.add_argument("--rig", default="")
ap.add_argument("--category", required=True, help="toys/ の下のフォルダ（style.json の categories の名前）")
ap.add_argument("--title", default="", help="日本語の名前。1 体ずつ渡す")
ap.add_argument("--tokucho", default="", help="見分ける特徴を短く。題材の一覧（スキルの references/daizai.md）に出る")
ap.add_argument("--level", default="", help="ぽってりレベル。例 顔3・体5")
ap.add_argument("--sekkei", default="", help="設計データ（JSON）。title・tokucho・level・骨タイプを、ここから読む。--script と --rig は要らない")
ap.add_argument("--style", default="Potteri-wood-toys")
ap.add_argument("--note", default="")
ap.add_argument("--force", action="store_true")
a = ap.parse_args()
if not a.sekkei and not (a.script and a.rig):
    sys.exit("--sekkei か、--script と --rig を渡してください")
base = os.path.join(ROOT, a.style)
with open(os.path.join(base, "style.json"), encoding="utf-8") as f:
    style = json.load(f)
cats = style["categories"]
if a.category not in cats:
    sys.exit(f"{a.category!r} は分け方の一覧にありません: {', '.join(cats)}")
if a.title and len(a.ids) > 1:
    sys.exit("--title は 1 体ずつ渡してください")
PLAN = {}
if a.sekkei:
    with open(os.path.join(base, a.sekkei), encoding="utf-8") as f:
        PLAN = json.load(f)
    PLAN = {d["id"]: d for d in (PLAN if isinstance(PLAN, list) else [PLAN])}
    if set(a.ids) - set(PLAN):
        sys.exit(f"設計データにない id です: {'、'.join(sorted(set(a.ids) - set(PLAN)))}")
LEVEL = {"stand": "顔3・体5", "quad": "顔3・体5", "car": "2"}        # 設計データに level がないときの標準


def lv(d):
    if d.get("level"):
        return d["level"]
    if not d.get("atama") and d["kata"] == "stand":
        return "体5"
    return LEVEL.get(d["kata"], "3")


placed = {m["name"]: dp for dp, m in metas(a.style)}


for n in a.ids:
    if not re.fullmatch(r"[a-z0-9_]+", n) or n.endswith("_sakka"):
        sys.exit(f"素材名 {n!r} は英小文字・数字・下線だけにしてください（_sakka は版の印なので使えません）")
    d, skill = PLAN.get(n), os.path.dirname(os.path.dirname(a.sekkei))
    script = a.script.replace("{id}", n) if not d else os.path.join(skill, d.get("script") or "scripts/tsukuru.py")
    if not os.path.isfile(os.path.join(base, script)):
        sys.exit(f"生成スクリプトがありません: {a.style}/{script}")
    names = [n + v + e for v in ("", "_sakka") for e in (".glb", "_base.png", "_zone.png", "_iro.json")]
    lost = [f for f in names if not os.path.isfile(os.path.join(a.src, f))]
    if lost:
        sys.exit(f"{n}: ファイルが足りません {lost}")
    dest = os.path.join(base, "toys", a.category, n)
    if placed.get(n, dest) != dest:
        sys.exit(f"{n} はもう別のフォルダにあります: {os.path.relpath(placed[n], ROOT)}")
    old = {}
    if os.path.exists(dest):
        if not a.force:
            sys.exit(f"もうあります: {os.path.relpath(dest, ROOT)}（置き換えるなら --force）")
        with open(os.path.join(dest, "meta.json"), encoding="utf-8") as f:
            old = json.load(f)
    g = [read_glb(os.path.join(a.src, n + v + ".glb")) for v in ("", "_sakka")]
    if geometry(*g[0]) != geometry(*g[1]):
        sys.exit(f"{n}: 通常版と作家性版の形・UV・骨・動きが違います")
    j, body = g[0]
    images = {"glb": "%dx%d" % png_size(next(iter(embedded_images(j, body).values())))}
    for v in ("", "sakka_"):
        for e in ("base", "zone"):
            with open(os.path.join(a.src, f"{n}_{v}{e}.png"), "rb") as f:
                images[v + e] = "%dx%d" % png_size(f.read(32))
    os.makedirs(dest, exist_ok=True)
    for f in names:
        shutil.copyfile(os.path.join(a.src, f), os.path.join(dest, f))
    files = {f: os.path.getsize(os.path.join(dest, f)) for f in sorted(names)}
    meta = {
        "name": n, "title": a.title or (d or old).get("title", ""), "tokucho": a.tokucho or (d or old).get("tokucho", ""), "level": a.level or (lv(d) if d else old.get("level", "")), "kind": "toy", "rooms": [], "slot": "アバターのおもちゃ", "created": old.get("created", datetime.date.today().isoformat()),
        "generator": {"script": script, "args": a.args if not d or d.get("script") else f"{a.sekkei} --dake {n} -o <出力先> --saigo", "tool": "bpy 5.3.1（Python 3.13）",
                      "written_by": "AI（Claude）がスクリプトを書いた。形・画像はすべてスクリプトから出る"},
        "rig": d["kata"] if d else a.rig, "bones": len(j["skins"][0]["joints"]), "clips": sorted(x["name"] for x in j["animations"]),
        "triangles": triangles(j), "images": images, "parts": [x["name"] for x in j["nodes"] if "mesh" in x],
        "files": files, "bytes": sum(files.values()),
        "adoption_cards": old.get("adoption_cards", []), "app_status": old.get("app_status", "未採用（保管のみ）"), "app_paths": old.get("app_paths", []),
        "ledger": old.get("ledger", {"doc": "本体の素材台帳", "row": 0}), "origin": "own",
    }
    note = a.note or old.get("note")
    if note:
        meta["note"] = note
    with open(os.path.join(dest, "meta.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(meta, ensure_ascii=False, indent=2) + "\n")
    print("置いた:", os.path.relpath(dest, ROOT), f"（{meta['bytes'] / 1048576:.2f} MB、三角形 {meta['triangles']}、骨 {meta['bones']}、動き {len(meta['clips'])}）")
    if subprocess.run([sys.executable, os.path.join(base, style["web"]), dest]).returncode:
        sys.exit(f"Web 表示用を作れませんでした。numpy と Pillow のある python で: python {a.style}/{style['web']} {os.path.relpath(dest, ROOT)}")
