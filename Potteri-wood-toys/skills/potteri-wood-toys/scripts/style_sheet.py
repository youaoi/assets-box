#!/usr/bin/env python3
# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""見本シートを描く。作った物を、見本シートの下に並べて見比べる。numpy と Pillow だけで動く（Blender は要らない。1 体 1 秒ほど）。
見比べる: python3 scripts/style_sheet.py <出力の絵.png> <おもちゃのファイルがあるフォルダ> <id>…     # 例 kurabe.png out bus train
            通常版を、見本シートの下に、同じ向き・同じ光で並べる。形だけの段階（STEP=katachi）で出した物は、木目のない色で描く
            --sakka を付けると、作家性を足す前と後を、2 枚目のシート（style_sheet_sakka.png）の下に並べる
            フォルダは <id>.glb が直に並ぶ形でも、<id>/<id>.glb の形でもよい。木目の濃さ（塗った面の細かい明暗の幅。%）も出す。目安は references/style_sheet.md
作り直す: python3 scripts/style_sheet.py --remake <Potteri-wood-toys/toys> [--font 日本語のフォント]    # 下の SHEET・PAIR の体の絵を直したとき
描き方は scripts/web.py の小さな絵と同じ近似で、Blender やゲームの画面とは光が少し違う。色と木目は、色替え用の絵（base・zone）から同じ式で出す。"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import web  # noqa: E402

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references")
OUT, OUT2 = os.path.join(REF, "style_sheet.png"), os.path.join(REF, "style_sheet_sakka.png")
SHEET = [("apple", "りんご", "丸い物: 全体 3"), ("bear", "くま", "立つ動物: 顔 3・体 5"), ("cow", "うし", "4足: 顔 3・体 5"), ("giraffe", "きりん", "首の長い体: 顔 3・体 5"),
         ("bird_perch", "ことり", "鳥: 顔 3・体 5"), ("fish", "さかな", "魚: 全体 3"), ("caterpillar", "いもむし", "細長い体: どの節も 3"), ("yuenchi_kart", "ゴーカート", "乗り物: 車体 2")]
PAIR = [("apple", "りんご", ["左前に継ぎ目を1本、白木の蝶を2つ", "丸い底を塗り残す", "小さい葉だけ白木", "塗った面に刷毛目"]),
        ("bear", "くま", ["お腹に継ぎ目と蝶を1つ、後頭部に2つ", "手先と足の裏側を塗り残す", "右の耳だけ白木", "塗った面に刷毛目"]),
        ("yuenchi_kart", "ゴーカート", ["左の横腹と鼻先に継ぎ目、蝶を1つずつ", "背もたれの上を塗り残す", "棒の先の玉だけ白木", "塗った面に刷毛目"])]
VIEWS = (0, 38, 90)            # 正面・斜め・横
PAIR_VIEWS = (38, 180)         # 斜め・後ろ
PX, TOP, COLS = 300, 40, 2
BG, INK, SUBINK, LINE = (253, 243, 232), (84, 56, 40), (140, 108, 88), (232, 214, 196)
FONTS = ("/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf",
         "/System/Library/Fonts/ヒラギノ角ゴシック W4.ttc", "C:/Windows/Fonts/YuGothM.ttc", "C:/Windows/Fonts/meiryo.ttc")


def font(size, path=None):
    f = path or next((p for p in FONTS if os.path.exists(p)), None)
    return ImageFont.truetype(f, size) if f else ImageFont.load_default(size)


def find(root, i):
    for p in (f"{root}/{i}.glb", f"{root}/{i}/{i}.glb", f"{root}/*/{i}/{i}.glb"):
        if glob.glob(p):
            return os.path.dirname(glob.glob(p)[0])
    sys.exit(f"{i}.glb が {root} にありません")


def grain(d, i, v):
    """塗った面の、細かい明暗の幅（標準偏差 ÷ 明るさ、%）。柄や継ぎ目も少し数えるので、目安。"""
    if not os.path.exists(f"{d}/{i}{v}_base.png"):
        return None
    b = Image.open(f"{d}/{i}{v}_base.png").convert("L")
    z = np.asarray(Image.open(f"{d}/{i}{v}_zone.png").convert("RGB"), float).max(2) > 230
    r = max(2, round(12 * b.width / 1024))
    m = np.asarray(Image.fromarray((z * 255).astype("u1")).filter(ImageFilter.BoxBlur(r))) >= 255
    a, blur = np.asarray(b, float), np.asarray(b.filter(ImageFilter.BoxBlur(r)), float)
    return float((a - blur)[m].std() / a[m].mean() * 100) if m.sum() > 500 else None


def draw(d, i, v, yaws):
    """1 体を、向きごとに同じ縮尺で描く。どれも、動きを付ける前のまっすぐな形。"""
    read = lambda e: open(f"{d}/{i}{e}", "rb").read()  # noqa: E731
    g = read(".glb")
    P = web.posed(g, None)[0]
    k = .84 / (1.12 * max(np.ptp(P, 0)))
    im = Image.new("RGB", (PX * len(yaws), PX), BG)
    flat = not os.path.exists(f"{d}/{i}{v}_iro.json")          # 形だけの段階。部品の色をそのまま塗る
    tex = None if flat else (read(f"{v}_base.png"), read(f"{v}_zone.png"), json.loads(read(f"{v}_iro.json")))
    for n, yaw in enumerate(yaws):
        view = dict(size=PX, ss=3, yaw=yaw, pitch=8, scale=k)
        t = web.flat_thumbnail(g, **view) if flat else web.thumbnail(g, *tex, clip=None, **view)
        im.paste(t, (n * PX, 0), t)
    return im


def label(im, name, note, fp):
    dr = ImageDraw.Draw(im)
    dr.text((18, 12), name, INK, font(24, fp))
    dr.text((18 + dr.textlength(name, font(24, fp)) + 16, 17), note, SUBINK, font(18, fp))
    dr.line((14, 1, im.width - 14, 1), LINE, 2)
    return im


def cell(root, i, name, note, fp=None):
    d = find(root, i)
    im = Image.new("RGB", (PX * len(VIEWS), PX + TOP), BG)
    im.paste(draw(d, i, "", VIEWS), (0, TOP))
    return label(im, name, note, fp), grain(d, i, "")


def pair(root, i, name, adds, fp=None):
    """作家性を足す前と後。右の下に、足した物を書く。"""
    d, w = find(root, i), PX * len(PAIR_VIEWS)
    im = Image.new("RGB", (w * 2 + 60, PX + TOP + (40 if adds else 0)), BG)
    for n, v in enumerate(("", "_sakka")):
        im.paste(draw(d, i, v, PAIR_VIEWS), (n * (w + 60), TOP))
    dr = ImageDraw.Draw(im)
    x, y = w + 14, TOP + PX // 2
    dr.polygon([(x, y - 9), (x + 14, y - 9), (x + 14, y - 20), (x + 34, y), (x + 14, y + 20), (x + 14, y + 9), (x, y + 9)], SUBINK)
    dr.text((w + 78, 17), "作家性版", SUBINK, font(18, fp))
    if adds:
        f = font(19, fp)
        dr.text(((im.width - dr.textlength("　".join(adds), f)) / 2, PX + TOP + 2), "　".join(adds), INK, f)
    return label(im, name, "通常版", fp), grain(d, i, "_sakka")


def lay(cells, head=0, cols=COLS):
    w, h = cells[0].size
    im = Image.new("RGB", (w * cols, head + h * -(-len(cells) // cols)), BG)
    for n, c in enumerate(cells):
        im.paste(c, (n % cols * w, head + n // cols * h))
    return im


def titled(cells, title, sub, fp, cols=COLS):
    im = lay(cells, 78, cols)
    dr = ImageDraw.Draw(im)
    dr.text((18, 14), title, INK, font(30, fp))
    dr.text((18, 50), sub, SUBINK, font(18, fp))
    return im


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--remake", metavar="toys")
    ap.add_argument("--sakka", action="store_true")
    ap.add_argument("--font")
    ap.add_argument("args", nargs="*", metavar="出力の絵 フォルダ id…")
    a = ap.parse_args()
    if a.remake:
        made = [cell(a.remake, *row, a.font) for row in SHEET]
        titled([c for c, _ in made], "Potteri-wood-toys 見本シート 1: 通常版", "合わせるのは、太さ・顔・木目・色。形は写さない。数字は、ぽってりレベル。左から正面・斜め・横", a.font).save(OUT, optimize=True)
        two = [pair(a.remake, *row, a.font) for row in PAIR]
        titled([c for c, _ in two], "Potteri-wood-toys 見本シート 2: 作家性を足す前と後", "通常版が合格してから見る。変わるのは絵だけで、形は同じ。左から斜め・後ろ", a.font, 1).save(OUT2, optimize=True)
        rows, made = [r[0] for r in SHEET] + [r[0] + "（作家性版）" for r in PAIR], made + two
    elif len(a.args) >= 3:
        out, root, rows = a.args[0], a.args[1], a.args[2:]
        made = [pair(root, i, i, None, a.font) if a.sakka else cell(root, i, i, "作った物", a.font) for i in rows]
        ref, new = Image.open(OUT2 if a.sakka else OUT).convert("RGB"), lay([c for c, _ in made], cols=1 if a.sakka else COLS)
        im = Image.new("RGB", (ref.width, ref.height + 16 + new.height), LINE)
        im.paste(ref, (0, 0))
        im.paste(new, (0, ref.height + 16))
        im.save(out)
    else:
        ap.error("出力の絵、フォルダ、id を渡してください")
    for i, (_, g) in zip(rows, made):
        print(f"{i}: 木目の濃さ {g:.1f}%" if g else f"{i}: 木目の濃さは測れない（形だけの段階か、塗った面が小さい）")


if __name__ == "__main__":
    main()
