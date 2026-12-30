"""assets-box の道具で共通に使う読み取り（標準ライブラリだけ）。"""
import hashlib
import json
import os
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def styles():
    """スタイル名の dir（直下に style.json を持つ dir）を返す。名前を変えても、そのまま動く。"""
    out = []
    for n in sorted(os.listdir(ROOT)):
        if os.path.isfile(os.path.join(ROOT, n, "style.json")):
            out.append(n)
    return out


def metas(style=None):
    """(素材 dir の絶対パス, meta の dict) を、スタイル・素材名の順に返す。ボツ（<スタイル>/botsu/）は入れない。"""
    return sorted((t for st in ([style] if style else styles()) for t in _walk(os.path.join(ROOT, st), skip="botsu")), key=lambda t: os.path.relpath(t[0], ROOT))


def botsu(style=None):
    """ボツにした素材の (dir, meta)。tools/botsu.py が入れる。"""
    return [t for st in ([style] if style else styles()) for t in _walk(os.path.join(ROOT, st, "botsu"))]


def _walk(top, skip=None):
    out = []
    if os.path.isdir(top):
        for dp, dn, fn in os.walk(top):
            if dp == top:
                dn[:] = [d for d in dn if d != skip]
            if "meta.json" in fn:
                with open(os.path.join(dp, "meta.json"), encoding="utf-8") as f:
                    out.append((dp, json.load(f)))
    out.sort(key=lambda t: os.path.relpath(t[0], ROOT))
    return out


def read_glb(path):
    """GLB の JSON と、本体（BIN）を返す。"""
    with open(path, "rb") as f:
        b = f.read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[28 + n:]


def triangles(j):
    t = 0
    for m in j.get("meshes", []):
        for p in m["primitives"]:
            acc = j["accessors"][p["indices"]] if "indices" in p else j["accessors"][p["attributes"]["POSITION"]]
            t += acc["count"] // 3
    return t


def embedded_images(j, body):
    """GLB の中の画像: {名前: PNG のバイト列}。"""
    out = {}
    for im in j.get("images", []):
        v = j["bufferViews"][im["bufferView"]]
        o = v.get("byteOffset", 0)
        out[im["name"]] = body[o:o + v["byteLength"]]
    return out


def png_size(b):
    return struct.unpack(">II", b[16:24])


def geometry(j, body):
    """絵を除いた中身（形・UV・骨・動き）。版どうしの比較に使う。データの列と、その読み方・つなぎ方（節・骨・動きの対象など）の両方を見る。"""
    im = {i["bufferView"] for i in j["images"]}
    data = [body[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]] for k, v in enumerate(j["bufferViews"]) if k not in im]
    views = [None if k in im else {x: y for x, y in v.items() if x != "byteOffset"} for k, v in enumerate(j["bufferViews"])]
    return data, views, {k: j.get(k) for k in ("scene", "scenes", "nodes", "meshes", "accessors", "skins", "animations")}


def asset_files(dp):
    """素材のフォルダにある元のファイル。meta.json・action.json と、そこから作る Web 表示用（web/）は数えない。"""
    return sorted(set(os.listdir(dp)) - {"meta.json", "action.json", "web"})


def web_source(dp):
    """元のファイルの指紋。色替え用のファイルがある素材（木のおもちゃ）は、スキルの scripts/web.py の fingerprint と同じ計算。ほかは glb と png の全部と、あれば action.json。"""
    n, h, names = os.path.basename(dp), hashlib.sha256(), sorted(os.listdir(dp))
    toy = [f for f in names if f.startswith(n) and f.endswith((".glb", "_base.png", "_zone.png", "_iro.json"))]
    for f in toy if n + "_iro.json" in toy else [f for f in names if f.endswith((".glb", ".png")) or f == "action.json"]:
        with open(os.path.join(dp, f), "rb") as fh:
            h.update(f"{f} {hashlib.sha256(fh.read()).hexdigest()}\n".encode())
    return h.hexdigest()


def web_problem(dp):
    """Web 表示用（web/）が、ないか、元のファイルと組になっていなければ、その説明を返す。"""
    p = os.path.join(dp, "web", "web.json")
    if not os.path.isfile(p):
        return "Web 表示用（web/）がない"
    with open(p, encoding="utf-8") as f:
        w = json.load(f)
    need = {"web.json"} | set(w["files"] if "files" in w else ["model.glb.gz", "thumb.webp"] + [f"{e}{v}.webp" for v in w["colors"] for e in ("base", "zone")])
    if set(os.listdir(os.path.dirname(p))) != need:
        return f"Web 表示用（web/）のファイルが違う: {sorted(set(os.listdir(os.path.dirname(p))) ^ need)}"
    return None if w["source"] == web_source(dp) else "Web 表示用（web/）が、元のファイルと違う版から作られている"
