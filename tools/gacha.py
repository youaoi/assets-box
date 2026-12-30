#!/usr/bin/env python3
"""ガチャの台紙（1 テーマ 1 枚の正方形の絵）を点検し、軽い絵の記録を付ける（点検は標準ライブラリだけ。karuku だけ Pillow）。
置き場所: <スタイル>/gacha-daishi/<テーマのフォルダ名>.png（2160×2160）と、同じ名前の .json（スキル potteri-gacha-daishi が一緒に出す物を、そのまま置く）、1024/<テーマ>.webp（ゲームとサイトで使う軽い絵）。素材の件数・catalog.md には入れない。サイトでは「ガチャの台紙」に出る。
使い方: python3 tools/gacha.py                    # 点検（CI でも動く。png を取り寄せていなくても見られる）
        python3 tools/gacha.py karuku [テーマ…]   # 台紙を置いた・描き直したあとに 1 回。軽い絵が png と同じ絵なら記録だけ、違うか無ければ作り直して、1024/moto.json に png の指紋（Git の番号）と大きさを書く
NG になる物: いない体や別のテーマの体が載っている、数と「全◯種」が合わない、下書き、png や軽い絵がない、png を描き直したのに軽い絵が古い。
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

PX, WEB, KARUI = 2160, 1024, "1024"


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
    git, have, p = tracked(style), {}, os.path.join(top, KARUI, "moto.json")
    moto = load(p) if os.path.isfile(p) else {}
    for dp, m in metas(style):
        have.setdefault(os.path.relpath(dp, ROOT).split(os.sep)[2], {})[m["name"]] = m["title"]
    names = {os.path.splitext(f)[0] for f in os.listdir(top) if f.endswith((".json", ".png"))} | {os.path.basename(p)[:-4] for p in git if p.endswith(".png") and p.count("/") == 2}
    for c in [c for c in cats if c in names] + sorted(names - set(cats)):
        j = os.path.join(top, c + ".json")
        d, ng, note = load(j) if os.path.isfile(j) else {}, [], []
        d = {**d, "tai": [t["id"] for t in d.get("omocha") or []], **moto.get(c, {})}
        tai, toys = d["tai"], have.get(c, {})
        if c not in cats:
            ng.append("style.json の categories にないテーマ")
        if not tai or len(tai) != d.get("kazu"):
            ng.append("json がないか、体の数が合わない")
        if (d.get("kensa") or {}).get("shitagaki"):
            ng.append("下書きの台紙")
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
            ng.append("軽い絵の元が、今の png でない（python3 tools/gacha.py karuku を 1 回）")
        if os.path.isfile(png) and png_size(open(png, "rb").read()) != (PX, PX):
            ng.append(f"大きさが {PX}×{PX} でない")
        if not os.path.isfile(os.path.join(top, KARUI, c + ".webp")) and f"{style}/gacha-daishi/{KARUI}/{c}.webp" not in git:
            ng.append(f"{KARUI}/ の軽い絵がない")
        new = [toys[t] for t in toys if t not in tai]
        if new:
            note.append(f"台紙に載っていない体が {len(new)} 体: " + "、".join(new[:8]))
        out.append((c, d, ng, note))
    return out


def karuku(only, style):
    from PIL import Image, ImageChops
    top = folder(style)
    p, cats = os.path.join(top, KARUI, "moto.json"), load(os.path.join(ROOT, style, "style.json"))["categories"]
    moto = load(p) if os.path.isfile(p) else {}
    os.makedirs(os.path.dirname(p), exist_ok=True)
    for c in only or [c for c in cats if os.path.isfile(os.path.join(top, c + ".png"))]:
        png, web = os.path.join(top, c + ".png"), os.path.join(top, KARUI, c + ".webp")
        with Image.open(png) as im:
            small = im.convert("RGB").resize((WEB, WEB), Image.LANCZOS)
        same = os.path.isfile(web)
        if same:
            with Image.open(web) as im:
                same = im.size == small.size and max(x for _, x in ImageChops.difference(*(i.convert("RGB").resize((128, 128), Image.BOX) for i in (im, small))).getextrema()) < 24     # 縮めて比べ、圧縮のざらつきと、描き直しを見分ける
        if not same:
            small.save(web, "webp", quality=88, method=6)
        moto[c] = {"png": blob(png), "bytes": os.path.getsize(png)}
        print("記録した" if same else "軽い絵を作り直した", c)
    with open(p, "w", encoding="utf-8") as f:
        f.write(json.dumps({c: moto[c] for c in cats if c in moto}, ensure_ascii=False, indent=1) + "\n")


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
    ap.add_argument("do", nargs="?", choices=["karuku"])
    ap.add_argument("only", nargs="*")
    ap.add_argument("--style", default="Potteri-wood-toys")
    a = ap.parse_args()
    if a.do:
        karuku(a.only, a.style)
    sys.exit(check())
