#!/usr/bin/env python3
"""meta.json の「実物から決まる項目」を実物に合わせて直し、古くなった Web 表示用（web/）を作り直す。
使い方: python3 tools/refresh_meta.py [素材のフォルダか名前…] [--check]     # 省くと全部。--check は書かずに、ずれだけを知らせる（ずれがあれば終了コード 1）
直す物   : triangles・vertices・bones・clips・parts・images・files の大きさ・bytes（glb と png を数える）、web/（スタイルに web の決まりがある物だけ。numpy と Pillow が要る）
直さない物: 人が決める項目（title・kind・rig・slot・generator・created・採用や台帳の記録）と、ファイルの増減（action.json だけは、足し引きも合わせる）。
            ファイルが足りない・余っているのは取り込みの間違いかもしれないので、合わせずに知らせる（tools/check_asset.py が NG にする）。
この道具は決まりの検査をしない。直したあとに check_asset.py・make_catalog.py・check.py を回す。"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, styles, metas, read_glb, triangles, embedded_images, png_size, asset_files, web_problem  # noqa: E402


def actual(dp, m):
    """実物から決まる項目だけを、今の meta にある物について返す。"""
    n = m["name"]
    out = {"files": {f: os.path.getsize(os.path.join(dp, f)) if os.path.isfile(os.path.join(dp, f)) else s for f, s in m["files"].items()}}
    if os.path.isfile(os.path.join(dp, "action.json")) or "action.json" in m["files"]:    # 動きと状態の設定だけは、あれば足し、なければ外す
        out["files"] = {f: os.path.getsize(os.path.join(dp, f)) for f in sorted({*m["files"], "action.json"}) if f != "action.json" or os.path.isfile(os.path.join(dp, f))}
    out["bytes"] = sum(out["files"].values())
    size, emb = lambda b: "%dx%d" % png_size(b), {}
    if os.path.isfile(os.path.join(dp, n + ".glb")):
        j, body = read_glb(os.path.join(dp, n + ".glb"))
        emb = embedded_images(j, body)
        skins = j.get("skins") or []
        out.update(triangles=triangles(j), vertices=j["accessors"][j["meshes"][0]["primitives"][0]["attributes"]["POSITION"]]["count"], bones=len(skins[0]["joints"]) if skins else 0,
                   clips=sorted(a["name"] for a in j.get("animations", [])), parts=[x["name"] for x in j["nodes"] if "mesh" in x and x.get("name")])
    images = {}
    for k, old in m["images"].items():
        side = next((p for p in (os.path.join(dp, f"{n}_{k}.png"), os.path.join(dp, f"{k}.png")) if os.path.isfile(p)), None)
        if k == "glb" and emb:
            images[k] = size(next(iter(emb.values())))
        elif k in emb:
            images[k] = size(emb[k])
        elif side:
            with open(side, "rb") as f:
                images[k] = size(f.read(32))
        else:
            images[k] = old
    out["images"] = images
    return {k: v for k, v in out.items() if k in m}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    want = {os.path.abspath(x) for x in a.names} | set(a.names)
    hit = drift = 0
    for st in styles():
        with open(os.path.join(ROOT, st, "style.json"), encoding="utf-8") as f:
            script = json.load(f).get("web")
        web = []
        for dp, m in metas(st):
            if want and dp not in want and os.path.basename(dp) not in want:
                continue
            hit += 1
            rel = os.path.relpath(dp, ROOT)
            diff = {k: v for k, v in actual(dp, m).items() if m[k] != v}
            if diff:
                drift += 1
                print(f"ずれ {rel}: meta.json の {'・'.join(diff)}")
                if not a.check:
                    m.update(diff)
                    with open(os.path.join(dp, "meta.json"), "w", encoding="utf-8") as f:
                        f.write(json.dumps(m, ensure_ascii=False, indent=2) + "\n")
            if script and web_problem(dp):
                drift += 1
                print(f"ずれ {rel}: {web_problem(dp)}")
                if set(m["files"]) == set(asset_files(dp)):       # 足りない物があるまま作らない
                    web.append(dp)
        if web and not a.check:
            subprocess.run([sys.executable, os.path.join(ROOT, st, script), "--force", *web], check=True)
    if want and not hit:
        sys.exit("指定した素材が見つかりません: " + ", ".join(a.names))
    print(f"{hit} 件のうち、ずれ {drift} 件" + ("" if a.check or not drift else "（直しました）"))
    sys.exit(1 if a.check and drift else 0)


if __name__ == "__main__":
    main()
