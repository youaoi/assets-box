#!/usr/bin/env python3
"""カタログサイトの印（タブの小さな絵と、ホーム画面のアイコン）を作る。使い方: python3 tools/icons.py（numpy と Pillow が要る）
もとは、この素材集の「くま」（作家性版。片方の耳だけ白木）。出す先は site/assets/。
  icon.svg・favicon.ico（16・32・48）    … 小さくても分かるよう、くまの顔を丸い形だけで描き直した物。明るい縁が付くので、暗いタブでも見える
  icon-180.png・icon-192.png・icon-512.png … くまの完成モデルを正面から描いた物。180 は iPhone のホーム画面用
  icon-mask-512.png                      … 端末が丸や角丸に切り抜く用。顔はまん中の 8 割の円に収まる"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _common import ROOT, metas  # noqa: E402

sys.path.insert(0, os.path.join(ROOT, "Potteri-wood-toys", "skills", "potteri-wood-toys", "scripts"))
import web  # noqa: E402

DEST = os.path.join(ROOT, "site", "assets")
CHA, SHIRAKI, KURO, FUCHI, JI = "#8f5230", "#f1d3a3", "#33262a", "#fff4e0", "#b9dbd2"
# (色, 中心 x, y, 横の半径, 縦の半径, 角ばり。2 で楕円、大きいほど四角い)。64×64 の中。奥から手前の順
KAO = [(SHIRAKI, 13, 17.5, 9.5, 9.5, 2), (CHA, 51, 17.5, 9.5, 9.5, 2), (SHIRAKI, 50.2, 18.6, 5, 5, 2), (CHA, 32, 37, 27, 21, 2.35),
       (SHIRAKI, 32, 43, 10, 7.6, 2.1), (KURO, 17.5, 38.5, 3.9, 4.5, 2), (KURO, 46.5, 38.5, 3.9, 4.5, 2), (KURO, 32, 39.4, 4.6, 3.1, 2.2)]


def ring(x, y, a, b, n, grow=0, k=1, m=48):
    out = []
    for i in range(m):
        c, s = math.cos(math.tau * i / m), math.sin(math.tau * i / m)
        out.append(((x + (a + grow) * math.copysign(abs(c) ** (2 / n), c)) * k, (y + (b + grow) * math.copysign(abs(s) ** (2 / n), s)) * k))
    return out


def shapes():
    return [(FUCHI, s[1:], 2.4) for s in KAO if s[3] > 9 and s[3] != 10] + [(s[0], s[1:], 0) for s in KAO]


def svg():
    def one(color, s, grow):
        if s[4] == 2:
            return f'<ellipse cx="{s[0]}" cy="{s[1]}" rx="{s[2] + grow:g}" ry="{s[3] + grow:g}" fill="{color}"/>'
        return f'<path d="M{" ".join(f"{x:.1f},{y:.1f}" for x, y in ring(*s, grow))}z" fill="{color}"/>'
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">' + "".join(one(*s) for s in shapes()) + "</svg>\n"


def small(px, ss=16):
    im = Image.new("RGBA", (px * ss, px * ss), FUCHI + "00")
    d = ImageDraw.Draw(im)
    for color, s, grow in shapes():
        d.polygon(ring(*s, grow, px * ss / 64, 96), fill=color)
    return im.convert("RGBa").resize((px, px), Image.LANCZOS).convert("RGBA")


def big():
    """くまを正面から描いて、(絵, 顔の枠) を返す。"""
    d = next(dp for dp, m in metas() if m["name"] == "bear")
    rd = lambda f: open(os.path.join(d, f), "rb").read()  # noqa: E731
    return web.thumbnail(rd("bear_sakka.glb"), rd("bear_sakka_base.png"), rd("bear_sakka_zone.png"), json.loads(rd("bear_sakka_iro.json")), size=1800, yaw=0, pitch=3, shadow=False)


def icon(im, px, face):
    """face は、耳から顔の下までが絵の高さに占める割合。体は下で切れる。"""
    x0, y0, x1, _ = im.getbbox()
    head = (x1 - x0) * .83                       # 耳の上から、あごまで
    r, cx, cy = head / face / 2, (x0 + x1) / 2, y0 + head / 2
    im = im.crop(tuple(round(v) for v in (cx - r, cy - r, cx + r, cy + r)))
    out = Image.new("RGBA", im.size, JI)
    out.alpha_composite(im)
    return out.convert("RGB").resize((px, px), Image.LANCZOS)


if __name__ == "__main__":
    with open(os.path.join(DEST, "icon.svg"), "w", encoding="utf-8") as f:
        f.write(svg())
    ico = [small(s) for s in (48, 32, 16)]
    ico[0].save(os.path.join(DEST, "favicon.ico"), sizes=[(s.width, s.width) for s in ico], append_images=ico[1:])
    im = big()
    for name, px, face in (("icon-180", 180, .74), ("icon-192", 192, .74), ("icon-512", 512, .74), ("icon-mask-512", 512, .58)):
        icon(im, px, face).save(os.path.join(DEST, name + ".png"), optimize=True)
    for n in sorted(os.listdir(DEST)):
        if n.startswith(("icon", "favicon")):
            print(n, os.path.getsize(os.path.join(DEST, n)), "バイト")
