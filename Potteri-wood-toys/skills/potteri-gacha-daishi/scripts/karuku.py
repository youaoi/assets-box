# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""ゲームに入れる軽い版を書き出す。1辺 1024 画素の WebP。
  python3 karuku.py -o 台紙の置き場 [--px 1024] [--q 88]      → <台紙の置き場>/<画素>/<id>.webp"""
import argparse, glob, os
from PIL import Image
a = argparse.ArgumentParser(); a.add_argument('-o', default='out'); a.add_argument('--px', type=int, default=1024); a.add_argument('--q', type=int, default=88); O = a.parse_args(); d = f'{O.o}/{O.px}'; os.makedirs(d, exist_ok=True); S = []
for p in sorted(glob.glob(O.o+'/*.png')): f = f'{d}/{os.path.basename(p)[:-4]}.webp'; Image.open(p).convert('RGB').resize((O.px, O.px), Image.LANCZOS).save(f, quality=O.q, method=6); S.append(os.path.getsize(f)/1024)
print(f'{len(S)}枚 / 1枚 {min(S):.0f}〜{max(S):.0f}KB、平均 {sum(S)/len(S):.0f}KB / 合計 {sum(S)/1024:.1f}MB')
