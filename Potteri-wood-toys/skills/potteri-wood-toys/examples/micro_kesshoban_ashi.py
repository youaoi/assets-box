"""血小板の足が、動きの途中（手をふる・たのしい）で体から離れて見えるのを直す（numpy だけ。bpy は不要）。micro_kesshoban.py が書き出しの最後に呼ぶ。
原因: 体の脚の先はとがっていて、足の丸の上に 0.026 しか入っていない。体がかたむくと抜けて、すき間から向こうが見える。
直し方: 足の丸の、いちばん上の4点（休めの姿では体の中か、そのすぐきわ）を UE へ動かして、体の中へ深く差しこむ。三角形の数、骨、動き、絵、色替え用のファイルは変えない。
使い方: python examples/micro_kesshoban_ashi.py <出力フォルダ>   … GLB の2版だけを書き換える。もう直してある物には何もしない"""
import json, os, struct, sys
import numpy as np
ID = 'micro_kesshoban'
MOTO, UE = .1535, (.022, .186, (-.024, .044))      # 直す前の高さ。直した後の、足の中心から横への幅、高さ、奥から手前（GLB の座標。高さが Y、手前が +Z）

def naosu(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); d = bytearray(b); o = 28+n
    pr = j['meshes'][0]['primitives'][0]; at = pr['attributes']
    def arr(i, ty, w):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; return np.frombuffer(d, ty, a['count']*{'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']], o+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, w)
    P, N, J = arr(at['POSITION'], '<f4', 3), arr(at['NORMAL'], '<f4', 3), arr(at['JOINTS_0'], 'u1', 4); F = arr(pr['indices'], {5123: '<u2', 5125: '<u4'}[j['accessors'][pr['indices']]['componentType']], 3).astype(int)
    nm = [j['nodes'][k]['name'] for k in j['skins'][0]['joints']]; foot = np.isin(J[:, 0], [nm.index('LeftLowerLeg'), nm.index('RightLowerLeg')]) & (P[:, 1] < .2)
    top = foot & (P[:, 1] > MOTO)
    if P[top, 1].min() > .18: print(os.path.basename(f), 'もう直してある'); return
    w = np.unique(np.round(P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel()
    if len(np.unique(w[top])) != 8: raise SystemExit(f'{f}: 足の上の点が8つ（左右4つずつ）ではありません（形が変わった）')
    c = np.sign(P[top, 0])*.150; z = P[top, 2] > .035; P[top] = np.stack([c+np.sign(P[top, 0]-c)*UE[0], np.full(top.sum(), UE[1]), np.where(z, UE[2][1], UE[2][0])], 1)
    # 動かした点と、そのとなりの点の向きを、面の角の大きさで重みをつけて出し直す
    near = np.isin(w, w[np.unique(F[top[F].any(1)])]); S = np.zeros((w.max()+1, 3)); Q = P.astype(float)
    for k in range(3):
        a, u, v = Q[F[:, k]], Q[F[:, (k+1) % 3]]-Q[F[:, k]], Q[F[:, (k+2) % 3]]-Q[F[:, k]]; x = np.cross(u, v); L = lambda y: np.linalg.norm(y, axis=1, keepdims=True)+1e-15
        np.add.at(S, w[F[:, k]], x/L(x)*np.arccos(np.clip((u*v).sum(1, keepdims=True)/L(u)/L(v), -1, 1)))
    N[near] = (S/(np.linalg.norm(S, axis=1, keepdims=True)+1e-15))[w[near]]
    open(f, 'wb').write(d); print(os.path.basename(f), '足の上の点', int(top.sum()), '向きを出し直した点', int(near.sum()))

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    for v in ('', '_sakka'): naosu(os.path.join(sys.argv[1], ID+v+'.glb'))
