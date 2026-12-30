#!/usr/bin/env python3
"""ガチャの台紙（1 テーマ 1 枚の正方形の絵）を取り込み、点検する（標準ライブラリだけ。取り込みのときだけ Pillow）。
置き場所: <スタイル>/gacha-daishi/<テーマのフォルダ名>.png（2160×2160）と、同じ名前の .json（載っている体と名前）。素材の件数・catalog.md には入れない。サイトでは「ガチャの台紙」に出る。
使い方: python3 tools/gacha.py ireru --from <台紙の png と json があるフォルダ> [テーマ…]     # テーマを省くと全部。サイト用の軽い絵 web/<テーマ>.webp も一緒に作る
        python3 tools/gacha.py                                                              # 点検（CI でも動く。png を取り寄せていなくても見られる）
json: {"tai": [載っている体の ID。並び順], "namae": [台紙に書いた名前], "maru": "全10種"}。取り込むと、png の指紋（Git の番号）と license が足される。
NG になる物: いない体や別のテーマの体が載っている、数と「全◯種」が合わない、png や軽い絵がない・古い。
知らせるだけの物: あとから増えた体が台紙に載っていない（台紙を描き直すまで、サイトは今の台紙を出す）、台紙のないテーマ。"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, metas, png_size, styles  # noqa: E402

PX, WEB = 2160, 1440


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def folder(style):
    return os.path.join(ROOT, style, "gacha-daishi")


def blob(p):
    """ファイルの Git の番号。png を取り寄せていない CI でも、Git の一覧と比べられる。"""
    with open(p, "rb") as f:
        b = f.read()
    return hashlib.sha1(b"blob %d\0" % len(b) + b).hexdigest()


def tracked(style):
    """Git が持っている絵の番号。Git がない所では空。"""
    r = subprocess.run(["git", "-C", ROOT, "ls-files", "-s", "--", f"{style}/gacha-daishi"], capture_output=True, text=True)
    return {ln.split("\t")[1]: ln.split()[1] for ln in r.stdout.splitlines()}


def daishi(style):
    """[(テーマ, json の中身, 食い違い（NG）, 知らせ)] を、分け方の順に返す。"""
    cats, top, out = load(os.path.join(ROOT, style, "style.json")).get("categories") or {}, folder(style), []
    if not os.path.isdir(top):
        return out
    git, have = tracked(style), {}
    for dp, m in metas(style):
        have.setdefault(os.path.relpath(dp, ROOT).split(os.sep)[2], {})[m["name"]] = m["title"]
    names = {os.path.splitext(f)[0] for f in os.listdir(top) if f.endswith((".json", ".png"))} | {os.path.basename(p)[:-4] for p in git if p.endswith(".png")}
    for c in [c for c in cats if c in names] + sorted(names - set(cats)):
        j = os.path.join(top, c + ".json")
        d, ng, note = load(j) if os.path.isfile(j) else {}, [], []
        tai, toys = d.get("tai") or [], have.get(c, {})
        if c not in cats:
            ng.append("style.json の categories にないテーマ")
        if not tai or len(tai) != len(d.get("namae") or []):
            ng.append("json がないか、体と名前の数が合わない")
        if len(set(tai)) != len(tai):
            ng.append("同じ体が 2 回載っている")
        lost = [t for t in tai if t not in toys]
        if lost:
            ng.append("このテーマにいない体が載っている: " + "、".join(lost))
        n = re.search(r"\d+", str(d.get("maru", "")))
        if n and int(n[0]) != len(tai):
            ng.append(f"「{d['maru']}」と、載っている数 {len(tai)} が違う")
        png = os.path.join(top, c + ".png")
        mark = blob(png) if os.path.isfile(png) else git.get(f"{style}/gacha-daishi/{c}.png")
        if not mark:
            ng.append("png がない")
        elif mark != d.get("png"):
            ng.append("png と、軽い絵の元が違う（python3 tools/gacha.py ireru で取り込み直す）")
        if os.path.isfile(png) and png_size(open(png, "rb").read()) != (PX, PX):
            ng.append(f"大きさが {PX}×{PX} でない")
        if not os.path.isfile(os.path.join(top, "web", c + ".webp")) and f"{style}/gacha-daishi/web/{c}.webp" not in git:
            ng.append("web/ の軽い絵がない")
        new = [toys[t] for t in toys if t not in tai]
        if new:
            note.append(f"台紙に載っていない体が {len(new)} 体: " + "、".join(new[:8]))
        out.append((c, d, ng, note))
    return out


def ireru(src, only, style):
    from PIL import Image
    top = folder(style)
    os.makedirs(os.path.join(top, "web"), exist_ok=True)
    lic = load(os.path.join(ROOT, style, load(os.path.join(ROOT, style, "style.json"))["license"]["values"]))
    cats = load(os.path.join(ROOT, style, "style.json"))["categories"]
    for c in only or [c for c in cats if os.path.isfile(os.path.join(src, c + ".png"))]:
        d = load(os.path.join(src, c + ".json"))
        if d.get("shitagaki"):
            sys.exit(f"{c}: 下書きの台紙です")
        with open(os.path.join(src, c + ".png"), "rb") as f, open(os.path.join(top, c + ".png"), "wb") as g:
            g.write(f.read())
        with Image.open(os.path.join(top, c + ".png")) as im:
            im.convert("RGB").resize((WEB, WEB), Image.LANCZOS).save(os.path.join(top, "web", c + ".webp"), "webp", quality=82, method=6)
        d = {"tai": d["tai"], "namae": d["namae"], "maru": d["maru"], "png": blob(os.path.join(top, c + ".png")), "bytes": os.path.getsize(os.path.join(top, c + ".png")),
             "license": f"{lic['name']} © {lic['author']}"}
        with open(os.path.join(top, c + ".json"), "w", encoding="utf-8") as f:
            f.write(json.dumps(d, ensure_ascii=False, indent=1) + "\n")
        print("取り込み", c)


def check():
    ng = n = 0
    for st in styles():
        got = daishi(st)
        for c, _d, errs, notes in got:
            n, ng = n + 1, ng + bool(errs)
            for e in errs:
                print(f"::error file={st}/gacha-daishi/{c}.json::{c}: {e}")
            for e in notes:
                print(f"::warning file={st}/gacha-daishi/{c}.json::{c}: {e}")
        lack = [c for c in load(os.path.join(ROOT, st, "style.json")).get("categories") or {} if c not in {g[0] for g in got}] if got else []
        if lack:
            print(f"台紙のないテーマ {len(lack)}: " + "、".join(lack))
    print(f"ガチャの台紙 {n} 枚、NG {ng} 件")
    return bool(ng)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("do", nargs="?", choices=["ireru"])
    ap.add_argument("only", nargs="*")
    ap.add_argument("--from", dest="src")
    ap.add_argument("--style", default="Potteri-wood-toys")
    a = ap.parse_args()
    if a.do:
        ireru(a.src or ap.error("--from が要ります"), a.only, a.style)
    sys.exit(check())
