# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""毒とお墓のおもちゃのうち4体の、形と焼き込みの乱れを直す（numpy と pillow だけ。bpy は不要）。各おもちゃのスクリプトが書き出しの最後に呼ぶ。
hakaba_banken  首輪が、隠れた面を消す処理と三角形を減らす処理で裂け、正面から中が見えていた。16角のきれいな輪に置きかえる（上と下はふた）
poison_kinoko  つばの下のふちに、細い三角の焼きむらが黒い点で出ていた。かさの中に隠れる柄の上だけ陰が付かず、かさが傾くと白い円に見えていた
poison_mandrake 葉のふちに、四角や三角の暗い焼きむらが出ていた
hakaba_rousoku ろうのたれの曲がり目で、絵の同じ場所を2つの面が使い、ぎざぎざの黒いしみが出ていた。まわりの色で埋める
黒い点と焼きむらの原因: 板のふちの細い面は、なめらかにした法線が面とほぼ直角になる。その法線で陰を焼くと、半分が自分の面に当たって暗くなる。面そのものの法線で陰を取り直す。
骨と動きは変えない。首輪のほかは形も変えない。
使い方: python examples/dokuhaka_naosu.py <出力フォルダ> <id>   … 1体1分ほど。GLB・base・zone を書き換える
面の印（FORM）が合わないときは止まる（もう直してあるか、形が変わった）"""
import io, math, os, sys, types
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, p) for p in (HERE, os.path.join(HERE, '..', 'scripts'))]
import irokae
import shinkai_ryugu_kasanari as K
TEX, VER = K.TEX, ('', '_sakka')
FORM = dict(hakaba_banken='08b4eec697b8d666', poison_kinoko='fd132c83dcd67e41', poison_mandrake='f179afb1740c5e7d', hakaba_rousoku='725417feb52fd219')

def engine():
    """塗りの式だけを使う（形は作らない）ので、bpy がなければ空の代わりを置く"""
    for m, a in (('bpy', ()), ('bmesh', ()), ('mathutils', ('Vector', 'Matrix', 'Euler')), ('mathutils.bvhtree', ('BVHTree',))):
        try: __import__(m)
        except ImportError: q = types.ModuleType(m); [setattr(q, x, None) for x in a]; sys.modules[m] = q
    import potteri, sakka; return potteri, sakka
rot = lambda ax, d: (lambda c, s: np.array(dict(x=[[1,0,0],[0,c,-s],[0,s,c]], y=[[c,0,s],[0,1,0],[-s,0,c]], z=[[c,-s,0],[s,c,0],[0,0,1]])[ax]))(math.cos(math.radians(d)), math.sin(math.radians(d)))

class Omocha:
    """2つの版をまとめて読み、書く。P・N は Blender の向き（正面 -Y、上 +Z）、lab はつながった面の番号"""
    def __init__(s, out, ID):
        from PIL import Image
        s.f = lambda e: os.path.join(out, ID+e); s.J = {v: K.read(s.f(v+'.glb')) for v in VER}; _, s.M = K.mesh(*s.J['']); s.M = [m.copy() for m in s.M]
        if K.form(s.M[2], s.M[5]) != FORM[ID]: raise SystemExit(f'{ID}: 面の並びが、直しを決めたときと違います（もう直してあるか、形が変わった） {K.form(s.M[2], s.M[5])}')
        rd = lambda e: np.asarray(Image.open(s.f(e+'.png')).convert('RGB')).copy(); s.base = {v: rd(v+'_base') for v in VER}; s.zone = {v: rd(v+'_zone') for v in VER}; s.tex = {}; s.icc = {}
        for v in VER: j, bl = s.J[v]; im = Image.open(io.BytesIO(bl[j['images'][0]['bufferView']])); s.tex[v] = np.asarray(im.convert('RGB')).copy(); s.icc[v] = im.info.get('icc_profile')
        s.touched = np.zeros((TEX, TEX), bool); s.derive()
    def derive(s):
        s.F = s.M[5].astype(int).reshape(-1, 3); s.uv = s.M[2].astype(float); b = lambda a: np.c_[a[:, 0], -a[:, 2], a[:, 1]].astype(float); s.P, s.N = b(s.M[0]), b(s.M[1])
        s.w = np.unique(np.round(s.P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); s.lab = K.group(s.w, s.F, s.w.max()+1)
        g = np.cross(s.P[s.F[:, 1]]-s.P[s.F[:, 0]], s.P[s.F[:, 2]]-s.P[s.F[:, 0]]); s.G = g/(np.linalg.norm(g, axis=1, keepdims=True)+1e-15)
    def pixels(s, tris):
        y, x, k, b = K.cover(s.uv, s.F, tris); u = np.unique(y*TEX+x, return_index=True)[1]; y, x, k, b = y[u], x[u], k[u], b[u]; m = lambda A: np.einsum('ij,ijk->ik', b, A[s.F[k]]); n = m(s.N); return y, x, k, m(s.P), n/(np.linalg.norm(n, axis=1, keepdims=True)+1e-12), np.einsum('ij,ij->i', b, K.pointiness(s.P, s.N, s.F, s.w)[s.F[k]])
    def ao(s, y, x, p, n, k, hide=(), S=64, step=2):
        """陰。step 画素おきに求めて、同じ面の中でぼかしてつなぐ"""
        from multiprocessing import get_context
        keep = np.where(~np.isin(s.lab, hide))[0]; inv = np.full(len(s.F), -1); inv[keep] = np.arange(len(keep)); T = s.P[s.F[keep]]; o = np.where(((y % step == 0) & (x % step == 0)) | (np.bincount(k)[k] < 200))[0]; o = o[np.argsort(k[o], kind='stable')]; r = np.zeros((2, len(p)))
        jobs = [(q, (p[q], n[q], inv[k[q]], T, (.35, .05), S, 7)) for q in np.array_split(o, len(o)//1000+1)]
        with get_context('spawn').Pool(min(4, os.cpu_count() or 1)) as pool:
            for (q, _), z in zip(jobs, pool.map(K.ao, [j for _, j in jobs], 1)): r[:, q] = z
        g = np.exp(-.5*(np.arange(-5, 6)/1.6)**2); f = lambda A: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, A, g, 'same'), g, 'same')
        for t in np.unique(k):
            q = np.where(k == t)[0]; y0, x0 = y[q].min(), x[q].min(); sh = (max(11, y[q].max()-y0+1), max(11, x[q].max()-x0+1)); W = np.zeros(sh); h = q[np.isin(q, o)]; W[y[h]-y0, x[h]-x0] = 1; d = np.maximum(f(W), 1e-6)
            for z in (0, 1): A = np.zeros(sh); A[y[h]-y0, x[h]-x0] = r[z, h]; r[z, q] = ((f(A)+1e-4*r[z, h].mean())/(d+1e-4))[y[q]-y0, x[q]-x0]      # 近くに求めた画素がない角は、面の平均
        return r
    def put(s, v, y, x, base=None, zone=None):
        """画素を書く。GLB の絵は、色替えと同じ式で base と zone から作る"""
        import json; J = json.load(open(s.f(v+'_iro.json'))); q = lambda a: np.round(np.clip(a, 0, 1)*255).astype(np.uint8)
        if zone is not None: s.zone[v][y, x] = q(zone)
        if base is not None: s.base[v][y, x] = q(base)
        s.tex[v][y, x] = q(irokae.compose(s.base[v][y, x]/255, s.zone[v][y, x]/255, {k: irokae.unhex(J[k]) for k in ('main', 'sub', 'wood', 'fixed')})); s.touched[y, x] = 1
    def save(s, old=None):
        """面のない所のうち、変えた面のまわりだけを近い色で埋めて書く。old: 前の版の、面のあった画素"""
        from PIL import Image
        own = np.zeros((TEX, TEX), bool); iy, ix, _, _ = K.cover(s.uv, s.F, range(len(s.F))); own[iy, ix] = 1; own |= s.touched; ny, nx = K.nearest(own); yy, xx = np.mgrid[:TEX, :TEX]
        fill = ~own & (s.touched[ny, nx] | (old if old is not None else False)) & (np.hypot(ny-yy, nx-xx) < 60)
        for v in VER:
            for A in (s.base[v], s.zone[v], s.tex[v]): A[fill] = A[ny[fill], nx[fill]]
            for e, A in (('_base', s.base[v]), ('_zone', s.zone[v])): Image.fromarray(A).save(s.f(v+e+'.png'), optimize=True)
            o = io.BytesIO(); Image.fromarray(s.tex[v]).save(o, 'PNG', icc_profile=s.icc[v]); j, bl = s.J[v]; ac, _ = K.mesh(j, bl); bl[j['images'][0]['bufferView']] = o.getvalue()
            for a, m in zip(ac, s.M):
                a['count'] = len(m); bl[a['bufferView']] = m.tobytes()
                if 'min' in a and a['type'] == 'VEC3': a['min'], a['max'] = [float(q) for q in m.min(0)], [float(q) for q in m.max(0)]
            K.write(s.f(v+'.glb'), j, bl)

def light(n, a, f, e):
    """焼き込みと同じ陰影の倍率（base の値）"""
    return irokae.shade(f, e, .96+.13*np.clip(n.dot(np.array([0, -.5, .87])), 0, 1), a[0], a[1])/irokae.SCALE
def rub(pt, edge, wear): return np.clip((edge-.55)/.02, 0, 1)*(.55+.45*pt.noise)*wear

def fuchi(s, comps, local, grain, seed, marks, hide=(), lim=.55, z0=-9):
    """法線が面とずれている細い面だけ、面そのものの法線で陰を取り直す。local(部品, 点)=その部品の座標、marks: {版: {部品: 明るさの倍率の関数}}"""
    pt, _ = engine(); T = np.where(np.isin(s.lab, comps))[0]; ng = np.einsum('kij,kj->ki', s.N[s.F[T]], s.G[T]); T = T[(ng.min(1) < lim) & (s.P[s.F[T]][:, :, 2].max(1) > z0)]
    y, x, k, p, n, ed = s.pixels(T); m = n+s.G[k]*1.5; m /= np.linalg.norm(m, axis=1, keepdims=True); m = np.where((np.einsum('ij,ij->i', n, s.G[k]) < .8)[:, None], s.G[k], m); a = s.ao(y, x, p, m, k, hide)
    for v in VER:
        b = np.zeros((len(y), 3))
        for c in comps:
            q = s.lab[k] == c
            if not q.any(): continue
            l = local(c, p[q]); f = pt.wood(l, grain(c), seed(c)); mk = marks.get(v, {}).get(c); f = f*mk(l) if mk else f; b[q] = light(n[q], a[:, q], f, np.zeros(q.sum()))
        s.put(v, y, x, b)
    # 塗り直した面のすぐ外に残る、黒いふちの画素。となりの色にそろえる
    A = np.zeros((TEX, TEX), bool); A[y, x] = 1; ny, nx = K.nearest(A); Y, X, _, _, _, _ = s.pixels(np.where(np.isin(s.lab, comps))[0]); q = ~A[Y, X] & (np.hypot(ny[Y, X]-Y, nx[Y, X]-X) < 2.9); Y, X = Y[q], X[q]
    for v in VER:
        B = s.base[v].astype(float); q = B[Y, X].mean(1) < .7*B[ny[Y, X], nx[Y, X]].mean(1); a, b_ = Y[q], X[q]; s.put(v, a, b_, B[ny[a, b_], nx[a, b_]]/255)
    print('陰を取り直した面', len(T), '画素', len(y))

# ---------------------------------------------------------------- 三つ首の番犬: 首輪を作り直す
def banken(s, C=11, seg=16):
    pt, _ = engine(); old = np.zeros((TEX, TEX), bool); T = np.where(s.lab == C)[0]; iy, ix, _, _ = K.cover(s.uv, s.F, T); old[iy, ix] = 1
    bone = {tuple(np.r_[s.M[3][i], s.M[4][i]]) for i in np.unique(s.F[T])}; assert len(bone) == 1      # 首輪は1本の骨だけで動く
    jt, wt = s.M[3][s.F[T[0], 0]], s.M[4][s.F[T[0], 0]]; R, at = rot('x', 14), np.array([0, -.110, .505-LIFT])
    keep = np.where(s.lab != C)[0]; use = np.unique(s.F[keep]); mp = np.full(len(s.P), -1); mp[use] = np.arange(len(use)); F = mp[s.F[keep]]; M = [m[use] for m in s.M[:5]]
    # 絵の空き。首輪の前の場所も使う
    free = np.ones((TEX, TEX), bool); iy, ix, _, _ = K.cover(s.uv, s.F, keep); free[iy, ix] = 0
    for _ in range(4): q = free.copy(); q[1:] &= free[:-1]; q[:-1] &= free[1:]; q[:, 1:] &= free[:, :-1]; q[:, :-1] &= free[:, 1:]; free = q
    free[:3] = free[-3:] = 0; free[:, :3] = free[:, -3:] = 0
    def spot(w, h):
        c = np.pad(np.cumsum(np.cumsum(free, 0), 1), ((1, 0), (1, 0))); S = c[h:, w:]-c[:-h, w:]-c[h:, :-w]+c[:-h, :-w]; q = np.argwhere(S == w*h)
        if not len(q): return None
        y, x = q[0]; free[y:y+h, x:x+w] = 0; return x, y
    A = np.linspace(0, 2*math.pi, seg, endpoint=False); prof = [(.250, -.035), (.262, 0), (.250, .035)]; ring = lambda r, z: np.stack([r*np.sin(A), -r*np.cos(A), np.full(seg, z)], 1); rs = [ring(*q) for q in prof]
    V, U, Q, L = [], [], [], []      # 点（部品の座標）、絵の場所、三角形
    def poly(pts, uv, tri): o = len(V); V.extend(pts); U.extend(uv); Q.extend([[o+i for i in t] for t in tri])
    for r, sc, up in ((rs[2], 330, 1), (rs[0], 330, 0)):       # 上と下のふた
        while True:
            w = int(.50*sc)+3; c = spot(w, w)
            if c: break
            sc *= .93
        poly(r, np.stack([c[0]+1.5+(r[:, 0]+.25)*sc, c[1]+1.5+(.25-r[:, 1])*sc], 1), [(0, i, i+1) if up else (0, i+1, i) for i in range(1, seg-1)]); print('ふたの細かさ', round(sc))
    n, st, H, sc = 4, 2*.262*math.sin(math.pi/seg), .0371, 330
    for g in range(0, seg, n):      # 横の帯を4つに分ける
        z = sc
        while True:
            w, h = int(st*n*z)+3, int(2*H*z)+3; c = spot(w, h); turn = False
            if not c: c = spot(h, w); turn = True
            if c: break
            z *= .93
        pts, uv = [], []
        for k in range(3):
            for i in range(n+1): pts.append(rs[k][(g+i) % seg]); a, b = 1.5+i*st*z, 1.5+(2-k)*H*z; uv.append((c[0]+b, c[1]+a) if turn else (c[0]+a, c[1]+b))
        poly(pts, uv, [t for k in range(2) for i in range(n) for t in ((k*(n+1)+i, k*(n+1)+i+1, (k+1)*(n+1)+i+1), (k*(n+1)+i, (k+1)*(n+1)+i+1, (k+1)*(n+1)+i))]); print('帯の細かさ', round(z), turn)
    V, U, Q = np.array(V), np.array(U)/TEX, np.array(Q); P = V@R.T+at; g = np.cross(P[Q[:, 1]]-P[Q[:, 0]], P[Q[:, 2]]-P[Q[:, 0]]); w = np.unique(np.round(P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
    nn = np.zeros((w.max()+1, 3)); [np.add.at(nn, w[Q[:, c]], g) for c in range(3)]; N = nn[w]; N /= np.linalg.norm(N, axis=1, keepdims=True)
    sd = np.repeat(np.arange(len(V)) >= 2*seg, 1); N[sd] = ((V[sd]*[1, 1, 0])/np.linalg.norm(V[sd][:, :2], axis=1, keepdims=True)*.93+np.c_[np.zeros((sd.sum(), 2)), np.sign(np.round(V[sd][:, 2], 4))*.36])@R.T; N[sd] /= np.linalg.norm(N[sd], axis=1, keepdims=True)
    N[:seg] = R@[0, 0, 1]; N[seg:2*seg] = R@[0, 0, -1]; gl = lambda a: np.c_[a[:, 0], a[:, 2], -a[:, 1]].astype('<f4'); o = len(M[0])
    s.M = [np.r_[M[0], gl(P)], np.r_[M[1], gl(N)], np.r_[M[2], U.astype('<f4')], np.r_[M[3], np.repeat(jt[None], len(V), 0)], np.r_[M[4], np.repeat(wt[None], len(V), 0)], np.r_[F, Q+o].astype(s.M[5].dtype).reshape(-1, 1)]; s.derive()
    T = np.arange(len(F), len(s.F)); assert (np.einsum('ij,ij->i', s.G[T], s.N[s.F[T]].mean(1)) > .5).all(); y, x, k, p, n_, ed = s.pixels(T); own = np.unique(s.lab[T]); assert len(own) == 1
    a = s.ao(y, x, p, n_, k); a = np.stack([np.maximum(a[0], .45), np.maximum(a[1], .62)])      # 頭が動くと見える所が、真っ黒にならないように
    l = (p-at)@R; rim = np.exp(-(np.minimum(np.abs(np.abs(l[:, 2])-.035)+np.abs(np.hypot(l[:, 0], l[:, 1])-.247), 1)/.006)**2); f = pt.wood(l, 0, SEED); b = light(n_, a, f, rim*(.55+.45*pt.noise(l*26, 9))*.3)
    for v in VER: s.put(v, y, x, b, np.tile([0., 1., 0.], (len(y), 1)))
    s.save(old)
LIFT, SEED = .0108, 17*7.31      # 足元を床に合わせた分、首輪の部品番号から決まる木目の種

# ---------------------------------------------------------------- ベニテングタケ
def kinoko(s, lift=.0076):
    pt, _ = engine(); fuchi(s, [2], lambda c, p: p+[0, 0, lift-.255], lambda c: 2, lambda c: 4*7.31, {}, hide=(1, 8))
    # かさの中に隠れる柄の上。かさの下の面より上の画素に、入口と同じ濃さの陰を付ける
    y, x, k, p, n, _ = s.pixels(np.where(s.lab == 3)[0]); f = pt.wood(p+[0, 0, lift-.35], 0, 0.); one = np.ones((2, len(p))); r = (s.base[''][y, x]/255/light(n, one, f, np.zeros(len(p)))).mean(1)      # いまの陰の濃さ
    ins = (p[:, 2] > .561) & (r > .80); A = np.zeros((TEX, TEX), bool); A[y[ins], x[ins]] = 1
    for _ in range(3): B = A.copy(); B[1:] |= A[:-1]; B[:-1] |= A[1:]; B[:, 1:] |= A[:, :-1]; B[:, :-1] |= A[:, 1:]; A = B
    q = A[y, x] & (p[:, 2] > .50); a = np.stack([np.full(q.sum(), .27), np.full(q.sum(), .52)]); b = light(n[q], a, f[q], np.zeros(q.sum())); print('かさの中の画素', q.sum())
    for v in VER: s.put(v, y[q], x[q], b)
    s.save()

# ---------------------------------------------------------------- マンドラゴラ
def mandrake(s, lift=.004):
    pt, sk = engine(); LF = [((20, 34, 1), 10), ((92, 40, .95), 11), ((165, 34, 1), 12), ((232, 62, .9), 13), ((308, 62, .9), 14)]; G = pt.C(124, 140, 86)
    def loc(j, p): (yaw, el, _), _ = LF[j]; return ((p+[0, 0, lift]-[0, .02, .92])@rot('z', yaw)-[.02, 0, 0])@(rot('y', -el)@rot('x', 90))
    who = {}
    for c in range(s.lab.max()+1):
        q = s.P[np.unique(s.F[s.lab == c])]
        if q[:, 2].min() < .85 or np.ptp(q, 0).max() < .2: continue
        d = [np.abs(loc(j, q)[:, 1]).max() for j in range(5)]; who[c] = int(np.argmin(d)); print('葉', c, who[c], np.round(d, 3))
    assert sorted(who.values()) == [0, 1, 2, 3, 4]; mk = sk.leave(G, sk.end(0, .33, -1))[1]
    fuchi(s, list(who), lambda c, p: loc(who[c], p), lambda c: 0, lambda c: LF[who[c]][1]*7.31, {'_sakka': {c: mk for c, j in who.items() if j != 2}}); s.save()

# ---------------------------------------------------------------- お供えのろうそく
def rousoku(s, box=(100, 112, 134, 140), C=6):
    """絵の重なり（たれの曲がり目）の黒い所を、まわりの明るさをなめらかにつないで埋める"""
    x0, y0, x1, y1 = box; own = np.zeros((TEX, TEX), bool); Y, X, _, _ = K.cover(s.uv, s.F, np.where(s.lab == C)[0]); own[Y, X] = 1; own = own[y0:y1, x0:x1]; g = np.exp(-.5*(np.arange(-9, 10)/3.)**2)
    f = lambda A: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, A, g, 'same'), g, 'same')
    for v in VER:
        B = s.base[v][y0:y1, x0:x1].astype(float); L = B.mean(2); bad = own & (L < .80*np.median(L[own])); D = bad.copy()
        for _ in range(2): E = D.copy(); E[1:] |= D[:-1]; E[:-1] |= D[1:]; E[:, 1:] |= D[:, :-1]; E[:, :-1] |= D[:, 1:]; D = E
        ok = own & ~D; w = np.maximum(f(ok.astype(float)), 1e-9); y, x = np.where(D); s.put(v, y+y0, x+x0, np.stack([(f(B[..., c]*ok)/w)[y, x] for c in range(3)], 1)/255); print('埋めた画素', len(y))
    s.save()

def naosu(out, ID):
    s = Omocha(out, ID); dict(hakaba_banken=banken, poison_kinoko=kinoko, poison_mandrake=mandrake, hakaba_rousoku=rousoku)[ID](s)
if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[2] not in FORM: sys.exit(__doc__)
    naosu(*sys.argv[1:])
