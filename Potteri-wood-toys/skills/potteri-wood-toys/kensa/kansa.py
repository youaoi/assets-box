#!/usr/bin/env python3
# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""監査の道具（numpy と Pillow だけ。Blender は要らない）。基準は references/kansa.md。設計データから作るときは scripts/tsukuru.py が自動で呼ぶ。
使い方: python kensa/kansa.py <段階> <おもちゃのファイルがあるフォルダ> <id>… [--toys <Potteri-wood-toys/toys>] [--out <絵の置き場>]
  段階  katachi … 形だけ。1 体 数秒
        tsujo   … 通常版の仕上げ。1 体 2〜3 分（全部の動きを測る。何体でも並べて動く）
        sakka   … 作家性。絵のほかが変わっていないことも確かめる
  --toys を付けると、入っている体の中で、シルエットのいちばん近い体を出す（katachi だけ）
画面に出るのは、合格しなかった項目だけ。「見る」は不合格ではなく、絵で確かめる合図。「直す」があれば終了コード 1。
開く絵は 1 段階に 1 枚: ichiran_<段階>.png（渡した体の全部が、3〜6 こまずつ並ぶ）。「見る」の体だけ、その場所の拡大 <id>_<段階>_mado.png も出る。
<id>_<段階>_kansa.json に数値の全部を残す。--zenbu で、合格した項目も出し、動きの全部を並べた絵 <id>_zenbu.png も作る（困ったときだけ）。"""
import argparse
import concurrent.futures as cf
import glob
import hashlib
import io
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, "..", "scripts"), os.path.join(HERE, "..", "examples")]
import style_sheet as S  # noqa: E402
import web as W  # noqa: E402

CLIPS = "joy frustrated sorrow fun surprise idea shy root whew nod breath sway look bow wave stand".split()
SHOW = "bow wave joy frustrated sorrow fun surprise idea shy root whew nod look".split()
TRI = 1400
VIEWS = {"katachi": [("正面", 0, 8), ("斜め", 38, 8), ("横", 90, 8)], "tsujo": [("正面", 0, 8), ("斜め", 38, 8), ("横", 90, 8), ("後ろ", 180, 8)], "sakka": [("正面", 0, 8), ("斜め", 38, 8), ("横", 90, 8), ("後ろ", 180, 8), ("下", 0, -60)]}
SWAP = [("あお・きいろ", "5b7da6", "eaaa42"), ("しろ・きいろ", "f4f1e8", "f2c230")]
SHIRO, KIIRO = W.rgb("f4f1e8"), W.rgb("f2c230")


class Body:
    """1 本の GLB。動きの途中の頂点と、部品（つながった面のかたまり）が分かる。"""

    def __init__(s, path):
        s.raw = open(path, "rb").read()
        s.j, s.b = W.parse(s.raw)
        s.P0, s.N0, s.U, s.F = W.posed(s.raw, None)
        g = np.unique(np.round(s.P0 * 1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
        lab = np.arange(g.max() + 1)
        gf = g[s.F]
        while True:
            m, q = lab[gf].min(1), lab.copy()
            for k in range(3):
                np.minimum.at(q, gf[:, k], m)
            q = q[q]
            if (q == lab).all():
                break
            lab = q
        s.vc = np.unique(lab[g], return_inverse=True)[1].ravel()          # 頂点 → 部品
        s.fc = s.vc[s.F[:, 0]]
        s.nc = s.vc.max() + 1
        s.eyes = [k for k in range(s.nc) if len(np.unique(g[s.vc == k])) in (33, 25) and (s.fc == k).sum() in (48, 36)]     # 目は裏のない円盤
        s.skin = s.j["skins"][0] if s.j.get("skins") else None
        s.clips = {}
        if s.skin:
            A = lambda i: W.accessor(s.j, s.b, i)  # noqa: E731
            s.ib = A(s.skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
            pr = s.j["meshes"][next(n for n in s.j["nodes"] if "skin" in n)["mesh"]]["primitives"]
            s.J, s.w = (np.concatenate([A(p["attributes"][k]) for p in pr]) for k in ("JOINTS_0", "WEIGHTS_0"))
            s.J = s.J.astype(int)
            s.V, s.VN = (np.concatenate([A(p["attributes"][k]) for p in pr]).astype(float) for k in ("POSITION", "NORMAL"))
            for a in s.j.get("animations", []):
                s.clips[a["name"]] = [(c["target"]["node"], c["target"]["path"], A(a["samplers"][c["sampler"]]["input"])[:, 0], A(a["samplers"][c["sampler"]]["output"])) for c in a["channels"]]
        s.kids = [n.get("children", []) for n in s.j["nodes"]]

    def length(s, name):
        return max(c[2][-1] for c in s.clips[name])

    def pose(s, name=None, t=0.):
        if not s.skin or name not in s.clips:
            return s.P0, s.N0
        nodes = [dict(n) for n in s.j["nodes"]]
        for i, path, ts, v in s.clips[name]:
            k = int(np.clip(np.searchsorted(ts, t, "right") - 1, 0, max(len(ts) - 2, 0)))
            if len(ts) == 1:
                x = v[0]
            else:
                f = np.clip((t - ts[k]) / (ts[k + 1] - ts[k]), 0, 1)
                b = v[k + 1] * (-1 if path == "rotation" and v[k] @ v[k + 1] < 0 else 1)
                x = v[k] * (1 - f) + b * f
            nodes[i][path] = x / np.linalg.norm(x) if path == "rotation" else x
        world = {}

        def walk(i, m):
            world[i] = m @ W.trs(nodes[i])
            for c in s.kids[i]:
                walk(c, world[i])
        for r in s.j["scenes"][s.j.get("scene", 0)]["nodes"]:
            walk(r, np.eye(4))
        M = np.einsum("vk,vkab->vab", s.w, (np.stack([world[q] for q in s.skin["joints"]]) @ s.ib)[s.J])
        return np.einsum("vab,vb->va", M[:, :3, :3], s.V) + M[:, :3, 3], np.einsum("vab,vb->va", M[:, :3, :3], s.VN)

    def image(s):
        v = s.j["bufferViews"][s.j["images"][0]["bufferView"]]
        o = v.get("byteOffset", 0)
        return np.asarray(Image.open(io.BytesIO(s.b[o:o + v["byteLength"]])).convert("RGB"), float) / 255


def basis(yaw, pitch):
    a, b = np.radians(yaw), np.radians(pitch)
    r, f = np.array([np.cos(a), 0, -np.sin(a)]), np.array([np.sin(a) * np.cos(b), np.sin(b), np.cos(a) * np.cos(b)])
    return r, np.cross(f, r), f


def seen(P, F, axes, res, c, size):
    """画素ごとに、いちばん手前の面の番号（なければ -1）と重心座標。"""
    r, u, f = axes
    Q = P - c
    X, Y, Z = (Q @ r / size + .5) * res, (.5 - Q @ u / size) * res, Q @ f
    zb, k, bc = np.full((res, res), -1e9), np.full((res, res), -1), np.zeros((res, res, 3))
    for q, t in enumerate(F):
        x, y = X[t], Y[t]
        d = (x[1] - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (y[1] - y[0])
        x0, x1, y0, y1 = max(int(x.min()), 0), min(int(x.max()) + 1, res), max(int(y.min()), 0), min(int(y.max()) + 1, res)
        if abs(d) < 1e-9 or x0 >= x1 or y0 >= y1:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        w1 = ((gx - x[0]) * (y[2] - y[0]) - (x[2] - x[0]) * (gy - y[0])) / d
        w2 = ((x[1] - x[0]) * (gy - y[0]) - (gx - x[0]) * (y[1] - y[0])) / d
        w = np.stack([1 - w1 - w2, w1, w2], -1)
        z = w @ Z[t]
        hit = (w.min(-1) >= -1e-7) & (z > zb[y0:y1, x0:x1])
        zb[y0:y1, x0:x1][hit], k[y0:y1, x0:x1][hit], bc[y0:y1, x0:x1][hit] = z[hit], q, w[hit]
    return k, bc


def normals(P, F):
    n = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    return n / np.linalg.norm(n, axis=1, keepdims=True).clip(1e-15)


def frame_of(P):
    return (P.min(0) + P.max(0)) / 2, np.linalg.norm(np.ptp(P, 0)) * 1.02


def holes(b, P, dirs, res=240):
    """面の裏が見えている画素。目のふちは、目の円盤の裏なので数えない。(画素, 横角度, 上角度, 部品)"""
    c, s = frame_of(P)
    n, worst = normals(P, b.F), (0,)
    for y, e in dirs:
        ax = basis(y, e)
        k, _ = seen(P, b.F, ax, res, c, s)
        m = k >= 0
        bad = np.zeros_like(m)
        bad[m] = (n[k[m]] @ ax[2] < -.02) & ~np.isin(b.fc[k[m]], b.eyes)
        if bad.sum() > worst[0]:
            worst = (int(bad.sum()), y, e, int(np.bincount(b.fc[k[bad]]).argmax()))
    return worst


def eyes_seen(b, P):
    """目ごとに、目の正面から見て、近くの部品に隠れずに見える割合。"""
    out = []
    fn = np.cross(P[b.F[:, 1]] - P[b.F[:, 0]], P[b.F[:, 2]] - P[b.F[:, 0]])
    for e in b.eyes:
        f = fn[b.fc == e].sum(0)
        f /= np.linalg.norm(f)
        r = np.cross([0, 1, 0], f)
        r /= np.linalg.norm(r).clip(1e-9)
        c = P[b.vc == e].mean(0)
        near = np.linalg.norm(P[b.F].mean(1) - c, axis=1) < .12
        size = np.ptp(P[b.vc == e], 0).max() * 1.4
        F, fc = b.F[near], b.fc[near]
        k, _ = seen(P, F, (r, np.cross(f, r), f), 40, c, size)
        a, _ = seen(P, F[fc == e], (r, np.cross(f, r), f), 40, c, size)
        out.append(round(float((k >= 0)[fc[np.maximum(k, 0)] == e].sum() / max(1, (a >= 0).sum())), 2))
    return out


def gaps(b, P, sets):
    """まとまりごとに、残りの体からのいちばん近い距離（中に入っていれば負）。"""
    from kage_naoshi import signed
    out = []
    for a in sets:
        inn, oth = a[b.vc], ~a[b.vc]
        fi, fo = a[b.fc], ~a[b.fc]
        lo, hi = P[inn].min(0) - .15, P[inn].max(0) + .15
        near = oth & ((P > lo) & (P < hi)).all(1)
        lo2, hi2 = P[oth].min(0) - .15, P[oth].max(0) + .15
        mine = inn & ((P > lo2) & (P < hi2)).all(1)
        Fo = b.F[fo][((P[b.F[fo]].min(1) < hi) & (P[b.F[fo]].max(1) > lo)).all(1)]
        d = [signed(P[p], P[f]).min() for p, f in ((mine, Fo), (near, b.F[fi])) if p.any() and len(f)]
        out.append(min(d) if d else 9.)
    return out


def anchors(b, sets):
    """まとまりごとに、立ち姿でいちばん深く入っている点と、入っている先の部品の面"""
    from kage_naoshi import signed
    P, out = b.pose("stand")[0], []
    for a in sets:
        best = (0,)
        for side in (a, ~a):
            v = np.where(side[b.vc])[0]
            for q in np.where(~side)[0]:
                if q in b.eyes:
                    continue
                T = P[b.F[b.fc == q]]
                near = v[((P[v] > T.min((0, 1))) & (P[v] < T.max((0, 1)))).all(1)]
                if len(near):
                    d = signed(P[near], T)
                    k = np.argsort(d)[:4]
                    if d[k[0]] < best[0]:
                        best = (d[k[0]], near[k], b.F[b.fc == q])
        out.append(best)
    return out


def limbs(b):
    """骨から先のまとまり（腕、脚、頭、尾）。部品ごとに、いちばん重い骨で決める。"""
    jt = b.skin["joints"]
    up = {c: i for i, k in enumerate(b.kids) for c in k}
    dom = [np.bincount(b.J[b.vc == k].ravel(), weights=b.w[b.vc == k].ravel(), minlength=len(jt)).argmax() for k in range(b.nc)]

    def line(q):
        n, o = jt[q], set()
        while True:
            o.add(n)
            if n not in up:
                return o
            n = up[n]
    ln, out = [line(q) for q in dom], {}
    for q in set(dom):
        a = np.array([jt[q] in x for x in ln])
        if a.any() and not a.all():
            out.setdefault(a.tobytes(), (b.j["nodes"][jt[q]]["name"], a))
    return list(out.values())


def clash(b):
    """動きの中での、部品どうしのずれ。(胴に付けた部品が浮く量, 部品, 動き, 秒), (頭がほかの部品へ新しくめり込む深さ, 頭の部品, 相手, 動き, 秒), (胴に付けた部品がゆがむ量 ÷ その厚み, 部品, 動き, 秒)
    浮く量: 立ち姿で胴に埋まっていた点が、どれだけ外へ出るか。腕・足・頭・尾の付け根は、曲がるのがふつうなので見ない。
    めり込み: 立ち姿で触れていない部品だけを見る。胴・腕・目は見ない。
    ゆがみ: 胴の曲がりを板や箱がまともに受けると、薄くつぶれて、のせた物が沈む。"""
    from kage_naoshi import signed
    P, jt, parts = b.pose("stand")[0], b.skin["joints"], [k for k in range(b.nc) if k not in b.eyes]
    name = {k: b.j["nodes"][jt[np.bincount(b.J[b.vc == k].ravel(), weights=b.w[b.vc == k].ravel(), minlength=len(jt)).argmax()]]["name"] for k in parts}
    V, F = {k: np.where(b.vc == k)[0] for k in parts}, {k: b.F[b.fc == k] for k in parts}
    body = [k for k in parts if name[k] in ("Hips", "Spine", "Chest", "UpperChest")]
    head = [k for k in parts if name[k] in ("Head", "Neck")]
    size = {k: np.prod(np.ptp(P[V[k]], 0)) for k in parts}
    trunk = max(body, key=size.get) if body else None
    hold = {}
    for i in body:
        for j in body:
            if i != j and size[i] <= size[j]:
                d = signed(P[V[i]], P[F[j]])
                if (d < 0).sum() >= 3:
                    hold.setdefault(i, []).append((V[i][d < 0], F[j]))
    deep = lambda Q, i, j: (lambda v: -signed(Q[v], Q[F[j]]).min() if len(v) else 0)(V[i][((Q[V[i]] > Q[F[j]].min((0, 1))) & (Q[V[i]] < Q[F[j]].max((0, 1)))).all(1)])  # noqa: E731
    near = lambda Q, i, j: max(deep(Q, i, j), deep(Q, j, i), 0)  # noqa: E731
    pairs = [(h, o) for h in head for o in body if o != trunk and near(P, h, o) == 0 and size[o] < size[h]]
    add = [k for k in body if k != trunk]
    thick = {k: max(float(np.ptp(P[V[k]], 0).min()), .01) for k in add}

    def warp(A, B):
        """部品を曲げずに動かしたときの形から、いちばん離れた点の距離"""
        a, c = A - A.mean(0), B - B.mean(0)
        u, _, w = np.linalg.svd(a.T @ c)
        return float(np.linalg.norm(c - a @ (u @ np.diag([1, 1, np.sign(np.linalg.det(u @ w))]) @ w), axis=1).max())
    loose, dig, yugami = (0.,), (0.,), (0.,)
    for n in b.clips:
        if n == "stand":
            continue
        for t in np.arange(.1, b.length(n), .1):
            Q = b.pose(n, t)[0]
            for i, e in hold.items():
                loose = max(loose, (round(min(float(signed(Q[v], Q[f]).max()) for v, f in e), 3), i, n, round(float(t), 1)))
            for h, o in pairs:
                dig = max(dig, (round(float(near(Q, h, o)), 3), h, o, n, round(float(t), 1)))
            for k in add:
                g = round(warp(P[V[k]], Q[V[k]]) / thick[k], 2)
                if g > yugami[0]:
                    yugami = (g, k, n, round(float(t), 1))
    return loose, dig, yugami


def overlap(b, S_):
    """絵の上で、2 つの面が同じ画素を使っている数。"""
    own, n = np.zeros((S_ + 2, S_ + 2), bool), 0
    for t in b.F:
        X, Y = b.U[t].T * S_
        d = (Y[1] - Y[2]) * (X[0] - X[2]) + (X[2] - X[1]) * (Y[0] - Y[2])
        x0, x1, y0, y1 = int(X.min()), int(X.max()) + 1, int(Y.min()), int(Y.max()) + 1
        if abs(d) < 1e-9:
            continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + .5, np.arange(y0, y1) + .5)
        p = ((Y[1] - Y[2]) * (gx - X[2]) + (X[2] - X[1]) * (gy - Y[2])) / d
        q = ((Y[2] - Y[0]) * (gx - X[2]) + (X[0] - X[2]) * (gy - Y[2])) / d
        m = (p > .03) & (q > .03) & (1 - p - q > .03)
        w = own[y0:y1, x0:x1]
        n += int((m & w).sum())
        w |= m
    return n


def texel_faces(b, S_):
    from kage_naoshi import cover
    return cover(b.U, b.F, S_)[0]


def files(d, i, v):
    rd = lambda e: np.asarray(Image.open(f"{d}/{i}{v}_{e}.png").convert("RGB"), float) / 255  # noqa: E731
    return rd("base"), rd("zone"), json.load(open(f"{d}/{i}{v}_iro.json", encoding="utf-8"))


def fly(b, k, base, zone, iro):
    """しろ・きいろに替えたとき、木目が消える面の割合（%。3D の面積。[メイン しろ, きいろ, サブ しろ, きいろ]）。塗る所が体の 1 % より小さいと None"""
    m = k >= 0
    area = np.linalg.norm(np.cross(b.P0[b.F[:, 1]] - b.P0[b.F[:, 0]], b.P0[b.F[:, 2]] - b.P0[b.F[:, 0]]), axis=1)
    w = np.zeros(k.shape)
    w[m] = (area / np.maximum(np.bincount(k[m], minlength=len(b.F)), 1))[k[m]]
    out = []
    for c in (0, 1):
        z = m & (zone[..., c] > .5)
        t, x = w[z].sum(), base[z] * iro["scale"]
        ok = t > .01 * w.sum()
        out += [round(100 * float((w[z] * ((x * SHIRO).min(1) >= .998)).sum() / t), 1), round(100 * float((w[z] * ((x * KIIRO)[:, 0] > 1.15)).sum() / t), 1)] if ok else [None, None]
    return out


def dark(b, base, zone, P, dirs, med, res=300):
    """部品のふつうの明るさの 3 割より暗く焼けた画素が、見えている数。"""
    c, s = (P.min(0) + P.max(0)) / 2, np.linalg.norm(np.ptp(P, 0)) * .95
    best, H = (0,), base.shape[0]
    for y, e in dirs:
        k, bc = seen(P, b.F, basis(y, e), res, c, s)
        m = k >= 0
        uv = np.clip((np.einsum("nk,nkj->nj", bc[m], b.U[b.F[k[m]]]) * H).astype(int), 0, H - 1)
        L, fc = base[uv[:, 1], uv[:, 0]] @ [.299, .587, .114], b.fc[k[m]]
        n = int(((zone[uv[:, 1], uv[:, 0]].max(1) > .5) & (L < .3 * med[fc])).sum())
        if n > best[0]:
            best = (n, y, e)
    return best


def usual(b, k, base, zone):
    L, m = base @ [.299, .587, .114], (k >= 0) & (zone.max(2) > .5)
    p = np.where(m, b.fc[np.maximum(k, 0)], -1)
    return np.array([np.percentile(L[p == q], 60) if (p == q).sum() > 50 else 0 for q in range(b.nc)])


def outline(P, F, yaw, res=96):
    lo, hi = P.min(0), P.max(0)
    k, _ = seen(P, F, basis(yaw, 0), res, (lo + hi) / 2, max(hi - lo) * 1.02)
    return k >= 0


def alike(b, i, toys):
    """入っている体と、正面・横のシルエットの重なり（0〜1）を比べ、近い順に 3 体。左右の向きは問わない。"""
    me = [outline(b.P0, b.F, y) for y in (0, 90)]
    cache, out = os.path.join(os.environ.get("TMPDIR", "/tmp"), "potteri_outline.npz"), []
    old = dict(np.load(cache)) if os.path.exists(cache) else {}
    n0 = len(old)
    for p in sorted(glob.glob(f"{toys}/*/*/meta.json")):
        n = os.path.basename(os.path.dirname(p))
        if n == i:
            continue
        g = f"{os.path.dirname(p)}/{n}.glb"
        key = f"{n}_{os.path.getsize(g)}"
        if key not in old:
            P, _, _, F = W.posed(open(g, "rb").read(), None)
            old[key] = np.stack([outline(P, F, y) for y in (0, 90)])
        iou = lambda a, q: max((a & r).sum() / (a | r).sum() for r in (q, q[:, ::-1]))  # noqa: E731
        out.append((round(float(np.mean([iou(a, q) for a, q in zip(me, old[key])])), 3), n))
    if len(old) > n0:
        np.savez_compressed(cache, **old)
    return sorted(out, reverse=True)[:3]


def picture(b, tex, P, N, yaw, pitch, size=220, back=False):
    """1 こま。面の裏は紫で描く。"""
    fn, eye = normals(P, b.F), np.isin(b.fc, b.eyes)

    def shade(uv, n, fwd, t):
        c = W.linear(W.sample(tex, uv)) * (.72 + .42 * np.clip(n @ W.LIGHT, 0, None))[:, None]
        c[(fn[t] @ fwd < -.02) & ~eye[t]] = (.8, 0, .8)
        return c
    im = Image.new("RGB", (size, size), S.BG)
    t = W.render(P, N, b.U, b.F, shade, size=size, yaw=yaw, pitch=pitch, shadow=False, foot=None)
    im.paste(t, (0, 0), t)
    return im


def board(rows, path, size=220):
    w = max(len(r) for r in rows)
    im = Image.new("RGB", (w * size, len(rows) * (size + 22)), S.BG)
    dr = ImageDraw.Draw(im)
    f = S.font(14)
    for y, r in enumerate(rows):
        for x, (cap, c) in enumerate(r):
            im.paste(c.resize((size, size)), (x * size, y * (size + 22) + 22))
            dr.text((x * size + 6, y * (size + 22) + 4), cap, S.INK, f)
    im.save(path)


def peak(b, name):
    """その動きで、立ち姿からいちばん離れる瞬間。"""
    P = b.pose("stand")[0]
    ts = np.arange(0, b.length(name) + 1e-6, 1 / 15)
    return float(ts[int(np.argmax([np.linalg.norm(b.pose(name, t)[0] - P, axis=1).mean() for t in ts]))])


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def audit(step, root, i, toys, out, everything):
    d, res, num, windows = S.find(root, i), [], {}, []

    def put(name, value, verdict, why="", at=None):
        """at=(横角度, 上角度[, 動き, 秒]) は、「見る」になったときに拡大して描く向き"""
        res.append((name, value, verdict, why))
        if verdict != "合格" and at:
            windows.append((name, *at))
    v = "_sakka" if step == "sakka" else ""
    b = Body(f"{d}/{i}{v}.glb")
    P, N = b.pose("stand")
    tri = len(b.F)
    ring = [(y, e) for e in (-35, 8, 35, 64) for y in range(0, 360, 45)] + [(0, 88)]
    tex = b.image()
    if step != "sakka":
        put("三角形", tri, "合格" if tri <= TRI else "直す", f"上限 {TRI}")
        s = np.ptp(b.P0, 0)
        put("大きさ（幅×高さ×奥行き）", "×".join(f"{x:.2f}" for x in s), "合格" if .8 <= max(s) <= 1.6 else "見る", "いちばん長い辺を 1.0 前後に")
        put("奥行き÷幅", round(float(s[2] / s[0]), 2), "合格" if s[2] / s[0] >= .55 else "見る", "薄く見えないか、一覧の横の絵で確かめる")
        h = holes(b, P, ring)
        put("面の裏が見える画素", h[0], "合格" if h[0] <= 25 else "見る" if h[0] <= 100 else "直す", f"横{h[1]}° 上{h[2]}° 部品{h[3]}" if h[0] else "", h[1:3])
        lone = [k for k, x in zip(range(b.nc), gaps(b, b.P0, [np.arange(b.nc) == k for k in range(b.nc)])) if x > .004]
        put("どこにも付いていない部品", len(lone), "直す" if lone else "合格", f"部品 {lone}" if lone else "", (38, 8))
        ev = eyes_seen(b, P)
        put("目が見える割合（立ち姿）", ev or "目なし", "合格" if not ev or min(ev) >= .9 else "見る" if min(ev) >= .5 else "直す", "", (0, 8))
        if toys and step == "katachi":
            near = alike(b, i, toys)
            num["似ている体"] = near
            put("シルエットの近い体", "、".join(f"{n} {x:.2f}" for x, n in near), "合格" if near[0][0] < .9 else "見る", "色を消しても見分けがつくか、その体の web/thumb.webp と並べて見る")
    row = [(f"{i} {n}" if n == "正面" else n, picture(b, tex, P, N, y, e)) for n, y, e in VIEWS[step]]
    if step != "katachi":
        base, zone, iro = files(d, i, v)
        gap = np.abs(W.paint(base, zone, iro) - tex).max(2)
        k = texel_faces(b, base.shape[0])
        bad = round(100 * float((gap[k >= 0] > .03).mean()), 2)
        put("色替え用の絵と GLB の絵のずれ", f"{bad}%", "合格" if bad < .5 else "見る" if bad < 5 else "直す", "元の色で作り直した絵と、差が 3 % を超える画素")
        fl = fly(b, k, base, zone, iro)
        hot = [x for x in fl[:2] if x is not None and x > 17] or [x for x in fl[2:] if x is not None and x > 37]
        put("明るい色で木目が消える面", "・".join("ー" if x is None else f"{x}%" for x in fl), "見る" if hot else "合格", "メイン しろ・きいろ、サブ しろ・きいろ。一覧の色替えのこまで、木目が残るか")
        g = S.grain(d, i, v)
        put("木目の濃さ", f"{g:.1f}%" if g else "測れない", "合格" if g and g <= 12 else "見る", "12 を超えたら、柄か木目かを絵で確かめる")
    if step == "tsujo":
        from kage_naoshi import signed
        put("骨と動き", f"骨 {len(b.skin['joints']) if b.skin else 0}・動き {len(b.clips)}", "合格" if set(b.clips) == set(CLIPS) else "直す", "" if set(b.clips) == set(CLIPS) else f"違い {sorted(set(b.clips) ^ set(CLIPS))}")
        n = overlap(b, 1024)
        put("絵の重なり", f"{n}画素", "合格" if n == 0 else "見る", "同じ画素を 2 つの面が使う。細い線やしみが出ていないか", (38, 8))
        flip = int(((b.N0[b.F].mean(1) * normals(b.P0, b.F)).sum(1) < 0).sum())
        put("向きが裏返った面", flip, "合格" if flip == 0 else "見る", "星形のしわや黒い切れ目になっていないか", (38, 8))
        sets = limbs(b)
        ends = [n for n in b.clips if n != "stand" and max(np.abs(b.pose(n, t)[0] - P).max() for t in (0, b.length(n))) > .01]
        put("動きの始まりと終わり", "立ち姿と同じ" if not ends else "、".join(ends), "直す" if ends else "合格")
        hold = anchors(b, [a for _, a in sets])
        away, eye, hole, low = [(-9,)] * len(sets), {}, (0,), (0,)
        lift = 0
        med = usual(b, k, base, zone)
        for n in b.clips:
            if n == "stand":
                continue
            L = b.length(n)
            for q, t in enumerate(np.arange(0, L + 1e-6, .1)):
                Q = b.pose(n, t)[0]
                lift = min(lift, Q[:, 1].min() - P[:, 1].min())
                loose = [x for x, h in enumerate(hold) if len(h) < 3 or signed(Q[h[1]], Q[h[2]]).min() > 0]
                for x, g in zip(loose, gaps(b, Q, [sets[x][1] for x in loose])):
                    if g > away[x][0]:
                        away[x] = (round(float(g), 3), sets[x][0], n, round(float(t), 1))
                for x, e in enumerate(eyes_seen(b, Q)):
                    if e < eye.get(x, (2,))[0]:
                        eye[x] = (e, n, round(float(t), 1))
            for f in (.25, .5, .75):
                Q = b.pose(n, L * f)[0]
                h = holes(b, Q, [(0, 8), (90, 8), (180, 8), (270, 8), (45, 40), (225, 40)])
                hole = max(hole, (*h, n, round(L * f, 1)))
                low = max(low, (*dark(b, base, zone, Q, [(y, e) for e in (10, 50) for y in (0, 60, 120, 180, 240, 300) if e < 50 or y % 120 == 60], med), n, round(L * f, 2)))
        w = max(max(away), (0,)) if away else (0,)
        num["離れ"] = sorted(away, reverse=True)[:5]
        put("動いたときに体から離れる量", w[0], "合格" if w[0] <= .023 else "見る", " ".join(map(str, w[1:])), (30, 10, w[2], w[3]) if len(w) > 1 else None)
        lo, dg, yu = clash(b)
        put("胴に付けた部品が、動くと浮く量", lo[0], "合格" if lo[0] <= .036 else "見る" if lo[0] <= .1 else "直す", " ".join(map(str, lo[1:])), (30, 10, *lo[2:]) if len(lo) > 1 else None)
        put("動くと、頭がほかの部品へめり込む深さ", dg[0], "合格" if dg[0] <= .056 else "見る" if dg[0] <= .15 else "直す", " ".join(map(str, dg[1:])), (30, 10, *dg[3:]) if len(dg) > 1 else None)
        put("動くと、胴に付けた部品がゆがむ量（÷厚み）", yu[0], "合格" if yu[0] <= .5 else "見る" if yu[0] <= 1 else "直す", " ".join(map(str, yu[1:])), (30, 10, *yu[2:]) if len(yu) > 1 else None)
        num["浮き・めり込み・ゆがみ"] = [lo, dg, yu]
        e = min(eye.values()) if eye else (1,)
        put("動いている間に目が見える割合", e[0] if eye else "目なし", "合格" if e[0] >= .9 else "見る", " ".join(map(str, e[1:])), (0, 8, *e[1:]))
        put("動いたとき、面の裏が見える画素", hole[0], "合格" if hole[0] <= 25 else "見る" if hole[0] <= 100 else "直す", " ".join(map(str, hole[1:])), hole[1:3] + hole[4:])
        put("床より下に出る量", round(float(-lift), 3), "合格" if lift > -.01 else "見る")
        st = dark(b, base, zone, P, [(y, e) for e in (10, 50) for y in range(0, 360, 60)], med)
        put("濃く焼けた影（立ち姿）", st[0], "合格" if st[0] < 50 else "見る", " ".join(map(str, st[1:])), st[1:])
        put("濃く焼けた影（動き）", low[0], "合格" if low[0] < 750 else "見る", " ".join(map(str, low[1:])) + " 縁のかたい黒い帯なら直す", low[1:])
        num["濃い影の場所"] = low
    if step == "sakka":
        a = Body(f"{d}/{i}.glb")
        same = all(np.array_equal(x, y) for x, y in ((a.P0, b.P0), (a.U, b.U), (a.F, b.F), (a.N0, b.N0))) and (not a.skin or np.array_equal(a.w, b.w) and np.array_equal(a.J, b.J)) \
            and a.clips.keys() == b.clips.keys() and all(len(x) == len(y) and all(p[:2] == q[:2] and np.array_equal(p[2], q[2]) and np.array_equal(p[3], q[3]) for p, q in zip(x, y)) for x, y in ((a.clips[n], b.clips[n]) for n in a.clips))
        put("形・UV・骨・動きが通常版と同じ", "同じ" if same else "違う", "合格" if same else "直す", "" if same else "形の段階へ戻す")
        p = f"{root}/{i}_tsujo_kansa.json"
        p = p if os.path.exists(p) else f"{out}/{i}_tsujo_kansa.json"
        if os.path.exists(p):
            old = json.load(open(p, encoding="utf-8")).get("ファイル", {})
            moved = [f for f, h in old.items() if sha(f"{d}/{f}") != h]
            put("通常版のファイルが、前の検査のときのまま", "そのまま" if not moved else "、".join(moved), "合格" if not moved else "直す", "" if not moved else "変わったので、tsujo をもう一度")
        else:
            put("通常版のファイルが、前の検査のときのまま", "前の検査の記録がない", "見る", "先に tsujo を通す")
        zb, zn = files(d, i, "")[1], zone
        m, wood = k >= 0, lambda z: (z[..., 2] > .5)  # noqa: E731
        up = 100 * float((wood(zn) & m).sum() - (wood(zb) & m).sum()) / m.sum()
        put("白木が増えた広さ", f"{up:+.1f}%", "合格" if 0 < up <= 25 else "見る", "絵の面積。主役の色が変わって見えないか")
        a.tex = a.image()
        diff = np.abs(a.tex - tex).max(2) > .08
        ey = m & np.isin(b.fc[np.maximum(k, 0)], b.eyes)
        put("目の絵が変わっていない", "同じ" if not (diff & ey).any() else f"{int((diff & ey).sum())}画素", "合格" if not (diff & ey).any() else "直す", "", (0, 8))
        for n, m_, s_ in SWAP if step == "tsujo" else SWAP[:1]:
            row.append((n, picture(b, W.paint(base, zone, {**iro, "main": m_, "sub": s_}), P, N, 38, 8)))
    if step == "sakka":
        row[1:1] = [("通常版", picture(a, a.tex, P, N, 38, 8))]
    if step == "tsujo":
        for n, y, e in (("bow", 30, 10), ("surprise", 205, 18)):
            t = peak(b, n)
            row.append(({"bow": "お辞儀", "surprise": "驚く・後ろ"}[n], picture(b, tex, *b.pose(n, t), y, e)))
    row += [(w[0][:12], picture(b, tex, *(b.pose(*w[3:5]) if len(w) > 3 else (P, N)), w[1], w[2])) for w in windows[:2]]      # 怪しい所
    if windows and everything:
        board([[(w[0][:14], picture(b, tex, *(b.pose(*w[3:5]) if len(w) > 3 else (P, N)), w[1], w[2], 340)) for w in windows[x:x + 3]] for x in range(0, len(windows), 3)], f"{out}/{i}_{step}_mado.png", 340)
    if everything and step != "katachi":
        cells = [(f"{y}°/{e}°", picture(b, tex, P, N, y, e)) for y, e in ((0, 8), (38, 8), (90, 8), (180, 8), (270, 8), (38, 50), (0, 88), (0, -60))]
        for n in SHOW:
            t = peak(b, n)
            cells += [(f"{n} {t:.1f} 前", picture(b, tex, *b.pose(n, t), 30, 10)), (f"{n} 後ろ", picture(b, tex, *b.pose(n, t), 200, 20))]
        board([cells[x:x + 8] for x in range(0, len(cells), 8)], f"{out}/{i}_zenbu.png")
    num["項目"] = {n: [str(x), z] for n, x, z, _ in res}
    num["ファイル"] = {f: sha(f"{d}/{f}") for f in sorted(os.listdir(d)) if f in [i + e for e in (".glb", "_base.png", "_zone.png", "_iro.json")]}
    json.dump(num, open(f"{out}/{i}_{step}_kansa.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    return res, row


def koma(row, d, out, step, size=200):
    """1 体ぶんの横長の絵を残す。分けて作っても、あとで全員を 1 枚に並べられる"""
    os.makedirs(f"{out}/koma", exist_ok=True)
    row = [(cap.replace(d["id"], "").strip(), c) for cap, c in row]
    board([row[:6 if step == "tsujo" else 7]], f"{out}/koma/{d['id']}_{step}.png", size)
    with open(f"{out}/koma/{d['id']}.txt", "w", encoding="utf-8") as f:
        f.write(d.get("title", d["id"]))


def zenin(ids, out, step):
    """残した絵を、名前を付けて 1 枚に並べる（6 体より多ければ 2 列）"""
    P = [(n, f"{out}/koma/{i}") for n, i in enumerate(ids, 1) if os.path.exists(f"{out}/koma/{i}_{step}.png")]
    ims = [Image.open(f"{p}_{step}.png") for _, p in P]
    if not ims:
        return 0
    cols, w, h = 2 if len(ims) > 6 else 1, max(x.width for x in ims) + 16, ims[0].height + 34
    im = Image.new("RGB", (w * cols, -(-len(ims) // cols) * h), S.BG)
    dr = ImageDraw.Draw(im)
    for q, ((n, p), x) in enumerate(zip(P, ims)):
        at = (q % cols * w, q // cols * h)
        dr.text((at[0] + 10, at[1] + 4), f"{n}. " + open(p + ".txt", encoding="utf-8").read(), S.INK, S.font(22))
        im.paste(x, (at[0], at[1] + 32))
        dr.line((at[0], at[1] + h - 1, at[0] + w, at[1] + h - 1), (205, 196, 185), 2)
    im.save(f"{out}/ichiran_{step}.png")
    return len(ims)


def hitotsu(x):
    """tsukuru.py から呼ぶ形"""
    return x and audit(*x, False)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["katachi", "tsujo", "sakka"])
    ap.add_argument("root")
    ap.add_argument("ids", nargs="+")
    ap.add_argument("--toys")
    ap.add_argument("--out", help="省くと、おもちゃのフォルダ")
    ap.add_argument("--zenbu", action="store_true")
    ap.add_argument("--jobs", type=int, default=os.cpu_count())
    a = ap.parse_args()
    out = a.out or a.root
    os.makedirs(out, exist_ok=True)
    ng, table, ex = False, [], cf.ProcessPoolExecutor(min(a.jobs, len(a.ids)))
    for i, job in [(i, ex.submit(audit, a.step, a.root, i, a.toys, out, a.zenbu)) for i in a.ids]:
        res, row = job.result()
        table.append(row)
        bad = [r for r in res if a.zenbu or r[2] != "合格"]
        print(f"{i}: 合格 {sum(r[2] == '合格' for r in res)}/{len(res)}")
        for n, x, z, why in bad:
            print(f"  {z}  {n}: {x}" + (f"  … {why}" if why and z != "合格" else ""))
        sys.stdout.flush()
        ng |= any(r[2] == "直す" for r in res)
    if a.step == "katachi" and len(table) > 4:                # 3 こまずつなので、2 体を横に並べる
        table = [sum(table[x:x + 2], []) for x in range(0, len(table), 2)]
    board(table, f"{out}/ichiran_{a.step}.png", 170)
    print(f"開く絵は 1 枚: {out}/ichiran_{a.step}.png" + ("" if not ng else "（先に「直す」を直す）"))
    sys.exit(ng)


if __name__ == "__main__":
    main()
