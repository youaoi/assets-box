# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""扉の glb に、開ける動き（open）と閉める動き（close）を入れる。形・絵・部品の名前・置いたままの姿（閉じた姿）は変えない。Python の標準ライブラリだけで動く。
使い方: python3 source/door.py <扉の glb>…     （fit.py が、書き出しのあとに自動で呼ぶ。もう一度かけると、前の動きを入れ替える）
動くのは Leaf（扉板）と、Handle（取っ手の位置の印）。
  開き戸  Leaf の原点（蝶番の側の縁）を通る縦の軸で、手前（+Z）へ OPEN 度回る。軸は扉板の表の角（奥行き FACE）に置く。板の厚みの中に置くと、開いたときに角が柱へめり込む
  引き戸  蝶番の側（-X）へ SLIDE m 滑る
重さの出し方: 動き出しはゆっくり、終わりに速さを少し残し、開き切った所で小さく揺れるか、柱に当たって小さく戻る"""
import json
import math
import os
import struct
import sys

FACE = 0.045                      # 扉板の、原点から表の面まで（fit.py の slab の front）
OPEN, SLIDE = 80.0, 0.74          # 開く角度（度）・滑る長さ（m。鴨居の左端から 5cm 残す）
SLIDES = {"fit-hinoki"}           # 引き戸。ほかは開き戸
FPS = 60


def run(u, end):
    """0 から 1 へ。始めの速さは 0、終わりの速さは end（かかった時間で割った平均の速さの何倍か）"""
    return u * u * (3 - 2 * u) + end * (u ** 3 - u * u)


def swing_open(t, T=1.10, end=0.45, w=9.0, damp=5.5):        # 開き切った所を少し過ぎて、揺れて止まる
    return run(t / T, end) if t < T else 1 + end / T / w * math.exp(-damp * (t - T)) * math.sin(w * (t - T))


def stop(T, end, hop, long):                                 # 柱に当たり、hop だけ戻って、もう一度着く
    def f(t):
        q = (t - T) / long
        return run(t / T, end) if t < T else 1 - hop * 4 * q * (1 - q) if q < 1 else 1.0
    return f


SWING = [("open", swing_open, 1.80), ("close", stop(1.00, 1.1, 0.016, 0.20), 1.25)]
SLIDING = [("open", stop(1.00, 0.9, 0.020, 0.24), 1.30), ("close", stop(1.00, 0.9, 0.016, 0.22), 1.30)]


def keys(f, long, tol=0.0012):
    """動きの曲線を、直線でつないでも tol より外れない、少ない時刻で写す。[(秒, 0 閉 〜 1 開 の割合), ...]"""
    n = round(long * FPS)
    v = [f(i / FPS) for i in range(n)] + [1.0]
    v[0], keep, i = 0.0, [0], 0
    while i < n:
        j = i + 1
        while j < n and all(abs(v[i] + (v[j + 1] - v[i]) * (k - i) / (j + 1 - i) - v[k]) < tol for k in range(i + 1, j + 1)):
            j += 1
        keep.append(j)
        i = j
    return [(k / FPS, v[k]) for k in keep]


def add(path):
    with open(path, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    j, body = json.loads(b[20:20 + n]), bytearray(b[28 + n:])
    if j.pop("animations", None):                            # 前に入れた動きは、後ろにまとめてある
        old = next(i for i, a in enumerate(j["accessors"]) if a.get("name") == "door")
        first = j["accessors"][old]["bufferView"]
        del body[j["bufferViews"][first]["byteOffset"]:], j["accessors"][old:], j["bufferViews"][first:]
    at = {x["name"]: i for i, x in enumerate(j["nodes"])}
    slide = os.path.splitext(os.path.basename(path))[0] in SLIDES

    def put(rows, kind):
        body.extend(b"\0" * (-len(body) % 4))
        flat = [x for r in rows for x in r]
        j["bufferViews"].append({"buffer": 0, "byteOffset": len(body), "byteLength": 4 * len(flat)})
        body.extend(struct.pack(f"<{len(flat)}f", *flat))
        j["accessors"].append({"name": "door", "bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(rows), "type": kind,
                               **({"min": [flat[0]], "max": [flat[-1]]} if kind == "SCALAR" else {})})
        return len(j["accessors"]) - 1
    anims = []
    for name, f, long in SLIDING if slide else SWING:
        ks = keys(f, long)
        k = [(t, x if name == "open" else 1 - x) for t, x in ks]
        times, samplers, channels = put([[t] for t, _ in k], "SCALAR"), [], []

        def track(node, path_, rows):
            channels.append({"sampler": len(samplers), "target": {"node": at[node], "path": path_}})
            samplers.append({"input": times, "output": put(rows, "VEC4" if path_ == "rotation" else "VEC3"), "interpolation": "LINEAR"})
        for node in ("Leaf", "Handle"):
            x, y, z = j["nodes"][at[node]].get("translation", [0, 0, 0])
            if slide:
                track(node, "translation", [[x - SLIDE * o, y, z] for _, o in k])
                continue
            turn = [math.radians(OPEN * o) for _, o in k]    # +Y の軸で、負の向き（取っ手の側が手前へ出る）
            track(node, "translation", [[x * math.cos(a) - (z - FACE) * math.sin(a), y, FACE + x * math.sin(a) + (z - FACE) * math.cos(a)] for a in turn])
            track(node, "rotation", [[0, -math.sin(a / 2), 0, math.cos(a / 2)] for a in turn])
        anims.append({"name": name, "samplers": samplers, "channels": channels})
    j["animations"], j["buffers"][0]["byteLength"] = anims, len(body)
    t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    body += b"\0" * (-len(body) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(body), len(t), 0x4E4F534A) + t + struct.pack("<II", len(body), 0x004E4942) + bytes(body))
    print("DOOR", os.path.basename(path), "引き戸" if slide else "開き戸", {a["name"]: j["accessors"][a["samplers"][0]["input"]]["count"] for a in anims})


if __name__ == "__main__":
    for p in sys.argv[1:]:
        add(p)
