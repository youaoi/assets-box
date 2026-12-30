#!/usr/bin/env python3
# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""おもちゃ 1 体の、Web 表示用の軽い版（web/ フォルダ）を作る。numpy と Pillow だけで動く（Blender もブラウザも要らない。1 体 1 秒ほど）。
使い方: python3 scripts/web.py <素材のフォルダ>…        # 例 toys/mori/bear。元より新しければ何もしない（--force で作り直す）
tools/init_toy.py と init_lite.py が、取り込みのときに自動で呼ぶ。元のファイルと同じコミットに入れる。
  web/model.glb.gz                 絵を外した glb（形・骨・動きは通常版と作家性版で同じなので 1 本）
  web/base*.webp・web/zone*.webp   色替え用の絵。塗る場所の地図（zone）は劣化なし
  web/thumb.webp                   標準の立ち姿の小さな絵（作家性版。透明な地）
  web/web.json                     元のファイルの指紋（source）と、実物から数えた値。指紋が元と違えば、表示用が古い（tools/check_asset.py が見る）
ファイルの時刻は、元のいちばん新しい時刻にそろえる。Git は時刻を残さないので、組になっているかは指紋で確かめる。"""
import argparse
import concurrent.futures as cf
import gzip
import hashlib
import io
import json
import os
import shutil
import struct
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")            # 並べて動かすので、1 体の計算は 1 本で

import numpy as np  # noqa: E402
from PIL import Image, ImageDraw, ImageFilter  # noqa: E402

VERSIONS = [("_sakka", "作家性版"), ("", "通常版")]     # 先頭が既定（ゲームで使う方）
YAW, PITCH = 38, 9                 # 斜め前から、少し見下ろす。サイトの 3D（site/assets/toy.js）の初めの向き・光と同じ値
LIGHT = np.array([-.45, 1., .9]) / np.linalg.norm([-.45, 1., .9])
DT = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def parse(b):
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def slim_glb(b):
    """絵（images・textures・samplers）を外した glb を返す。著作権の表記（asset）は残す。"""
    j, body = parse(b)
    drop = {i["bufferView"] for i in j.get("images", [])}
    views, out, new = [], bytearray(), {}
    for k, v in enumerate(j["bufferViews"]):
        if k in drop:
            continue
        o = v.get("byteOffset", 0)
        out += b"\0" * (-len(out) % 4)
        new[k] = len(views)
        views.append({**v, "byteOffset": len(out)})
        out += body[o:o + v["byteLength"]]
    out += b"\0" * (-len(out) % 4)
    for a in j["accessors"]:
        if "bufferView" in a:
            a["bufferView"] = new[a["bufferView"]]
    for k in ("images", "textures", "samplers"):
        j.pop(k, None)
    for m in j.get("materials", []):
        m.get("pbrMetallicRoughness", {}).pop("baseColorTexture", None)
    j["bufferViews"], j["buffers"] = views, [{"byteLength": len(out)}]
    t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(out), len(t), 0x4E4F534A) + t + struct.pack("<II", len(out), 0x004E4942) + bytes(out)


def accessor(j, body, i):
    a = j["accessors"][i]
    v = j["bufferViews"][a["bufferView"]]
    dt, w = np.dtype(DT[a["componentType"]]), WIDTH[a["type"]]
    o, step = v.get("byteOffset", 0) + a.get("byteOffset", 0), v.get("byteStride", dt.itemsize * w)
    raw = np.frombuffer(body, "u1", count=step * (a["count"] - 1) + dt.itemsize * w, offset=o)
    idx = np.arange(a["count"])[:, None] * step + np.arange(dt.itemsize * w)
    r = raw[idx].reshape(-1).view(dt).reshape(a["count"], w)
    if a.get("normalized"):
        r = r / np.iinfo(dt).max
    return r


def trs(n):
    x, y, z, w = n.get("rotation", (0, 0, 0, 1))
    m = np.eye(4)
    m[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(n.get("scale", (1, 1, 1)))
    m[:3, 3] = n.get("translation", (0, 0, 0))
    return m


def posed(b, clip="stand"):
    """立ち姿の頂点・法線・UV・三角形。clip を None にすると、動きを付ける前のまっすぐな形。"""
    j, body = parse(b)
    nodes = [dict(n) for n in j["nodes"]]
    for an in j.get("animations", []):
        if an["name"] == clip:
            for c in an["channels"]:
                nodes[c["target"]["node"]][c["target"]["path"]] = accessor(j, body, an["samplers"][c["sampler"]]["output"])[0]
    world = {}

    def walk(i, m):
        world[i] = m @ trs(nodes[i])
        for c in nodes[i].get("children", []):
            walk(c, world[i])
    for r in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    k = next(i for i, n in enumerate(nodes) if "mesh" in n)
    P, N, U, F = [], [], [], []
    for p in j["meshes"][nodes[k]["mesh"]]["primitives"]:
        at = p["attributes"]
        pos, nor, uv = (accessor(j, body, at[x]).astype(float) for x in ("POSITION", "NORMAL", "TEXCOORD_0"))
        if "skin" in nodes[k]:
            s = j["skins"][nodes[k]["skin"]]
            ib = accessor(j, body, s["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            M = np.stack([world[q] for q in s["joints"]]) @ ib
            m = np.einsum("vk,vkab->vab", accessor(j, body, at["WEIGHTS_0"]), M[accessor(j, body, at["JOINTS_0"]).astype(int)])
        else:
            m = np.broadcast_to(world[k], (len(pos), 4, 4))
        F.append(accessor(j, body, p["indices"]).reshape(-1, 3).astype(int) + sum(map(len, P)))
        P.append(np.einsum("vab,vb->va", m[:, :3, :3], pos) + m[:, :3, 3])
        N.append(np.einsum("vab,vb->va", m[:, :3, :3], nor))
        U.append(uv)
    return tuple(map(np.concatenate, (P, N, U, F)))


def rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)]) / 255


def paint(base, zone, iro):
    """できあがり = base × 1.5 × (R×メイン + G×サブ + B×木地 + 残り×固定)。sRGB の値のまま。"""
    u, c = rgb(iro["under"]), iro["cover"]
    z = zone[..., :3]
    mix = (z[..., :1] * (u * (1 - c) + rgb(iro["main"]) * c) + z[..., 1:2] * (u * (1 - c) + rgb(iro.get("sub") or iro["main"]) * c)
           + z[..., 2:3] * rgb(iro["wood"]) + np.clip(1 - z.sum(-1, keepdims=True), 0, 1) * rgb(iro["fixed"]))
    return np.clip(base[..., :3] * iro["scale"] * mix, 0, 1)


def sample(img, uv):
    h, w = img.shape[:2]
    x, y = uv[:, 0] * w - .5, uv[:, 1] * h - .5
    x0, y0 = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = (x - x0)[:, None], (y - y0)[:, None]
    g = lambda a, b: img[np.clip(b, 0, h - 1), np.clip(a, 0, w - 1)]  # noqa: E731
    return (g(x0, y0) * (1 - fx) + g(x0 + 1, y0) * fx) * (1 - fy) + (g(x0, y0 + 1) * (1 - fx) + g(x0 + 1, y0 + 1) * fx) * fy


def render(P, N, U, F, shade, size=480, ss=2, yaw=YAW, pitch=PITCH, scale=None, foot=.90, shadow=True):
    """透明な地に、形と足元の影を描いた正方形の絵（PIL）。色は shade(uv, 法線, 見る人の方向, 三角形の番号) が、明るさ（リニア）で返す。
    foot は足元の高さ（絵の上からの割合。None なら、まん中に置く）。scale は 1.0 の長さを絵の幅の何倍で描くか（なければ、いっぱいに収める）。"""
    a, b = np.radians(yaw), np.radians(pitch)
    right = np.array([np.cos(a), 0, -np.sin(a)])
    fwd = np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)])   # 見る人の方向
    up = np.cross(fwd, right)
    S = size * ss
    P = P - [(P[:, 0].min() + P[:, 0].max()) / 2, 0, (P[:, 2].min() + P[:, 2].max()) / 2]
    x, y, z = P @ right, P @ up, P @ fwd
    cx = (x.min() + x.max()) / 2
    k = S * scale if scale else min(S * .84 / (x.max() - x.min()), S * .80 / (y.max() - y.min()))
    foot = S * foot + y.min() * k if foot else S / 2 + (y.max() + y.min()) / 2 * k
    X, Y = S / 2 + (x - cx) * k, foot - y * k
    zb, uvb, nb, tb = np.full((S, S), -1e9), np.zeros((S, S, 2)), np.zeros((S, S, 3)), np.zeros((S, S), int)
    for q, t in enumerate(F):
        X3, Y3 = X[t], Y[t]
        d = (X3[1] - X3[0]) * (Y3[2] - Y3[0]) - (X3[2] - X3[0]) * (Y3[1] - Y3[0])
        if abs(d) < 1e-9:
            continue
        x0, x1 = max(int(X3.min()), 0), min(int(X3.max()) + 2, S)
        y0, y1 = max(int(Y3.min()), 0), min(int(Y3.max()) + 2, S)
        if x0 >= x1 or y0 >= y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w1 = ((gx - X3[0]) * (Y3[2] - Y3[0]) - (X3[2] - X3[0]) * (gy - Y3[0])) / d
        w2 = ((X3[1] - X3[0]) * (gy - Y3[0]) - (gx - X3[0]) * (Y3[1] - Y3[0])) / d
        w = np.stack([1 - w1 - w2, w1, w2], -1)
        zz = w @ z[t]
        hit = (w.min(-1) >= -1e-6) & (zz > zb[y0:y1, x0:x1])
        zb[y0:y1, x0:x1][hit] = zz[hit]
        uvb[y0:y1, x0:x1][hit] = (w @ U[t])[hit]
        nb[y0:y1, x0:x1][hit] = (w @ N[t])[hit]
        tb[y0:y1, x0:x1][hit] = q
    m = zb > -1e8
    n = nb[m]
    n = n * np.where((n @ fwd)[:, None] < 0, -1, 1) / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-9)
    img = np.zeros((S, S, 4), "u1")
    img[m, :3] = np.clip(shade(uvb[m], n, fwd, tb[m]), 0, 1) ** (1 / 2.2) * 255 + .5
    img[m, 3] = 255
    # 縁の外側を体の色で埋めてから縮めると、黒いにじみが出ない
    pre = Image.fromarray(img).convert("RGBa").resize((size, size), Image.LANCZOS).convert("RGBA")
    if not shadow:
        return pre
    # 影: 体を床へ真下に落とした形をぼかす
    sh = Image.new("L", (size, size), 0)
    dr = ImageDraw.Draw(sh)
    G = P * [1, 0, 1]
    GX, GY = (S / 2 + (G @ right - cx) * k) / ss, (foot - (G @ up) * k) / ss
    low = P[:, 1] < P[:, 1].min() + .55 * (np.ptp(P[:, 1]))
    for t in F:
        if low[t].all():
            dr.polygon([(GX[i], GY[i]) for i in t], fill=120)
    sh = sh.filter(ImageFilter.GaussianBlur(size * .018))
    out = Image.new("RGBA", (size, size), (24, 40, 40, 0))
    out.putalpha(sh)
    return Image.alpha_composite(out, pre)


def linear(s):
    return np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)


def thumbnail(glb, base_png, zone_png, iro, clip="stand", **view):
    """体の小さな絵。足元の高さは、どの体も同じ所にそろえる。view は render の size・yaw・pitch・scale など。"""
    tex = paint(*(np.asarray(Image.open(io.BytesIO(x)).convert("RGB"), float) / 255 for x in (base_png, zone_png)), iro)
    return render(*posed(glb, clip), lambda uv, n, _fwd, _t: linear(sample(tex, uv)) * (.72 + .42 * np.clip(n @ LIGHT, 0, None))[:, None], **view)


def flat_thumbnail(glb, **view):
    """形だけの段階（STEP=katachi）の絵。GLB の中の、塗り分けだけの絵をそのまま使う。"""
    j, body = parse(glb)
    v = j["bufferViews"][j["images"][0]["bufferView"]]
    tex = np.asarray(Image.open(io.BytesIO(body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB"), float) / 255
    return render(*posed(glb, None), lambda uv, n, _fwd, _t: linear(sample(tex, uv)) * (.72 + .42 * np.clip(n @ LIGHT, 0, None))[:, None], **view)


def fingerprint(src, n):
    """元のファイル（glb・base・zone・iro。両方の版）の指紋。tools/_common.py の web_source と同じ計算。"""
    h = hashlib.sha256()
    for f in sorted(os.listdir(src)):
        if f.startswith(n) and f.endswith((".glb", "_base.png", "_zone.png", "_iro.json")):
            with open(os.path.join(src, f), "rb") as fh:
                h.update(f"{f} {hashlib.sha256(fh.read()).hexdigest()}\n".encode())
    return h.hexdigest()


def convert(src, force=False):
    """src/web/ を作る。作ったら True。"""
    src = os.path.abspath(src)
    n, dest = os.path.basename(src), os.path.join(src, "web")
    mark = fingerprint(src, n)
    old = os.path.join(dest, "web.json")
    if not force and os.path.isfile(old) and json.load(open(old, encoding="utf-8")).get("source") == mark:
        return False
    read = lambda f: open(os.path.join(src, f), "rb").read()  # noqa: E731
    glb = read(n + ".glb")
    j, _ = parse(glb)
    tmp = dest + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    with open(os.path.join(tmp, "model.glb.gz"), "wb") as f:
        f.write(gzip.compress(slim_glb(glb), 9, mtime=0))
    colors, size = {}, None
    vers = [v for v, _label in VERSIONS if os.path.isfile(os.path.join(src, f"{n}{v}_iro.json"))]      # ボツは、通常版だけのことがある
    for v in vers:
        iro = json.loads(read(f"{n}{v}_iro.json"))
        colors[v] = {k: iro[k] for k in ("scale", "cover", "under", "main", "sub", "wood", "fixed") if iro.get(k) is not None}
        for e, opt in (("base", {"quality": 82}), ("zone", {"lossless": True})):
            im = Image.open(io.BytesIO(read(f"{n}{v}_{e}.png"))).convert("RGB")
            size = im.size[0]
            im.save(os.path.join(tmp, f"{e}{v}.webp"), "webp", method=6, **opt)
    v = vers[0]
    thumbnail(glb, read(f"{n}{v}_base.png"), read(f"{n}{v}_zone.png"), colors[v]).save(os.path.join(tmp, "thumb.webp"), "webp", quality=84, method=4)   # 透明つきの絵は、6 だと 1 枚に 2 秒かかる
    data = {"source": mark, "triangles": sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"]),
            "bones": len(j["skins"][0]["joints"]) if j.get("skins") else 0, "clips": [a["name"] for a in j.get("animations", [])], "texture": size, "colors": colors}
    with open(os.path.join(tmp, "web.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
    t = max(os.path.getmtime(os.path.join(src, f)) for f in os.listdir(src) if f.startswith(n))
    for f in os.listdir(tmp):
        os.utime(os.path.join(tmp, f), (t, t))
    shutil.rmtree(dest, ignore_errors=True)
    os.rename(tmp, dest)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    made = 0
    with cf.ProcessPoolExecutor(min(a.jobs, len(a.dirs))) as ex:
        jobs = {ex.submit(convert, d, a.force): d for d in a.dirs}
        for f in cf.as_completed(jobs):
            try:
                made += f.result()
            except Exception as e:
                sys.exit(f"{jobs[f]}: 表示用を作れません（{type(e).__name__}: {e}）")
    print(f"表示用: 作った {made} 体、そのまま {len(a.dirs) - made} 体")


if __name__ == "__main__":
    main()
