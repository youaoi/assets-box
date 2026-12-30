# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""Potteri-wood-toys の色替え。numpy と pillow だけで動く（bpy は不要）。

絵を2枚に分ける。
  <名前>_base.png  色のない木目と陰影。明るさの倍率を 1/SCALE にして入れる
  <名前>_zone.png  塗る場所の地図。R=メイン G=サブ B=木地。どれでもない所（黒）は「固定」
色は <名前>_iro.json に、メイン・サブ・木地・固定の4つを持つ。
できあがり(sRGB) = base × SCALE × 塗る場所の色
塗りの色 = 木の色 ×(1-濃さ) + 絵の具の色 × 濃さ   （メインとサブだけ。木地と固定は濃さに関係なし）
"""
import json, struct, sys
import numpy as np
SCALE = 1.5
WOOD = np.array((244, 207, 163))/255        # 無塗装の木
INK = np.array((52, 40, 36))/255
COVER = 1.0                                 # 塗りの濃さの既定
ZONES = ('main', 'sub', 'wood')
hexs = lambda c: '%02x%02x%02x' % tuple(int(round(float(x)*255)) for x in c)
unhex = lambda h: np.array([int(h.lstrip('#')[i:i+2], 16) for i in (0, 2, 4)])/255

def shade(f, e, lit, ao, ac):
    """色のない倍率 (N,3)。f=木目 e=角の擦れ lit=上向き面の明るさ ao,ac=広い陰と継ぎ目の陰"""
    m = f[:, None]*(1-(1-f[:, None])*np.array([0, .25, .5]))*(1+.25*e)[:, None]*lit[:, None]
    return m*(.55+.45*np.clip(ao*1.15, 0, 1))[:, None]**np.array([.8, 1, 1.15])*(1-.42*np.clip(1-ac*1.08, 0, 1))[:, None]**np.array([.8, 1, 1.2])

def split(c0, sh, known, zones=None):
    """c0=陰影を付ける前の塗り色 (N,3)、sh=shade の結果。zones={'main':[色…],'sub':[色…],'wood':[色…]}。
    zones がなければ、広い順にメイン・サブ、白木を木地、目の黒を固定にする"""
    q = np.round(c0*255).astype(int); key = q @ np.array([65536, 256, 1]); u, n = np.unique(key[known], return_counts=True)
    cols = np.stack([u >> 16, u >> 8 & 255, u & 255], 1)/255; order = np.argsort(-n)
    near = lambda a, b: np.abs(np.asarray(a)-b).max() < .005
    if not zones:
        free = [cols[i] for i in order if not near(cols[i], WOOD) and not near(cols[i], INK)]
        zones = dict(main=free[:1], sub=free[1:2], wood=[WOOD])
    col = {z: np.asarray(zones[z][0], float) if zones.get(z) else (WOOD if z == 'wood' else np.asarray(zones['main'][0], float)) for z in ZONES}
    where = {int(k): next((z for z in ZONES if any(near(c, v) for v in zones.get(z, []))), 'fixed') for k, c in zip(u, cols)}
    fx = [c for k, c in zip(u, cols) if where[int(k)] == 'fixed']; col['fixed'] = np.max(fx, 0) if fx else INK
    base, mask = np.zeros_like(sh), np.zeros_like(sh)
    for k, c in zip(u, cols):
        s = known & (key == k); z = where[int(k)]
        base[s] = sh[s]*(c/np.maximum(col[z], 1e-3))/SCALE       # 同じ場所に2色あるときは、差を明るさに残す
        if z != 'fixed': mask[s] = np.eye(3)[ZONES.index(z)]
    return np.clip(base, 0, 1), mask, col

def compose(base, mask, col, cover=COVER):
    """できあがりの絵 (…,3) 0〜1 sRGB"""
    mix = lambda c: WOOD*(1-cover)+c*cover
    m = mask; w = m[..., :1]*mix(col['main'])+m[..., 1:2]*mix(col['sub'])+m[..., 2:]*col['wood']+np.clip(1-m.sum(-1, keepdims=True), 0, 1)*col['fixed']
    return np.clip(base*SCALE*w, 0, 1)

def save(path, base, mask, col):
    from PIL import Image
    im = lambda a: Image.fromarray(np.round(a*255).astype(np.uint8))
    im(base).save(path+'_base.png', optimize=True); im(mask).save(path+'_zone.png', optimize=True)
    json.dump(dict(scale=SCALE, cover=COVER, under=hexs(WOOD), **{k: hexs(v) for k, v in col.items()}), open(path+'_iro.json', 'w'), indent=1)

def swap_texture(src, img, out, mime='image/png'):
    """GLB の中の絵を入れ替える。img は絵の bytes"""
    b = open(src, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20+n]); d = b[28+n:]; iv = j['images'][0]['bufferView']; o = b''
    for i, v in enumerate(j['bufferViews']):
        s = img if i == iv else d[v.get('byteOffset', 0):v.get('byteOffset', 0)+v['byteLength']]
        o += b'\0'*(-len(o) % 4); v['byteOffset'] = len(o); v['byteLength'] = len(s); o += s
    o += b'\0'*(-len(o) % 4); j['images'][0]['mimeType'] = mime; j['buffers'][0]['byteLength'] = len(o); t = json.dumps(j).encode(); t += b' '*(-len(t) % 4)
    open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28+len(t)+len(o))+struct.pack('<I4s', len(t), b'JSON')+t+struct.pack('<I4s', len(o), b'BIN\0')+o)

if __name__ == '__main__':                  # python irokae.py out/bear out/bear_ao.glb main=5f7fa6 [sub=…] [wood=…] [cover=.8]
    import io; from PIL import Image
    if len(sys.argv) < 4: sys.exit('使い方: python irokae.py <フォルダ/名前> <出力.glb> main=5f7fa6 [sub=…] [wood=…] [cover=0.8]')
    p, out = sys.argv[1:3]; a = dict(x.split('=') for x in sys.argv[3:]); J = json.load(open(p+'_iro.json'))
    rd = lambda s: np.asarray(Image.open(p+s).convert('RGB'))/255
    r = compose(rd('_base.png'), rd('_zone.png'), {k: unhex(a.get(k, J[k])) for k in ('main', 'sub', 'wood', 'fixed')}, float(a.get('cover', J['cover'])))
    f = io.BytesIO(); Image.fromarray(np.round(r*255).astype(np.uint8)).save(f, 'PNG'); swap_texture(p+'.glb', f.getvalue(), out)
