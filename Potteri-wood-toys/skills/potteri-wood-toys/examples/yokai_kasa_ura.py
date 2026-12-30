"""からかさの裏（白木）にもれた、表の紫とつぎあての黄色を白木に戻す（numpy と pillow だけ。bpy は不要）。作家性版だけ。
原因: 白木を残す線を高さだけで決めたので、線より高くなる裏の奥が、表と同じ色で塗られた。今の yokai_kasa.py は裏を必ず白木に塗るので、作り直すときは要らない。前に書き出したファイルを直すための道具。
直し方: 裏の、白木でない画素を、近くの白木の明るさで塗り直し、塗る場所の地図（zone）も白木にする。形、UV、骨、動き、縫い目は変えない。
使い方: python examples/yokai_kasa_ura.py <フォルダ>"""
import io, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kage_naoshi import read, write, mesh, cover, blur

def naosu(out):
    from PIL import Image
    f = lambda e: os.path.join(out, 'yokai_kasa_sakka'+e); rgb = lambda im: np.asarray(im.convert('RGB')).astype(float)
    j, bl = read(f('.glb')); P, uv, F, fc, me = mesh(j, bl); im = Image.open(f('_base.png')); b = rgb(im); S = im.size[0]; k, bc = cover(uv, F, S); M = k >= 0; q = np.bincount(fc).argmax()
    X = np.full((S, S, 3), 9.); X[M] = np.einsum('ij,ijk->ik', bc[M], P[F[k[M]]]); part = np.where(M, fc[np.maximum(k, 0)], -1); iv = j['images'][0]['bufferView']; tex = Image.open(io.BytesIO(bl[iv])); g = rgb(tex); z = rgb(Image.open(f('_zone.png')))
    ura = (part == q) & (np.hypot(X[..., 0], X[..., 2]) < .345) & (X[..., 1] < .40); wood = z[..., 2] > 127; w = ura & ~wood; src = ura & wood; n0 = int(w.sum())
    m = b.mean(2); u = m[w]/np.maximum(blur(m, w, 2)[w], 1); u = np.where(u < .7, u, np.clip(u, .94, 1.06)); t = src.astype(float)
    def fill(a):      # 白木の所だけを広くならした値
        o = np.zeros(int(w.sum())); left = np.ones(len(o), bool)
        for s in (6, 14, 32):
            r = int(3*s); G = np.exp(-.5*(np.arange(-r, r+1)/s)**2); c = lambda x: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, x, G, 'same'), G, 'same'); d = c(t)[w]; e = left & (d > G.sum()**2*.05); o[e] = c(a*t)[w][e]/d[e]; left &= ~e
        o[left] = a[src].mean(); return o
    for a in (b, g):
        for i in range(3): a[..., i][w] = fill(a[..., i])*u
    z[w] = 0, 0, 255; m = M.copy(); near = w.copy()
    for _ in range(8):      # 面のすぐ外の余白
        for d in ((0, 1), (1, 0), (0, -1), (-1, 0)):
            n = ~m & np.roll(m, d, (0, 1)); e = n & np.roll(near, d, (0, 1))
            for a in (b, g, z): a[e] = np.roll(a, d, (0, 1))[e]
            near |= e; m |= n
    fix = lambda a: Image.fromarray(np.clip(np.round(a), 0, 255).astype(np.uint8)); t = io.BytesIO(); fix(g).save(t, 'PNG', icc_profile=tex.info.get('icc_profile')); bl[iv] = t.getvalue(); write(f('.glb'), j, bl); fix(b).save(f('_base.png'), optimize=True); fix(z).save(f('_zone.png'), optimize=True); print('yokai_kasa_sakka 直した画素', n0)

if __name__ == '__main__':
    if len(sys.argv) != 2: sys.exit(__doc__)
    naosu(sys.argv[1])
