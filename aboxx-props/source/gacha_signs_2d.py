# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""札と看板の glb を読んで、背景が透明の絵（2D で使う人向け）を描く。描く道具は台紙のスキルと同じ物（Potteri-wood-toys/skills/potteri-gacha-daishi/scripts/）。
使い方: python3 aboxx-props/source/gacha_signs_2d.py <glb のあるフォルダ> <出力フォルダ> [ja,en]
出す物: gacha-sold-out[-en]_flat.png（札）、gacha-complete[-en]_still.png（最後の止め絵）、gacha-complete[-en]_<部品>.png と gacha-complete[-en]_2d.json（部品のまん中の位置）"""
import json, math, os, struct, sys
import numpy as np
from PIL import Image

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../Potteri-wood-toys/skills/potteri-gacha-daishi/scripts"))
from moderu import Bamen, Glb, Mesh, NC, hexl, io, ita, lin, shago  # noqa: E402

PX = 1400                                                     # 部品の絵の細かさ（1 m あたりの画素）


class Yomu:
    """glb を部品ごとに読む（親子つき）。陰は色に混ぜる"""
    def __init__(s, path, albedo=None):
        b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; g = object.__new__(Glb); g.j = json.loads(b[20:20 + n]); g.b = b[28 + n:]
        def im(i): v = g.j["bufferViews"][g.j["images"][i]["bufferView"]]; return Image.open(io.BytesIO(g.b[v["byteOffset"]:v["byteOffset"] + v["byteLength"]])).convert("RGB")
        a = np.asarray(Image.open(albedo).convert("RGB") if albedo else im(0), float) / 255; r = np.asarray(im(1).resize(a.shape[1::-1], Image.BILINEAR), float) / 255
        al = lin(a) * (.45 + .55 * r[..., :1]); al = np.where(al <= .0031308, al * 12.92, 1.055 * al ** (1 / 2.4) - .055); s.tex = Image.fromarray((al * 255 + .5).clip(0, 255).astype("u1"))
        N = g.j["nodes"]; oya = {c: i for i, q in enumerate(N) for c in q.get("children", [])}; s.nodes, mat = {}, {}
        for i, nd in enumerate(N):
            pr = g.j["meshes"][nd["mesh"]]["primitives"][0]; A = pr["attributes"]; F = g.acc(pr["indices"]).astype(int).reshape(-1, 3); uv = g.acc(A["TEXCOORD_0"])[F]
            c = (uv.reshape(-1, 2) * r.shape[0]).astype(int).clip(0, r.shape[0] - 1); ro = round(float(np.median(r[c[:, 1], c[:, 0], 1])), 2)
            s.nodes[nd["name"]] = (Mesh(g.acc(A["POSITION"])[F], g.acc(A["NORMAL"])[F], uv, mat.setdefault(ro, dict(tex=s.tex, rough=ro, spec=.045))), np.array(nd["translation"]), N[oya[i]]["name"] if i in oya else None)

    def pos(s, n): _, t, p = s.nodes[n]; return t + (s.pos(p) if p else 0)


def toru(ms, W, H, w, cy=0, spp=48):
    """横幅 w（m）を画面の幅にして、正面から撮る。背景は透明"""
    b = Bamen(); b.env = [hexl("ffffff") * 1.0, hexl("fbfaf8") * .85, hexl("d6c8c8") * .5]; b.sun((-.5, .9, 1.1), "fff6ea", 2.1, 9)
    b.add(Mesh(np.array([[[-1.9, 1.0, 2.2], [-1.1, 1.0, 2.6], [-1.1, 2.0, 2.4]], [[-1.9, 1.0, 2.2], [-1.1, 2.0, 2.4], [-1.9, 2.0, 2.0]]]), np.tile([0, 0, -1.], (2, 3, 1)), None, dict(col="ffffff", emi="ffffff", pw=5, flag=2)))
    for m in ms: b.add(m, 1)
    c, al, _, _ = b.draw(W, H, dict(pos=(0, cy, 6), look=(0, cy, 0), fov=math.degrees(2 * math.atan(w * H / W / 2 / 6))), spp)
    a = np.dstack([np.asarray(ita(shago(c, al, 1., 1.1))), (al * 255 + .5).astype("u1")]); a[a[..., 3] == 0] = 0; return Image.fromarray(a)


def main(src, out, langs):
    os.makedirs(out, exist_ok=True); save = lambda im, n: im.save(f"{out}/{n}.png", optimize=True)
    for l in langs:
        e = "" if l == "ja" else "-" + l
        f = Yomu(f"{src}/gacha-sold-out.glb", f"{src}/gacha-sold-out{e}_albedo.png" if e else None); save(toru([m.move(t) for m, t, _ in f.nodes.values()], 1024, 1024, .55, .030, 70), f"gacha-sold-out{e}_flat")
        n = f"gacha-complete{e}"; g = Yomu(f"{src}/{n}.glb"); save(toru([m.move(g.pos(k)) for k, (m, _, _) in g.nodes.items()], 1536, 1536, 1.06, .049, 80), n + "_still"); J = dict(px_per_m=PX, parts=[])
        for k in g.nodes:
            if k.startswith(("Letter", "Confetti")): continue
            ms = [g.nodes[k][0]] + ([g.nodes["Letter" + k[4:]][0]] if k.startswith("Ball") else []); r = np.abs(np.concatenate([m.p.reshape(-1, 3) for m in ms])).max(0)[:2] + .012
            W, H = [int(math.ceil(v * PX)) * 2 for v in r]; save(toru([m.move((0, 0, 0)) for m in ms], W, H, W / PX), f"{n}_{k.lower()}"); c = g.pos(k); J["parts"].append(dict(name=k.lower(), x=round(c[0] * PX, 1), y=round(-c[1] * PX, 1), w=W, h=H))
        with open(f"{out}/{n}_2d.json", "w") as fh: fh.write(json.dumps(J, indent=1) + "\n")


if __name__ == "__main__": main(sys.argv[1], sys.argv[2], (sys.argv[3] if len(sys.argv) > 3 else "ja,en").split(","))
