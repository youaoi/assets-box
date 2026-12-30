# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""売り切れの札（gacha-sold-out）と、コンプリートの看板（gacha-complete・英語版 gacha-complete-en）を作る。Blender は使わない。
面の束・陰・書き出しは gacha.py（ガチャの台）と同じ物を使う。使い方の説明は aboxx-props/GACHA_SIGNS.md
使い方: GACHA_FONTS=<フォントのフォルダ> python3 aboxx-props/source/gacha_signs.py <出力フォルダ>
要る物: numpy・Pillow・fonttools・brotli・shapely・mapbox_earcut と、陰の計算に C コンパイラ cc。
フォント（どちらも SIL Open Font License 1.1。このリポジトリには置かない）: npm の @fontsource/dela-gothic-one の dela-gothic-one-japanese-400-normal.woff2 と、
  @fontsource/noto-sans-jp の noto-sans-jp-latin-900-normal.woff2。札の字は、線を自分で描いた手書き（フォントは使わない）
単位 m。上が +Y、正面が +Z"""
import json, math, os, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import gacha as G
from gacha import Chart, obi, ita, han, maru, kaku, fuchi, rot, tri, hexc, yaku, nuru, png, awase, sogi, nrm

IRO = dict(aka="f0483e", ki="ffbf1c", ao="2a94e0", mido="2fb98a", pin="f576a6", mura="7a62d6", dai="ff8f2e")
FD = os.environ.get("GACHA_FONTS", os.path.expanduser("~/gacha-fonts"))
DELA, NOTO = FD + "/dela-gothic-one-japanese-400-normal.woff2", FD + "/noto-sans-jp-latin-900-normal.woff2"
# ことば: 玉の (色, x, y) を読む順に。en は「COMP / LETE!」の 9 玉。全体の幅と、星・テープの名前はそろえる
KOTOBA = dict(
    ja=dict(ji="コンプリート！", R=.1235, seg=(48, 36, 14), k=1.50, tama=[("aka", -.241, .126), ("ki", 0, .138), ("ao", .241, .126), ("mido", -.3650, -.090), ("pin", -.1217, -.078), ("mura", .1217, -.078), ("dai", .3650, -.090)], teepu=-.165),
    en=dict(ji="COMPLETE!", R=.1005, seg=(40, 24, 10), k=1.78, tama=[("aka", -.2955, .118), ("ki", -.0985, .130), ("ao", .0985, .130), ("mido", .2955, .118), ("pin", -.3900, -.060), ("mura", -.1950, -.052), ("dai", 0, -.046), ("ao", .1950, -.052), ("aka", .3900, -.060)], teepu=-.115))
pal = {"white": hexc("f9f7f1"), "ji": hexc("fffdf8"), "ura": hexc("d9d3c6")}
for k, c in IRO.items(): pal.update({k: hexc(c), k + "_u": hexc(c) * .80, k + "_k": hexc(c) * .36})
G.ROUGH.update({"white": .26, "ji": .20, "ura": .5, **{k: .16 for k in IRO}, **{k + "_u": .2 for k in IRO}, **{k + "_k": .35 for k in IRO}})


def futa(P, ana, z, zone):
    """平らなふた（穴つき）。三角形に割るのは mapbox_earcut"""
    import mapbox_earcut as ec
    V = np.concatenate([P] + ana); F = ec.triangulate_float64(V, np.cumsum([len(P)] + [len(a) for a in ana]).astype(np.uint32)).reshape(-1, 3).astype(int)
    a = V[F]; x = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); F[x < 0] = F[x < 0][:, ::-1]
    return sogi(Chart(np.column_stack([V, np.full(len(V), z)]), np.tile([0, 0, 1.], (len(V), 1)), V, F, zone))


# 貼り方のちがい（同じ札が並んでも印刷に見えないように）: 札の傾き、左のテープの横ずれと傾き、右のテープの横ずれと傾き（度・m）。台の番号 % 6 で選ぶ
HARIKATA = [(5.5, 0, 4, 0, -9), (-3.5, .020, -7, -.012, 5), (2.5, -.022, 10, .018, 2), (-5.5, .008, 3, -.022, -12), (4.0, .024, -5, .010, 8), (-1.5, -.018, -11, -.022, -4)]


# ---- 字の輪郭 ----
_f = {}


def rin(c, path, n):
    """1文字の輪郭（高さ1の枠、まん中が原点）"""
    from fontTools.ttLib import TTFont
    from fontTools.pens.recordingPen import DecomposingRecordingPen
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    import shapely.affinity as af
    if path not in _f: t=TTFont(path); _f[path]=(t,t.getGlyphSet(),t.getBestCmap(),t['head'].unitsPerEm)
    t,gs,cm,u=_f[path]; p=DecomposingRecordingPen(gs); gs[cm[ord(c)]].draw(p); R=[]; cur=[]
    for op,a in p.value:
        if op=='moveTo': cur=[a[0]]
        elif op=='lineTo': cur.append(a[0])
        elif op in('qCurveTo',):
            q=list(a); s=cur[-1]
            for i in range(len(q)-1):
                e=q[i+1] if i==len(q)-2 else ((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                for k in range(1,n+1): z=k/n; cur.append(tuple((1-z)**2*s[j]+2*z*(1-z)*q[i][j]+z*z*e[j] for j in (0,1)))
                s=e
        elif op=='curveTo':
            s=cur[-1]
            for k in range(1,n+1): z=k/n; cur.append(tuple((1-z)**3*s[j]+3*z*(1-z)**2*a[0][j]+3*z*z*(1-z)*a[1][j]+z**3*a[2][j] for j in (0,1)))
        elif op in('closePath','endPath'): R.append(np.array(cur)/u); cur=[]
    P=[Polygon(r).buffer(0) for r in R if len(r)>2]; ar=lambda r:.5*np.sum(r[:,0]*np.roll(r[:,1],-1)-np.roll(r[:,0],-1)*r[:,1]); s0=np.sign(ar(max(R,key=lambda r:abs(ar(r)))))
    o=unary_union([q for q,r in zip(P,R) if np.sign(ar(r))==s0]).difference(unary_union([q for q,r in zip(P,R) if np.sign(ar(r))!=s0]) if any(np.sign(ar(r))!=s0 for r in R) else Polygon())
    b=o.bounds; return af.translate(o,-(b[0]+b[2])/2,-(b[1]+b[3])/2),b


# ---- 輪郭 → 面の束 ----
def wa(c):
    """閉じた輪郭（外は左回り、穴は右回り）→ gacha.py の輪郭の形（点・外向き・半径）"""
    a, b = nrm(c - np.roll(c, 1, 0)), nrm(np.roll(c, -1, 0) - c)
    n0, n1 = np.stack([a[:, 1], -a[:, 0]], 1), np.stack([b[:, 1], -b[:, 0]], 1)
    n = nrm(n0 + n1); m = n / np.maximum((n * n0).sum(1), .6)[:, None]
    return np.column_stack([c - m, m, np.ones(len(c))])


def katanuki(g, z0, z1, zone, r=0., n=2, tol=.0010, cap=True):
    """形 g（shapely）を z0 → z1 に押し出し、手前の角を r で丸める"""
    o = []
    for p in ([g] if g.geom_type == "Polygon" else list(g.geoms)):
        p = p.simplify(tol); rs = [np.array(p.exterior.coords)[:-1]] + [np.array(q.coords)[:-1] for q in p.interiors]
        rs = [c if (np.sum(c[:, 0] * np.roll(c[:, 1], -1) - np.roll(c[:, 0], -1) * c[:, 1]) > 0) == (i == 0) else c[::-1] for i, c in enumerate(rs)]
        L = [wa(c) for c in rs]; pr = [(0, z0)] + (fuchi(0, z1, r, n) if r else [(0, z1)])
        for q in L: o += obi(q, pr, zone, n1=(0, 1) if r else None)
        w = [q[:, :2] + q[:, 2:4] * (1 + pr[-1][0]) for q in L]; o.append(futa(w[0], w[1:], z1, zone))
    return o


def tama_(iro, R, seg):
    """玉（カプセル）。合わせ目の白いふちが正面を向く。原点=まん中"""
    X = rot(90, "x")
    o = obi(maru(R, seg[0]), [(0, -.014), (0, .010), (-.012, .019)], "white", crease=80)
    f = han(R * .955, iro, seg[1], 3); b = han(R * .94, iro + "_u", seg[2], 2)
    return o + [f.move(R=X), b.move(R=rot(-90, "x"))]


def ji_(c, iro, i, R, k):
    import shapely.affinity as af
    g, _ = rin(c, DELA if ord(c) > 255 else NOTO, 3 if ord(c) > 255 else 2); s = R * k; e = s * .020; kn = ord(c) < 256
    g = af.scale(g, s, s, origin=(0, 0)).buffer(-e, quad_segs=2).buffer(2 * e, quad_segs=2).buffer(-e + s * (.022 if kn else .012), quad_segs=2)
    if c == "コ":                                             # 書体の角の小さな段をなくし、3 本の棒で組み直す
        from shapely.geometry import box
        from shapely.ops import unary_union
        x0, y0, x1, y1 = g.bounds; h = (y1 - y0) * .265; g = unary_union([box(x0, y1 - h, x1, y1), box(x0, y0, x1, y0 + h), box(x1 - h * 1.12, y0, x1, y1)])
    if c == "プ":                                             # 半濁点の輪は細くて消えるので、大きめの丸にする
        from shapely.geometry import Polygon, Point
        ana = [Polygon(h) for p in ([g] if g.geom_type == "Polygon" else g.geoms) for h in p.interiors]; m = max(ana, key=lambda a: a.centroid.x + a.centroid.y).centroid
        g = Polygon(max(([g] if g.geom_type == "Polygon" else g.geoms), key=lambda a: a.area).exterior).difference(Point(m).buffer(R * .40)).union(Point(m).buffer(R * .245, quad_segs=4))
    q = R * .105; g = g.buffer(-q, quad_segs=2).buffer(q, quad_segs=2)      # 外の角の丸みを、面取りより大きくする（面が裏返らない）
    g = af.rotate(g, (-1) ** i * 3.5, origin=(0, 0)); z = R * .86
    return katanuki(g.buffer(R * .093, quad_segs=2), z, z + .015, iro + "_k", tol=.0018 if kn else .0016) + katanuki(g, z + .012, z + .040, "ji", R * .089, 2, .0013 if kn else .0011)


def hoshi(r, iro):
    from shapely.geometry import Polygon
    a = np.arange(10) * np.pi / 5 + np.pi / 2; q = np.where(np.arange(10) % 2 == 0, r, r * .52)
    g = Polygon(np.c_[q * np.cos(a), q * np.sin(a)]).buffer(-r * .16).buffer(r * .25, quad_segs=2).buffer(-r * .08, quad_segs=2)
    return katanuki(g.buffer(r * .17, quad_segs=2), -.014, .004, "white", .005 if r > .06 else 0, 1, .0014) + katanuki(g, .002, .030, iro, r * .13, 2 if r > .06 else 1, .0010)


def ura(c):
    """薄い物の裏の面"""
    d = Chart(c.p, -c.n, c.q, c.f[:, ::-1], c.zone, c.wt); return [c, d]


def teepu(L, iro, ph, r=.021, maki=1.9, w=.017, n=20):
    """くるくるの紙テープ。原点=上の端"""
    t = np.linspace(0, 1, n + 1); a = t * maki * 2 * np.pi + ph; q = r * (1 - .2 * t); C = np.column_stack([q * np.cos(a) + .022 * np.sin(t * 4 + ph), -L * t, q * np.sin(a)]); C -= C[0]
    N = np.column_stack([np.cos(a), 0 * a, np.sin(a)]); P = np.concatenate([C + [0, w / 2, 0], C - [0, w / 2, 0]]); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(C, axis=0), axis=1))]); k = n + 1
    f = [q for j in range(n) for q in ((j, j + k, j + k + 1), (j, j + k + 1, j + 1))]
    F = np.array(f); g = np.cross(P[F[0][1]] - P[F[0][0]], P[F[0][2]] - P[F[0][0]]); F = F[:, ::-1] if g @ N[0] < 0 else F
    return ura(Chart(P, np.tile(N, (2, 1)), np.column_stack([np.tile(s, 2), np.repeat([w, 0], k)]), F, iro, .35))


def kami_(iro, w=.022, h=.034):
    """紙吹雪 1 枚（少し反る）。原点=まん中"""
    y = np.array([-.5, 0, .5]) * h; z = np.array([.006, 0, .006]); P = np.array([(s * w / 2, y[i], z[i]) for i in range(3) for s in (-1, 1)]); n = nrm(np.array([(0, .6 * -np.sign(v), 1) for v in y for _ in (0, 1)], float))
    return ura(Chart(P, n, P[:, :2], [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4)], iro, .5))


def kanban(lang):
    """部品 = (名前, 面の束, 置く位置, 親)"""
    o, K = [], KOTOBA[lang]
    for i, (c, x, y) in enumerate(K["tama"]):
        o += [("Ball%d" % (i + 1), tama_(c, K["R"], K["seg"]), (x, y, 0), None), ("Letter%d" % (i + 1), ji_(K["ji"][i], c, i, K["R"], K["k"]), (0, 0, 0), "Ball%d" % (i + 1))]
    o += [("Star1", hoshi(.078, "ki"), (0, .338, -.010), None), ("Star2", hoshi(.050, "pin"), (-.170, .306, -.016), None), ("Star3", hoshi(.050, "ao"), (.170, .306, -.016), None)]
    for i, (x, L, c, p) in enumerate(((-.405, .205, "ki", 0), (-.265, .150, "mido", 2.), (.275, .165, "mura", 1.), (.405, .220, "aka", 2.4))): o.append(("Streamer%d" % (i + 1), teepu(L, c, p), (x, K["teepu"], -.035), None))
    for i, (c, x, y) in enumerate((("aka", -.44, .19), ("ki", -.33, .29), ("ao", -.08, .47), ("mido", .10, .45), ("pin", .34, .28), ("mura", .45, .17), ("dai", -.40, .33))): o.append(("Confetti%d" % (i + 1), [q.move(R=rot(i * 47 % 90 - 45, "z") @ rot(i * 61 % 80 - 40, "x") @ rot(i * 37 % 70 - 35, "y")) for q in kami_(c)], (x, y, 0), None))
    return o


# ---- 看板の動き ----
def shisu(x, y, z):
    """度の回転（Z → Y → X の順に掛けた姿）→ 四元数"""
    a, b, c = (math.radians(v) / 2 for v in (x, y, z)); q = lambda p, r: (p[3] * r[0] + p[0] * r[3] + p[1] * r[2] - p[2] * r[1], p[3] * r[1] - p[0] * r[2] + p[1] * r[3] + p[2] * r[0], p[3] * r[2] + p[0] * r[1] - p[1] * r[0] + p[2] * r[3], p[3] * r[3] - p[0] * r[0] - p[1] * r[1] - p[2] * r[2])
    return q(q((0, 0, math.sin(c), math.cos(c)), (0, math.sin(b), 0, math.cos(b))), (math.sin(a), 0, 0, math.cos(a)))


def mabiku(t, v, tol):
    """直線でつないでも tol より外れない所まで、コマを間引く"""
    keep, st = {0, len(t) - 1}, [(0, len(t) - 1)]
    while st:
        a, b = st.pop()
        if b - a < 2: continue
        s = ((t[a + 1:b] - t[a]) / (t[b] - t[a]))[:, None]; e = np.abs(v[a + 1:b] - v[a] * (1 - s) - v[b] * s).max(1); i = int(e.argmax())
        if e[i] > tol: i += a + 1; keep.add(i); st += [(a, i), (i, b)]
    return sorted(keep)


def iwai(P):
    """celebrate = お祝いの動き（3.6 秒）。玉が読む順に落ちて、つぶれてはね、「！」が着くと、星・紙テープ・紙吹雪が出る。終わりは、置いたままの姿と同じ。
    P = 部品 [(名前, 面の束, 位置, 親)]。戻り = 動き [dict(名前, 部品ごとの軌道)]。時刻の表は aboxx-props/GACHA_SIGNS.md"""
    FALL, LAST, OWARI, HZ = .26, 1.25, 3.6, 120; pos = {n: np.array(t, float) for n, _, t, _ in P}; B = [n for n in pos if n[:4] == "Ball"]; N = len(B)
    hit = [.61 + .52 * i / (N - 2) for i in range(N - 1)] + [LAST]; clip = lambda x: min(max(x, 0.), 1.); yawa = lambda u: clip(u) ** 2 * (3 - 2 * clip(u))
    X, Y = np.array([pos[n][0] for n in B]), np.array([pos[n][1] for n in B]); ue = Y > 0; dy = Y[ue].max() - Y[~ue].min() + .012
    shizu = lambda t: 1 - yawa((t - 2.4) / 1.0)                    # 終わりへ向けて、ゆれを消す

    def tama(i, t):
        d = t - hit[i]
        if d < -FALL: return None
        y, sx, sy, r = 0, 1, 1, 0
        if d < 0: u = (d + FALL) / FALL; y, sx, sy, r = .85 * (1 - u * u), .97, 1.05, (-1) ** i * 22 * (1 - u)
        else:
            if d < .12: s = math.sin(d / .12 * math.pi); sx, sy, y = 1 + .13 * s, 1 - .17 * s, -.017 * s
            elif d < .36: s = (d - .12) / .24; y = .16 * s * (1 - s); sx, sy = 1 - .03 * math.sin(s * math.pi), 1 + .04 * math.sin(s * math.pi)
            elif d < .46: s = math.sin((d - .36) / .10 * math.pi); sx, sy = 1 + .04 * s, 1 - .05 * s
            r = (-1) ** (i + 1) * 7 * math.exp(-d * 7) * math.sin(d * 18) * shizu(t)
            for k in range(N):                                     # となりに玉が着くと、少し沈む
                e = t - hit[k]
                if k != i and 0 < e < .25 and abs(X[k] - X[i]) < .30: y -= .007 * math.sin(e / .25 * math.pi) * (1 - e / .25)
            e = (t - LAST - .13 - .028 * i) / .30                  # そろったあと、読む順に 1 回はねる
            if 0 < e < 1: y += .208 * e * (1 - e)
        h = min(max(y, 0), dy); z = 0 if ue[i] else math.sqrt(h * (2 * dy - h))      # 下の段の玉は、上の段の玉の手前を通る（すり抜けない）
        return (0, y, z), (0, 0, r), (sx, sy, sx if d >= 0 else 1)
    back = lambda u, s=2.2: 1 + (clip(u) - 1) ** 2 * ((s + 1) * (clip(u) - 1) + s)

    def hoshi_(i, t):
        e = t - LAST - (.14, .05, .05)[i]
        return None if e <= 0 else ((0, 0, 0), (0, 0, (1 - clip(e / .4)) * (-80, -60, 60)[i] + 3 * math.sin(t * 2.5 + (4, 0, 2)[i]) * shizu(t) * yawa(e / .4)), (max(.02, back(e / .26)),) * 3)

    def teepu_(i, t):
        e = t - LAST - .06 - .04 * i; v = 1 - (1 - clip(e / .38)) ** 3
        return None if e <= 0 else ((0, 0, 0), (0, 0, 1.6 * math.sin(t * 2.6 + i) * shizu(t)), (.5 + .5 * v, max(.02, v), .5 + .5 * v))

    def kami__(i, t):
        """左右の下からふき出して上がり、ひらひら落ちて、置いた所で止まる"""
        p = pos["Confetti%d" % (i + 1)]; e = t - LAST - .02 - .013 * (i * 3 % 7)
        if e <= 0: return None
        m = 1.55 + .09 * (i * 4 % 7); u = clip(e / m); a = np.array([math.copysign(.24, p[0]) * (1 + .1 * i), -.02, .19]); top = p + (p[0] * .10, .06 + .018 * (i * 5 % 7), .17)
        k = .27; f = 1 - (1 - clip(u / k)) ** 2.4; g = yawa((u - k) / (1 - k)); q = a + (top - a) * f + (p - top) * g; w = (1 - u) * clip(u / k)
        q[0] += .035 * math.sin(e * 6 + i) * w; mawaru = 360 * (1 - u) ** 1.6 * (2 + i % 2)
        return tuple(q - p), (mawaru * (-1) ** i, mawaru * .6, mawaru * .35 * (-1) ** (i // 2)), (clip(e / .05) * (1.35 - .35 * yawa(u)),) * 3
    T = np.arange(round(OWARI * HZ) + 1) / HZ; tr = []
    for n in pos:
        fn = {"Ball": tama, "Star": hoshi_, "Stre": teepu_, "Conf": kami__}.get(n[:4])
        if not fn: continue
        q = [fn(int(n[-1]) - 1, t) for t in T]; q[-1] = ((0, 0, 0), (0, 0, 0), (1, 1, 1)); at = next(i for i, v in enumerate(q) if v)
        go = [v or (q[at][0], q[at][1], (0, 0, 0)) for v in q]     # 出てくるまでは、大きさ 0 で隠す
        mv = pos[n] + np.array([v[0] for v in go]); ro = np.array([shisu(*v[1]) for v in go]); sc = np.array([v[2] for v in go], float)
        for k, v, tol in (("translation", mv, .0004), ("rotation", G.tsunagu(list(ro)), .006 if n[:4] == "Conf" else .0015), ("scale", sc, .0025)):
            if np.ptp(v, axis=0).max() < 1e-6: continue
            i = mabiku(T, v, tol)
            if k == "scale" and at: i = sorted(set(i) | {at - 1, at})
            tr.append((n, k, T[i], v[i]))
    return [dict(name="celebrate", tracks=tr)]


# ---- 書き出し ----
def kakidasu(path, name, parts, imgs, anims=()):
    """gacha.py の書き出しに、親子と動きを足す。parts=[(名前, 形, 位置, 親)]"""
    G.kaku_glb(path, name, [(n, m, t) for n, m, t, _ in parts], {}, imgs)
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); nm = [q["name"] for q in j["nodes"]]
    for i, (a, _, _, p) in enumerate(parts):
        if p: j["nodes"][nm.index(p)].setdefault("children", []).append(i); j["scenes"][0]["nodes"].remove(i)
    j["asset"]["generator"] = "aboxx-props/source/gacha_signs.py"
    B = bytearray(b[28 + n:]); an = []

    def num(a, ty):
        a = np.asarray(a, "<f4"); j["bufferViews"].append({"buffer": 0, "byteOffset": len(B), "byteLength": a.nbytes}); B.extend(a.tobytes())
        j["accessors"].append({"bufferView": len(j["bufferViews"]) - 1, "componentType": 5126, "count": len(a), "type": ty, **({"min": [float(a.min())], "max": [float(a.max())]} if ty == "SCALAR" else {})}); return len(j["accessors"]) - 1
    for a in anims:
        sm = [{"input": num(t, "SCALAR"), "output": num(v, "VEC4" if k == "rotation" else "VEC3"), "interpolation": "LINEAR"} for _, k, t, v in a["tracks"]]
        an.append({"name": a["name"], "samplers": sm, "channels": [{"sampler": i, "target": {"node": nm.index(q[0]), "path": q[1]}} for i, q in enumerate(a["tracks"])]})
    if an: j["animations"] = an; j["buffers"][0]["byteLength"] = len(B)
    s = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4); r = struct.pack("<I4s", len(B), b"BIN\0") + bytes(B)
    open(path, "wb").write(struct.pack("<4sII", b"glTF", 2, 20 + len(s) + len(r)) + struct.pack("<I4s", len(s), b"JSON") + s + r)


def yaku_kanban(out, lang, px=512):
    name = "gacha-complete" + ("" if lang == "ja" else "-" + lang); P = kanban(lang); ch, km, oc = [], [], []; pos = {n: np.array(t, float) for n, _, t, _ in P}
    for i, (n, cs, t, p) in enumerate(P):
        k = n[-1]; me = tri(cs)
        if n[:4] in ("Ball", "Lett"): me = np.concatenate([tri(q[1]) for q in P if q[0] in ("Ball" + k, "Letter" + k)])      # 玉と字は、いっしょに動くので互いの陰を焼く
        ch += cs; km += [i] * len(cs); oc.append(me if n[:4] not in ("Stre", "Conf") else np.full((1, 9), 9.) + np.arange(9) % 4)          # 薄い紙は、裏の面で陰にならないように
    zi, names, ao, uv, k = yaku(ch, km, oc, px, .10)
    rough = np.array([G.ROUGH.get(n, .4) for n in names] + [.5])[zi]; arm = np.dstack([.30 + .70 * ao, rough, 0 * ao]); alb = nuru(zi, names, pal)
    im = {"albedo": png(alb), "ao-roughness-metallic": png((arm * 255 + .5).astype("u1"))}; q, i = [], 0
    for n, cs, t, p in P: q.append((n, awase(cs, uv[i:i + len(cs)]), t, p)); i += len(cs)
    kakidasu(f"{out}/{name}.glb", name, q, im, iwai(P))
    T = {n: len(m["f"]) for n, m, _, _ in q}; print(name, "三角形", sum(T.values()), T, "1mあたり%.0fpx" % k, "%.0fKB" % (os.path.getsize(f"{out}/{name}.glb") / 1024))


# ---- 札。紙と、太いペンの手書き ----
KURO = (24, 24, 28)
KAKU={'売':([[(14,15),(86,12)],[(50,-2),(50,33)],[(25,34),(76,31)],[(12,46),(8,64)],[(12,47),(91,44)],[(91,44),(84,62)],[(38,56),(35,80),(8,101)],[(61,55),(60,84),(66,96),(90,95),(96,78)]],100),
 'り':([[(12,12),(8,40),(14,66),(32,50)],[(70,2),(78,40),(70,76),(36,106)]],84),
 '切':([[(-6,46),(42,32)],[(16,4),(16,68)],[(16,68),(24,82),(44,68)],[(50,19),(102,15)],[(102,15),(100,64),(90,99),(72,88)],[(74,20),(70,58),(40,104)]],98),
 'れ':([[(26,0),(26,104)],[(-4,30),(34,25)],[(34,25),(-6,84)],[(-6,84),(34,42),(64,22),(76,36),(70,76),(78,98),(108,78)]],100)}
EIJI = {"S": ([[(92, 16), (62, 0), (22, 6), (8, 27), (42, 46), (80, 58), (90, 80), (60, 101), (20, 97), (0, 80)]], 92), "O": ([[(54, 0), (16, 14), (0, 52), (16, 90), (52, 101), (88, 84), (99, 46), (84, 12), (46, -3)]], 100),
        "L": ([[(8, 0), (5, 97)], [(5, 97), (92, 91)]], 90), "D": ([[(12, 3), (9, 99)], [(-6, 4), (48, 3), (92, 30), (88, 70), (46, 98), (-6, 100)]], 92), "U": ([[(4, 0), (3, 56), (20, 94), (50, 101), (80, 86), (93, 50), (94, -2)]], 96), "T": ([[(-6, 8), (108, 0)], [(52, 4), (48, 103)]], 100)}
FW, FH = .475, .3325      # 紙の大きさ
def kami(w,h,seed=0,c=(252,251,246)):
    g=np.random.default_rng(seed); a=np.ones((h,w,3))*np.array(c); n=np.asarray(Image.fromarray((g.random((h//6,w//6))*255).astype('u1')).resize((w,h),Image.BICUBIC),float)/255-.5; return Image.fromarray(np.clip(a+n[...,None]*4,0,255).astype('u1'))


def sen(P,n=60):
    P=np.array(P,float)
    if len(P)==2: t=np.linspace(0,1,n)[:,None]; return P[0]*(1-t)+P[1]*t
    Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        t=np.linspace(0,1,n)[:,None]; a,b,c,d=Q[i-1:i+3]; o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.vstack(o)


def tsutsumu(d,P):
    c=P[np.lexsort((P[:,1],P[:,0]))].tolist()
    def h(c):
        o=[]
        for p in c:
            while len(o)>1 and (o[-1][0]-o[-2][0])*(p[1]-o[-2][1])-(o[-1][1]-o[-2][1])*(p[0]-o[-2][0])<=0: o.pop()
            o.append(p)
        return o[:-1]
    d.polygon([tuple(p) for p in h(c)+h(c[::-1])],fill=255)


def tegaki(im,moji,col,futo,seed=3):
    """moji=[(字,x,y,横,縦,傾き)…]。太いペン。線ごとに少し濃さと太さが変わる"""
    g=np.random.default_rng(seed); W,H=im.size; acc=np.zeros((H,W),'f4')
    for c,x,y,w,h,ro in moji:
        S,bw=KAKU[c]; r=math.radians(ro)
        for s in S:
            p=sen(s); p=p+np.cumsum(g.normal(0,.10,p.shape),0); u=(p[:,0]/bw-.5)*w; v=(p[:,1]/100-.5)*h; X=x+w/2+u*math.cos(r)-v*math.sin(r); Y=y+h/2+u*math.sin(r)+v*math.cos(r)
            L=Image.new('L',(W,H),0); d=ImageDraw.Draw(L); n=len(X); k=futo*g.uniform(.94,1.06); th=math.radians(-24+g.uniform(-4,4)); ca,sa=math.cos(th),math.sin(th); nb=np.array([(-.5,-.30),(-.38,-.36),(.38,-.36),(.5,-.30),(.5,.30),(.38,.36),(-.38,.36),(-.5,.30)])
            for i in range(n-1):
                t=i/(n-1); q=k*(1-.07*math.sin(t*3.1)); N=nb*q; N=np.stack([N[:,0]*ca-N[:,1]*sa,N[:,0]*sa+N[:,1]*ca],-1); a=N+[X[i],Y[i]]; b=N+[X[i+1],Y[i+1]]; from_=np.vstack([a,b]); tsutsumu(d,from_)
            m=np.asarray(L.filter(ImageFilter.GaussianBlur(1.2)),'f4')/255; acc=1-(1-acc)*(1-m*.90)
    a=np.asarray(im,'f4'); acc=np.clip(acc*1.06,0,1)[...,None]; return Image.fromarray((a*(1-acc)+np.array(col,'f4')*acc).clip(0,255).astype('u1'))


def men(X, Y, Z, u0, v0, u1, v1):
    ny, nx = X.shape; P = np.stack([X, Y, Z], -1); du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = nrm(np.cross(du, -dv)); U, V = np.meshgrid(np.linspace(u0, u1, nx), np.linspace(v0, v1, ny))
    f = [t for j in range(ny - 1) for i in range(nx - 1) for a in [j * nx + i] for t in ((a, a + nx, a + nx + 1), (a, a + nx + 1, a + 1))]
    return dict(p=P.reshape(-1, 3), n=N.reshape(-1, 3), uv=np.stack([U, V], -1).reshape(-1, 2), f=np.array(f))


def fuda(out, px=1024):
    W, H = 1500, 1050; pw, ph = px, int(px * .7); KAKU.update(EIJI)
    MOJI = dict(ja=[("売", 75, 120, 390, 790, -2), ("り", 555, 140, 190, 770, 2), ("切", 830, 150, 310, 745, -2), ("れ", 1225, 330, 195, 540, 3)],      # 最後の字が入りきらず、せまくなる
                en=[("S", 90, 165, 265, 370, -3), ("O", 435, 170, 285, 365, 2), ("L", 815, 155, 205, 375, -2), ("D", 1125, 160, 270, 370, 2), ("O", 95, 630, 470, 345, -2), ("U", 675, 625, 455, 340, 1), ("T", 1235, 655, 140, 290, 6)])
    kaki = {k: tegaki(kami(W, H, 7, (250, 248, 240)), v, KURO, 60 if k == "ja" else 64).resize((pw, ph), Image.LANCZOS) for k, v in MOJI.items()}
    A = Image.new("RGB", (px, px), (250, 248, 240))
    y0 = ph + 24; th = px - y0 - 8; g = np.random.default_rng(4)                                       # 養生テープ: 細い糸の目
    for k in (0, 1):
        t = np.ones((th, 440, 3)) * hexc("4fb58a"); yy, xx = np.mgrid[0:th, 0:440]; w = .030 * ((xx % 6) < 2) + .022 * ((yy % 7) < 2) + np.repeat(g.normal(0, .010, (th, 1)), 440, 1); t = np.clip(t - w[..., None], 0, 1); A.paste(Image.fromarray((t * 255).astype("u1")), (30 + k * 500, y0))
    # 形: ふくらみ、右下と左下のめくれ、折り目
    nx, ny = 15, 11; u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny)); X, Y = (u - .5) * FW, (.5 - v) * FH
    Z = .0015 + .008 * np.sin(u * np.pi) * np.sin(v * np.pi) * (.6 + .4 * np.sin(u * 7 + v * 5 + 9)) + .003 * np.exp(-np.abs(u - .357) * FW / .028)
    for cx, cy, z, l in ((-1, -1, .034, .12), (1, -1, .022, .09)): q = np.maximum(0, 1 - np.hypot(X - cx * FW / 2, Y - cy * FH / 2) / l); Z = Z + z * q ** 2; X = X - cx * z * .5 * q ** 3; Y = Y - cy * z * .5 * q ** 3
    def tape(k, L=.122, w=.054):
        n = 9; xs = np.linspace(-w / 2, w / 2, n); zz = np.array([(.0028 if i % 2 else 0) for i in range(n)]); ys = np.array([L / 2, L / 6, -L / 6, -L / 2]); X_, Y_ = np.meshgrid(xs, ys); Y_ = Y_.copy(); Y_[0] -= zz; Y_[-1] += zz; Z_ = np.repeat(np.array([.0005, .0030, .0092, .0112])[:, None], n, 1)
        return men(X_, Y_, Z_, (30 + k * 500 + 6) / px, (y0 + 6) / px, (30 + k * 500 + 434) / px, (y0 + th - 6) / px)
    q = [("Paper", men(X, Y, Z, 0, 0, 1, ph / px), (0, 0, 0), None), ("Tape1", tape(0), (-.112, FH / 2 + .004, .0005), None), ("Tape2", tape(1), (.142, FH / 2 - .002, .0005), None)]
    r = np.full((px // 2, px // 2), .82); r[y0 // 2 - 6:] = .42; arm = np.dstack([np.ones_like(r), r, 0 * r])
    B = A.copy(); B.paste(kaki["en"], (0, 0)); open(f"{out}/gacha-sold-out-en_albedo.png", "wb").write(png(np.asarray(B))); A.paste(kaki["ja"], (0, 0))      # 英語版は、この色の絵に差し替えるだけ
    kakidasu(f"{out}/gacha-sold-out.glb", "gacha-sold-out", q, {"albedo": png(np.asarray(A)), "ao-roughness-metallic": png((arm * 255 + .5).astype("u1"))})
    print("札 三角形", {n: len(m["f"]) for n, m, _, _ in q}, "%.0fKB" % (os.path.getsize(f"{out}/gacha-sold-out.glb") / 1024))


if __name__ == "__main__":
    o = sys.argv[1]; os.makedirs(o, exist_ok=True); fuda(o); [yaku_kanban(o, l) for l in KOTOBA]
