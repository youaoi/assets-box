#!/usr/bin/env python3
"""新しい素材を取り込み、meta.json と Web 表示用（web/）を作る（web/ には numpy と Pillow が要る。Blender は要らない）。
Blender が出した glb（と、あれば同名の png）を、素材 dir にそろえて置き、glb に埋め込まれた画像を Godot と同じ名前
（<glb 名>_<画像名>.png）で取り出し、三角形数・画像の大きさ・容量を数えて meta.json を書く。
著者名の表示が要るスタイル（style.json の attribution_required）では、glb に著者名とライセンスも書き込む（元の --glb は変えない）。
使い方（例）:
  python3 tools/init_meta.py --glb /絶対パス/out/my-chair.glb --style aboxx-props --group props/hinoki \\
      --title 丸い背の椅子 --kind furniture --rooms hinoki --slot seat --script hinoki.py --args my-chair [--cards c_xxxx] [--note 文]
  --dry-run を付けると、何も書かずに meta を表示する。--group は <スタイル>/ の下の置き場（props/<部屋>・props/shared・play-shelf・art）。
書いたあとに: python3 tools/check_asset.py <名前> → python3 tools/make_catalog.py → python3 tools/check.py。
本体の台帳の行（--ledger-row）と、本体での使用状況（--app-status）は、本体に採用された後で直す。"""
import argparse
import datetime
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, read_glb, triangles, embedded_images, png_size  # noqa: E402
from stamp_license import stamped, values  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--glb", required=True)
ap.add_argument("--style", required=True)
ap.add_argument("--group", required=True)
ap.add_argument("--title", required=True, help="日本語の名前。カタログサイトに出る")
ap.add_argument("--kind", required=True)
ap.add_argument("--rooms", default="")
ap.add_argument("--slot", required=True)
ap.add_argument("--script", required=True, help="<スタイル>/source/ の中のスクリプトの名前")
ap.add_argument("--args", default="")
ap.add_argument("--sculta", default=None, help="Sculta の形の元（<スタイル>/source/ の中）")
ap.add_argument("--cards", default="")
ap.add_argument("--note", default="")
ap.add_argument("--app-status", default="未採用（保管のみ）")
ap.add_argument("--ledger-row", type=int, default=0)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()

style_dir = os.path.join(ROOT, a.style)
with open(os.path.join(style_dir, "style.json"), encoding="utf-8") as f:
    style = json.load(f)
if a.kind not in style["kinds"]:
    sys.exit(f"種類 {a.kind!r} は {a.style}/style.json の kinds にありません: {style['kinds']}")
if not os.path.isfile(os.path.join(style_dir, "source", a.script)):
    sys.exit(f"生成スクリプトが {a.style}/source/ にありません: {a.script}")
if a.sculta and not os.path.isfile(os.path.join(style_dir, "source", a.sculta)):
    sys.exit(f"Sculta の形の元が {a.style}/source/ にありません: {a.sculta}")
name = os.path.basename(a.glb)[:-4]
if not all(c.islower() or c.isdigit() or c == "-" for c in name):
    sys.exit(f"素材名 {name!r} は英小文字・数字・ハイフンだけにしてください")
dest = os.path.join(style_dir, a.group, name)
if os.path.exists(dest) and not a.dry_run:
    sys.exit(f"もうあります: {os.path.relpath(dest, ROOT)}（上書きしません）")

j, body = read_glb(a.glb)
imgs = embedded_images(j, body)
with open(a.glb, "rb") as f:
    glb = f.read()
lic = values(a.style)
if lic:
    glb = stamped(glb, lic)
files = {f"{name}.glb": len(glb)}
images = {}
sides = {}
for k, data in imgs.items():
    w, h = png_size(data)
    images[k] = f"{w}x{h}"
    files[f"{name}_{k}.png"] = len(data)
    sides[f"{name}_{k}.png"] = data
files = dict(sorted(files.items()))
parts = [n.get("name") for n in j.get("nodes", []) if "mesh" in n and n.get("name")]
meta = {
    "name": name, "title": a.title, "kind": a.kind, "rooms": [r for r in a.rooms.split(",") if r], "slot": a.slot,
    "created": datetime.date.today().isoformat(),
    "generator": {
        "script": f"source/{a.script}", "args": a.args, "sculta_shape": (f"source/{a.sculta}" if a.sculta else None),
        "tool": "Blender 5.3.0（Sculta v0.5.1 は硬い形だけ）" if a.sculta else "Blender 5.3.0（Sculta は使っていない）",
        "base_code": {"repo": "https://github.com/nayuengin/cc0-props", "commit": "8ff008500de2a44dc28acbfc744adc57cdae3e16",
                      "files": ["pipeline/craft_lib.py", "pipeline/pbr_materials.py"], "license": "CC0 1.0", "vendored_at": "source/vendor/cc0-props" if os.path.isdir(os.path.join(style_dir, "source", "vendor", "cc0-props")) else "../aboxx-props/source/vendor/cc0-props"},
        "written_by": "AI（Claude）がスクリプトを書いた。形・画像はすべてスクリプトから出る",
    },
    "triangles": triangles(j), "images": images, "parts": parts, "files": files, "bytes": sum(files.values()),
    "adoption_cards": [c for c in a.cards.split(",") if c], "app_status": a.app_status,
    "app_paths": [("assets/props/" + ("toys/" if a.group == "play-shelf" else "") + fn) for fn in files],
    "ledger": {"doc": "本体の素材台帳", "row": a.ledger_row}, "origin": "own",
}
if a.note:
    meta["note"] = a.note
text = json.dumps(meta, ensure_ascii=False, indent=2) + "\n"
if a.dry_run:
    print(text)
    sys.exit(0)
os.makedirs(dest)
with open(os.path.join(dest, f"{name}.glb"), "wb") as f:
    f.write(glb)
for fn, data in sides.items():
    with open(os.path.join(dest, fn), "wb") as f:
        f.write(data)
with open(os.path.join(dest, "meta.json"), "w", encoding="utf-8") as f:
    f.write(text)
print("置いた:", os.path.relpath(dest, ROOT), f"（{len(files)} ファイル、{meta['bytes'] / 1048576:.2f} MB、三角形 {meta['triangles']}）")
if style.get("web"):                        # 元のファイルと同じコミットに入れる
    subprocess.run([sys.executable, os.path.join(style_dir, style["web"]), dest], check=True)
print("次: python3 tools/check_asset.py", name)
