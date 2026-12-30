# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""遊園地と古代の神像の、書き出したあとの手入れ（numpy と pillow だけ。bpy は不要）。各 examples/<id>.py が書き出しの最後に呼ぶ。
使い方: python examples/yuenchi_kodai_teire.py <出力フォルダ> <id>   … 8ファイル（GLB・base・zone・iro の2版）のうち、GLB・base・zone を書き換える。4コアで1分ほど（カエルは5分ほど）
直す物（体ごとの決まりは、下の TEIRE）:
  yuenchi_bikkuri ばねの面どうしが絵の同じ場所を使い、三角の影が出ていた → 重なる面を絵の空いた所へ移し、塗り直す
  yuenchi_cup     カップの内側に、外側の青が点線で出ていた → 白木にする。取っ手の先が内側へ突き抜けていた → 壁の厚みの中に収める
  yuenchi_coaster 後ろの背びれが、頭から浮いていた → 付け根を頭に沿わせて埋める
  yuenchi_kaeru   作家性版の継ぎ目が、口の中にも出ていた → 消す。色を替えても口の中だけ赤いままだった → サブの色に入れる。ふたが胴から浮いていた → うしろを胴のふちに埋め、どの動きでもそこを軸に開け閉めする
  yuenchi_panda   ハンドルの棒の先が、横棒の裏に突き抜けていた → 中に収める
  kodai_hebi      とぐろの1周目と2周目のつなぎ目で、同じ所にある面の影が細いぎざぎざの線に焼けていた → 互いの影を数えずに塗り直す。絵の重なりも分ける
  kodai_taiyo     下向きの光の角が、背中に突き出ていた → 中に収める
  kodai_haniwa    手をふると、手が頭の中に隠れていた → 上げた腕の動きを小さくする
塗り直しの式は potteri._finish と同じ。影だけが変わる所は、前の絵に「新しい影÷前の影」を掛け、木目と焼き込みの細かさを残す。
面は、部品の番号（つながった面のまとまり）と場所で選ぶ。1体に掛けるのは1回だけ。掛け直すときは、先に元の書き出しへ戻す"""
import io, math, os, re, sys, types
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS'): os.environ.setdefault(_v, '1')      # 4つに分けて計算するので、1つずつは1本で回す
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'scripts')]
from shinkai_ryugu_kasanari import KEYS, NC, TEX, ao, cover, group, mesh, nearest, pointiness, read, twin, write

class Any:
    """形を作る道具の代わり。何をされても自分を返す"""
    def __getattr__(s, k):
        if k.startswith('__'): raise AttributeError(k)
        return s
    def __call__(s, *a, **k): return s
    def __iter__(s): return iter(())
    def __len__(s): return 0
    def __getitem__(s, k): return s
    def __setitem__(s, k, v): pass
    def __setattr__(s, k, v): pass
for _o in 'add sub mul matmul truediv neg radd rsub rmul iadd isub imul'.split(): setattr(Any, f'__{_o}__', lambda s, *a: s)

def recipe(id):
    """examples/<id>.py の塗りの決まりだけを読む（形は作らない）。(Toy, 変数)"""
    for m, a in (('bpy', ()), ('bmesh', ('new',)), ('mathutils', ('Vector', 'Matrix', 'Euler')), ('mathutils.bvhtree', ('BVHTree',))):
        q = types.ModuleType(m); [setattr(q, x, Any()) for x in a]; sys.modules.setdefault(m, q)
    import potteri
    class Rec:
        def __init__(s, n): s.parts, s.wear, s.alt, s.pair, s.zones, s.eye_on = [], [], {}, set(), None, {}
        def add(s, bm, col, mirror=False, grain='z', paint=False, wear=1., **_):
            i = len(s.parts); c = col if callable(col) else (lambda p, c=potteri.color(col): np.broadcast_to(c, p.shape).copy())
            for _ in range(1+mirror): s.parts.append((Any(), c, 'xyz'.index(grain), len(s.parts)*7.31, paint)); s.wear.append(wear)
            if mirror: s.pair.add(i)
            return i
        def eye(s, *a, mirror=True, **k): return s.add(None, 'ink', mirror=mirror, paint=True)
        def surf(s, *a): return Any(), Any()
        paint, sakka = potteri.Toy.paint, potteri.Toy.sakka
        def build(s, *a, **k): pass
    names = ('ball', 'rbox', 'plate', 'lathe', 'tube', 'pottari', 'place', '_dome'); keep = {k: getattr(potteri, k) for k in names+('Toy',)}
    potteri.Toy = Rec; [setattr(potteri, k, lambda *a, **kw: Any()) for k in names]; g = {'__file__': os.path.join(HERE, id+'.py'), '__name__': 'recipe'}
    src = re.split(r'\ndef karuku|\nt\.build', open(g['__file__'], encoding='utf-8').read())[0]
    try: exec(compile(src, g['__file__'], 'exec'), g)
    finally: [setattr(potteri, k, v) for k, v in keep.items()]
    return g['t'], g

# ---------------------------------------------------------------- 絵の置き場所
def kasanari(uv, F, comp):
    """部品 comp の面のうち、ほかの面と絵の場所が重なっていて、移さないといけない面。(移す面のまとまり, 重なっていた画素)"""
    n = np.zeros((TEX, TEX), int); px = {}
    for k in comp:
        c = [q for q in [cover_in(uv, F, k)] if q is not None]; px[k] = c[0] if c else (np.zeros(0, int),)*2; np.add.at(n, px[k], 1)
    E = {}
    for k in comp:
        for a in range(3): E.setdefault(tuple(sorted((F[k][a], F[k][(a+1) % 3]))), []).append(k)
    nb = {k: set() for k in comp}
    for l in E.values(): [nb[a].add(b) for a in l for b in l if a != b]
    def grow(left, lay):      # つながりをたどって、重ならずに置ける面を集める
        s, got, seen = [left[0]], [], {left[0]}; L = set(left)
        while s:
            k = s.pop(0)
            if (lay[px[k]]).sum() > 1: continue
            lay[px[k]] = 1; got.append(k)
            for q in sorted(nb[k]):
                if q in L and q not in seen: s.append(q); seen.add(q)
        return got
    lay = np.zeros((TEX, TEX), bool); free = [k for k in comp if not (n[px[k]] > 1).any()]; [lay.__setitem__(px[k], 1) for k in free]
    left, move = [k for k in comp if k not in set(free)], []
    while left:      # 今の場所に置けるだけ残す
        g = grow(left, lay); move += [] if g else [left[0]]; left = [k for k in left if k not in set(g or left[:1])]
    out, left = [], move
    while left: g = grow(left, np.zeros((TEX, TEX), bool)); out.append(g); left = [k for k in left if k not in set(g)]
    return out, n > 1
def cover_in(uv, F, k):
    X = uv[F[k]]*TEX; d = X[1:]-X[0]
    return None if abs(d[0, 0]*d[1, 1]-d[0, 1]*d[1, 0]) < 1 else tuple(cover(uv, F, [k])[:2])
def oku(uv, F, pieces, used, sc=.92, gap=5):
    """まとまりを、絵の空いた所へ置く。[(面, 点, 新しい UV)]"""
    def grow(m, r):
        y, x = np.ogrid[-r:r+1, -r:r+1]; d = np.zeros(m.shape); yy, xx = np.where(x*x+y*y <= r*r); d[yy-r, xx-r] = 1; return np.fft.irfft2(np.fft.rfft2(m.astype(float))*np.fft.rfft2(d), m.shape) > .5
    occ = grow(used, gap); occ[:gap] = occ[-gap:] = 1; occ[:, :gap] = occ[:, -gap:] = 1; new = []
    todo = sorted(pieces, key=lambda q: -len(cover(uv, F, q)[0]))
    while todo:
        q = todo.pop(0); fo = np.fft.rfft2(occ.astype(float)); V = np.unique(F[q]); hit = None
        for s, a in [(s, a) for s in (sc, .8, .7) for a in range(0, 360, 15)]:
            r = math.radians(a); Z = uv[V]*TEX @ np.array([[math.cos(r), math.sin(r)], [-math.sin(r), math.cos(r)]])*s; Z -= Z.min(0)-1; w = np.ceil(Z.max(0)).astype(int)+2
            t = np.zeros((len(uv), 2)); t[V] = Z/TEX; y, x = cover(t, F, q)[:2]; m = np.zeros((TEX, TEX)); m[y, x] = 1
            h = np.fft.irfft2(fo*np.conj(np.fft.rfft2(m)), m.shape); h[TEX-w[1]:] = 9; h[:, TEX-w[0]:] = 9; ok = np.argwhere(h < .5)
            if len(ok): hit = ok[ok.sum(1).argmin()]; break
        if hit is None and len(q) > 1: todo[:0] = [q[:len(q)//2], q[len(q)//2:]]; continue      # 入らなければ半分に分ける
        if hit is None: raise SystemExit('絵に置く場所がありません')
        new.append((q, V, (Z+hit[::-1])/TEX)); m = np.zeros((TEX, TEX), bool); m[y+hit[0], x+hit[1]] = 1; occ |= grow(m, gap)
    return new

# ---------------------------------------------------------------- 体ごとの決まり
class Karada:
    """GLB の形と、直す所の書き込み帳。座標は potteri と同じ（正面 -Y、上 +Z）"""
    def __init__(s, id, j, bl):
        s.id = id; s.nm = [j['nodes'][q]['name'] for q in j['skins'][0]['joints']]; s.kata(mesh(j, bl)[1])
        s.uv_move = []      # (部品, 塗りの番号): 絵の重なりを分ける
        s.nuri = []         # (面, 塗りの番号, 影を数えない面): 塗り直す
        s.kage = []         # 面: 形を動かしたので、影の差だけを直す
        s.moto = lambda p: p      # 点を、塗り直す部品のもとの座標（t.add に渡した形の座標）へ戻す
        s.shiro = None      # (部品, 塗りの番号, 点→もとの座標, もとの座標→選ぶ所): 白木にする
        s.kesu = None       # (部品, 塗りの番号, 点→もとの座標, もとの座標→選ぶ所): 作家性版の継ぎ目の線を消す
        s.sub = None        # 部品: 固定の色の所を、サブの色（明るさの差は残す）にする
        s.ude = None        # (骨, 割合): 動きを小さくする
        s.futa = None       # (胴の骨, ふたの骨, ちょうつがいの場所, 前へ倒れる角度の上限): どの動きでも、ふたがそこから離れないようにする
    def kata(s, M):
        s.M, s.F = M, M[5].astype(int).reshape(-1, 3); B = lambda a: np.c_[a[:, 0], -a[:, 2], a[:, 1]].astype(float); s.P, s.N, s.uv = B(M[0]), B(M[1]), M[2].astype(float)
        s.w = np.unique(np.round(s.P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); s.lab = group(s.w, s.F, s.w.max()+1); s.vl = np.zeros(len(s.P), int); s.vl[s.F] = s.lab[:, None]; s.P0, s.N0 = s.P.copy(), s.N.copy()
        b = M[3][np.arange(len(s.P)), M[4].argmax(1)]; s.limb = [q for q in range(s.lab.max()+1) if any(w in s.nm[b[s.vl == q][0]] for w in ('Arm', 'Tail'))]      # 影を焼くときに外す手足（potteri._finish と同じ）
    def part(s, *c):
        """外接箱の中心がその場所にある部品の番号"""
        m = [(s.P0[s.vl == q].max(0)+s.P0[s.vl == q].min(0))/2 for q in range(s.lab.max()+1)]; k = int(np.argmin([np.linalg.norm(a-c) for a in m]))
        if np.linalg.norm(m[k]-c) > .004: raise SystemExit(f'{s.id}: 部品が見つかりません（形が変わったか、もう直してある） {np.round(m[k], 3)}')
        return k
    def faces(s, k): return np.where(s.lab == k)[0]
    def verts(s, k): return np.where(s.vl == k)[0]
    def close(s, k, c, r):
        """部品 k の面のうち、点 c から r より近い所を通るもの"""
        g = np.array([(i, j, 8-i-j) for i in range(9) for j in range(9-i)])/8; f = s.faces(k); d = np.linalg.norm(np.einsum('gi,kij->kgj', g, s.P[s.F[f]])[:, :, None]-np.atleast_2d(c), axis=3).min((1, 2)); return f[d < r]
def kiru(k, q, d):
    """部品 q を、d < 0 の側で切り落とす。残る面の形と絵は変わらない。d: 全部の点の、切り口からの距離"""
    M = [m.astype(float) for m in k.M[:3]]+list(k.M[3:5]); add = [[] for _ in M]; n = len(M[0]); F = []; new = {}
    def cut(a, b):
        if (a, b) not in new and (b, a) not in new:
            t = d[a]/(d[a]-d[b]); new[a, b] = n+len(new); [o.append(m[a]*(1-t)+m[b]*t if m.dtype == float else m[a]) for o, m in zip(add, M)]
        return new.get((a, b), new.get((b, a)))
    for f, c in zip(k.F, k.lab):
        if c != q or (d[f] >= 0).all(): F.append(list(f)); continue
        o = []
        for a, b in zip(f, np.roll(f, -1)): o += ([a] if d[a] >= 0 else [])+([cut(a, b)] if (d[a] < 0) != (d[b] < 0) else [])
        F += [[o[0], o[z], o[z+1]] for z in range(1, len(o)-1)]
    F = np.array(F); M = [np.r_[m, np.array(o)] if o else m for m, o in zip(M, add)]; M[1] /= np.linalg.norm(M[1], axis=1, keepdims=True); u, back = np.unique(F, return_inverse=True)
    k.kata([m[u].astype(z.dtype) for m, z in zip(M, k.M)]+[back.reshape(-1, 1).astype('<u2')])
def turn(P, a):      # X 軸まわり。a 度だけ後ろ（+Y）へ倒す
    r = math.radians(a); return P @ np.array([[1, 0, 0], [0, math.cos(r), -math.sin(r)], [0, math.sin(r), math.cos(r)]])

def bikkuri(k, g): k.uv_move = [(k.part(-.0308, -.0046, .6), g['spring'])]
def hebi(k, g):
    a, b = k.part(.0106, .023, .1307), k.part(-.0188, .0169, .2339); A, B = k.faces(a), k.faces(b); k.uv_move = [(b, g['coil2'])]; k.moto = lambda p: p+np.array([0, 0, .022])
    ta, tb = twin(k.P, k.F, A, B, .02), twin(k.P, k.F, B, A, .02); k.nuri = [(ta, g['coil'], tb), (tb, g['coil2'], ta)]
def cup(k, g):
    c, h = k.part(.0841, .0497, .4479), k.part(.575, .0329, .3872); a, b = math.radians(-5), math.radians(9)
    W = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]) @ np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])*1.14; at = np.array([0, 0, .125]); lp = lambda p: (p-at) @ np.linalg.inv(W).T
    q = lp(k.P); tip = k.P[(k.vl == h) & (q[:, 0] < .392) & (q[:, 2] > .30)]; kiru(k, h, np.where(q[:, 2] > .30, q[:, 0]-.392, 1.)); c = k.part(.0841, .0497, .4479)      # 取っ手の上の先: カップの壁（.37〜.43）の中で切る
    f = k.close(c, tip, .10); r = np.hypot(*lp(k.P[k.F[f]].reshape(-1, 3))[:, :2].T).reshape(-1, 3).mean(1); k.nuri = [(f[r < .39], g['cup'], [])]; k.moto = lp; k.shiro = (c, g['cup'], lp, lambda q: (np.hypot(q[:, 0], q[:, 1]) < .395) & (q[:, 2] > .30))
def coaster(k, g):
    a, b, h = k.part(0, -.115, 1.0844), k.part(0, .030, .9606), k.part(-.002, -.25, .8152)      # 前の背びれ、後ろの背びれ、頭
    for q, foot, to, dg in ((a, (0, -.115, .9925), (0, -.115, .990), 12), (b, (0, .030, .8775), (0, -.038, .862), 55)):
        v = k.verts(q); k.P[v] = turn(k.P[v]-foot, dg)+to; k.N[v] = turn(k.N[v], dg)
    k.kage = [np.r_[k.faces(a), k.faces(b), k.close(h, np.r_[k.P0[k.verts(a)], k.P0[k.verts(b)], k.P[k.verts(a)], k.P[k.verts(b)]], .12)]]
def kaeru(k, g):
    k.sub = p = k.part(0, 0, .2607); q = k.part(0, .073, .757); k.kesu = (p, g['pot'], lambda p: p-np.array([0, 0, .0332]), lambda q: (np.hypot(q[:, 0], q[:, 1]) < .325) & (q[:, 2] > .30))
    v = np.where(k.M[3][np.arange(len(k.P)), k.M[4].argmax(1)] == k.nm.index('Head'))[0]; c = np.array([0, .336, .509])      # ふたと目: うしろの下の角を軸に少し起こして下げ、胴のふちに埋める（口の前の高さは変わらない）
    k.P[v] = turn(k.P[v]-c, 2.5)+c-[0, 0, .03]; k.N[v] = turn(k.N[v], 2.5); z = k.P[k.F][:, :, 2]; k.kage = [np.where((k.lab == q) & (z.min(1) < .70) | (k.lab == p) & (z.max(1) > .40))[0]]; k.futa = ('Spine', 'Head', (0, .340, .478), 12)
def panda(k, g):
    b, s = k.part(-.0134, .0744, 1.0825), k.part(0, .1518, .8873); v = k.verts(s); v = v[k.P[v][:, 2] > 1.1]; c = np.array([.090, 1.105]); d = k.P[v][:, 1:]-c; r = np.linalg.norm(d, axis=1, keepdims=True); k.P[v, 1:] = c+d*np.minimum(1, .030/np.maximum(r, 1e-6))      # 棒の先: 横棒の中へ
    k.nuri = [(k.close(b, k.P0[v], .05), g['bar'], []), (k.close(s, k.P0[v], .05), g['stem'], [])]
def taiyo(k, g):
    r, b = k.part(.0017, 0, .3232), k.part(0, 0, .2376); v = k.verts(r); v = v[k.P[v][:, 2] > .34]; far = k.P0[v].copy(); k.P[v, :2] *= .5      # 下向きの光の先: 体の中へ
    k.nuri = [(k.close(b, far, .06), g['body'], [])]; k.moto = lambda p: p-np.array([0, 0, .245])
def haniwa(k, g): k.ude = ('LeftUpperArm', .4)
TEIRE = dict(yuenchi_bikkuri=bikkuri, yuenchi_cup=cup, yuenchi_coaster=coaster, yuenchi_kaeru=kaeru, yuenchi_panda=panda, kodai_hebi=hebi, kodai_taiyo=taiyo, kodai_haniwa=haniwa)

# ---------------------------------------------------------------- 直す
def coat(t, alt, i, p, N, edge, a, c5):
    """potteri._finish の coat と同じ塗り。(塗りの色, 色のない倍率)"""
    import irokae, potteri
    _, col, g, seed, _ = t.parts[i]; c2, mk, wr = alt.get(i, (None,)*3); c0 = np.clip((c2 or col)(p), 0, 1); f = potteri.wood(p, g, seed)*(mk(p) if mk else 1)
    e = np.clip((edge-.55)/.02, 0, 1)*(.55+.45*potteri.noise(p*26, 9))*(wr if wr is not None else t.wear[i]); return c0, irokae.shade(f, e, .96+.13*np.clip(N @ np.array([0, -.5, .87]), 0, 1), a, c5)
def yugami(f):      # 木目の倍率 f の、色ごとの効き方（potteri と同じ）
    return f[:, None]*(1-(1-f[:, None])*np.array([0, .25, .5]))
def kage(k, P, N, y, f, b, hide, S):
    """画素ごとの陰 (広い陰, 継ぎ目の陰)。hide: 影を数えない面"""
    from multiprocessing import get_context
    keep = np.setdiff1d(np.where(~np.isin(k.lab, k.limb))[0], hide); inv = np.full(len(k.F), -1); inv[keep] = np.arange(len(keep)); mix = lambda A: np.einsum('ij,ijk->ik', b, A[k.F[f]]); p, n = mix(P), mix(N); n /= np.linalg.norm(n, axis=1, keepdims=True)
    jobs = [(p[q], n[q], inv[f[q]], P[k.F[keep]], (.35, .05), S, 7) for q in np.array_split(np.arange(len(f)), len(f)//5000+1)]
    with get_context('spawn').Pool(min(4, os.cpu_count() or 1)) as pool: return np.concatenate(pool.map(ao, jobs, 1), 1), p, n

def choutsugai(j, bl, body, lid, at, most):
    """ふたの骨の動きを、胴から見て点 at を軸に回るだけに直す。前へ倒れる角度は most 度までに、なめらかに抑える"""
    nd = j['nodes']; no = {n.get('name'): i for i, n in enumerate(nd)}; up = {c: i for i, n in enumerate(nd) for c in n.get('children', [])}; sk = j['skins'][0]; at = np.array([at[0], at[2], -at[1]]); get = lambda i: (lambda a: np.frombuffer(bl[a['bufferView']], '<f4', a['count']*dict(NC, MAT4=16)[a['type']], a.get('byteOffset', 0)).reshape(a['count'], -1).astype(float))(j['accessors'][i])
    ib = get(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); B, L = no[body], no[lid]; bind = lambda q: ib[sk['joints'].index(q)]; chain = [L]
    while chain[-1] != B: chain.append(up[chain[-1]])
    def quat(m):      # 回転の行列 → 四元数 (x, y, z, w)
        w, v = np.linalg.eigh(np.array([[m[0, 0]-m[1, 1]-m[2, 2], 0, 0, 0], [m[0, 1]+m[1, 0], m[1, 1]-m[0, 0]-m[2, 2], 0, 0], [m[0, 2]+m[2, 0], m[1, 2]+m[2, 1], m[2, 2]-m[0, 0]-m[1, 1], 0], [m[2, 1]-m[1, 2], m[0, 2]-m[2, 0], m[1, 0]-m[0, 1], m.trace()]])/3); return v[:, -1]
    def mat(p, q, c): x, y, z, w = q/np.linalg.norm(q); m = np.eye(4); m[:3, :3] = np.array([[1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w)], [2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w)], [2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)]])*c; m[:3, 3] = p; return m
    def tasu(a, ty): bl.append(np.asarray(a, '<f4').tobytes()); j['bufferViews'].append(dict(buffer=0)); j['accessors'].append(dict(bufferView=len(bl)-1, componentType=5126, count=len(a), type=ty)); return len(j['accessors'])-1
    for an in j['animations']:
        ch = {(c['target']['node'], c['target']['path']): c for c in an['channels']}; sm = lambda q, p: an['samplers'][ch[q, p]['sampler']]; use = [sm(q, p) for q in chain[:-1] for p in ('translation', 'rotation', 'scale') if (q, p) in ch]; T = max((get(s['input'])[:, 0] for s in use), key=len); ti = next(s['input'] for s in use if len(get(s['input'])) == len(T))
        def val(q, p, t):
            if (q, p) not in ch: return np.array(nd[q].get(p, dict(translation=(0, 0, 0), rotation=(0, 0, 0, 1), scale=(1, 1, 1))[p]), float)
            x, y = get(sm(q, p)['input'])[:, 0], get(sm(q, p)['output']); i = int(np.clip(np.searchsorted(x, t+1e-6)-1, 0, len(x)-1)); return y[i]
        pos, rot = [], []
        for t in T:
            par = np.eye(4)      # 胴の骨から見た、ふたの骨の親
            for q in chain[-2:0:-1]: par = par @ mat(*(val(q, p, t) for p in ('translation', 'rotation', 'scale')))
            A = np.linalg.inv(bind(B)) @ par @ mat(*(val(L, p, t) for p in ('translation', 'rotation', 'scale'))) @ bind(L); r = A[:3, :3]/np.linalg.norm(A[:3, :3], axis=0)      # 胴に乗って見たときの、ふたの動き
            p = math.degrees(math.atan2(r[2, 1], r[2, 2])); d = math.radians((most*math.tanh(p/most) if p > 0 else p)-p); r = r @ np.array([[1, 0, 0], [0, math.cos(d), -math.sin(d)], [0, math.sin(d), math.cos(d)]]); W = np.eye(4); W[:3, :3] = r; W[:3, 3] = at-r @ at
            m = np.linalg.inv(par) @ bind(B) @ W @ np.linalg.inv(bind(L)); s = val(L, 'scale', t); q = quat(m[:3, :3]); q = q*(1 if not rot and q[3] >= 0 or rot and q @ rot[-1] >= 0 else -1); pos.append(m[:3, 3]); rot.append(q)
        for p, a, ty in (('translation', pos, 'VEC3'), ('rotation', rot, 'VEC4')): s = dict(input=ti, interpolation='LINEAR', output=tasu(a, ty)); an['samplers'].append(s); ch[L, p]['sampler'] = len(an['samplers'])-1
    print('ふたを、ちょうつがいの所で回るだけに直した動き', len(j['animations']))

def naosu(out, id, S=64):
    from PIL import Image; t, g = recipe(id); import irokae, sakka; f = lambda e: os.path.join(out, id+e); J = {v: read(f(v+'.glb')) for v in ('', '_sakka')}; k = Karada(id, *J['']); TEIRE[id](k, g); F = k.F
    # 絵の置き場所を分ける
    uv, G, src = k.uv.copy(), F.copy(), list(range(len(k.uv))); again = []
    for part, i in k.uv_move:
        piece, dup = kasanari(k.uv, F, k.faces(part)); moved = [q for p in piece for q in p]; keep = np.setdiff1d(np.arange(len(F)), moved); y, x = cover(k.uv, F, keep)[:2]; used = np.zeros((TEX, TEX), bool); used[y, x] = 1
        stay = np.zeros(len(uv), bool); stay[F[keep]] = 1; add = []
        for q, V, Z in oku(k.uv, F, piece, used):
            for v, z in zip(V, Z):
                n = v
                if stay[v]: n = len(src); src.append(v); add.append(z)
                else: uv[v] = z; stay[v] = 1
                c = G[q]; c[F[q] == v] = n; G[q] = c
        uv = np.r_[uv, np.array(add).reshape(-1, 2)]; yy, xx, kk, _ = cover(k.uv, F, k.faces(part)); hit = np.unique(kk[dup[yy, xx]]); again.append((np.union1d(moved, hit), i, [])); print(f'{id}: 絵を移した面 {len(moved)}（{len(piece)} まとまり）、塗り直す面 {len(again[-1][0])}')
    src = np.array(src); uv = uv.astype('<f4').astype(float); own = np.full((TEX, TEX), -1); Y, X, kk, _ = cover(uv, G, range(len(G))); own[Y, X] = kk
    P, N, k.P, k.N, P0, N0, k.F, F0 = k.P[src], k.N[src], k.P[src], k.N[src], k.P0[src], k.N0[src], G, F; done = []
    # 塗り直す
    w = k.w[src]; pt = pointiness(P0, N0, G, w); nu = {}
    for q, i, h in k.nuri+again:
        q = np.setdiff1d(q, [z for a in nu.values() for z in a[0]]) if nu else np.asarray(q); y, x, ff, b = cover(uv, G, q); a, p, n = kage(k, P, N, y, ff, b, h, 96); nu[len(nu)] = (q, i, y, x, k.moto(p), n, np.einsum('ij,ij->i', b, pt[G[ff]]), a); print(f'{id}: 塗り直した画素 {len(y)}')
    # 影の差だけを直す
    ks = []
    for q in k.kage:
        y, x, ff, b = cover(uv, G, q);
        a0, a1 = [kage(k, p, n, y, ff, b, [], S)[0] for p, n in ((P0, N0), (P, N))]; o = np.ones(len(y)); r = irokae.shade(o, o*0, o, *a1)/irokae.shade(o, o*0, o, *a0); m = np.abs(r-1).max(1) > .004; ks.append((y[m], x[m], r[m])); print(f'{id}: 影を直した画素 {m.sum()}')
    for v, alt in (('', {}), ('_sakka', t.alt)):
        j, bl = J[v]; iv = j['images'][0]['bufferView']; tex = Image.open(io.BytesIO(bl[iv])); icc = tex.info.get('icc_profile'); A, B, Z = [np.asarray(im.convert('RGB')).astype(float)/255 for im in (tex, Image.open(f(v+'_base.png')), Image.open(f(v+'_zone.png')))]; ch = np.zeros((TEX, TEX), bool)
        co = {q: irokae.unhex(h) for q, h in __import__('json').load(open(f(v+'_iro.json'))).items() if q in ('main', 'sub', 'wood', 'fixed')}
        for y, x, r in ks: B[y, x] = np.clip(B[y, x]*r, 0, 1); ch[y, x] = 1
        for q, i, y, x, p, n, ed, a in nu.values():
            c0, sh = coat(t, alt, i, p, n, ed, *a); bs, zn, cl = irokae.split(c0, sh, np.ones(len(y), bool), t.zones)
            for z in range(3): s = zn[:, z] > .5; bs[s] *= cl[irokae.ZONES[z]]/np.maximum(co[irokae.ZONES[z]], 1e-3)
            B[y, x], Z[y, x] = np.clip(bs, 0, 1), zn; ch[y, x] = 1
        for what, job in (('shiro', k.shiro), ('kesu', k.kesu if v else None)):
            if not job: continue
            part, i, lp, sel = job; y, x, ff, b = cover(uv, G, k.faces(part)); q = lp(np.einsum('ij,ijk->ik', b, P[G[ff]])); s = sel(q); y, x, q = y[s], x[s], q[s]; mk = alt.get(i, (None,)*3)[1]; import potteri; wd = potteri.wood(q, t.parts[i][2], t.parts[i][3])
            if what == 'shiro': s = Z[y, x, 2] < .5; new = np.ones(len(q))
            else: e = sakka.edge; sakka.edge = lambda d, *a: np.ones(len(d)); new = mk(q); sakka.edge = e; s = np.abs(mk(q)/new-1) > .002
            y, x = y[s], x[s]; B[y, x] = np.clip(B[y, x]*yugami(wd*new)[s]/yugami(wd*(mk(q) if mk else 1))[s], 0, 1); ch[y, x] = 1; print(f'{id}{v}: {dict(shiro="白木にした", kesu="線を消した")[what]}画素 {s.sum()}')
            if what == 'shiro': Z[y, x] = (0, 0, 1)
        A[ch] = irokae.compose(B, Z, co)[ch]
        if k.sub is not None:      # 元の色の見え方は変えず、塗る場所だけを替える
            y, x, _, _ = cover(uv, G, k.faces(k.sub)); s = Z[y, x].max(1) < .5; y, x = y[s], x[s]; B[y, x] *= co['fixed']/co['sub']; Z[y, x] = (0, 1, 0); ch[y, x] = 1; print(f'{id}{v}: サブの色に入れた画素 {s.sum()}')
        if ch.any():      # 面のない所は、近くの面の色で埋める。となりが前と同じ所は触らない
            old = np.full((TEX, TEX), -1); y, x, kk, _ = cover(k.uv, F0, range(len(F0))); old[y, x] = kk; ny, nx = nearest(own >= 0); my, mx = nearest(old >= 0); fill = (own < 0) & (ch[ny, nx] | (own[ny, nx] != old[my, mx]))
            for im in (A, B, Z): im[fill] = im[ny[fill], nx[fill]]
            pic = [Image.fromarray(np.round(im*255).astype(np.uint8)) for im in (A, B, Z)]; o = io.BytesIO(); pic[0].save(o, 'PNG', icc_profile=icc); bl[iv] = o.getvalue(); pic[1].save(f(v+'_base.png'), optimize=True); pic[2].save(f(v+'_zone.png'), optimize=True)
        ac, _ = mesh(j, bl); M = [m[src] for m in k.M[:5]]+[G.astype('<u2').reshape(-1, 1)]; M[2] = uv.astype('<f4'); mv = np.abs(P-P0).max(1) > 1e-7; back = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4')
        M[0], M[1] = M[0].copy(), M[1].copy(); M[0][mv], M[1][mv] = back(P)[mv], back(N)[mv]
        for a, m in zip(ac, M): a['count'] = len(m); bl[a['bufferView']] = m.tobytes()
        ac[0]['min'], ac[0]['max'] = [[float(z) for z in q] for q in (M[0].min(0), M[0].max(0))]
        if k.ude:      # 骨の回転を、基準の向きへ寄せる
            node = next(q for q, n in enumerate(j['nodes']) if n.get('name') == k.ude[0]); rest = np.array(j['nodes'][node].get('rotation', (0, 0, 0, 1)), float); seen = set()
            for an in j['animations']:
                for c in an['channels']:
                    ai = an['samplers'][c['sampler']]['output']
                    if c['target'] != dict(node=node, path='rotation') or ai in seen: continue
                    a = j['accessors'][ai]; vw = a['bufferView']; at = a.get('byteOffset', 0); q = np.frombuffer(bl[vw], '<f4', a['count']*4, at).reshape(-1, 4).astype(float); q = q*np.where(q@rest < 0, -1, 1)[:, None]; th = np.arccos(np.clip(q@rest, -1, 1))[:, None]; s = np.maximum(np.sin(th), 1e-9); u = k.ude[1]
                    q = np.where(th < 1e-5, q, rest*np.sin((1-u)*th)/s+q*np.sin(u*th)/s).astype('<f4'); b = bl[vw]; bl[vw] = b[:at]+q.tobytes()+b[at+len(q)*16:]; seen.add(ai)
            print(f'{id}: 動きを小さくした数 {len(seen)}')
        if k.futa: choutsugai(j, bl, *k.futa)
        write(f(v+'.glb'), j, bl)

if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in TEIRE: sys.exit(__doc__)
    naosu(sys.argv[1], sys.argv[2])
