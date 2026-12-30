# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""ガチャの台 3 種（横長ブロック・まど上・まるカプセル）とカプセルを作る。Blender は使わない（Python 3・numpy・Pillow と、陰の計算に C コンパイラ cc）。
使い方: python3 aboxx-props/source/gacha.py <出力フォルダ> [素材名,…]      # 省略で全部
出す物: <素材名>.glb（絵は埋め込み。材質 1 つ）と、横長ブロックの色ちがい gacha-block-<シリーズ>_albedo.png、カプセルの色ちがい gacha-capsule-<色>_albedo.png
単位 m。上が +Y、正面が +Z。部品の名前と軸は aboxx-props/GACHA.md"""
import io, json, math, os, struct, subprocess, sys, tempfile
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
hexc = lambda s: np.array([int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)])
nrm = lambda a: a / np.maximum(np.linalg.norm(a, axis=-1, keepdims=True), 1e-12)
CAPS = ["ff5a4d", "ffc21f", "2f9be6", "3fbf8a", "f77fb0", "8a6fe0", "ff8f2e"]
IRO = dict(aka="f0483e", daidai="ff8a2a", ki="ffbf1c", kimidori="86c83c", mido="2fb98a", mizu="35b3e4", ao="2f6fe0", mura="7a62d6", pin="f576a6")
# シリーズ: (本体の色, 差し色)。上から積む順。隣り合う台は、必ず違う色
SERIES = dict(shinobi=("aka", "ki"), mori=("kimidori", "daidai"), shinkai=("ao", "ki"), kyoryu_fantasy=("daidai", "mura"), kodai=("mizu", "ki"), punk=("ki", "aka"),
              mizube_mushi=("mido", "daidai"), poison=("mura", "kimidori"), junkfood=("aka", "ki"), uchu=("ao", "pin"), mijika=("daidai", "mido"), hakaba=("mura", "daidai"),
              norimono_omocha=("ki", "ao"), micro=("pin", "mizu"), yuenchi=("mido", "pin"), tori=("mizu", "ki"), savanna=("kimidori", "daidai"), yokai=("aka", "mizu"))
ROUGH = dict(body=.28, acc=.24, **{"cap%d" % i: .24 for i in range(7)}, white=.26, uchi=.55, oku=.55, gomu=.8, kuro=.6)


def palette(body, acc):
    b, a, w = hexc(IRO.get(body, body)), hexc(IRO.get(acc, acc)), hexc("f7f5ef")
    p = dict(body=b, acc=a, white=w, uchi=b * .35 + .65, oku=b * .40, gomu=hexc("3a3d44"), kuro=hexc("26282d"))
    return {**p, **{"cap%d" % i: hexc(c) for i, c in enumerate(CAPS)}}


# ---- 形。面の束（chart）= 点・向き・平らに広げた位置（m）・三角形・塗り分けの名前・絵の細かさ ----
class Chart:
    def __init__(s, p, n, q, f, zone, wt=1.0):
        s.p, s.n, s.q, s.f, s.zone, s.wt = np.asarray(p, float), nrm(np.asarray(n, float)), np.asarray(q, float), np.asarray(f, int).reshape(-1, 3), zone, wt
        s.q = s.q - s.q.min(0)

    def move(s, t=(0, 0, 0), R=None, k=1.0):
        R = np.eye(3) if R is None else R
        return Chart(s.p * k @ R.T + np.asarray(t, float), s.n @ R.T, s.q * k, s.f, s.zone, s.wt)

    def cut(s, keep):
        """三角形を間引き、使わない点を捨てる"""
        s.f = s.f[keep]
        u, i = np.unique(s.f, return_inverse=True)
        s.p, s.n, s.q, s.f = s.p[u], s.n[u], s.q[u], i.reshape(-1, 3)
        if len(u): s.q = s.q - s.q.min(0)
        return s


def rot(deg, axis):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return np.array(dict(x=[[1, 0, 0], [0, c, -s], [0, s, c]], y=[[c, 0, s], [0, 1, 0], [-s, 0, c]], z=[[c, -s, 0], [s, c, 0], [0, 0, 1]])[axis], float)


UP = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)      # 押し出す向き（+Z）を上（+Y）に起こす


def kaku(w, h, r, n=5):
    """角丸四角の輪郭（反時計回り）。(点, 外向き)"""
    o = []
    for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        for k in range(n + 1):
            t = math.radians(a + 90 * k / n)
            o.append((sx * (w / 2 - r), sy * (h / 2 - r), math.cos(t), math.sin(t), r))
    return np.array(o)


def maru(r, n=24):
    t = np.arange(n) * 2 * np.pi / n
    return np.stack([0 * t, 0 * t, np.cos(t), np.sin(t), 0 * t + r], 1)


def rin(L, e):
    """輪郭を外へ e ずらした点"""
    return L[:, :2] + L[:, 2:4] * np.maximum(L[:, 4:5] + e, 1e-5)


def obi(L, prof, zone, c=(0, 0), n0=None, n1=None, wt=1.0, split=1, futa=False, crease=50, futa_wt=1.0):
    """輪郭 L に沿って断面 prof=[(外へのずれ, z)…] を通す。奥の外側 → 手前 → 内側の順。futa=True で最後をふさぐ"""
    e, z = np.array(prof, float).T
    d = np.stack([np.diff(e), np.diff(z)], 1)
    ln = np.linalg.norm(d, axis=1)
    sn = np.stack([d[:, 1], -d[:, 0]], 1) / ln[:, None]
    rows = []                                                 # (断面の点, 向き, 道のり)
    s = np.concatenate([[0], np.cumsum(ln)])
    for i in range(len(prof)):
        a, b = (sn[i - 1] if i else None), (sn[i] if i < len(sn) else None)
        if a is None: rows.append((i, n0 if n0 is not None else b))
        elif b is None: rows.append((i, n1 if n1 is not None else a))
        elif a @ b < math.cos(math.radians(crease)): rows += [(i, a), (i, b)]
        else: rows.append((i, a * ln[i - 1] ** 2 + b * ln[i] ** 2))   # 広い面の向きを優先する（面取りだけが丸く見える）
    m, P, N, Q = len(L), [], [], []
    mid = rin(L, float(e.mean()))
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.vstack([mid, mid[:1]]), axis=0), axis=1))])
    J = np.arange(m + 1)
    for i, k in rows:
        p = rin(L, e[i])[J % m]
        k = np.asarray(k, float); k = k / np.linalg.norm(k)
        P.append(np.column_stack([p + np.array(c), np.full(m + 1, z[i])]))
        N.append(np.column_stack([L[J % m, 2:4] * k[0], np.full(m + 1, k[1])]))
        Q.append(np.column_stack([u, np.full(m + 1, s[i])]))
    P, N, Q = np.array(P), np.array(N), np.array(Q)
    out, B = [], np.linspace(0, m, split + 1).astype(int)
    for j0, j1 in zip(B, B[1:]):
        w = j1 - j0 + 1
        f = [t for r in range(len(rows) - 1) if rows[r][0] != rows[r + 1][0] for j in range(w - 1) for a in [r * w + j] for t in ((a, a + 1, a + w + 1), (a, a + w + 1, a + w))]
        g = lambda A: A[:, j0:j1 + 1].reshape(-1, A.shape[-1])
        out.append(sogi(Chart(g(P), g(N), g(Q), f, zone, wt)))
    if futa:
        out.append(ita(rin(L, e[-1]) + np.array(c), z[-1], zone, futa_wt))
    return out


def sogi(c):
    """つぶれた三角形を捨てる"""
    a = np.linalg.norm(np.cross(c.p[c.f[:, 1]] - c.p[c.f[:, 0]], c.p[c.f[:, 2]] - c.p[c.f[:, 0]]), axis=1)
    return c.cut(a > 1e-10) if (a <= 1e-10).any() else c


def ita(P, z, zone, wt=1.0, ana=(), back=False):
    """平らな板（輪郭 P・穴 ana）。back で裏向き"""
    V, F = mimi(P, list(ana))
    n = np.tile([0, 0, -1.0 if back else 1.0], (len(V), 1))
    return sogi(Chart(np.column_stack([V, np.full(len(V), z)]), n, V, F[:, ::-1] if back else F, zone, wt))


def mimi(P, ana):
    """穴のある多角形を三角形に割る（穴を橋でつなぎ、とがった所から切り取る）"""
    V = [tuple(p) for p in P]; poly = list(range(len(V)))
    for H in sorted(ana, key=lambda h: -max(p[0] for p in h)):
        H = [tuple(p) for p in H][::-1]; b = len(V); V += H
        h = max(range(len(H)), key=lambda i: H[i][0]); hp = np.array(H[h])
        E = [(V[poly[i]], V[poly[(i + 1) % len(poly)]]) for i in range(len(poly))]
        best = None
        for i, k in enumerate(poly):
            q = np.array(V[k]); d = np.linalg.norm(q - hp)
            if q[0] > hp[0] and (best is None or d < best[0]) and not any(kosa(hp, q, np.array(a), np.array(c)) for a, c in E): best = (d, i)
        i = best[1]; ring = [b + (h + k) % len(H) for k in range(len(H))]
        poly = poly[:i + 1] + ring + [ring[0], poly[i]] + poly[i + 1:]
    A, F = np.array(V), []
    x2 = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    while len(poly) > 3:
        best = None
        for i in range(len(poly)):
            a, b, c = poly[i - 1], poly[i], poly[(i + 1) % len(poly)]
            ar = x2(A[a], A[b], A[c])
            if ar <= 1e-12: continue
            o = np.array([k for k in poly if k not in (a, b, c)])
            if len(o):
                q = A[o]; s = [((A[v][0] - A[u][0]) * (q[:, 1] - A[u][1]) - (A[v][1] - A[u][1]) * (q[:, 0] - A[u][0])) for u, v in ((a, b), (b, c), (c, a))]
                same = np.min([np.abs(q - A[k]).max(1) for k in (a, b, c)], axis=0) < 1e-9
                if ((np.minimum(np.minimum(s[0], s[1]), s[2]) > -1e-12) & ~same).any(): continue
            L = max(np.linalg.norm(A[a] - A[b]), np.linalg.norm(A[b] - A[c]), np.linalg.norm(A[c] - A[a])); q = ar / L ** 2   # 細長い三角形を避ける
            if best is None or q > best[0]: best = (q, i)
        if best is None:
            poly = [k for i, k in enumerate(poly) if np.linalg.norm(A[k] - A[poly[i - 1]]) > 1e-9 and abs(x2(A[poly[i - 1]], A[k], A[poly[(i + 1) % len(poly)]])) > 1e-12] if len(poly) > 4 else []
            if not poly: break
            continue
        i = best[1]; F.append((poly[i - 1], poly[i], poly[(i + 1) % len(poly)])); poly.pop(i)
    if len(poly) == 3: F.append(tuple(poly))
    return A, np.array(F)


def kosa(a, b, c, d):
    x = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    if min(np.abs(b - c).max(), np.abs(b - d).max()) < 1e-9: return False
    return x(a, b, c) * x(a, b, d) < 0 and x(c, d, a) * x(c, d, b) < 0


def fuchi(e, z, r=.0, n=3):
    """手前の角を丸める断面: 横の面 (0, z-r) から、手前の面 (-r, z) まで"""
    return [(e - r * (1 - math.cos(t)), z - r * (1 - math.sin(t))) for t in np.linspace(0, math.pi / 2, n + 1)]


# ---- 3 つの台で共通の部品 ----
def hako(w, h, d, r, fr, hy, ana):
    """樹脂の箱。底が y=0。ana は正面の穴（輪郭の点）"""
    L, f, c = kaku(w, h, r, 6), d / 2, (0, h / 2)
    o = obi(L, [(-.014, -f), (0, -f + .014)] + fuchi(0, f, fr), "body", c, n0=(0, -1), n1=(0, 1), split=2, wt=.8)
    P = lambda e: rin(L, e) + np.array(c)
    return o + [ita(P(-fr), f, "body", 1.2, ana), ita(P(-.014), -f, "body", .35, back=True)]


def daishi_waku(cx, cy, s, z, b, r, oku=0.0):
    """台紙入れの白いふち。台紙の面（Daishi）は別の部品"""
    L = kaku(s + 2 * b, s + 2 * b, r, 5)
    o = obi(L, [(0, z - .001 - oku), (0, z + .008), (-.0035, z + .012), (-b + .0035, z + .012), (-b, z + .0085), (-b, z + .002)], "white", (cx, cy), split=4, crease=62)
    h = s / 2 + .001
    return o + [ita(np.array([[cx - h, cy - h], [cx + h, cy - h], [cx + h, cy + h], [cx - h, cy + h]]), z + .002, "white", .3)]


def daishi_men(cx, cy, s, z):
    """台紙の面。UV は 0〜1 で、絵の上下左右と同じ"""
    h = s / 2 + .0005
    return dict(p=np.array([[cx - h, cy - h, z], [cx + h, cy - h, z], [cx + h, cy + h, z], [cx - h, cy + h, z]]), n=np.tile([0, 0, 1.0], (4, 1)), uv=np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float), f=np.array([[0, 1, 2], [0, 2, 3]]))


def mado(cx, cy, w, h, r, f, dep, zone, b=.013):
    """白いふちのある、くぼみ（窓・取り出し口）。(面, 正面の板に開ける穴)"""
    L, c = kaku(w, h, r, 7), (cx, cy)
    o = obi(L, [(b, f - .001), (b, f + .005), (b - .004, f + .009), (.004, f + .009), (0, f + .005), (0, f - .006)], "white", c, split=2, crease=62)
    o += obi(L, [(0, f - .006), (0, f - dep)], zone, c, split=2, wt=.8) + [ita(rin(L, 0) + np.array(c), f - dep, zone, .8)]
    return o, rin(L, b * .5) + np.array(c)


def toriguchi(cx, cy, w, h, f, dep=.15):
    o, hole = mado(cx, cy, w, h, h * .36, f, dep, "oku", .014)
    return o + obi(kaku(w - .014, .022, .0108, 3), [(0, f)] + fuchi(0, f + .054, .006, 2), "white", (cx, cy - h / 2 - .008), n1=(0, 1), futa=True), hole


def sara(cx, cy, R, f):
    """つまみの受け皿（白）。回らない"""
    return obi(maru(R * 1.16, 28), [(0, f - .001)] + fuchi(0, f + .009, .004, 2) + [(-R * .3, f + .009)], "white", (cx, cy), futa=False)


def tsumami(R):
    """つまみ。回る中心が (0, 0)、軸が Z"""
    o = obi(maru(R, 28), [(0, .009)] + fuchi(0, .036, .007), "acc", n1=(0, 1), futa=True)
    g = obi(kaku(R * 1.62, R * .52, R * .259, 5), [(0, .035)] + fuchi(0, .035 + R * .52, R * .16), "white", n1=(0, 1), futa=True)
    return o + [c.move(R=rot(-32, "z")) for c in g]


def coin(cx, cy, f):
    return obi(kaku(.050, .072, .016, 3), [(0, f - .001)] + fuchi(0, f + .007, .003, 2), "white", (cx, cy), n1=(0, 1), futa=True) + \
        [ita(rin(kaku(.010, .040, .0048, 3), 0) + np.array([cx, cy]), f + .0074, "kuro", .8)]


def ashi(xs, zs, r=.028, h=.024):
    return [c.move((x, 0, z), UP) for x in xs for z in zs for c in obi(maru(r, 16), [(-.004, 0), (0, .004), (0, h)], "gomu", wt=.5) + [ita(rin(maru(r, 16), -.004), 0, "gomu", .2, back=True)]]


def han(r, zone, seg=14, ring=3, sita=False):
    """半分の球（上半分。sita で下半分）。y=0 が切り口"""
    t = np.linspace(0, np.pi / 2, ring + 1)
    P, Q = [(0, r, 0)], [(0, 0)]
    for k in t[1:]:
        for j in range(seg):
            a = 2 * np.pi * j / seg
            P.append((r * math.sin(k) * math.cos(a), r * math.cos(k), -r * math.sin(k) * math.sin(a)))
            Q.append((r * k * .8 * math.cos(a), r * k * .8 * math.sin(a)))
    f = [(0, 1 + j, 1 + (j + 1) % seg) for j in range(seg)]
    for i in range(ring - 1):
        for j in range(seg):
            a, b = 1 + i * seg + j, 1 + i * seg + (j + 1) % seg
            f += [(a, a + seg, b + seg), (a, b + seg, b)]
    P = np.array(P)
    c = Chart(P, P, Q, f, zone, .8)
    return c.move(R=rot(180, "x")) if sita else c


def yama(naka, x, y, z, r, seed, top, seg=14, ring=3):
    """カプセルの山。1 個ずつ、いちばん低く置ける所へ落とす。naka(x, y, z) = 入ってよいか。姿は gacha-capsule と同じ（白いふた・色の器・器のふち）で、r も出てくるカプセルとそろえる"""
    g, C, o = np.random.default_rng(seed), np.zeros((0, 3)), []
    X = np.stack(np.meshgrid(np.linspace(x[0] + r, x[1] - r, 40), np.linspace(z[0] + r, z[1] - r, 24)), -1).reshape(-1, 2)
    ys = np.linspace(y[0] + r, y[1], 50)
    iro = []
    while True:
        X2 = X + g.uniform(-.003, .003, X.shape)
        ok = naka(X2[:, :1], ys[None], X2[:, 1:]) if naka else np.ones((len(X2), len(ys)), bool)
        Y = np.where(ok.any(1), ys[ok.argmax(1)], 9.0)
        for c in C:
            d2 = ((X2 - c[[0, 2]]) ** 2).sum(1); q = d2 < 4 * r * r
            Y[q] = np.maximum(Y[q], c[1] + np.sqrt(4 * r * r - d2[q]))
        if naka: Y[~naka(X2[:, 0], Y, X2[:, 1])] = 9.0
        k = (Y + g.uniform(0, .006, len(Y))).argmin()
        if Y[k] + r > top: break
        p = np.array([X2[k, 0], Y[k], X2[k, 1]])
        near = [iro[i] for i, c in enumerate(C) if np.linalg.norm(c - p) < 2.5 * r]
        cand = [i for i in range(7) if i not in near] or list(range(7)); v = cand[int(g.integers(len(cand)))]
        C = np.vstack([C, p]); iro.append(v)
        R = rot(g.uniform(0, 360), "y") @ rot(g.uniform(-60, 60), "x") @ rot(g.uniform(-70, 70), "z")
        o += [han(r, "white", seg, ring).move(p, R), han(r, "cap%d" % v, seg, ring, sita=True).move(p, R)]
        w = o[-1]; w.p[-seg:] += (w.p[-seg:] - p) * .045        # 器のふち: 切り口の輪を少し張り出させて、ふたとの段を 1 周の帯でふさぐ
        a = np.arange(seg + 1) * 2 * np.pi / seg; e = np.stack([np.cos(a), 0 * a, -np.sin(a)], 1)
        o.append(Chart(np.concatenate([e * r * .97, e * r * 1.045]), np.tile([0, 1.0, 0], (2 * seg + 2, 1)), np.concatenate([np.stack([a * r, 0 * a + h], 1) for h in (r * .08, 0)]),
                       [t for j in range(seg) for t in ((j, j + seg + 1, j + seg + 2), (j, j + seg + 2, j + 1))], "cap%d" % v, .6).move(p, R))
    return o, len(C)


# ---- 動き。物理の計算を前もって済ませた、決まった動き。30 コマ/秒 ----
FPS, CR = 30, .036                                            # CR = カプセルの半径


def quat(R):
    """回転行列 → 四元数 (x, y, z, w)"""
    K = np.array([[R[0, 0] - R[1, 1] - R[2, 2], 0, 0, 0], [R[0, 1] + R[1, 0], R[1, 1] - R[0, 0] - R[2, 2], 0, 0], [R[0, 2] + R[2, 0], R[1, 2] + R[2, 1], R[2, 2] - R[0, 0] - R[1, 1], 0],
                  [R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1], R[0, 0] + R[1, 1] + R[2, 2]]]) / 3
    w, v = np.linalg.eigh(K); return v[:, -1]


def tsunagu(q):
    """となりのコマと符号をそろえる"""
    for i in range(1, len(q)):
        if q[i] @ q[i - 1] < 0: q[i] = -q[i]
    return np.array(q)


def ugoki(x, yuka, tenjo, f, w=.0, yoko_kara=False, CR=CR):
    """turn = つまみが 3 回引っかかりながら右へ半回転し、窓のカプセルがはねる。roll = カプセルが奥の上から落ち（yoko_kara なら、口の左の壁の向こうから転がり込み、右の壁に当たって）、受け皿で揺れて止まる。w = 口の幅"""
    e = lambda u: u * u * (3 - 2 * u)
    K = [(0, 0), (.10, 8), (.27, -64), (.33, -58), (.51, -124), (.57, -118), (.76, -190), (.85, -176), (.93, -181.5), (1.0, -180)]; t = np.arange(FPS + 1) / FPS
    ang = [next(a0 + (a1 - a0) * e((u - t0) / (t1 - t0)) for (t0, a0), (t1, a1) in zip(K, K[1:]) if u <= t1 + 1e-9) for u in t]
    hop = sum(np.where((t >= c) & (t < c + d), h * np.sin(np.pi * np.clip((t - c) / d, 0, 1)), 0) for c, d, h in ((.24, .17, .004), (.48, .17, .004), (.72, .2, .006)))
    yoko = .0016 * np.sin(t * 40) * np.clip(np.minimum((t - .2) * 8, (1 - t) * 6), 0, 1)
    turn = dict(name="turn", t=t, tracks=[("Knob", "rotation", tsunagu([quat(rot(a, "z")) for a in ang])), ("Capsules", "translation", np.stack([yoko, hop + FEET, 0 * t], 1))])
    # roll: 細かい刻みで落下・はね返り・転がりを解いてから、30 コマ/秒に間引く
    n, dt, y0 = 8, 1 / FPS / 8, yuka + CR; goal, hit, yure = np.array([x, y0, f - .002]), [], False
    if yoko_kara: p, v, migi = np.array([x - w / 2 - CR * 1.15, y0 + .016, f - .092]), np.array([.40, 0, .0]), x + w / 2 - CR * 1.03
    else: p, v, migi = np.array([x + .020, tenjo + CR * 1.12, f - .15 + CR * 1.17]), np.array([-.05, 0, .10]), 9.0
    P, hane = [p.copy()], .42 if yoko_kara else min(.42, math.sqrt(max(tenjo - yuka - 2.09 * CR, .002) / (p[1] - y0)))      # はね返りは、口の天井に当たらない高さまで
    for i in range(int((1.7 if yoko_kara else 1.4) * FPS) * n):
        if not yoko_kara or p[0] > x - w / 2 + .012: v[1] -= (3.2 if yoko_kara else 5.2) * dt     # 横からは、口に入った所で小さな段を降りる
        yuka_ = p[1] <= y0 + 1e-6 and v[1] <= 0
        if yuka_:
            if v[1] < -.12:
                hit.append(round((i + 1) * dt, 2)); v[1] *= -hane
                if len(hit) == 1 and not yoko_kara: v[2] = max(v[2], .34)
            else: v[1] = 0; p[1] = y0
        if p[0] > migi and v[0] > 0: hit.append(round((i + 1) * dt, 2)); v[0] *= -.38; v[2] = .20      # 右の壁に当たり、手前へ向きを変える
        yure = yure or p[2] > f - (.075 if yoko_kara else .05)
        if yure: v[[0, 2]] += ((60 if yoko_kara else 130) * (goal - p)[[0, 2]] - (7.5 if yoko_kara else 9.5) * v[[0, 2]]) * dt      # 受け皿のくぼみに引かれて、行きすぎて戻る
        p = p + v * dt; p[1] = max(p[1], y0); P.append(p.copy())
    P = np.array(P); P[-n:] += (goal - P[-1]) * np.linspace(0, 1, n)[:, None]
    R = [np.eye(3)]                                           # 止まったとき、ふたが真上に来るように、終わりからさかのぼって転がす
    for a, b in zip(P[:0:-1], P[-2::-1]):
        d = a - b; k = math.hypot(d[0], d[2]) / CR
        if k > 1e-9:
            u = np.array([d[2], 0, -d[0]]) / math.hypot(d[0], d[2]); U = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
            D = np.eye(3) + math.sin(k) * U + (1 - math.cos(k)) * U @ U; R.append(D.T @ R[-1])
        else: R.append(R[-1])
    R = R[::-1][::n]; P = P[::n]
    roll = dict(name="roll", t=np.arange(len(P)) / FPS, tracks=[("CapsuleSlot", "translation", P + (0, FEET, 0)), ("CapsuleSlot", "rotation", tsunagu([quat(m) for m in R]))])
    return [turn, roll], dict(CapsuleSlot=P[0]), hit


# ---- 台 ----
FEET = .024


def gacha_block():
    """横長ブロック。積む間隔は 0.52 m ちょうど"""
    W, H, D, S = .735, .520, .400, .436
    f = D / 2; cx, cy = -W / 2 + .042 + S / 2, H / 2; x = W / 2 - .118
    m, h1 = mado(x, .404, .170, .180, .048, f, .125, "uchi"); t, h2 = toriguchi(x, .094, .164, .100, f)
    b = hako(W, H, D, .042, .020, 0, [h1, h2]) + daishi_waku(cx, cy, S, f, .018, .024) + m + t + sara(x, .232, .058, f)
    y, n = yama(None, (x - .085, x + .085), (.314, .5), (f - .125, f - .004), CR, 84, .500)
    lid = [c.move((0, H, 0), UP) for c in obi(kaku(W - .09, D - .09, .035, 4), [(0, 0)] + fuchi(0, .016, .007), "white", n1=(0, 1), futa=True, wt=.6, futa_wt=.3)]
    return dict(name="gacha-block", color=("ao", "ki"), top=H, body=b, knob=(tsumami(.058), (x, .232, f)), caps=y, daishi=daishi_men(cx, cy, S, f + .0045), base=ashi((-.29, .29), (-.13, .13)), lid=lid,
                glass=(x, .404, .170, .180, .048, f + .001), ugoki=(x, .044, .144, f, .164, True), stack=H, mae=True, n=n)


def gacha_window():
    """まど上"""
    W, H, D, S = .540, .875, .440, .424
    f = D / 2; cy = .449
    m, h1 = mado(0, .773, .440, .124, .052, f, .150, "uchi"); t, h2 = toriguchi(.135, .100, .180, .128, f)
    b = hako(W, H, D, .055, .026, 0, [h1, h2]) + daishi_waku(0, cy, S, f, .022, .026) + m + t + sara(-.135, .110, .072, f) + coin(-.010, .142, f)
    y, n = yama(None, (-.216, .216), (.711, .83), (f - .150, f - .004), CR, 100, .838)
    return dict(name="gacha-window", color=("aka", "ki"), top=H, body=b, knob=(tsumami(.072), (-.135, .110, f)), caps=y, daishi=daishi_men(0, cy, S, f + .0045), base=ashi((-.19, .19), (-.14, .14)), lid=[],
                glass=(0, .773, .440, .124, .052, f + .001), ugoki=(.135, .036, .164, f), mae=True, n=n)


def gacha_dome():
    """まるカプセル。台そのものが大きなカプセル"""
    DR = .060                                                 # この台のカプセルの半径。gacha-capsule を DR / CR 倍で使う
    R, n, dz, ym, yt, S = .330, 3.4, .84, .590, .965, .424
    a = np.arange(52) * 2 * np.pi / 52
    sg = lambda v, k: np.sign(v) * np.abs(v) ** k
    X, Z = sg(np.cos(a), 2 / n), sg(np.sin(a), 2 / n) * dz
    N = nrm(np.stack([sg(X, n - 1), sg(Z / dz, n - 1) / dz], 1))
    L = lambda s: np.column_stack([X * s * R, Z * s * R, N, 0 * a])      # 平面図の輪郭（s 倍）

    def lath(prof, zone, wt=1.0, n0=None, n1=None, split=2, futa=False, crease=50):
        """平面図の輪郭を s 倍しながら上へ通す"""
        A = np.stack([np.column_stack([L(s)[:, 0], np.full(len(a), y), -L(s)[:, 1]]) for s, y in prof])
        e = [(R * s, y) for s, y in prof]
        ch = obi(np.column_stack([0 * a, 0 * a, N, 0 * a + R]), [(q - R, y) for q, y in e], zone, n0=n0, n1=n1, wt=wt, split=split, crease=crease)
        for c in ch:                                          # obi の点を、本当の輪郭の位置に置き直す（道のりと向きはそのまま使う）
            c.p = c.p @ UP.T; c.n = c.n @ UP.T
        J = np.linspace(0, len(a), split + 1).astype(int)
        for c, j0, j1 in zip(ch, J, J[1:]):
            y = c.p[:, 1]; w = j1 - j0 + 1
            k = np.arange(len(c.p)) % w + j0
            r_ = np.linalg.norm(c.p[:, [0, 2]], axis=1) / R
            c.p = np.column_stack([X[k % len(a)] * r_ * R, y, -Z[k % len(a)] * r_ * R])
        if futa:
            q = L(prof[-1][0]); ch.append(ita(q[:, :2], prof[-1][1], zone, .5).move(R=UP))
        return ch
    f = R * dz; zp = f + .006; cy = .312 + .022 + S / 2
    t = np.linspace(0, math.pi / 2, 5)
    b = lath([(.76 + .24 * math.sin(q), .10 * (1 - math.cos(q))) for q in t] + [(1.0, .25), (1.0, ym)], "body", .8, n0=(0, -1))
    b.append(ita(L(.76)[:, :2], 0, "body", .2, back=True).move(R=UP))
    for c in b[:2]:                                           # 取り出し口の奥にあたる面を抜く（前の板でかくれる所だけ）
        q = c.p[c.f]
        c.cut(~((q[..., 2].min(1) > 0) & (q[..., 0].max(1) > .001) & (q[..., 0].min(1) < .215) & (q[..., 1].min(1) > .09) & (q[..., 1].max(1) < .26)))
    b += lath([(1.0, ym - .020), (1.044, ym - .014), (1.044, ym + .012), (1.034, ym + .020)], "white", .8, crease=62, futa=True)
    m, h2 = toriguchi(.113, .181, .182, .140, zp)
    P = kaku(.470, .300, .050, 6); c0 = (0, .220)
    b += obi(P, [(0, zp - .075)] + fuchi(0, zp, .012), "body", c0, n1=(0, 1), split=2) + [ita(rin(P, -.012) + np.array(c0), zp, "body", 1.2, [h2])] + m
    b += sara(-.118, .186, .072, zp) + daishi_waku(0, cy, S, zp + .010, .022, .028, oku=.10)
    b.append(ita(rin(kaku(S + .044, S + .044, .028, 5), 0) + np.array([0, cy]), zp - .091, "white", .3, back=True))
    dome = lath([(.985, ym + .018), (.985, ym + .11)] + [(.985 * math.cos(q) ** .62, ym + .11 + (yt - ym - .11) * math.sin(q)) for q in np.radians([15, 31, 47, 62, 77])] + [(.13, yt)], "white", .4, n1=(0, 1), futa=True)

    def naka(x, y, z):
        q = np.clip((y - ym - .11) / (yt - ym - .11), 0, 1); k = R * .985 * np.maximum(1 - q ** 2, 0) ** .31 - DR - .008
        return (np.abs(x) ** n + np.abs(z / dz) ** n) < np.maximum(k, 0) ** n
    y, cnt = yama(naka, (-R, R), (ym + .020, yt), (-f, f - .088), DR, 30,  ym + .290, seg=12)
    return dict(name="gacha-dome", color=("pin", "mura"), top=yt, body=b, knob=(tsumami(.072), (-.118, .186, zp)), caps=y, daishi=daishi_men(0, cy, S, zp + .0145), base=ashi((-.17, .17), (-.13, .13)), lid=[],
                dome=dome, ugoki=(.113, .111, .251, zp, 0, False, DR), bai=DR / CR, mae=False, n=cnt)


def gacha_capsule(r=.036):
    """カプセル 1 個。Lower（色）と Upper（ふた。蝶番は奥のふち）。中が空の殻。原点は玉のまん中"""
    def kara(zone, sita):
        o = [han(r, zone, 24, 5)]
        q = han(r * .93, zone, 24, 4); q.n = -q.n; q.f = q.f[:, ::-1]; o.append(q)
        o += [c.move(R=UP) for c in obi(maru(r, 24), [(-r * .07, 0), (0, 0)], zone, wt=.6)]   # 切り口
        for c in o[2:]: c.n = np.tile([0, -1.0, 0], (len(c.p), 1))
        w = obi(maru(r, 24), [(0, 0), (r * .045, 0), (r * .045, r * .09), (0, r * .13)], zone, wt=.6, crease=30) if sita else []
        o += [c.move(R=UP) for c in w]
        return [c.move(R=rot(180, "x")) for c in o] if sita else o
    up = [c.move((0, 0, r)) for c in kara("white", False)]
    return dict(name="gacha-capsule", color=("ki", "ki"), parts=[("Lower", kara("acc", True), (0, 0, 0)), ("Upper", up, (0, 0, -r))], top=2 * r)


# ---- 絵の割り付け・陰・書き出し ----
def tsumeru(charts, px, pad=3):
    """面の束を、px 四方に棚の形で詰める。戻り: 束ごとの (x, y, 倍率, 横倒しか)"""
    sz = [c.q.max(0) * c.wt for c in charts]

    def go(k):
        box = []
        for i, (w, h) in enumerate(sz):
            w, h = max(1, math.ceil(w * k)) + 1 + 2 * pad, max(1, math.ceil(h * k)) + 1 + 2 * pad
            box.append((i, w, h, False) if w >= h else (i, h, w, True))
        box.sort(key=lambda b: (-b[2], -b[1])); shelves, y, out = [], 0, {}
        for i, w, h, t in box:
            for s in shelves:
                if s[1] + w <= px and h <= s[2]: out[i] = (s[1], s[0], t); s[1] += w; break
            else:
                if w > px or y + h > px: return None
                shelves.append([y, w, h]); out[i] = (0, y, t); y += h
        return out
    lo, hi, best = 10, 4000, None
    for _ in range(26):
        k = (lo + hi) / 2; r = go(k)
        if r: lo, best = k, (k, r)
        else: hi = k
    k, r = best
    return k, [(r[i][0] + pad, r[i][1] + pad, k * c.wt, r[i][2]) for i, c in enumerate(charts)]


def kage(tris, P, N, rays, reach):
    exe = os.path.join(tempfile.gettempdir(), "gacha-kage"); src = os.path.join(HERE, "kage.c")
    if not os.path.exists(exe) or os.path.getmtime(exe) < os.path.getmtime(src):
        subprocess.run(["cc", "-O3", "-fopenmp", src, "-o", exe, "-lm"], check=True)
    with tempfile.TemporaryDirectory() as d:
        with open(d + "/i", "wb") as f:
            f.write(struct.pack("<3if", len(tris), len(P), rays, reach)); f.write(np.asarray(tris, "<f4").tobytes()); f.write(np.column_stack([P, N]).astype("<f4").tobytes())
        subprocess.run([exe, d + "/i", d + "/o"], check=True)
        return np.fromfile(d + "/o", "<f4")


def yaku(charts, kumi, occs, px, reach=.30):
    """割り付けて、陰を焼く。束 i の陰は、相手の形 occs[kumi[i]] で計算する。戻り: 塗り分けの番号の絵、陰の絵、束ごとの UV"""
    k, box = tsumeru(charts, px)
    zi, names = np.full((px, px), -1, int), []
    pos, nor = np.zeros((px, px, 3)), np.zeros((px, px, 3)); have = np.zeros((px, px), bool); uvs = []; dare = np.zeros((px, px), int)
    for ci, (c, (x, y, s, t)) in enumerate(zip(charts, box)):
        if c.zone not in names: names.append(c.zone)
        q = c.q[:, ::-1] if t else c.q
        q = q * s + (x + .5, y + .5); uvs.append(q / px)
        w, h = (np.ceil(q.max(0)) - np.floor(q.min(0))).astype(int)
        zi[max(y - 3, 0):y + h + 3, max(x - 3, 0):x + w + 3] = names.index(c.zone)
        for f in c.f:
            a, b, d = q[f] - .5; det = (b[0] - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (b[1] - a[1])
            if abs(det) < 1e-9: continue
            lo = np.floor(np.min([a, b, d], 0)).astype(int); hi = np.ceil(np.max([a, b, d], 0)).astype(int)
            gx, gy = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
            u = ((gx - a[0]) * (d[1] - a[1]) - (d[0] - a[0]) * (gy - a[1])) / det; v = ((b[0] - a[0]) * (gy - a[1]) - (gx - a[0]) * (b[1] - a[1])) / det
            ok = (u >= -.02) & (v >= -.02) & (u + v <= 1.02) & (gx >= 0) & (gy >= 0) & (gx < px) & (gy < px)
            if not ok.any(): continue
            gx, gy, u, v = gx[ok], gy[ok], u[ok][:, None], v[ok][:, None]
            pos[gy, gx] = c.p[f[0]] * (1 - u - v) + c.p[f[1]] * u + c.p[f[2]] * v
            nor[gy, gx] = nrm(c.n[f[0]] * (1 - u - v) + c.n[f[1]] * u + c.n[f[2]] * v); have[gy, gx] = True; dare[gy, gx] = kumi[ci]
    ao = np.zeros((px, px))
    for i, o in enumerate(occs):
        m = have & (dare == i); ao[m] = kage(o, pos[m], nor[m], 128, reach)
    for _ in range(4):                                        # 余白へ延ばす（縮めた絵で、すき間の色が入らないように）
        s, w = np.zeros_like(ao), np.zeros_like(ao)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                s += np.roll(ao * have, (dy, dx), (0, 1)); w += np.roll(have, (dy, dx), (0, 1))
        new = ~have & (w > 0); ao[new] = (s / np.maximum(w, 1))[new]; have = have | new
    ao[~have] = 1
    return zi, names, ao, uvs, k


def png(a):
    b = io.BytesIO(); Image.fromarray(a).save(b, "PNG", optimize=True); return b.getvalue()


def nuru(zi, names, pal):
    C = np.array([pal[n] for n in names] + [pal[names[0]]]); return (C[zi] * 255 + .5).astype("u1")


def kaku_glb(path, name, parts, marks, imgs, anims=()):
    """parts = [(部品名, dict(p, n, uv, f), 置く位置)]"""
    B, views, acc, meshes, nodes = bytearray(), [], [], [], []

    def put(a, target=None):
        while len(B) % 4: B.append(0)
        views.append({"buffer": 0, "byteOffset": len(B), "byteLength": len(a), **({"target": target} if target else {})}); B.extend(a); return len(views) - 1
    for n, m, t in parts:
        p, q = m["p"].astype("<f4"), m["f"].astype("<u2")
        at = {}
        for key, v, ty in (("POSITION", p, "VEC3"), ("NORMAL", m["n"].astype("<f4"), "VEC3"), ("TEXCOORD_0", m["uv"].astype("<f4"), "VEC2")):
            acc.append({"bufferView": put(v.tobytes(), 34962), "componentType": 5126, "count": len(v), "type": ty, **({"min": p.min(0).tolist(), "max": p.max(0).tolist()} if key == "POSITION" else {})}); at[key] = len(acc) - 1
        acc.append({"bufferView": put(q.tobytes(), 34963), "componentType": 5123, "count": q.size, "type": "SCALAR"})
        meshes.append({"name": n, "primitives": [{"attributes": at, "indices": len(acc) - 1, "material": 0}]})
        nodes.append({"name": n, "mesh": len(meshes) - 1, "translation": [round(float(x), 6) for x in t]})
    for n, (t, k) in marks.items(): nodes.append({"name": n, "translation": [round(float(x), 6) for x in t], **({"scale": [k] * 3} if k != 1 else {})})
    an, no = [], {n["name"]: i for i, n in enumerate(nodes)}

    def num(a, ty):
        a = np.asarray(a, "<f4"); acc.append({"bufferView": put(a.tobytes()), "componentType": 5126, "count": len(a), "type": ty, **({"min": [float(a.min())], "max": [float(a.max())]} if ty == "SCALAR" else {})}); return len(acc) - 1
    for a in anims:
        ti = num(a["t"], "SCALAR"); sm = [{"input": ti, "output": num(v, "VEC4" if k == "rotation" else "VEC3"), "interpolation": "LINEAR"} for _, k, v in a["tracks"]]
        an.append({"name": a["name"], "samplers": sm, "channels": [{"sampler": i, "target": {"node": no[n], "path": k}} for i, (n, k, _) in enumerate(a["tracks"])]})
    im = [{"name": k, "mimeType": "image/png", "bufferView": put(v)} for k, v in imgs.items()]
    while len(B) % 4: B.append(0)
    j = {"asset": {"version": "2.0", "generator": "aboxx-props/source/gacha.py"}, "scene": 0, "scenes": [{"name": name, "nodes": list(range(len(nodes)))}], "nodes": nodes, "meshes": meshes, "accessors": acc, "bufferViews": views,
         "buffers": [{"byteLength": len(B)}], "images": im, "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 33071, "wrapT": 33071}], "textures": [{"source": i, "sampler": 0} for i in range(len(im))],
         "materials": [{"name": name, "pbrMetallicRoughness": {"baseColorTexture": {"index": 0}, "metallicRoughnessTexture": {"index": 1}}, "occlusionTexture": {"index": 1}}]}
    if an: j["animations"] = an
    s = json.dumps(j, ensure_ascii=False, separators=(",", ":")).encode(); s += b" " * (-len(s) % 4)
    with open(path, "wb") as f:
        f.write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(s) + 8 + len(B)) + struct.pack("<I4s", len(s), b"JSON") + s + struct.pack("<I4s", len(B), b"BIN\0") + bytes(B))


def awase(charts, uvs):
    k, P, N, U, F = 0, [], [], [], []
    for c, u in zip(charts, uvs): P.append(c.p); N.append(c.n); U.append(u); F.append(c.f + k); k += len(c.p)
    return dict(p=np.concatenate(P), n=np.concatenate(N), uv=np.concatenate(U), f=np.concatenate(F))


tri = lambda cs: np.concatenate([c.p[c.f] for c in cs]).reshape(-1, 9) if cs else np.zeros((0, 9))


def tsukuru(d, out, px=512):
    name, pt = d["name"], []
    if "parts" in d:
        pt = [(n, cs, t) for n, cs, t in d["parts"]]
        occ = {n: tri(cs) for n, cs, _ in pt}; sets = [(n, cs, t, occ[n]) for n, cs, t in pt]; px = 256
    else:
        K, kt = d["knob"]; kw = [c.move(kt) for c in K]; B, Y, A, Li = d["body"], d["caps"], d["base"], d["lid"]
        yuka = np.array([[-3, -FEET, -3, 3, -FEET, 3, 3, -FEET, -3], [-3, -FEET, -3, -3, -FEET, 3, 3, -FEET, 3]], float)
        # どこからも見えないカプセルの面を捨てる
        for c in Y:
            q = c.p[c.f]; g = q.mean(1); n = nrm(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])); pts = np.concatenate([g, *(g * .3 + q[:, i] * .7 for i in range(3))])
            v = kage(np.concatenate([tri(B), tri(Y)]), pts, np.tile(n, (4, 1)), 96, 2.0).reshape(4, -1).max(0)
            c.cut((v > (.004 if d["mae"] else .13)) & ((n[:, 2] > -.25) if d["mae"] else True))
        Y = d["caps"] = [c for c in Y if len(c.f)]
        up = lambda t: np.concatenate([t + np.tile([0, s * d["stack"], 0], 3) for s in (-1, 1)]) if d.get("stack") else np.concatenate([yuka, tri([c.move((0, -FEET, 0)) for c in A])])
        me = np.concatenate([tri(B), tri(kw), tri(Y)])
        oB = np.concatenate([me, up(tri(B))])                 # 積む台は、上下の台がある形で陰を焼く（つなぎ目が自然に沈む）
        kara = np.concatenate([tri(B), tri(kw), up(tri(B))])   # 本体の陰は、カプセルが無い姿で焼く。売り切れで Capsules を隠しても、跡が残らない
        sets = [("Body", B, (0, FEET, 0), kara), ("Knob", K, (kt[0], kt[1] + FEET, kt[2]), None), ("Capsules", Y, (0, FEET, 0), oB), ("Base", A, (0, 0, 0), None)]
        if Li: sets.append(("Lid", Li, (0, FEET, 0), np.concatenate([tri(Li), tri(B)])))
        if "dome" in d: sets.append(("Dome", d["dome"], (0, FEET, 0), tri(d["dome"])))
        pt = [(n, cs, t) for n, cs, t, _ in sets]
    allc = [c for _, cs, _ in pt for c in cs]
    kumi, occs = [], []                                       # 陰は、部品ごとに相手を変えて焼く
    for i, (n, cs, t, o) in enumerate(sets):
        if o is None: o = oB - np.tile(kt, 3) if n == "Knob" else np.concatenate([tri(cs), tri(B) + np.tile([0, FEET, 0], 3), yuka + np.tile([0, FEET, 0], 3)])
        kumi += [i] * len(cs); occs.append(o)
    zi, names, ao, uvs, k = yaku(allc, kumi, occs, px)
    rough = np.array([ROUGH.get(n, .2) for n in names] + [.5])[zi]
    arm = np.dstack([.22 + .78 * ao, rough, np.zeros_like(ao)])
    imgs = {"albedo": png(nuru(zi, names, palette(*d["color"]))), "ao-roughness-metallic": png((arm * 255 + .5).astype("u1"))}
    parts, i = [], 0
    for n, cs, t in pt: parts.append((n, awase(cs, uvs[i:i + len(cs)]), t)); i += len(cs)
    if "daishi" in d:
        m = d["daishi"]; c = m["p"].mean(0); m = {**m, "p": m["p"] - c}; parts.insert(2, ("Daishi", m, c + (0, FEET, 0)))
    if d.get("glass"):
        x, y, w, h, r, z = d["glass"]; g = ita(rin(kaku(w, h, r, 5), 0), 0, "white"); white = np.argwhere(zi == names.index("white"))[0][::-1] + 4
        parts.append(("Glass", dict(p=g.p, n=g.n, uv=np.tile((white + .5) / px, (len(g.p), 1)), f=g.f), (x, y + FEET, z)))
    anims, marks, hit = ugoki(*d["ugoki"]) if "ugoki" in d else ((), {}, [])
    marks = {n: (np.array(t) + (0, FEET, 0), d.get("bai", 1.0)) for n, t in marks.items()}
    path = os.path.join(out, name + ".glb"); kaku_glb(path, name, parts, marks, imgs, anims)
    print(name, "三角形", sum(len(m["f"]) for _, m, _ in parts), {n: len(m["f"]) for n, m, _ in parts}, "点", sum(len(m["p"]) for _, m, _ in parts), "1mあたり%.0fpx" % k, "カプセル", d.get("n", 1), "%.0fKB" % (os.path.getsize(path) / 1024), *(["床に当たる時刻", hit] if hit else []))
    if name == "gacha-block":
        for s, (b, a) in SERIES.items():
            with open(os.path.join(out, "gacha-block-%s_albedo.png" % s.replace("_", "-")), "wb") as f: f.write(png(nuru(zi, names, palette(b, a))))
    if name == "gacha-capsule":
        for n, c in zip(("aka", "ki", "ao", "mido", "pin", "mura", "daidai"), CAPS):
            with open(os.path.join(out, "gacha-capsule-%s_albedo.png" % n), "wb") as f: f.write(png(nuru(zi, names, palette(c, c))))


ALL = {"gacha-block": gacha_block, "gacha-window": gacha_window, "gacha-dome": gacha_dome, "gacha-capsule": gacha_capsule}
if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for n in (sys.argv[2].split(",") if len(sys.argv) > 2 else ALL): tsukuru(ALL[n](), sys.argv[1])
