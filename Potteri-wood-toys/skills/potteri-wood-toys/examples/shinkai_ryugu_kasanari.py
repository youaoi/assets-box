# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""リュウグウノツカイの絵の重なりを直す（numpy と pillow だけ。bpy は不要）。shinkai_ryugu.py が書き出しの最後に呼ぶ。
原因: とぐろは1本の管が2重に巻いているので、自動の展開では、上の段と下の段が絵の同じ場所に重なる。後から焼いた段の絵が、もう片方の段にも出る。
もう1つ、とぐろの終わりと胴の始まりは同じ道すじの管で、面がほぼ同じ所にある。互いの影が、交わる所に細いぎざぎざの線で焼けていた。
直し方: 形・骨・動きは変えない。重なる面だけを絵の空いた所へ移し（KIRE）、その面と、重なっていた相手の面を、同じ塗りの式で塗り直す。
とぐろと胴が同じ所にある面は、互いの影を数えずに塗り直し、とぐろの終わりの木目を胴の木目へなじませる。ほかの面の絵は1画素も変えない。
使い方: python examples/shinkai_ryugu_kasanari.py <出力フォルダ>   … 4コアで1〜2分。8ファイル（GLB・base・zone・iro の2版）のうち、GLB・base・zone を書き換える
面の番号は決まった形に対するもの。形を変えたときは止まるので、KIRE を決め直す"""
import hashlib, io, json, math, os, struct, sys, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', 'scripts'))
ID, TEX, SC, FORM = 'shinkai_ryugu', 1024, .92, 'f9f56c24c3ca288e'      # SC: 移した面の、絵の中での大きさ。FORM: 直す前の面と UV の印
PART, HIRE = {0: 'tail', 2: 'body'}, (1, 10)      # つながった面の番号（group）: とぐろ、胴、腕のひれ
KIRE = [      # (回す角度, 横へ, 縦へ, 面の番号)。画素の単位。とぐろの上下の面を4つずつに分けた8枚と、首の付け根の2面
    (210, 420.45, 1747.81, [88,89,96,100,101,108,201,214,219,226]),
    (0, 91.16, -117.6, [85,92,93,104,105,112,113,203,204,210,211,216,222,223,229]),
    (120, 1073.81, 810.0, [59,60,61,67,74,75,82,177,178,184,191,192,193,199,200]),
    (270, -368.7, 855.6, [4,5,11,15,16,21,124,130,135,139,140]),
    (285, -426.8, 896.37, [55,56,63,64,70,71,78,79,173,174,181,188,196,197]),
    (15, -1.41, -70.06, [8,13,14,17,18,23,126,127,132,142]),
    (180, 623.73, 1847.24, [24,25,31,38,39,47,48,146,150,151,157,165,166]),
    (285, -713.86, 1074.76, [28,34,35,42,43,51,52,148,149,154,160,161,169]),
    (330, -194.13, 632.97, [268,366]),
]

# ---------------------------------------------------------------- GLB
def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); d = b[28+n:]
    return j, [d[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']] for v in j['bufferViews']]
def write(f, j, bl):
    o = b''
    for v, s in zip(j['bufferViews'], bl): o += b'\0'*(-len(o) % 4); v['byteOffset'] = len(o); v['byteLength'] = len(s); o += s
    o += b'\0'*(-len(o) % 4); j['buffers'][0]['byteLength'] = len(o); t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(o))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(o), b'BIN\0')+o)
KEYS = ('POSITION', 'NORMAL', 'TEXCOORD_0', 'JOINTS_0', 'WEIGHTS_0'); TY = {5121: 'u1', 5123: '<u2', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}
def mesh(j, bl):
    pr = j['meshes'][0]['primitives'][0]; ids = [pr['attributes'][k] for k in KEYS]+[pr['indices']]; ac = [j['accessors'][i] for i in ids]
    return ac, [np.frombuffer(bl[a['bufferView']], TY[a['componentType']]).reshape(a['count'], NC[a['type']]) for a in ac]
def form(uv, F): return hashlib.sha256(uv.tobytes()+F.tobytes()).hexdigest()[:16]

# ---------------------------------------------------------------- 画素と面
def cover(uv, F, tris):
    """面が使う画素。(縦, 横, 面, 重心座標)"""
    o = []
    for k in tris:
        X, Y = uv[F[k]].T*TEX; x0, x1, y0, y1 = int(X.min()), int(X.max())+1, int(Y.min()), int(Y.max())+1; gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5)
        D = (Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(D) < 1e-9: continue
        a = ((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; b = ((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; m = (a >= 0) & (b >= 0) & (a+b <= 1)
        iy, ix = np.where(m); o.append((iy+y0, ix+x0, np.full(len(iy), k), np.stack([a[m], b[m], 1-a[m]-b[m]], 1)))
    return [np.concatenate(z) for z in zip(*o)]
def group(a, F, n):
    """つながった面の番号"""
    p = np.arange(n)
    while True:
        m = p[a[F]].min(1); q = p.copy()
        for c in range(3): np.minimum.at(q, p[a[F[:, c]]], m)
        q = q[q]
        if (q == p).all(): return np.unique(p[a[F[:, 0]]], return_inverse=True)[1].ravel()
        p = q
def nearest(known):
    """いちばん近い known の画素 (縦, 横)"""
    n = len(known); r = np.arange(n); up = np.where(known, r[:, None], -10**6); up = np.maximum.accumulate(up, 0); dn = np.where(known, r[:, None], 10**6); dn = np.minimum.accumulate(dn[::-1], 0)[::-1]
    ny = np.where(r[:, None]-up <= dn-r[:, None], up, dn); g = (ny-r[:, None]).astype(float)**2; iy, ix = np.zeros((n, n), int), np.zeros((n, n), int); D = (r[:, None]-r[None])**2
    for y in range(n): k = (g[y][None]+D).argmin(1); ix[y] = k; iy[y] = ny[y, k]
    return iy, ix

# ---------------------------------------------------------------- 焼き込み（potteri._finish と同じ式）
def pointiness(P, N, F, w):
    """Cycles の Pointiness。w: 同じ場所の点をまとめた番号"""
    n = w.max()+1; Q = np.zeros((n, 3)); Q[w] = P; V = np.zeros((n, 3)); np.add.at(V, w, N); V /= np.linalg.norm(V, axis=1, keepdims=True)+1e-12
    E = np.unique(np.sort(w[np.r_[F[:, :2], F[:, 1:], F[:, [2, 0]]]], 1), axis=0); E = E[E[:, 0] != E[:, 1]]; d = Q[E[:, 1]]-Q[E[:, 0]]; d /= np.linalg.norm(d, axis=1, keepdims=True)+1e-12
    A = np.zeros((n, 3)); c = np.zeros(n); np.add.at(A, E[:, 0], d); np.add.at(A, E[:, 1], -d); np.add.at(c, E.ravel(), 1)
    r = np.arccos(np.clip((V*(A/np.maximum(c, 1)[:, None])).sum(1), -1, 1))/np.pi; o = r.copy(); np.add.at(o, E[:, 0], r[E[:, 1]]); np.add.at(o, E[:, 1], r[E[:, 0]]); return (o/(c+1))[w]
def ao(a):
    """陰。余弦の重みの半球へ S 本飛ばし、dist より近くで面 T に当たらない割合。own: 自分の面の番号"""
    P, N, own, T, dist, S, seed = a; e1, e2, T0 = [x.astype(np.float32) for x in (T[:, 1]-T[:, 0], T[:, 2]-T[:, 0], T[:, 0])]; R = max(dist); out = np.zeros((len(dist), len(P))); rng = np.random.default_rng(seed); lo, hi = T.min(1), T.max(1)
    for i in range(0, len(P), 1000):
        s = slice(i, i+1000); p, n, w = P[s], N[s], own[s]; q = np.where((lo < p.max(0)+R).all(1) & (hi > p.min(0)-R).all(1))[0]; c = np.cross(e1[q], e2[q]); tv = (p[:, None]-T0[None, q]).astype(np.float32); num = np.einsum('ijk,jk->ij', tv, c); me = w[:, None] == q[None]
        h = np.where(np.abs(n[:, :1]) < .9, [[1., 0, 0]], [[0, 1., 0]]); u = np.cross(h, n); u /= np.linalg.norm(u, axis=1, keepdims=True); v = np.cross(n, u)
        sh = rng.random((2, len(p)))
        for k in range(S):      # 画素ごとにずらした、むらの少ない並び（R2 列）
            r1 = (sh[0]+k*.7548776662466927) % 1; r2 = (sh[1]+k*.5698402909980532) % 1*2*np.pi; r = np.sqrt(r1); d = (u*(r*np.cos(r2))[:, None]+v*(r*np.sin(r2))[:, None]+n*np.sqrt(1-r1)[:, None]).astype(np.float32)
            det = -(d@c.T); t = num/np.where(np.abs(det) < 1e-12, 1e-12, det); I, J = np.where((t > 1e-5) & (t < R) & ~me); dv = np.cross(tv[I, J], d[I]); D = det[I, J]
            uu = (e2[q[J]]*dv).sum(1)/D; vv = -(e1[q[J]]*dv).sum(1)/D; ok = (uu >= 0) & (vv >= 0) & (uu+vv <= 1); m = np.full(len(p), 1e9); np.minimum.at(m, I[ok], t[I, J][ok])
            for z, l in enumerate(dist): out[z, s] += m >= l
    return out/S
def coat(t, alt, k, p, N, edge, a, c5):
    """potteri._finish の coat と同じ塗り。(できあがりの色, 塗りの色, 色のない倍率)"""
    import irokae, potteri
    _, col, g, seed, _ = t.parts[k]; c2, mk, wr = alt.get(k, (None,)*3); c = np.clip((c2 or col)(p), 0, 1); c0 = c.copy(); f = potteri.wood(p, g, seed)*(mk(p) if mk else 1)
    c = c*f[:, None]*(1-(1-f[:, None])*np.array([0, .25, .5])); e = np.clip((edge-.55)/.02, 0, 1)*(.55+.45*potteri.noise(p*26, 9))*(wr if wr is not None else t.wear[k]); c = c+(np.clip(c*1.22+.05, 0, 1)-c)*(e*.8)[:, None]
    li = .96+.13*np.clip(N.dot(np.array([0, -.5, .87])), 0, 1); c = c*li[:, None]*(.55+.45*np.clip(a*1.15, 0, 1))[:, None]**np.array([.8, 1, 1.15])*(1-.42*np.clip(1-c5*1.08, 0, 1))[:, None]**np.array([.8, 1, 1.2])
    return np.clip(c, 0, 1), c0, irokae.shade(f, e, li, a, c5)

def twin(P, F, A, B, near=.03):
    """面の組 A のうち、B とほぼ同じ所にあって同じ向きの面"""
    nm = lambda k: (lambda n: n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12))(np.cross(P[F[k, 1]]-P[F[k, 0]], P[F[k, 2]]-P[F[k, 0]]))
    g = np.array([(i, j, 6-i-j) for i in range(7) for j in range(7-i)])/6; pt = lambda k: np.einsum('gi,kij->kgj', g, P[F[k]]); a, b, na, nb = pt(A), pt(B), nm(A), nm(B); o = np.zeros(len(A), bool)
    for z in range(len(B)): o |= (((a[:, :, None]-b[z][None, None])**2).sum(-1).min((1, 2)) < near**2) & (na@nb[z] > .6)
    return A[o]

def along(p, coil):
    """とぐろの道すじ（折れ線）の上の位置 0〜1"""
    A, B = coil[:-1], coil[1:]; d = B-A; u = np.clip(((p[:, None]-A)*d).sum(-1)/(d*d).sum(-1), 0, 1); k = (((A+d*u[..., None]-p[:, None])**2).sum(-1)).argmin(1); return (k+u[np.arange(len(p)), k])/len(d)
FADE = (.78, .92)      # とぐろの木目を、胴の木目へなじませる区間

def bake(uv0, uv, F, P, N, w, lab, moved, coil, S=96):
    """塗り直す画素と、その場所の値"""
    from multiprocessing import get_context
    iy, ix, _, _ = cover(uv0, F, range(len(F))); n = np.zeros((TEX, TEX), int); np.add.at(n, (iy, ix), 1)
    y, x, k, b = cover(uv, F, np.where(np.isin(lab, list(PART)))[0]); tl, bd = [np.where(lab == q)[0] for q in PART]; ct, cb = twin(P, F, tl, bd), twin(P, F, bd, tl); fd = tl[along(P[F[tl]].reshape(-1, 3), coil).reshape(-1, 3).max(1) > FADE[0]]; s = np.isin(k, np.r_[moved, ct, cb, fd]) | (n[y, x] > 1); y, x, k, b = y[s], x[s], k[s], b[s]
    mix = lambda A: np.einsum('ij,ijk->ik', b, A[F[k]]); p = mix(P); nn = mix(N); nn /= np.linalg.norm(nn, axis=1, keepdims=True); ed = np.einsum('ij,ij->i', b, pointiness(P, N, F, w)[F[k]])
    jobs = []
    for sel, no in ((np.isin(k, ct), cb), (np.isin(k, cb), ct), (~np.isin(k, np.r_[ct, cb]), [])):
        keep = np.setdiff1d(np.where(~np.isin(lab, HIRE))[0], no); inv = np.full(len(F), -1); inv[keep] = np.arange(len(keep)); o = np.where(sel)[0]; o = o[np.argsort(k[o], kind='stable')]      # 腕のひれは動くので、体に影を焼かない
        jobs += [(q, (p[q], nn[q], inv[k[q]], P[F[keep]], (.35, .05), S, 7)) for q in np.array_split(o, len(o)//5000+1)]
    with get_context('spawn').Pool(min(4, os.cpu_count() or 1)) as pool: r = pool.map(ao, [j for _, j in jobs], 1)
    a = np.zeros((2, len(p)))
    for (q, _), z in zip(jobs, r): a[:, q] = z
    print('同じ所にある面', len(ct), len(cb)); return y, x, k, p, nn, ed, a

def naosu(out, t=None, ids=None):
    """out の中のファイルを直す。t: 塗りの決まり（Toy）、ids: 部品の番号と道すじ {'tail','body','coil'}"""
    import irokae; from PIL import Image
    if t is None: t, ids = recipe()
    f = lambda e: os.path.join(out, ID+e); J = {v: read(f(v+'.glb')) for v in ('', '_sakka')}; ac, M = mesh(*J['']); F = M[5].astype(int).reshape(-1, 3); uv0 = M[2].astype(float)
    if form(M[2], M[5]) != FORM: raise SystemExit(ID+': 面の並びが、KIRE を決めたときと違います（もう直してあるか、形が変わった）')
    # 移す面の点を分ける。元の点の並びは残し、分かれた点を後ろへ足す
    uv = uv0.copy(); G = F.copy(); src = list(range(len(uv0))); moved = np.concatenate([q for *_, q in KIRE]); stay = np.zeros(len(uv0), bool); stay[F[np.setdiff1d(np.arange(len(F)), moved)]] = 1; uv = list(uv)
    for a, x, y, q in KIRE:
        r = math.radians(a); R = np.array([[math.cos(r), -math.sin(r)], [math.sin(r), math.cos(r)]])
        for v in np.unique(F[q]):
            z = (R@(uv0[v]*TEX)*SC+(x, y))/TEX; i = v
            if stay[v]: i = len(uv); uv.append(z); src.append(v)
            else: uv[v] = z; stay[v] = 1
            c = G[q]; c[F[q] == v] = i; G[q] = c
    uv = np.array(uv).astype('<f4'); src = np.array(src); B = [m[src] for m in M[:5]]; B[2] = uv; B.append(G.astype('<u2').reshape(-1, 1))
    P = np.c_[B[0][:, 0], -B[0][:, 2], B[0][:, 1]].astype(float); N = np.c_[B[1][:, 0], -B[1][:, 2], B[1][:, 1]].astype(float); w = np.unique(np.round(P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); lab = group(w, G, w.max()+1)
    uv = uv.astype(float); y, x, k, p, nn, ed, a = bake(uv0[src], uv, G, P, N, w, lab, moved, ids['coil']); print('塗り直した画素', len(y))
    own = np.full((TEX, TEX), -1); iy, ix, kk, _ = cover(uv, G, range(len(G))); own[iy, ix] = kk; old = np.full((TEX, TEX), -1); iy, ix, kk, _ = cover(uv0[src], G, range(len(G))); old[iy, ix] = kk
    ny, nx = nearest(own >= 0); my, mx = nearest(old >= 0); fill = (own < 0) & ((own[ny, nx] != old[my, mx]) | np.isin(own[ny, nx], moved))      # 面のない所は、近くの面の色で埋める。となりが前と同じ面の所は触らない
    for v, alt in (('', {}), ('_sakka', t.alt)):
        c, c0, sh = [np.zeros((len(y), 3)) for _ in range(3)]
        for part, nm in PART.items(): s = lab[k] == part; c[s], c0[s], sh[s] = coat(t, alt, ids[nm], p[s], nn[s], ed[s], a[0][s], a[1][s])
        z = (along(p, ids['coil'])-FADE[0])/(FADE[1]-FADE[0]); s = (lab[k] == 0) & (z > 0) & (p[:, 2] > .12); z = np.clip(z[s], 0, 1)[:, None]; z = z*z*(3-2*z)
        q = coat(t, alt, ids['body'], p[s], nn[s], ed[s], a[0][s], a[1][s]); c[s] += (q[0]-c[s])*z; sh[s] += (q[2]-sh[s])*z
        bs, zn, _ = irokae.split(c0, sh, np.ones(len(y), bool), t.zones); j, bl = J[v]; iv = j['images'][0]['bufferView']
        def put(im, val):
            A = np.asarray(im.convert('RGB')).copy(); A[y, x] = np.round(val*255).astype(np.uint8); A[fill] = A[ny[fill], nx[fill]]; return Image.fromarray(A)
        tex = Image.open(io.BytesIO(bl[iv])); o = io.BytesIO(); put(tex, c).save(o, 'PNG', icc_profile=tex.info.get('icc_profile'))
        for e, val in (('_base', bs), ('_zone', zn)): put(Image.open(f(v+e+'.png')), val).save(f(v+e+'.png'), optimize=True)
        ac, _ = mesh(j, bl); bl[iv] = o.getvalue()
        for q, m in zip(ac, B): q['count'] = len(m); bl[q['bufferView']] = m.tobytes()
        write(f(v+'.glb'), j, bl)

def recipe():
    """shinkai_ryugu.py の塗りの決まりだけを読む（形は作らない）"""
    for m, a in (('bpy', ()), ('bmesh', ()), ('mathutils', ('Vector', 'Matrix', 'Euler')), ('mathutils.bvhtree', ('BVHTree',))):
        q = types.ModuleType(m); [setattr(q, x, None) for x in a]; sys.modules.setdefault(m, q)
    import potteri
    class Rec:
        def __init__(s, n): s.parts, s.wear, s.alt, s.pair, s.zones = [], [], {}, set(), None
        def add(s, bm, col, mirror=False, grain='z', paint=False, wear=1., **_):
            i = len(s.parts); c = col if callable(col) else (lambda p, c=potteri.color(col): np.broadcast_to(c, p.shape).copy())
            for _ in range(1+mirror): s.parts.append((None, c, 'xyz'.index(grain), len(s.parts)*7.31, paint)); s.wear.append(wear)
            if mirror: s.pair.add(i)
            return i
        def eye(s, *a, **k): return s.add(None, 'ink', mirror=True, paint=True)
        paint, sakka = potteri.Toy.paint, potteri.Toy.sakka
        def build(s, *a, **k): pass
    keep = potteri.Toy, potteri.tube, potteri.ball; potteri.Toy = Rec; potteri.tube = potteri.ball = lambda *a, **k: None; g = {'__file__': os.path.join(HERE, ID+'.py'), '__name__': 'recipe'}
    try: exec(compile(open(g['__file__'], encoding='utf-8').read(), g['__file__'], 'exec'), g)
    finally: potteri.Toy, potteri.tube, potteri.ball = keep
    return g['t'], dict(tail=g['tail'], body=g['body'], coil=np.array(g['coil']))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    naosu(sys.argv[1])
