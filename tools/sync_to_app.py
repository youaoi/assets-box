#!/usr/bin/env python3
"""assets-box の素材を、ASOBI BOXX（仮）のアプリ本体（Godot プロジェクト）の assets/ へ写す。上書きだけで、本体のファイルは消さない。
使い方: python3 tools/sync_to_app.py --app <本体の絶対パス> [--only 名前,名前…] [--style aboxx-props] [--dry-run]
写すのは meta.json の app_paths（本体の assets/ 以下の相対パス）に書かれたファイルだけ。.import は写さない・作らない
（Godot が開いたときに作る。本体にある .import は設定ごと残る）。app_status が「使用していない」の素材は、--only で名指ししたときだけ写す。"""
import argparse
import filecmp
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import metas  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--app", required=True)
ap.add_argument("--only", default="")
ap.add_argument("--style", default=None)
ap.add_argument("--dry-run", action="store_true")
a = ap.parse_args()
only = {s for s in a.only.split(",") if s}
if not os.path.isfile(os.path.join(a.app, "project.godot")):
    sys.exit("本体の project.godot が見つかりません: " + a.app)
new = same = 0
for dp, m in metas(a.style):
    if only and m["name"] not in only:
        continue
    if not only and m["app_status"].startswith("使用していない"):
        continue
    for rel in m["app_paths"]:
        src = os.path.join(dp, os.path.basename(rel))
        dst = os.path.join(a.app, rel)
        if os.path.isfile(dst) and filecmp.cmp(src, dst, shallow=False):
            same += 1
            continue
        new += 1
        print(("写す（予行） " if a.dry_run else "写す ") + rel)
        if not a.dry_run:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copyfile(src, dst)
print(f"違う・無い {new} 件、同じ {same} 件")
