# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""動くと見える黒い帯を直す（numpy と pillow だけ。bpy は不要）。おもちゃのスクリプトが、書き出しの最後に呼ぶ。
原因: 陰は休めの姿で焼く。頭の下の首など、ほかの部品の中に隠れた所は真っ黒に焼け、首をかしげたり、お辞儀をしたりすると、縁のかたい黒い帯として出てくる。
直し方: 休めの姿でほかの部品の中に隠れている画素だけを、やわらかい陰の濃さ（KOSA）と、その濃さの所の色みに置きかえる。木目は残る。
休めで見えている画素（触れ合う線のすぐ外の細い幅を除く）、塗る場所の地図（zone）、色（iro）、形、骨、動きは変えない。目など固定の色の所も触らない。
使い方: python examples/kage_naoshi.py <フォルダ> <id>…   … 通常版と作家性版の base と、GLB の中の絵を書き換える。1体 20秒ほど"""
import io, json, os, struct, sys
import numpy as np
KOSA, SOTO, FUKASA = .68, (.012, .045), .30      # 影の濃さの下限（部品のふつうの明るさに対する比）、触れ合う線のすぐ外で一緒に直す幅と、その先でなだらかに元へ戻す幅、ほかの部品の中とみなす深さの上限
TY = {5121: 'u1', 5123: '<u2', 5125: '<u4', 5126: '<f4'}; NC = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}

def read(f):
    b = open(f, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); d = b[28+n:]
    return j, [d[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']] for v in j['bufferViews']]
def write(f, j, bl):
    o = b''
    for v, s in zip(j['bufferViews'], bl): o += b'\0'*(-len(o) % 4); v['byteOffset'] = len(o); v['byteLength'] = len(s); o += s
    o += b'\0'*(-len(o) % 4); j['buffers'][0]['byteLength'] = len(o); t = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode(); t += b' '*(-len(t) % 4)
    open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(o))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(o), b'BIN\0')+o)

def mesh(j, bl):
    """点、UV、面、面ごとの部品の番号、目の部品"""
    pr = j['meshes'][next(n for n in j['nodes'] if 'skin' in n)['mesh']]['primitives'][0]
    A = lambda i: (lambda a: np.frombuffer(bl[a['bufferView']], TY[a['componentType']], a['count']*NC[a['type']], a.get('byteOffset', 0)).reshape(a['count'], -1))(j['accessors'][i])
    P = A(pr['attributes']['POSITION']).astype(float); uv = A(pr['attributes']['TEXCOORD_0']).astype(float); F = A(pr['indices']).astype(int).reshape(-1, 3)
    w = np.unique(np.round(P*1e5).astype(int), axis=0, return_inverse=True)[1].ravel(); g = w[F]; lab = np.arange(w.max()+1)
    while True:
        m = lab[g].min(1); q = lab.copy()
        for k in range(3): np.minimum.at(q, g[:, k], m)
        q = q[q]
        if (q == lab).all(): break
        lab = q
    c = np.unique(lab, return_inverse=True)[1].ravel(); fc = c[g[:, 0]]; me = [k for k in range(c.max()+1) if (c == k).sum() <= 33 and (fc == k).sum() in (36, 48)]      # 目は裏のない円盤（16角か12角）
    return P, uv, F, fc, me
def cover(uv, F, S):
    """画素 → 面の番号（なければ -1）と、休めの姿での重心座標"""
    k_, bc = np.full((S, S), -1), np.zeros((S, S, 3))
    for k, t in enumerate(F):
        X, Y = uv[t].T*S; x0, x1, y0, y1 = max(0, int(X.min())), min(S, int(X.max())+1), max(0, int(Y.min())), min(S, int(Y.max())+1); D = (Y[1]-Y[2])*(X[0]-X[2])+(X[2]-X[1])*(Y[0]-Y[2])
        if abs(D) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        gx, gy = np.meshgrid(np.arange(x0, x1)+.5, np.arange(y0, y1)+.5); a = ((Y[1]-Y[2])*(gx-X[2])+(X[2]-X[1])*(gy-Y[2]))/D; b = ((Y[2]-Y[0])*(gx-X[2])+(X[0]-X[2])*(gy-Y[2]))/D; m = (a >= -1e-7) & (b >= -1e-7) & (a+b <= 1+1e-7)
        k_[y0:y1, x0:x1][m] = k; bc[y0:y1, x0:x1][m] = np.stack([a, b, 1-a-b], -1)[m]
    return k_, bc
def signed(p, T):
    """点 p から面 T までの、いちばん近い距離。面の裏側にいれば負"""
    a, b, c = T[:, 0], T[:, 1], T[:, 2]; n = np.cross(b-a, c-a); l = np.linalg.norm(n, axis=1); T, a, b, c, n = [x[l > 1e-10] for x in (T, a, b, c, n)]; n /= np.linalg.norm(n, axis=1, keepdims=True); p, a, b, c, n = [x.astype('f4') for x in (p, a, b, c, n)]; out = np.zeros(len(p))
    for i in range(0, len(p), 400):
        q = p[i:i+400, None]; h = ((q-a)*n).sum(-1); d = np.full(h.shape, 1e9); ins = np.ones(h.shape, bool)
        for u, v in ((a, b), (b, c), (c, a)):
            e = v-u; s = np.clip(((q-u)*e).sum(-1)/((e*e).sum(-1)+1e-15), 0, 1); d = np.minimum(d, ((q-u-e*s[..., None])**2).sum(-1)); ins &= (np.cross(np.broadcast_to(e, (q.shape[0],)+e.shape), q-u)*n).sum(-1) >= 0
        d = np.where(ins, h*h, d); m = d.min(1, keepdims=True); z = np.where(d <= m+1e-12, np.abs(h), -1).argmax(1); r = np.arange(len(z)); out[i:i+400] = np.sqrt(m[:, 0])*np.where(h[r, z] < 0, -1, 1)
    return out
def inside(p, pc, P, F, fc, me):
    """休めの姿で、ほかの部品の中に隠れている度合い（0〜1。触れ合う線の外へ、なだらかに 0 になる）"""
    o = np.zeros(len(p))
    for j in np.unique(fc):
        if j in me: continue
        T = P[F[fc == j]]; lo, hi = T.min((0, 1)), T.max((0, 1)); s = np.where((pc != j) & (o < 1) & (p > lo-SOTO[1]).all(1) & (p < hi+SOTO[1]).all(1))[0]
        if len(s): d = signed(p[s], T); o[s] = np.maximum(o[s], np.where(d > -FUKASA, np.clip((SOTO[1]-d)/(SOTO[1]-SOTO[0]), 0, 1), 0))
    return o
def blur(a, m, s=2.5):
    r = int(3*s); g = np.exp(-.5*(np.arange(-r, r+1)/s)**2); f = lambda x: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, x, g, 'same'), g, 'same'); return f(a*m)/np.maximum(f(m.astype(float)), 1e-9)

def naosu(out, ID, ten=()):
    """ten: 形を直して新しく見えるようになった所の点（GLB の座標）。その点を使う面は、隠れていた所と同じに扱う"""
    from PIL import Image
    f = lambda e: os.path.join(out, ID+e); P, uv, F, fc, me = mesh(*read(f('.glb'))); S = Image.open(f('_base.png')).size[0]; k, bc = cover(uv, F, S); M = k >= 0; part = np.where(M, fc[np.maximum(k, 0)], -1); known = {}; add = M & np.array([np.abs(P-q).max(1) < .002 for q in ten]).any(0)[F].any(1)[k] if len(ten) else ~M & M
    for v in ('', '_sakka'):
        if not os.path.exists(f(v+'.glb')) or (os.environ.get('STEP') == 'sakka' and not v): continue      # 作家性の段階では、できている通常版に触らない
        rgb = lambda im: np.asarray(im.convert('RGB')).astype(float)
        im = Image.open(f(v+'_base.png')); b = rgb(im); L = b@[.299, .587, .114]; z = rgb(Image.open(f(v+'_zone.png'))); zi = np.where(z.max(2) > 127, z.argmax(2), 3); key = np.where(M, part*4+zi, -1); r = np.ones((S, S)); areas = [(key == q, L >= np.percentile(L[key == q], 60)) for q in np.unique(key[M]) if q % 4 < 3]
        for w, hi in areas: r[w] = blur(L, w)[w]/max(1, L[w & hi].mean())      # 部品と塗る場所ごとに、ふつうの明るさ（明るい方から4割の平均）で割る
        y, x = np.where(M & (r < KOSA)); cell = np.stack([y//2, x//2, part[y, x]], 1); u, first, back = np.unique(cell, axis=0, return_index=True, return_inverse=True); t = [tuple(c) for c in u]; n = np.array([i for i, c in enumerate(t) if c not in known], int)      # 隠れているかは 2×2 画素ごとに調べる
        if len(n): yy, xx = y[first[n]], x[first[n]]; known.update(zip([t[i] for i in n], inside(np.einsum('ij,ijk->ik', bc[yy, xx], P[F[k[yy, xx]]]), part[yy, xx], P, F, fc, me)))
        W = np.zeros((S, S)); W[y, x] = np.array([known[c] for c in t])[back.ravel()] if len(t) else 0; W[add & (r < KOSA)] = 1; mix = np.clip((KOSA-r)/.25, 0, 1)[..., None]
        for w, _ in areas: W[w] = np.minimum(1, blur(W, w, 1.2)[w])
        H = (W > .01) & (r < KOSA)
        def fix(a):
            """木目の濃淡だけ残して、影の濃さと色みを置きかえる。面のすぐ外の余白は、となりの面の色で埋める（縮小した絵で黒がにじまないように。塗る場所が違う余白は、色替えで合わなくなるので触らない）"""
            o = a.copy()
            for w, hi in areas:
                h = H & w
                if not h.any(): continue
                g = np.stack([blur(a[..., c], w) for c in range(3)], -1)[h]; mid = w & (np.abs(r-KOSA) < .08) & (W < .5); ref = a[mid].mean(0) if mid.sum() > 300 else KOSA*a[w & hi].mean(0); goal = ref*mix[h]+g*(KOSA/np.maximum(r[h], .02))[:, None]*(1-mix[h]); o[h] += (goal*np.clip(a[h]/np.maximum(g, 1), .8, 1.25)-a[h])*W[h][:, None]
            m, near = M.copy(), H.copy()
            for _ in range(8):
                for d in ((0, 1), (1, 0), (0, -1), (-1, 0)): n = ~m & np.roll(m, d, (0, 1)); e = n & np.roll(near, d, (0, 1)) & (np.roll(zi, d, (0, 1)) == zi); o[e] = np.roll(o, d, (0, 1))[e]; near |= e; m |= n
            return Image.fromarray(np.clip(np.round(o), 0, 255).astype(np.uint8))
        j, bl = read(f(v+'.glb')); iv = j['images'][0]['bufferView']; tex = Image.open(io.BytesIO(bl[iv])); t = io.BytesIO(); fix(rgb(tex)).save(t, 'PNG', icc_profile=tex.info.get('icc_profile')); bl[iv] = t.getvalue(); write(f(v+'.glb'), j, bl); fix(b).save(f(v+'_base.png'), optimize=True)
        print(ID+v, '直した画素', int(H.sum()))

if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    for i in sys.argv[2:]: naosu(sys.argv[1], i)
