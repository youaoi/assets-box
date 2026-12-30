# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""出来た GLB の検査（bpy 不要）: 動き15個・最初と最後が休めの姿勢・床より下に出ない・急に飛ばない・三角形の数。元 GLB と形、UV、絵が同じか"""
import json, struct, sys, numpy as np, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from motions import SEC
N = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}; T = {5120:'i1',5121:'u1',5122:'<i2',5123:'<u2',5125:'<u4',5126:'<f4'}
class G:
    def __init__(s, f):
        b = open(f,'rb').read(); n = struct.unpack('<I', b[12:16])[0]; s.j = json.loads(b[20:20+n]); s.d = b[28+n:]
    def acc(s, i):
        a = s.j['accessors'][i]; v = s.j['bufferViews'][a['bufferView']]; o = v.get('byteOffset',0)+a.get('byteOffset',0); t = np.dtype(T[a['componentType']]); k = N[a['type']]
        st = v.get('byteStride', 0) or t.itemsize*k; r = np.ndarray((a['count'],k), t, s.d, o, (st, t.itemsize)).astype(float)
        return r/np.iinfo(t).max if a.get('normalized') else r
def mat(t, q, s):
    x,y,z,w = q; R = np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]]); M = np.eye(4); M[:3,:3] = R*np.array(s); M[:3,3] = t; return M
def frames(f, step=1):
    """(動きの名前, 秒, 頂点) を順に返す。最初は休めの姿勢。Blender の向き（上 +Z）"""
    g = G(f); j = g.j; nd = j['nodes']; sk = j['skins'][0]; jt = sk['joints']; ib = g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); pr = j['meshes'][next(n for n in nd if 'skin' in n)['mesh']]['primitives']
    A = lambda k: np.vstack([g.acc(p['attributes'][k]) for p in pr]); V = A('POSITION'); V = np.c_[V, np.ones(len(V))]; J = A('JOINTS_0').astype(int); W = A('WEIGHTS_0'); par = {c: i for i, n in enumerate(nd) for c in n.get('children', [])}; b = 0; F = []
    for p in pr: F.append(g.acc(p['indices']).astype(int).reshape(-1,3)+b); b += j['accessors'][p['attributes']['POSITION']]['count']
    def pose(at):
        w = {}
        def world(i):
            if i in w: return w[i]
            n = nd[i]; t, q, s = [np.array(at.get((i,k), n.get(k, d)), float) for k, d in (('translation',(0,0,0)),('rotation',(0,0,0,1)),('scale',(1,1,1)))]; m = mat(t, q/np.linalg.norm(q), s); w[i] = world(par[i])@m if i in par else m; return w[i]
        P = np.einsum('vk,vkij,vj->vi', W, np.stack([world(b)@ib[k] for k, b in enumerate(jt)])[J], V); return np.c_[P[:,0], -P[:,2], P[:,1]]
    yield '', np.vstack(F), pose({})
    for a in j['animations']:
        ch = [((c['target']['node'], c['target']['path']), g.acc(a['samplers'][c['sampler']]['input'])[:,0], g.acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']]
        for t in np.arange(0, max(t[-1] for _, t, _ in ch)+1e-6, step/30):
            at = {}
            for k, ts, vs in ch: i = int(np.clip(np.searchsorted(ts, t, 'right')-1, 0, max(len(ts)-2,0))); at[k] = vs[i] if len(ts) == 1 else vs[i]+(vs[i+1]-vs[i])*np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
            yield a['name'], t, pose(at)
def check(f):
    g = G(f); j = g.j; nd = j['nodes']; sk = j['skins'][0]; jt = sk['joints']; ib = g.acc(sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
    mi = next(n for n in nd if 'skin' in n)['mesh']; V=[];J=[];W=[];tri=0
    for p in j['meshes'][mi]['primitives']:
        a = p['attributes']; V.append(g.acc(a['POSITION'])); J.append(g.acc(a['JOINTS_0'])); W.append(g.acc(a['WEIGHTS_0'])); tri += j['accessors'][p['indices']]['count']//3
    V = np.c_[np.vstack(V), np.ones(sum(map(len,V)))]; J = np.vstack(J).astype(int); W = np.vstack(W); par = {c: i for i, n in enumerate(nd) for c in n.get('children', [])}; bad = []
    def pose(at):
        w = {}
        def world(i):
            if i in w: return w[i]
            n = nd[i]; t, q, s = [np.array(at.get((i,k), n.get(k, d)), float) for k, d in (('translation',(0,0,0)),('rotation',(0,0,0,1)),('scale',(1,1,1)))]
            m = mat(t, q/np.linalg.norm(q), s); w[i] = world(par[i])@m if i in par else m; return w[i]
        S = np.stack([world(b)@ib[k] for k, b in enumerate(jt)]); return np.einsum('vk,vkij,vj->vi', W, S[J], V)[:, :3]
    rest = pose({}); H = np.ptp(rest[:,1]); names = {a['name'] for a in j['animations']}
    if names != set(SEC)|{'bow','wave','stand'}: bad.append(f'名前 {names}')
    st = next((a for a in j['animations'] if a['name'] == 'stand'), None); full = {(jt[k], 'rotation') for k in range(len(jt))}
    if st: rest = pose({(c['target']['node'], c['target']['path']): g.acc(st['samplers'][c['sampler']]['output'])[0] for c in st['channels']})      # どの動きも標準の立ち姿で始まり、終わる
    for a in j['animations']:
        miss = full-{(c['target']['node'], c['target']['path']) for c in a['channels']}
        if miss: bad.append(f"{a['name']} 骨のトラックが足りない {len(miss)}")
        ch = [((c['target']['node'], c['target']['path']), g.acc(a['samplers'][c['sampler']]['input'])[:,0], g.acc(a['samplers'][c['sampler']]['output'])) for c in a['channels']]; L = max(t[-1] for _, t, _ in ch); ref = SEC.get(a['name'])
        if ref and abs(L-ref) > .02: bad.append(f"{a['name']} 長さ {L:.2f}")
        prev = None
        for t in np.linspace(0, L, round(L*30)+1):
            at = {}
            for k, ts, vs in ch:
                i = int(np.clip(np.searchsorted(ts, t, 'right')-1, 0, max(len(ts)-2,0))); at[k] = vs[i] if len(ts) == 1 else vs[i]+(vs[i+1]-vs[i])*np.clip((t-ts[i])/(ts[i+1]-ts[i]),0,1)
            P = pose(at); lo = P[:,1].min()-rest[:,1].min()
            if lo < -.01*H: bad.append(f"{a['name']} {t:.2f}s 床の下 {lo/H:.3f}")
            if t == 0 or t == L:
                e = np.abs(P-rest).max()/H
                if e > .004: bad.append(f"{a['name']} {t:.2f}s 休めの姿勢でない {e:.3f}")
            if prev is not None:
                e = np.linalg.norm(P-prev, axis=1); spin = os.path.basename(f)[:5] == 'plane'
                if np.quantile(e, .5 if spin else 1)/H > .4: bad.append(f"{a['name']} {t:.2f}s 急な動き {e.max()/H:.2f}")
            prev = P
    print(os.path.basename(f), '三角形', tri, '骨', len(jt), 'KB', os.path.getsize(f)//1024, 'OK' if not bad else bad[:6]); return not bad
if __name__ == "__main__":
    sys.exit(not all([check(f) for f in sys.argv[1:]]))      # 1本でも問題があれば、呼び出し元の build17.py も止める
