#!/usr/bin/env python3
"""README の絵（.github/images/）を作る。使い方: python3 tools/narabi.py（Pillow が要る）
素材の web/thumb.webp（完成モデルを斜めから描いた、地が透明な絵）を並べるだけ。並べる物を替えるときは EE を直す。
level.webp は、スキルの references/levels.png を、スマホでも読めるように 3 つずつ 2 段に並べ替えた物。"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, metas  # noqa: E402

W, S = 1600, 2      # 出来上がりの幅。角を滑らかにするため、いちど S 倍で板を描く
# (板の色, 1 つの絵の大きさ, 行の間隔, 高さの真ん中に置くか（平たい物用。ふつうは足元をそろえる）, [[素材名…]…])。行は奥から手前の順
EE = {"narabi": [
    ("#f6e9d6", 400, 312, False, [["elephant", "dragon", "yokai_kasa", "yuenchi_mokuba", "giraffe"],
                                  ["fox", "junkfood_donut", "bear", "shinobi_minarai", "penguin"],
                                  ["truck", "hakaba_obake", "cpu_robot", "shinobi_onigiri", "uchu_kame"]]),
    ("#e4e7dc", 360, 300, False, [["wing-chair", "kaidan-dansu", "stained-lamp", "kotatsu-ai", "gramophone-cabinet"]]),
    ("#ecdfd2", 300, 270, True, [["toy-card-stand", "toy-tile-tray", "toy-reversi-board", "toy-peg-board", "toy-notebook"]]),
], "shinobi": [
    ("#dfe5e0", 400, 322, False, [["shinobi_minarai", "shinobi_choro", "shinobi_komuso", "shinobi_yamori", "shinobi_maruta"],
                                  ["shinobi_kemuridama", "shinobi_yashiki", "shinobi_niguruma", "shinobi_namazu", "shinobi_onigiri"]]),
]}
GAP, PAD = 24, 28


def narabi(name, board):
    where = {m["name"]: dp for dp, m in metas()}
    lack = [n for *_, rows in board for r in rows for n in r if n not in where]
    if lack:
        sys.exit("素材がない: " + "、".join(lack))
    hs = [PAD * 2 + step * (len(rows) - 1) + int(size * .86) for _, size, step, _, rows in board]
    out = Image.new("RGBA", (W, sum(hs) + GAP * (len(hs) - 1)))
    y = 0
    for (color, size, step, flat, rows), h in zip(board, hs):
        ita = Image.new("RGBA", (W * S, h * S))
        ImageDraw.Draw(ita).rounded_rectangle((0, 0, W * S - 1, h * S - 1), 44 * S, fill=color)
        out.alpha_composite(ita.resize((W, h), Image.LANCZOS), (0, y))
        for i, row in enumerate(rows):
            for k, n in enumerate(row):
                im = Image.open(os.path.join(where[n], "web", "thumb.webp")).convert("RGBA")
                im = im.crop(im.getbbox())      # 余白を落として、足元をそろえる
                r = min(size * .80 / im.height, size * .78 / im.width)
                im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1, 40, 2))
                cx = PAD + (W - PAD * 2) * (k + .5) / len(row)
                top = y + (h - im.height) // 2 if flat else y + PAD + step * i + int(size * .83) - im.height
                out.alpha_composite(im, (round(cx - im.width / 2), top))
        y += h + GAP
    dest = os.path.join(ROOT, ".github", "images", name + ".webp")
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    out.save(dest, "webp", quality=86, method=6)
    print(os.path.relpath(dest, ROOT), out.size, os.path.getsize(dest) // 1024, "KB")


def level():
    im = Image.open(os.path.join(ROOT, "Potteri-wood-toys/skills/potteri-wood-toys/references/levels.png")).convert("RGB")
    w, h = im.width // 6, 350
    out = Image.new("RGB", (w * 3, h * 2))
    for i in range(6):
        out.paste(im.crop((w * i, 0, w * (i + 1), h)), (w * (i % 3), h * (i // 3)))
    out.save(os.path.join(ROOT, ".github", "images", "level.webp"), "webp", quality=90, method=6)


if __name__ == "__main__":
    for k, v in EE.items():
        narabi(k, v)
    level()
