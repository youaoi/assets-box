# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""動いている間の検査（全部の動き、全コマ）: 目が体に埋まる／離れるか、車輪が真円のままか、羽根が機体に当たるか。python moving.py x.glb…  （toys.py が書く x.lab.json を使う）"""
import bpy, sys, json, os, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
from check import frames
def run(f):
    L = json.load(open(f[:-4]+'.lab.json')); it = frames(f); _, F, R = next(it); kd = KDTree(len(R)); [kd.insert(Vector(p), i) for i, p in enumerate(R)]; kd.balance(); H = np.ptp(R[:,2]); n = os.path.basename(f)[:-4]
    ix = {g: np.array(sorted({i for p in P for _, i, d in kd.find_range(Vector(p), 2e-5)})) for g, P in L.items()}
    for g, P in L.items():
        if len(ix[g]) == 0: print('!! 見つからない', n, g)
    lab = np.zeros(len(R), object); [lab.__setitem__(v, g) for g, v in ix.items()]; fl = lab[F]
    if 'eye' in ix:
        e = np.all(fl == 'eye', 1); E, B = F[e], F[~e]; w = np.array([(a, b, 1-a-b) for a in np.linspace(.04,.92,6) for b in np.linspace(.04,.96-a,4)]); lo0 = None; worst = {}
        for nm, t, P in [('', 0, R), *it]:
            tr = BVHTree.FromPolygons([Vector(p) for p in P], B.tolist()); q = np.einsum('sk,fkx->fsx', w, P[E]).reshape(-1,3); h = []
            for p in q: l, m, _, d = tr.find_nearest(Vector(p)); h.append((Vector(p)-l).dot(m))
            h = np.array(h)/H*100; r = (h.min(), h.max(), (h <= 0).mean()*100)
            if lo0 is None: lo0 = r
            k = worst.setdefault(nm, [9, 0, 0]); k[0] = min(k[0], r[0]); k[1] = max(k[1], r[1]); k[2] = max(k[2], r[2])
        a = min(worst, key=lambda k: worst[k][0]); print(f'EYE {n} 止: 低{lo0[0]:.2f} 高{lo0[1]:.2f}  動: 低{worst[a][0]:.2f}({a}) 高{max(v[1] for v in worst.values()):.2f} 埋{max(v[2] for v in worst.values()):.0f}%', '' if worst[a][0] > 0 else {k: round(v[2]) for k, v in worst.items() if v[0] <= 0})
        return
    wh = [g for g in ix if g.startswith('wheel')]; pr = np.isin(lab, [g for g in ix if g.startswith('propeller')]); dev = 0; hit = {}; gap = 9
    for g in wh:
        Q = R[ix[g]]; c = (Q.min(0)+Q.max(0))/2; r = np.hypot(*(Q-c)[:,1:].T); big = r > r.max()*.97; print(f'WHEEL {n} {g} 半径 {r.max():.3f} 外周のばらつき {np.ptp(r[big])/r.max()*100:.1f}% 縦横 {np.ptp(Q[:,1]):.3f}x{np.ptp(Q[:,2]):.3f}')
    for nm, t, P in it:
        for g in wh:
            A = R[ix[g]]-R[ix[g]].mean(0); B = P[ix[g]]-P[ix[g]].mean(0); s = np.linalg.svd(np.linalg.lstsq(A, B, rcond=None)[0])[1]; dev = max(dev, s[0]/s[2]-1)      # 全体が同じ割合で縮む動き（whew、shy）は、ゆがみに数えない
        if pr.any():
            b = pr[F].all(1); far = ~pr[F].any(1) & ~np.isin(lab, ['nose', 'shaft'])[F].any(1)
            X = BVHTree.FromPolygons([Vector(p) for p in P], F[b].tolist()); body = F[far]; Y = BVHTree.FromPolygons([Vector(p) for p in P], body.tolist())
            if X.overlap(Y): hit[nm] = hit.get(nm, 0)+1
            gap = min(gap, min(Y.find_nearest(Vector(p))[3] for p in P[pr]))
    print(f'  {n} 動いている間の車輪のゆがみ {dev*100:.3f}%', f'羽根が当たるコマ {hit or "なし"} いちばん近い所 {gap:.3f}' if pr.any() else '')
for f in sys.argv[1:]: run(f)
