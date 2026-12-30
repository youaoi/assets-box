#!/usr/bin/env python3
"""家具・小物・ゲームの素材 1 件の、Web 表示用の軽い版（web/ フォルダ）を作る。numpy と Pillow だけで動く（Blender もブラウザも要らない。1 件 数秒）。
使い方: python3 tools/web_props.py <素材のフォルダ>…        # 例 aboxx-props/props/fuji/stained-lamp。元と組になっていれば何もしない（--force で作り直す）
tools/init_meta.py が、取り込みのときに自動で呼ぶ。元のファイルと同じコミットに入れる。木のおもちゃの web/ は、スキルの scripts/web.py が作る（形を描く所は、この道具も同じ物を使う）。
  web/model.glb.gz    絵を外して、部品を 1 つにまとめた形。部品の並べ方は style.json の web_parts
  web/albedo*.webp    色の絵。色ちがい（<別の名前>_albedo.png）があれば、その分も
  web/arm.webp        陰・粗さ・金属。ほかに、あれば normal.webp（凹凸）・emission.webp（光）
  web/thumb.webp      斜めから見た小さな絵（透明な地）。<素材名>_mihon.png があれば、それを縮めた絵
  web/web.json        元のファイルの指紋（source）と、実物から数えた値（三角形・大きさ）。指紋が元と違えば、表示用が古い（tools/check_asset.py が見る）
形のない素材（材質の絵）は、image.webp と thumb.webp だけを作る。
style.json の web_parts: hide＝見せない部品、at＝部品の置き場 {名前: [x, y, z]}（ない部品は右へ並べる）、names＝大きさを書くときの日本語名、with＝ひとまとめに測る相手、together＝部品を glb の置き場のまま組んで、1 つの物として見せる素材
action.json（動きと状態の設定。aboxx-props/ACTIONS.md）がある素材は、動きがあれば、部品を glb の置き場のまま組んで、部品ごとの骨と動きを残す。隠す部品・絵を差し替える面・透明の板は、分けて描けるようにする。
web_parts の at で離して並べる素材（扉・額・鏡の組）は、並べた置き場のまま動かす。hide のうち always に書いた部品は、動きがある素材でも見せない"""
import argparse
import concurrent.futures as cf
import gzip
import io
import json
import os
import shutil
import struct
import sys

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [TOOLS, os.path.join(os.path.dirname(TOOLS), "Potteri-wood-toys/skills/potteri-wood-toys/scripts")]
import web as W  # noqa: E402  描くときに並べて動かす数の設定も、この中でする
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402
import action  # noqa: E402
from action import PICTURES  # noqa: E402
from _common import ROOT, embedded_images, web_source  # noqa: E402

COLOR_MAX, DATA_MAX = 1024, 512    # 長い辺の上限。色と、それ以外
LAMP = np.array([-.45, 1., .9]) / np.linalg.norm([-.45, 1., .9])


def parts_of(j, body, rule):
    """部品ごとの (名前, 位置, 法線, UV, 三角形)。見せない部品は除き、並べ終えた位置で返す。"""
    world, out = {}, []

    def walk(i, m):
        world[i] = m @ W.trs(j["nodes"][i])
        for c in j["nodes"][i].get("children", []):
            walk(c, world[i])
    for r in j["scenes"][j.get("scene", 0)]["nodes"]:
        walk(r, np.eye(4))
    names = [n.get("name", "") for n in j["nodes"] if "mesh" in n]
    many, right = len([n for n in names if n not in rule.get("hide", [])]) > 1, 0
    for i, n in enumerate(j["nodes"]):
        if "mesh" not in n or n.get("name", "") in rule.get("hide", []):
            continue
        P, N, U, F, k = [], [], [], [], 0
        for p in j["meshes"][n["mesh"]]["primitives"]:
            pos, nor, uv = (W.accessor(j, body, p["attributes"][x]).astype(float) for x in ("POSITION", "NORMAL", "TEXCOORD_0"))
            F.append(W.accessor(j, body, p["indices"]).reshape(-1, 3).astype(int) + k)
            k += len(pos)
            P.append(pos @ world[i][:3, :3].T + world[i][:3, 3])
            N.append(nor @ np.linalg.inv(world[i][:3, :3]))
            U.append(uv)
        P, N, U, F = map(np.concatenate, (P, N, U, F))
        if many:
            at = rule.get("at", {}).get(n.get("name", ""))
            P = P + (at if at else [right + .2 - P[:, 0].min(), -P[:, 1].min(), 0] if right else [0, 0, 0])
            right = max(right, P[:, 0].max())
        out.append((n.get("name", ""), P, N, U, F))
    return out


def sizes(parts, rule):
    """部品ごとの [幅, 高さ, 奥行き]。with で組にした部品は、まとめて測る。"""
    group = {}
    for name, P, *_ in parts:
        group.setdefault(rule.get("with", {}).get(name, name), []).append(P)
    out = []
    for name, ps in group.items():
        p = np.concatenate(ps)
        out.append({"name": rule.get("names", {}).get(name, name) if len(group) > 1 else "", "size": [round(float(v), 3) for v in np.ptp(p, axis=0)]})
    return out


def layers_of(act, names):
    """分けて描く部品。[main, 隠す部品と絵を差し替える面, 透明の板] の順（透ける物は最後）"""
    clear = [n for n in names if n in act.get("clear", [])]
    apart = {x for s in act.get("states", []) for x in s.get("hide", [])} | {act.get("picture", {}).get("part")}
    return ["main"] + [n for n in names if n in apart and n not in clear] + clear


def moving(j, body, parts, layers, at):
    """at は、部品を並べる置き場。部品ごとの骨（頂点は、自分の部品の骨だけについて動く）と、動きと、描く順の組。形のない置き場も骨に残す（ほかの物を付けて動かすため）。"""
    names = [n.get("name", "") for n in j["nodes"]]
    if len(set(names)) < len(names) or "" in names:
        raise ValueError("動きや状態のある素材は、部品に、重ならない名前を付けてください")
    nodes = [{k: n[k] for k in ("name", "translation", "rotation", "scale", "children") if k in n} for n in j["nodes"]]
    roots, world = j["scenes"][j.get("scene", 0)]["nodes"], {}

    def walk(i, m):
        world[i] = m @ W.trs(j["nodes"][i])
        for c in j["nodes"][i].get("children", []):
            walk(c, world[i])
    for r in roots:
        walk(r, np.eye(4))
    if any(abs(np.linalg.det(world[i][:3, :3])) < 1e-9 for i in range(len(nodes))):
        raise ValueError("置いたままの姿の拡大に 0 があります（初めに見せない物は、動きの最初のコマで 0 にしてください）")
    for i in list(roots):                                          # 離して並べる部品は、置き場の節でくるむ。動きは、もとの節のまま
        d = at.get(names[i], [0, 0, 0])
        if any(d):
            nodes.append({"name": names[i] + " の置き場", "translation": list(d), "children": [i]})
            world[len(nodes) - 1] = W.trs(nodes[-1])
            roots = [len(nodes) - 1 if r == i else r for r in roots]

            def shift(k, m=world[len(nodes) - 1]):
                world[k] = m @ world[k]
                for c in j["nodes"][k].get("children", []):
                    shift(c)
            shift(i)
    inv = np.array([np.linalg.inv(world[i]).T for i in range(len(nodes))])    # 列ごとに並べる
    joint = np.concatenate([np.full(len(p[1]), names.index(p[0])) for p in parts])
    kind = np.concatenate([np.full(len(p[4]), layers.index(p[0]) if p[0] in layers else 0) for p in parts])
    clips = [(a["name"], [(c["target"]["node"], c["target"]["path"], a["samplers"][c["sampler"]].get("interpolation", "LINEAR"), *(W.accessor(j, body, a["samplers"][c["sampler"]][x]) for x in ("input", "output"))) for c in a["channels"]]) for a in j.get("animations", [])]
    return {"nodes": nodes, "roots": roots, "inv": inv, "joint": joint, "kind": kind, "clips": clips, "layers": layers}


def glb_of(P, N, U, F, asset, mv=None):
    """部品を 1 つにまとめた、絵のない glb。著作権の表記（asset）は残す。mv（moving の答え）があれば、骨と動きも入れ、描く順の組ごとに三角形を分ける。"""
    cols = [(P.astype("<f4"), 5126, "VEC3"), (N.astype("<f4"), 5126, "VEC3"), (U.astype("<f4"), 5126, "VEC2"),
            (F.reshape(-1, 1).astype("<u2" if len(P) < 65536 else "<u4"), 5123 if len(P) < 65536 else 5125, "SCALAR")]
    body, views, acc = bytearray(), [], []
    for a, ct, ty in cols:
        body += b"\0" * (-len(body) % 4)
        views.append({"buffer": 0, "byteOffset": len(body), "byteLength": a.nbytes})
        acc.append({"bufferView": len(views) - 1, "componentType": ct, "count": len(a), "type": ty})
        body += a.tobytes()
    acc[0].update(min=[float(x) for x in cols[0][0].min(0)], max=[float(x) for x in cols[0][0].max(0)])
    body += b"\0" * (-len(body) % 4)
    j = {"asset": asset, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0}], "accessors": acc, "bufferViews": views, "buffers": [{"byteLength": len(body)}],
         "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "TEXCOORD_0": 2}, "indices": 3}]}]}
    if mv:
        def add(a, ct, ty, **more):
            views.append({"buffer": 0, "byteOffset": len(body), "byteLength": a.nbytes})
            acc.append({"bufferView": len(views) - 1, "componentType": ct, "count": len(a), "type": ty, **more})
            body.extend(a.tobytes() + b"\0" * (-a.nbytes % 4))
            return len(acc) - 1
        at = {**j["meshes"][0]["primitives"][0]["attributes"], "JOINTS_0": add(np.pad(mv["joint"][:, None], ((0, 0), (0, 3))).astype("u1"), 5121, "VEC4"),
              "WEIGHTS_0": add(np.tile(np.array([255, 0, 0, 0], "u1"), (len(P), 1)), 5121, "VEC4", normalized=True)}
        prims, first, wide = [], 0, cols[3][0].itemsize
        for k in sorted(set(mv["kind"])):                          # 三角形は組の順に並べてある（convert）
            c = int((mv["kind"] == k).sum()) * 3
            acc.append({"bufferView": 3, "byteOffset": first * wide, "componentType": cols[3][1], "count": c, "type": "SCALAR"})
            prims.append({"attributes": at, "indices": len(acc) - 1, "material": len(prims)})
            first += c
        n = len(mv["nodes"])
        j["materials"] = [{"name": mv["layers"][k]} for k in sorted(set(mv["kind"]))]
        j["meshes"] = [{"primitives": prims}]
        j["nodes"] = mv["nodes"] + [{"mesh": 0, "skin": 0}]
        j["scenes"] = [{"nodes": [*mv["roots"], n]}]
        j["skins"] = [{"joints": list(range(n)), "inverseBindMatrices": add(mv["inv"].reshape(n, 16).astype("<f4"), 5126, "MAT4")}]
        if mv["clips"]:
            j["animations"] = []
        for name, chans in mv["clips"]:
            sam = [{"input": add(t.astype("<f4"), 5126, "SCALAR", min=[float(t.min())], max=[float(t.max())]), "output": add(v.astype("<f4"), 5126, "VEC4" if path == "rotation" else "VEC3"), "interpolation": how} for _i, path, how, t, v in chans]
            j["animations"].append({"name": name, "samplers": sam, "channels": [{"sampler": i, "target": {"node": c[0], "path": c[1]}} for i, c in enumerate(chans)]})
        j["buffers"] = [{"byteLength": len(body)}]
    t = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode()
    t += b" " * (-len(t) % 4)
    return struct.pack("<4sIIII", b"glTF", 2, 28 + len(t) + len(body), len(t), 0x4E4F534A) + t + struct.pack("<II", len(body), 0x004E4942) + bytes(body)


def look(tex, P, U, F, on=None, pic=None):
    """材質の見え方。サイトの 3D（site/assets/item.js の PBR）と同じ式。片方を変えたら両方を直す。on は三角形ごとの、絵を差し替える面か、pic はその絵。"""
    e1, e2 = P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]
    d1, d2 = U[F[:, 1]] - U[F[:, 0]], U[F[:, 2]] - U[F[:, 0]]
    det = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    sg = np.where(det < 0, -1, 1)[:, None]
    T, B = (e1 * d2[:, 1:] - e2 * d1[:, 1:]) * sg, (e1 * d2[:, :1] - e2 * d1[:, :1]) * sg    # B は絵の上の向き
    unit = lambda v: v / np.linalg.norm(v, axis=1, keepdims=True).clip(1e-12)  # noqa: E731

    def shade(uv, n, v, tri):
        a = W.linear(W.sample(tex["albedo"], uv))
        ao, r, m = W.sample(tex["arm"], uv).T[:, :, None]
        if pic is not None:                                        # 絵を差し替える面
            p = on[tri][:, None]
            a, ao, r, m = np.where(p, W.linear(W.sample(pic, uv)), a), np.where(p, 1, ao), np.where(p, .6, r), np.where(p, 0, m)
        if "normal" in tex:
            q = W.sample(tex["normal"], uv) * 2 - 1
            t, b = T[tri], B[tri]
            t = unit(t - n * (t * n).sum(1, keepdims=True))
            b = unit(b - n * (b * n).sum(1, keepdims=True))
            n = unit(t * q[:, :1] + b * q[:, 1:2] + n * np.maximum(q[:, 2:], .2))
        dot = lambda p, q: np.clip((p * q).sum(1, keepdims=True), 0, 1)  # noqa: E731
        nl, nv, h = dot(n, LAMP), dot(n, v).clip(.05), (LAMP + v) / np.linalg.norm(LAMP + v)
        r2 = r.clip(.12) ** 4
        f0 = .04 * (1 - m) + a * m
        D = r2 / (dot(n, h) ** 2 * (r2 - 1) + 1) ** 2 / 4
        up = (2 * nv * n - v)[:, 1:2]
        sky = .28 + .72 * np.clip((up + .25) / 1.1, 0, 1)
        fr = f0 + (np.maximum(1 - r, f0) - f0) * (1 - nv) ** 5
        c = a * (1 - m) * (ao * (.56 + .16 * n[:, 1:2]) + .5 * nl) + np.minimum(D * f0 * nl, 1.5) + fr * sky * ao
        return c + (W.linear(W.sample(tex["emission"], uv)) if "emission" in tex else 0)
    return shade


def glazed(img, P, N, U, F, on, **view):
    """透明の板（on が真の三角形）を、描き終えた絵の上に重ねる。濃さの式は site/assets/item.js の glass と同じ。"""
    def shade(uv, n, v, tri):
        h = (LAMP + v) / np.linalg.norm(LAMP + v)
        f = .05 + .42 * (1 - (n @ v).clip(0, 1)) ** 2.5 + .5 * (n @ h).clip(0, 1) ** 160
        return np.repeat((f * on[tri]).clip(0, 1)[:, None] ** 2.2, 3, 1)
    f = np.asarray(W.render(P, N, U, F, shade, **view, shadow=False), float)
    f, a = f[:, :, :1] * f[:, :, 3:] / 255 ** 2, np.asarray(img, float)
    al = a[:, :, 3:] / 255
    out = f + al * (1 - f)
    return Image.fromarray(np.concatenate([(255 * f + a[:, :, :3] * al * (1 - f)) / out.clip(1e-6), out * 255], 2).round().astype("u1"))


def view_of(P, kind):
    """初めの向き（度）と、床に影を落とすか。平たい物は上から、壁に掛ける物は正面寄りから見る。"""
    w, h, d = np.ptp(P, axis=0)
    if kind == "wall-art" or d < .06 * max(w, h):
        return [18, 4], False
    if h < .03 * max(w, d):
        return [28, 48], False
    if h < .35 * max(w, d):
        return [32, 28], True
    return ([24, 9] if d < .35 * w else [32, 13]), True


def small(b, top):
    im = Image.open(io.BytesIO(b)).convert("RGB")
    k = top / max(im.size)
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS) if k < 1 else im


def convert(src, force=False):
    """src/web/ を作る。作ったら True。"""
    src = os.path.abspath(src)
    n, dest, mark = os.path.basename(src), os.path.join(src, "web"), web_source(src)
    old = os.path.join(dest, "web.json")
    if not force and os.path.isfile(old) and json.load(open(old, encoding="utf-8")).get("source") == mark:
        return False
    read = lambda f: open(os.path.join(src, f), "rb").read()  # noqa: E731
    meta = json.loads(read("meta.json"))
    act = action.read(src)
    with open(os.path.join(ROOT, os.path.relpath(src, ROOT).split(os.sep)[0], "style.json"), encoding="utf-8") as f:
        rule = json.load(f).get("web_parts", {})
    tmp = dest + ".tmp"
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)

    def save(im, name, **opt):
        im.save(os.path.join(tmp, name), "webp", method=6, **opt)
    if not os.path.isfile(os.path.join(src, n + ".glb")):          # 絵だけの素材
        png = [f for f in sorted(os.listdir(src)) if f.endswith(".png")]
        if len(png) != 1:
            raise ValueError(f"形のない素材は、絵を 1 枚だけにしてください: {png}")
        im = small(read(png[0]), COLOR_MAX)
        save(im, "image.webp", quality=88)
        save(small(read(png[0]), 480), "thumb.webp", quality=84)
        data = {"source": mark, "form": "image", "triangles": 0, "texture": "x".join(map(str, Image.open(os.path.join(src, png[0])).size)),
                "tone": "%02x%02x%02x" % tuple(int(v) for v in np.asarray(im).reshape(-1, 3).mean(0))}
    else:
        glb = read(n + ".glb")
        j, body = W.parse(glb)
        whole = n in rule.get("together", [])
        layers = layers_of(act, [x.get("name", "") for x in j["nodes"] if "mesh" in x])
        moves = bool(act and (j.get("animations") or len(layers) > 1))
        if moves:
            rule = {**rule, "hide": rule.get("always", [])}
        ns = [x.get("name", "") for x in j["nodes"] if "mesh" in x]
        apart = any(any(rule.get("at", {}).get(x, [])) for x in ns)   # 扉・額・鏡の組のように、離して並べる素材
        if whole or moves and not apart:                           # 札や看板のように、部品が初めから組み上がっている素材
            rule = {**rule, "at": dict.fromkeys(ns, [0, 0, 0]), "with": dict.fromkeys(ns, ns[0])}
        emb, parts = embedded_images(j, body), parts_of(j, body, rule)
        P, N, U = (np.concatenate([p[i] for p in parts]) for i in (1, 2, 3))
        k, F = 0, []
        for p in parts:
            F.append(p[4] + k)
            k += len(p[1])
        F, mv = np.concatenate(F), moving(j, body, parts, layers, rule.get("at", {})) if moves else None
        if mv:
            order = np.argsort(mv["kind"], kind="stable")
            F, mv["kind"] = F[order], mv["kind"][order]
        with open(os.path.join(tmp, "model.glb.gz"), "wb") as f:
            f.write(gzip.compress(glb_of(P, N, U, F, j["asset"], mv), 9, mtime=0))
        skins = {"": emb["albedo"]}
        for f in sorted(os.listdir(src)):
            if f.endswith("_albedo.png") and f != n + "_albedo.png":
                skins[f[:-len("_albedo.png")]] = read(f)
        for s, b in skins.items():
            save(small(b, COLOR_MAX), f"albedo{'-' + s if s else ''}.webp", quality=84)
        maps = {k: small(emb[e], DATA_MAX) for k, e in (("arm", "ao-roughness-metallic"), ("normal", "normal"), ("emission", "emission")) if e in emb}
        for k, im in maps.items():
            save(im, k + ".webp", quality=88 if k == "normal" else 82)
        view, ground = view_of(P, "wall-art" if whole else meta["kind"])
        view = act.get("view", view)
        tex = {k: np.asarray(im, float) / 255 for k, im in {"albedo": small(skins[""], COLOR_MAX), **maps}.items()}
        eye = {"yaw": view[0], "pitch": view[1], "foot": .88 if ground else None}
        if mv:                                                     # 絵を差し替える面に初めの絵を貼り、透明の板を重ねる
            pic, clear = act.get("picture"), np.isin(mv["kind"], [layers.index(x) for x in act.get("clear", [])])
            solid, on = F[~clear], (mv["kind"] == layers.index(pic["part"]))[~clear] if pic else None
            paper = np.asarray(small(open(os.path.join(ROOT, PICTURES[pic["from"]], pic["first"] + ".webp"), "rb").read(), 512), float) / 255 if pic else None
            img = W.render(P, N, U, solid, look(tex, P, U, solid, on, paper), **eye, shadow=ground)
            if clear.any():
                img = glazed(img, P, N, U, F, clear, **eye)
        else:
            img = W.render(P, N, U, F, look(tex, P, U, F), **eye, shadow=ground)
        if os.path.isfile(os.path.join(src, n + "_mihon.png")):    # 見本の絵がある素材（ほかの物と組んで見せる演出）は、それを小さな絵にする
            img = Image.open(os.path.join(src, n + "_mihon.png")).convert("RGBA").resize((480, 480), Image.LANCZOS)
        img.save(os.path.join(tmp, "thumb.webp"), "webp", quality=84, method=4)
        px = np.asarray(img).reshape(-1, 4)
        px = px[px[:, 3] > 250][:, :3]
        data = {"source": mark, "form": "pbr", "triangles": sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"]),
                "texture": "x".join(map(str, Image.open(io.BytesIO(emb["albedo"])).size)), "parts": sizes(parts, rule), "view": view, "ground": ground,
                "tone": "%02x%02x%02x" % tuple(int(v) for v in px.mean(0)), "skins": list(skins), "maps": list(maps)}
        if mv:
            data.update(moves=[c for c, _ in mv["clips"]])
    data["files"] = sorted(os.listdir(tmp))
    with open(os.path.join(tmp, "web.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(data, ensure_ascii=False, indent=1) + "\n")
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
    print(f"表示用: 作った {made} 件、そのまま {len(a.dirs) - made} 件")


if __name__ == "__main__":
    main()
