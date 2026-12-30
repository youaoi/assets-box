# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""面の向き（法線）の乱れを直す（numpy と pillow だけ。bpy は不要）。おもちゃのスクリプトが、書き出しの最後に呼ぶ。
原因: 三角形を減らした角で、点の法線が、使っている面とまるで違う向きになることがある。明るさがそこだけ乱れ、陰もその向きで焼けるので、星形のしわや黒い切れ目に見える。
直し方: 指定した所（中心と半径の球の中の、1つの部品）の点だけ、法線を面の向きの平均に戻し、暗く焼けた画素を部品のふつうの明るさの何割か（下限）まで戻す。木目は残る。
点の数、位置、UV、骨、動き、zone、iro は変えない。
使い方: naosu(フォルダ, id, [((x, y, z), 半径, 明るさの下限), …])   … 座標は GLB（右 +X、上 +Y、手前 +Z）。いちばん近い点の部品だけを直す"""
import io, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kage_naoshi import read, write, mesh, cover, blur
LIM = .25      # 面の向きと法線の内積が、これより小さい角を乱れとみなす

def hosen(P, N, F, sel):
    T = P[F]; n = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True)+1e-15; w = np.zeros((len(P), 3)); low = lambda N: (lambda m: (np.minimum.at(m, F, np.einsum('ij,ikj->ik', n, N[F])), m)[1])(np.ones(len(P)))
    for c in range(3): a, b = T[:, (c+1) % 3]-T[:, c], T[:, (c+2) % 3]-T[:, c]; np.add.at(w, F[:, c], n*np.arccos(np.clip((a*b).sum(1)/(np.linalg.norm(a, axis=1)*np.linalg.norm(b, axis=1)+1e-15), -1, 1))[:, None])
    m = low(N); bad = sel & (m < LIM); o = N.copy(); o[bad] = w[bad]/(np.linalg.norm(w[bad], axis=1, keepdims=True)+1e-12); keep = bad & (low(o) > m); N = N.copy(); N[keep] = o[keep]; return N, int(keep.sum())

def naosu(out, ID, spots):
    from PIL import Image
    f = lambda e: os.path.join(out, ID+e); rgb = lambda im: np.asarray(im.convert('RGB')).astype(float)
    for v in ('', '_sakka'):
        j, bl = read(f(v+'.glb')); P, uv, F, fc, me = mesh(j, bl); ac = j['accessors'][j['meshes'][0]['primitives'][0]['attributes']['NORMAL']]; N = np.frombuffer(bl[ac['bufferView']], '<f4').reshape(-1, 3).astype(float); vc = np.zeros(len(P), int); vc[F] = fc[:, None]
        im = Image.open(f(v+'_base.png')); b = rgb(im); S = im.size[0]; k, bc = cover(uv, F, S); M = k >= 0; iv = j['images'][0]['bufferView']; tex = Image.open(io.BytesIO(bl[iv])); g = rgb(tex); z = rgb(Image.open(f(v+'_zone.png'))); zi = np.where(z.max(2) > 127, z.argmax(2), 3); near = np.zeros((S, S), bool); e = 0
        X = np.zeros((S, S, 3)); X[M] = np.einsum('ij,ijk->ik', bc[M], P[F[k[M]]]); part = np.where(M, fc[np.maximum(k, 0)], -1); L = b@[.299, .587, .114]
        for o, r, kosa in spots:
            d = np.linalg.norm(P-o, axis=1); q = vc[d.argmin()]; N, i = hosen(P, N, F, (vc == q) & (d < r)); e += i
            for y in range(4):
                w = (part == q) & (zi == y)
                if not w.any(): continue
                t = blur(L, w, 2)[w]/max(1, np.percentile(L[w], 70)); s = np.clip((r-np.linalg.norm(X[w]-o, axis=1))/(r*.35), 0, 1); h = np.clip((kosa-t)/.12, 0, 1)*s*s*(3-2*s)
                for a in (b, g):      # 暗い所は、部品のふつうの色×下限に置きかえ、木目の濃淡だけ残す
                    ref = a[w & (L >= np.percentile(L[w], 60))].mean(0); u = np.stack([blur(a[..., c], w, 2) for c in range(3)], -1)[w]; a[w] += (kosa*ref*np.clip(a[w].mean(1)/np.maximum(u.mean(1), 1), .9, 1.12)[:, None]-a[w])*h[:, None]
                near[w] |= h > 0
        m = M.copy(); nuri = int(near.sum())
        for y in (-2, -1, 0, 1, 2):      # 触っていない面のすぐ外の余白は、そのまま残す
            for x in (-2, -1, 0, 1, 2): m |= np.roll(M & ~near, (y, x), (0, 1))
        for _ in range(6):      # 面のすぐ外の余白（塗る場所が違う所は、色替えで合わなくなるので触らない）
            for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): n = ~m & np.roll(m, d, (0, 1)) & np.roll(near, d, (0, 1)) & (np.roll(zi, d, (0, 1)) == zi); b[n], g[n] = np.roll(b, d, (0, 1))[n], np.roll(g, d, (0, 1))[n]; near |= n; m |= n
        fix = lambda a: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8))
        t = io.BytesIO(); fix(g).save(t, 'PNG', icc_profile=tex.info.get('icc_profile')); bl[iv] = t.getvalue(); bl[ac['bufferView']] = N.astype('<f4').tobytes(); write(f(v+'.glb'), j, bl); fix(b).save(f(v+'_base.png'), optimize=True)
        print(ID+v, '直した点', e, '直した画素', nuri)
