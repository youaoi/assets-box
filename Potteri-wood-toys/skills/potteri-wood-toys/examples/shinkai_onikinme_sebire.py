"""オニキンメの背びれの、黒い三角の穴を直す（numpy だけ。bpy は不要）。shinkai_onikinme.py が書き出しの最後に呼ぶ。
原因: ぎざぎざの深い板の横の面を、まん中の点から放射に張っている。前の谷のところはまん中から見通せず、1枚が折り返して裏返り、板の口が開いて中が見える。
直し方: 左右1枚ずつ、折り返した面のとなりとの対角線を張りかえる。新しい面は、もとの大きい方の面の中に収まるので、絵はそのまま使える。穴のふちに焼けていた影と、動くと見える黒い帯は、kage_naoshi.py で明るくする。三角形の数、骨、動き、色替え用のファイルは変えない。
使い方: python examples/shinkai_onikinme_sebire.py <出力フォルダ>   … GLB と base の2版を書き換える。もう直してある物には何もしない"""
import json, os, struct, sys
import numpy as np
ID = 'shinkai_onikinme'
MANNAKA, YAMA, TANI = (.7509, -.0888), ((.785, .055), (.789, .070)), ((.742, .009), (.743, -.006))      # 横の面のまん中の点、前の山、前の谷（GLB の座標の高さと前後。山と谷は、左右で少し違う）
TANI_TEN = [(.040, .742, .009), (-.047, .743, -.006), (-.021, .743, .020)]      # 谷の3点（影を明るくする所）

def naosu(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); d = bytearray(b); o = 28+n
    pr = j['meshes'][0]['primitives'][0]; at = pr['attributes']
    def arr(i, ty):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; w = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(d, ty, a['count']*w, o+v.get('byteOffset', 0)+a.get('byteOffset', 0)).reshape(-1, w)
    P, N, T = arr(at['POSITION'], '<f4'), arr(at['NORMAL'], '<f4'), arr(at['TEXCOORD_0'], '<f4'); F = arr(pr['indices'], {5123: '<u2', 5125: '<u4'}[j['accessors'][pr['indices']]['componentType']]).reshape(-1, 3)
    w = np.unique(np.round(P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); moved = []; is_ = lambda v, q: np.abs(P[v, 1:]-q).max() < .002
    for sd, yama, tani in zip((1, -1), YAMA, TANI):
        side = [k for k in np.where((P[F][:, :, 0]*sd > .03).all(1))[0] if any(is_(v, MANNAKA) for v in F[k])]
        ori = [k for k in side if any(is_(v, yama) for v in F[k]) and any(is_(v, tani) for v in F[k])]; oo = [k for k in side if any(is_(v, yama) for v in F[k]) and k not in ori]
        if not ori: continue
        if len(ori) != 1 or len(oo) != 1: raise SystemExit(f'{f}: 折り返した面が見つかりません（形が変わった）')
        s, g = ori[0], oo[0]; C = next(v for v in F[g] if is_(v, MANNAKA)); B = next(v for v in F[g] if is_(v, yama)); A = next(v for v in F[g] if v not in (B, C)); D0 = next(v for v in F[s] if is_(v, tani))
        D = next((v for v in F[s] if (F == v).sum() == 1), None)      # 折り返した面だけが使っている点を、新しい谷の点に使い回す
        if D is None: raise SystemExit(f'{f}: 使い回せる点がありません')
        q = np.linalg.lstsq(np.stack([P[A, 1:]-P[C, 1:], P[B, 1:]-P[C, 1:]], 1), P[D0, 1:]-P[C, 1:], rcond=None)[0]
        if q.min() < 0 or q.sum() > 1: raise SystemExit(f'{f}: 谷が、となりの面の中にありません')
        for x in [arr(i, '<f4') for k, i in at.items() if k in ('POSITION', 'NORMAL', 'WEIGHTS_0')]+[arr(at['JOINTS_0'], {5121: 'u1', 5123: '<u2'}[j['accessors'][at['JOINTS_0']]['componentType']])]: x[D] = x[D0]
        T[D] = T[C]+q[0]*(T[A]-T[C])+q[1]*(T[B]-T[C]); w[D] = w[D0]
        ring = list(F[g]); r = ring.index(C); a, b_ = ring[(r+1) % 3], ring[(r+2) % 3]      # 面の向き（C→a→b_）を保つ
        F[g], F[s] = ([C, A, D], [A, B, D]) if a == A else ([C, D, A], [D, B, A]); moved += [w[A], w[B], w[C], w[D]]
    if not moved: print(os.path.basename(f), 'もう直してある'); return False
    near = np.isin(w, moved); S = np.zeros((w.max()+1, 3)); Q = P.astype(float); L = lambda y: np.linalg.norm(y, axis=1, keepdims=True)+1e-15      # まわりの点の向きを、面の角の大きさで重みをつけて出し直す
    for k in range(3):
        a, u, v = Q[F[:, k]], Q[F[:, (k+1) % 3]]-Q[F[:, k]], Q[F[:, (k+2) % 3]]-Q[F[:, k]]; x = np.cross(u, v); np.add.at(S, w[F[:, k]], x/L(x)*np.arccos(np.clip((u*v).sum(1, keepdims=True)/L(u)/L(v), -1, 1)))
    new = (S/L(S))[w]; print(os.path.basename(f), '張りかえた面', len(moved)//2, '向きを出し直した点', int(near.sum()), 'ほかの点の向きの式とのずれ', round(float(np.median(np.abs(new-N)[~near])), 4)); N[near] = new[near]
    open(f, 'wb').write(d); return True

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    if all([naosu(os.path.join(sys.argv[1], ID+v+'.glb')) for v in ('', '_sakka')]):
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import kage_naoshi; kage_naoshi.naosu(sys.argv[1], ID, TANI_TEN)
