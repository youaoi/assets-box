"""机を拡大したときの細かい木目（assets/art/desk_grain.png。512x512・灰色 1 色・上下左右に継ぎ目なし）を作る。自作。外部の素材・ライブラリは使わない。
使い方: python3 tools/desk_grain/make_grain.py assets/art/desk_grain.png
横に長い（x の周期が少ない）値ノイズを重ねる。明るさは 0.80〜1.00（平均 0.95 前後。シェーダーで 0.95 を基準に掛ける）。"""
import random
import struct
import sys
import zlib

N = 512


def noise(rx, ry, seed):
    """x に rx 個・y に ry 個の格子の、継ぎ目のない値ノイズ（-1〜1）"""
    r = random.Random(seed)
    g = [[r.uniform(-1, 1) for _ in range(rx)] for _ in range(ry)]
    ease = lambda t: t * t * (3 - 2 * t)
    xs = [(int(x * rx / N), ease(x * rx / N % 1)) for x in range(N)]
    out = []
    for y in range(N):
        j = int(y * ry / N)
        f = ease(y * ry / N % 1)
        a, b = g[j], g[(j + 1) % ry]
        row = [a[i] + (b[i] - a[i]) * f for i in range(rx)]
        out.append([row[i] + (row[(i + 1) % rx] - row[i]) * t for i, t in xs])
    return out


layers = [(noise(3, 40, 1), 0.030), (noise(5, 90, 2), 0.028), (noise(9, 170, 3), 0.022), (noise(2, 14, 4), 0.022)]
rows = b""
for y in range(N):
    rows += b"\0" + bytes(int(255 * min(1.0, max(0.8, 0.95 + sum(l[y][x] * w for l, w in layers)))) for x in range(N))
chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
open(sys.argv[1], "wb").write(
    b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", N, N, 8, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b""))
