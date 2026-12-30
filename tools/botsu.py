#!/usr/bin/env python3
"""ボツにした木のおもちゃを、理由つきで残す（標準ライブラリだけ。web/ を作るときだけ numpy と Pillow）。
置き場所: <スタイル>/botsu/<テーマ>/<id>/。toys/ とは別で、全体のカタログ・catalog.md・件数・ゲームへの取り込みには出ない。サイトでは、ボツだけのカタログに出る。
使い方: python3 tools/botsu.py ireru --from <出力フォルダ> --theme <テーマ> --sekkei <設計.json> --riyu <理由.json> [id…]     # id を省くと、理由.json の全部。--force で置き換え
        python3 tools/botsu.py                                                                                          # 点検。理由が空、設計や Web 表示用がない、で NG（形や動きの良し悪しは見ない）
理由.json: {"<id>": {"kijun": [4], "warui": "どこが悪いか（どの動き、どの向き）", "genin": "原因（推測なら「推測:」で始める）", "naosu": "直すならどこか（設計データの項目）", "yoi": "そのまま使える良い所", "saiyou": "直して採用した体の id（同じ id なら省く）"}}
  kijun は、スキルの references/kansa.md の「1 枚で見るときの線」の番号。機械の検査で落ちた項目は、出力の <id>_tsujo_kansa.json から自動で入る（番号か機械のどちらかが要る）。
作り直す: スキルのフォルダで python scripts/tsukuru.py ../../botsu/<テーマ>/<id>/sekkei.json -o <出力フォルダ>
直して採用したら: ふつうに toys/ へ入れる。同じ id なら、サイトで互いにつながる。ボツの方は消さない。"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, botsu, read_glb, triangles, styles  # noqa: E402

RIYU = {"warui": "どこが悪いか", "genin": "原因", "naosu": "直すならどこか", "yoi": "そのまま使える良い所"}


def dump(p, x):
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps(x, ensure_ascii=False, indent=2) + "\n")


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def problems(m):
    b = m.get("botsu") or {}
    out = [f"{label}（{k}）が空" for k, label in RIYU.items() if len(str(b.get(k) or "").strip()) < 4]
    if not b.get("kijun") and not b.get("kensa"):
        out.append("当たった基準（kijun の番号か、機械の検査の項目）がない")
    if not re.fullmatch(r"\d{4}-\d\d-\d\d", str(b.get("date", ""))):
        out.append("日付（date）がない")
    return out


def check():
    ng = 0
    for dp, m in botsu():
        rel, n = os.path.relpath(dp, ROOT), m.get("name", "")
        errs = problems(m) + [f"{k} がない" for k in ("title", "tokucho", "rig", "files", "generator") if not m.get(k)]
        if n != os.path.basename(dp):
            errs.append(f"name {n!r} がフォルダ名と違う")
        if m.get("origin") != "own":
            errs.append("origin が own でない")
        errs += [f"{f} がない" for f in ("sekkei.json", "web/web.json") if not os.path.isfile(os.path.join(dp, f))]
        for f, size in m.get("files", {}).items():      # CI では絵とモデルを取り寄せないので、手元にある物だけを見る
            p = os.path.join(dp, f)
            if os.path.isfile(p) and os.path.getsize(p) != size:
                errs.append(f"{f} の大きさが meta.json と違う")
            if f.endswith(".glb") and os.path.isfile(p) and "CC BY-SA" not in str(read_glb(p)[0]["asset"].get("copyright")):
                errs.append(f"{f} に著者名とライセンスの表記がない（スキルの scripts/kenri.py で付ける）")
        for e in errs:
            print(f"NG {rel}: {e}")
        ng += len(errs)
    print(f"ボツ {len(botsu())} 件、NG {ng} 件")
    return 1 if ng else 0


def ireru(a):
    base = os.path.join(ROOT, a.style)
    style = load(os.path.join(base, "style.json"))
    if a.theme not in style["categories"]:
        sys.exit(f"{a.theme!r} は分け方の一覧にありません（style.json の categories に足してください）: {', '.join(style['categories'])}")
    x = load(a.sekkei)
    plan, why = {d["id"]: d for d in (x if isinstance(x, list) else [x])}, load(a.riyu)
    ids = a.ids or list(why)
    lost = [i for i in ids if i not in plan or i not in why]
    if lost:
        sys.exit("設計か理由がない id です: " + "、".join(lost))
    made = []
    for i in ids:
        d, dest = plan[i], os.path.join(base, "botsu", a.theme, i)
        if os.path.exists(dest) and not a.force:
            sys.exit(f"もうあります: {os.path.relpath(dest, ROOT)}（置き換えるなら --force）")
        p = os.path.join(a.src, f"{i}_tsujo_kansa.json")
        kensa = [f"{n}: {v[0]}" for n, v in (load(p).get("項目", {}) if os.path.isfile(p) else {}).items() if v[1] == "直す"]
        m = {"name": i, "title": d["title"], "tokucho": d["tokucho"], "level": d.get("level", ""), "kind": "toy", "created": datetime.date.today().isoformat(),
             "botsu": {"date": datetime.date.today().isoformat(), "kijun": why[i].get("kijun", []), "kensa": why[i].get("kensa") or kensa, **{k: why[i].get(k, "") for k in RIYU}}}
        if why[i].get("saiyou"):
            m["botsu"]["saiyou"] = why[i]["saiyou"]
        if problems(m):
            sys.exit(f"{i}: " + "、".join(problems(m)))
        names = [i + v + e for v in ("", "_sakka") for e in (".glb", "_base.png", "_zone.png", "_iro.json")]
        names = [f for f in names if os.path.isfile(os.path.join(a.src, f))]
        if len(names) not in (4, 8) or i + ".glb" not in names:
            sys.exit(f"{i}: 通常版の 4 ファイル（glb・base・zone・iro）がそろっていません {names}")
        shutil.rmtree(dest, ignore_errors=True)
        os.makedirs(dest)
        for f in names:
            shutil.copyfile(os.path.join(a.src, f), os.path.join(dest, f))
        dump(os.path.join(dest, "sekkei.json"), d)
        j = read_glb(os.path.join(dest, i + ".glb"))[0]
        files = {f: os.path.getsize(os.path.join(dest, f)) for f in sorted(names + ["sekkei.json"])}
        skill = os.path.dirname(os.path.dirname(style["web"]))
        m |= {"generator": {"script": f"{skill}/{d.get('script') or 'scripts/tsukuru.py'}", "args": f"botsu/{a.theme}/{i}/sekkei.json -o <出力先>", "tool": "bpy 5.3.1（Python 3.13）",
                            "written_by": "AI（Claude）がスクリプトを書いた。形・画像はすべてスクリプトから出る"},
              "rig": d["kata"], "bones": len(j["skins"][0]["joints"]), "clips": sorted(c["name"] for c in j["animations"]), "triangles": triangles(j), "files": files, "bytes": sum(files.values()), "origin": "own"}
        dump(os.path.join(dest, "meta.json"), m)
        made.append(dest)
        print("置いた:", os.path.relpath(dest, ROOT))
    sys.exit(subprocess.run([sys.executable, os.path.join(base, style["web"]), "--force", *made]).returncode)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    s = ap.add_subparsers(dest="cmd").add_parser("ireru")
    s.add_argument("ids", nargs="*")
    s.add_argument("--from", dest="src", required=True)
    s.add_argument("--theme", required=True)
    s.add_argument("--sekkei", required=True)
    s.add_argument("--riyu", required=True)
    s.add_argument("--style", default="Potteri-wood-toys", choices=styles())
    s.add_argument("--force", action="store_true")
    a = ap.parse_args()
    sys.exit(ireru(a) if a.cmd else check())
