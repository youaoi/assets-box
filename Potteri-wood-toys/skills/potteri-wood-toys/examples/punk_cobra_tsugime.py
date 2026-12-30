# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""コブラのとぐろの継ぎ目に出る、細いぎざぎざの黒い線を消す（numpy と pillow だけ。bpy は不要）。punk_cobra.py が書き出しの最後に呼ぶ。
原因: とぐろの下の段と上の段は、背中側で同じ道すじの管の端が重なっている。面がほぼ同じ所にあるので、互いの影が、交わる所に細い線で焼ける（shinkai_ryugu_kasanari.py の2つめの原因と同じ）。
直し方: 継ぎ目の近くで、相手の管の面とほぼ同じ所（TIKA より近い）か、その中に隠れている画素の陰だけを、すぐ隣の、離れた所の明るさから塗り直す。
木目、革のベルト、広い影は残る。形、UV、骨、動き、zone は変えない。
使い方: python examples/punk_cobra_tsugime.py <出力フォルダ>"""
import io, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kage_naoshi import read, write, mesh, cover, blur, signed
ID, O, R, TIKA = 'punk_cobra', (0, .17, -.24), .20, .022      # 継ぎ目の場所（GLB の座標）と、直す広さ、同じ所とみなす距離

def naosu(out):
    from PIL import Image
    f = lambda e: os.path.join(out, ID+e); rgb = lambda im: np.asarray(im.convert('RGB')).astype(float)
    for v in ('', '_sakka'):
        j, bl = read(f(v+'.glb')); P, uv, F, fc, me = mesh(j, bl); im = Image.open(f(v+'_base.png')); b = rgb(im); S = im.size[0]; k, bc = cover(uv, F, S); M = k >= 0; part = np.where(M, fc[np.maximum(k, 0)], -1)
        X = np.full((S, S, 3), 9.); X[M] = np.einsum('ij,ijk->ik', bc[M], P[F[k[M]]]); iv = j['images'][0]['bufferView']; tex = Image.open(io.BytesIO(bl[iv])); g = rgb(tex); z = rgb(Image.open(f(v+'_zone.png'))); zi = np.where(z.max(2) > 127, z.argmax(2), 3); near = np.zeros((S, S), bool)
        c = [q for q in np.unique(fc) if q not in me and (fc == q).sum() > 40 and np.linalg.norm(P[F[fc == q]].reshape(-1, 3)-O, axis=1).min() < .16 and P[F[fc == q]][..., 1].max() < .42]
        if len(c) != 2: raise SystemExit(ID+': とぐろの2つの部品が見つからない')
        d = np.full((S, S), 9.); ro = np.linalg.norm(X-O, axis=2); two = np.isin(part, c); w = two & (ro < R*1.6); L = b@[.299, .587, .114]
        for q, o in (c, c[::-1]): y, x = np.where(w & (part == q)); t = signed(X[y, x], P[F[fc == o]]); d[y, x] = np.where(t > -.25, t, 9)
        for e in np.unique(zi[w]):      # 塗る場所ごと（黄土色、革、白木）。2つの管で同じ明るさに塗るので、継ぎ目の両側がそろう
            H = w & (zi == e) & (d < TIKA) & (ro < R); src = w & (zi == e) & (d > TIKA*1.4)
            if not H.any(): continue
            if src.sum() < 200: src = w & (zi == e) & (L >= np.percentile(L[w & (zi == e)], 60))      # 革は、ほとんどが継ぎ目の近く
            u = np.where(src); pick = np.random.default_rng(1).permutation(len(u[0]))[:3000]; u = u[0][pick], u[1][pick]; D = ((X[H][:, None]-X[u][None])**2).sum(-1).astype('f4'); W = 1/(D+4e-4)**2; W /= W.sum(1, keepdims=True); s = np.clip((TIKA-d[H])/(TIKA*.4), 0, 1)[:, None]
            for a in (b, g): m = sum(blur(a.mean(2), (part == q) & (zi == e), 1.5)*(part == q) for q in c); q_ = np.stack([blur(a[..., i], two & (zi == e), 1.5) for i in range(3)], -1); a[H] += (W@q_[u]*np.clip(a[H].mean(1)/np.maximum(m[H], 1), .94, 1.02)[:, None]-a[H])*s
            near |= H
        m = M.copy(); n0 = int(near.sum())
        for y in (-2, -1, 0, 1, 2):      # 触っていない面のすぐ外の余白は、そのまま残す
            for x in (-2, -1, 0, 1, 2): m |= np.roll(M & ~near, (y, x), (0, 1))
        for _ in range(6):      # 面のすぐ外の余白（塗る場所が違う所は、色替えで合わなくなるので触らない）
            for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): n = ~m & np.roll(m, d, (0, 1)) & np.roll(near, d, (0, 1)) & (np.roll(zi, d, (0, 1)) == zi); b[n], g[n] = np.roll(b, d, (0, 1))[n], np.roll(g, d, (0, 1))[n]; near |= n; m |= n
        fix = lambda a: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)); t = io.BytesIO(); fix(g).save(t, 'PNG', icc_profile=tex.info.get('icc_profile')); bl[iv] = t.getvalue(); write(f(v+'.glb'), j, bl); fix(b).save(f(v+'_base.png'), optimize=True); print(ID+v, '部品', c, '直した画素', n0)

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    naosu(sys.argv[1])
