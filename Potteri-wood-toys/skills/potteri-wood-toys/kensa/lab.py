"""moving.py が読む目の位置（<名前>.lab.json）を GLB から作る。目は三角形48枚・頂点33個のかたまり。python kensa/lab.py x.glb…"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'first17'))
from check import frames
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
for f in sys.argv[1:]:
    _, F, R = next(frames(f)); u, w = np.unique(np.round(R*1e5).astype(int), axis=0, return_inverse=True); w = w.ravel(); g = w[F]; n = len(u)
    _, l = cc(coo_matrix((np.ones(len(g)*2), (np.r_[g[:,0],g[:,1]], np.r_[g[:,1],g[:,2]])), shape=(n, n)), directed=False)
    e = [k for k in range(l.max()+1) if (l == k).sum() == 33 and (l[g[:,0]] == k).sum() == 48]
    json.dump({'eye': R[np.isin(l[w], e)].tolist()} if e else {}, open(f[:-4]+'.lab.json', 'w')); print(os.path.basename(f), '目', len(e))
