# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""どの型でも使う物: 体を読む、描く、題名を組む、丸の置き場所をさがす。"""
import argparse, glob, hashlib, itertools, pickle, time
from moderu import *
from kami import *
import dougu
from dougu import *
from PIL import ImageDraw
O = argparse.Namespace()          # daishi.py が入れる
MM = 30.                                                      # 3D の 1 = 30mm（z=0 の所で）
TOBU = ('bird_fly', 'plane')                                  # 飛んでいる姿なので、わざと浮かせる型
POSE = dict(stand=[('joy', .2), ('look', .25), ('fun', .35), ('idea', .35), ('wave', .4), ('stand', 0)], quad=[('look', .25), ('idea', .35), ('fun', .2), ('stand', 0)])
KAGE = dict(                                                  # 光の組: 上 横 下 の環境光、日（向き 色 強さ ぼけ）…
    hiru=(('dcecfa', .95), ('f3ece0', .72), ('b8a890', .45), [((-.5, .9, .9), 'fff2dc', 2.7, 7), ((.8, .8, -.8), 'fff6e0', 1.6, 8)]),
    yuu=(('c8a0a8', .75), ('f0c8a0', .70), ('90604a', .45), [((-.5, .75, 1), 'fff0dc', 2.4, 8), ((.7, .6, -.9), 'ffb070', 2.9, 6)]),
    yoru=(('5a6cb8', .9), ('8e96c8', .75), ('4a4a60', .5), [((-.55, .75, 1), 'fff0dc', 2.7, 8), ((.35, 1, -.9), 'b4ccff', 2.6, 6), ((-1, .5, -.6), 'b4ccff', 1., 10)]),
    umi=(('6ab0c8', .95), ('5a90b0', .80), ('2a4a6a', .55), [((-.4, 1, .9), 'f4fbff', 2.6, 8), ((.4, 1, -.8), '9fe0f0', 2.4, 6)]),
    neon=(('8a70b0', .80), ('a080a8', .75), ('503a58', .5), [((-.5, .8, 1), 'fff0e4', 2.6, 8), ((.9, .5, -.7), 'ff7aa8', 2.4, 7), ((-.9, .5, -.7), '6ac8ff', 2., 7)]))

def toru(b, w, h, cam, spp, ev=1., sat=1.15):
    """場面を描く。同じ場面は使い回す"""
    k = 4 if O.shitagaki else 1; spp = O.spp or (10 if O.shitagaki else spp); H = hashlib.sha1(pickle.dumps([w, h, k, cam, spp, [np.asarray(e).tolist() for e in b.env], b.suns, b.lamps])); [H.update(m.p.tobytes()+m.uv.tobytes()+repr({a: c for a, c in m.mat.items() if a != 'tex'}).encode()+(np.asarray(m.mat['tex']).tobytes() if m.mat.get('tex') is not None else b'')) for m, _ in b.ms]
    d = os.environ.get('GACHA_TMP', tempfile.gettempdir())+'/toru'; os.makedirs(d, exist_ok=True); f = f'{d}/{H.hexdigest()[:16]}.npz'
    if os.path.exists(f): z = np.load(f); r = [z[q].astype('f4') for q in 'cas']+[z['o']]
    else: r = b.draw(w//k, h//k, cam, spp); np.savez(f, c=r[0].astype('f2'), a=r[1].astype('f2'), s=r[2].astype('f2'), o=r[3].astype('i2'))
    c, a, s, o = r; rgb = shago(c.astype(float), a, ev, sat).astype('f4')
    if k > 1: rs = lambda x, m=Image.BILINEAR: np.asarray(Image.fromarray(x).resize((w, h), m)); rgb = np.stack([rs(rgb[..., i].copy()) for i in range(3)], -1); a = rs(a); s = rs(s); o = rs(o.astype('i4'), Image.NEAREST)
    return rgb, a, o, s

# ---- 体 ----
def yomu(D):
    """カテゴリのフォルダにいる体を全部読む。設計の tai に書いた値（namae yaw pose k）だけ上書きする"""
    R = f"{O.repo}/Potteri-wood-toys/toys/{D['category']}"; ids = sorted(os.path.basename(os.path.dirname(p)) for p in glob.glob(R+'/*/meta.json')); W_ = D.get('tai', {}); ng = [i for i in W_ if i not in ids]
    if ng: raise SystemExit(f'設計の tai に、フォルダにいない体があります: {ng}')
    T = []
    for n, i in enumerate(ids):
        m = json.load(open(f'{R}/{i}/meta.json')); t = dict(no=n+1, id=i, name=m['title'], sei=m['title'], rig=m['rig'], iro=hexc(json.load(open(f'{R}/{i}/{i}_sakka_iro.json'))['main'])); t.update({{'namae': 'name'}.get(a, a): b for a, b in W_.get(i, {}).items()}); p = POSE['stand' if t['rig'] == 'stand' else 'quad']; t['pose'] = tuple(t.get('pose') or p[n % len(p)]); g = Glb(f'{R}/{i}/{i}_sakka.glb'); st = g.pose('stand', 0).p.reshape(-1, 3); h = max(np.ptp(st[:, 1]), .62*np.hypot(np.ptp(st[:, 0]), np.ptp(st[:, 2]))); t['sc'] = h**-.55*t.get('k', 1); t['m'] = marumeru(g.pose(*t['pose'])); T.append(t)
    hb = [muki(t, 1)[1] for t in T]; me = 1.18*np.median(hb)       # 横に長い体だけが場所を取り、ほかが小さくなるのを防ぐ
    for t, h in zip(T, hb): t['sc'] *= min(1, me/h)
    hb = [muki(t, 1)[2] for t in T]; me = 1.15*np.median(hb)       # 縦に長い体も同じ
    for t, h in zip(T, hb): t['sc'] *= min(1, me/h)
    return T
def muki(t, x):
    """まん中へ少し向ける。四つ足・魚・乗り物は横顔が見えるまで回す"""
    y = t.get('yaw'); a = 16 if t['rig'] in ('stand', 'round', 'jelly', 'top', 'bird_perch') else 36
    if y is None: y = a*(1 if x < 0 or (x == 0 and t['no'] % 2) else -1)
    m = t['m'].move(yaw=y, scale=t['sc']); p = m.p.reshape(-1, 3); lo, hi = p.min(0), p.max(0); ue = .16 if t['rig'] in TOBU else 0                           # いちばん低い点を床に着ける
    return Mesh(m.p-np.array([(lo[0]+hi[0])/2, lo[1]-ue, (lo[2]+hi[2])/2*.7]), m.n, m.uv, m.mat), hi[0]-lo[0], hi[1]-lo[1]+ue
# ---- 題名 ----
def daimei_ji(D):
    """行ごとの字の並び。戻り: 字の一覧、題名の下の端 mm"""
    q = D['daimei']; f = q.get('f', 'potta'); y = q.get('y', 7.5); cs = []; ft = q.get('futosa', 3.2)
    for i, l in enumerate(q['gyo']):
        t, s = l[0], l[1]; x0 = l[2] if len(l) > 2 else 90; wd = []; ks = []
        for c in t: kn = 1. if '\u4e00' <= c <= '\u9fff' else q.get('kana', .88); b = font(f, s*kn).getbbox(c, anchor='ls'); wd.append((b[2]-b[0])/PX); ks.append(kn)
        gap = q.get('aida', 1.6); tot = sum(wd)+gap*(len(t)-1); hb = q.get('haba', 164)-2*ft
        if tot > hb: raise SystemExit(f'題名「{t}」が {tot:.0f}mm で、{hb:.0f}mm に入りません。大きさを {s*hb/tot:.1f} 以下にする')
        x = x0-tot/2; yc = y+ft+s*.5
        for j, c in enumerate(t):
            u = (x+wd[j]/2-x0)/80; k = q.get('kata', 'hane'); dy, rot = dict(hane=(((-1)**j)*s*.035, ((-1)**j)*-3.2), yama=(u*u*s*.55, -u*15), tani=(-u*u*s*.4, u*11), massugu=(0, 0))[k]; cs.append(dict(c=c, x=x+wd[j]/2, y=yc+dy, s=s*ks[j], rot=rot, f=f)); x += wd[j]+gap
        y += s*q.get('okuri', 1.12)
    return cs, max(c['y']+c['s']*.5 for c in cs)+ft+1.4

# ---- 「全◯種」の丸 ----
def oku(k, dm, fd, r):
    """題名・体・名前にかからない所をさがす。題名の右どなりに近いほどよい。戻り: まん中の x y"""
    s = HEN; q = W//s; o = 8.*dm[q//2::q, q//2::q]
    for t in k.tai: o = np.maximum(o, 5.*t['mask'][q//2::q, q//2::q])
    Y, X = np.mgrid[0:s, 0:s]+.5
    for x, y, w in fd: o[(abs(X-x) < w) & (abs(Y-y) < 3.4)] = 8
    d = np.hypot(np.minimum(X, s-X), np.minimum(Y, s-Y)) < r+1.6; c = np.fft.irfft2(np.fft.rfft2(o)*np.fft.rfft2(d.astype(float)), (s, s)); ys, xs = np.where(dm[q//2::q, q//2::q]); x1, y0, y1 = xs.max(), ys.min(), ys.max(); m = r+HAJI
    c = np.where(c < .5, 0, c)+.10*np.hypot((X-min(x1+r+2, s-m))*.8, Y-(y0+y1)/2); c[(X < m) | (X > s-m) | (Y < m) | (Y > s-m)] = 1e9; j, i = np.unravel_index(c.argmin(), c.shape); return i+.5, j+.5

# ---- 題名を枠に合わせる・塗る ----
KOU = ('gyo', 'f', 'y', 'haba', 'kana', 'kata', 'aida', 'okuri', 'iro', 'futosa', 'naga', 'kage', 'box', 'tate', 'katamuki', 'yose', 'shitate')
def tashikameru(D):
    am = [a for a in D['daimei'] if a not in KOU]
    if am: raise SystemExit(f'題名に使えない項目: {am}（副題や一言は入れない）')
def waku_ji(D, box, tate=False):
    """題名を枠 (x0,y0,x1,y1) いっぱいの大きさで組む。行は [文字, 大きさの割合]。tate なら縦書き（行は右から左へ）"""
    q = D['daimei']; box = q.get('box', box); tate = q.get('tate', tate); f = q.get('f', 'potta'); ft = q.get('futosa', 3.2); gap = q.get('aida', .07); ok = q.get('okuri', 1.06); x0, y0, x1, y1 = box; bw, bh = x1-x0-2*ft, y1-y0-2*ft-1.2; L = [(g[0], g[1] if len(g) > 1 else 1.) for g in q['gyo']]; kn = lambda c: 1. if '\u4e00' <= c <= '\u9fff' else q.get('kana', .9)
    hb = lambda c: (lambda b: (b[2]-b[0])/PX/40)(font(f, 40*kn(c)).getbbox(c, anchor='ls')); H = [w*(sum(kn(c) if tate else hb(c) for c in t)+gap*(len(t)-1)) for t, w in L]; Z = sum(w for _, w in L)+(ok-1)*(len(L)-1)*np.mean([w for _, w in L]); s = min((bh if tate else bw)/max(H), (bw if tate else bh)/Z); cs = []; cx, cy = (x0+x1)/2, (y0+y1)/2; p = -Z/2; ka = math.radians(q.get('katamuki', 0)); kt = q.get('kata', 'hane'); yo = q.get('yose', 'naka')
    for i, ((t, w), l) in enumerate(zip(L, H)):
        z = -l/2 if yo == 'naka' else -max(H)/2 if yo == 'hidari' or (yo == 'zure' and i == 0) else max(H)/2-l if yo == 'migi' or (yo == 'zure' and i == len(L)-1) else -l/2
        for j, c in enumerate(t):
            e = (kn(c) if tate else hb(c))*w; u = (z+e/2)/max(1e-6, max(H)/2); m = (-1)**j; dy, ro = dict(hane=(m*.032*w, m*-3.), yama=(u*u*.30*w, -u*9), tani=(-u*u*.25*w, u*8), massugu=(0, 0))[kt]; a, b = ((-(p+w/2), z+e/2) if tate else (z+e/2, p+w/2+dy)); a, b = a*s, b*s
            cs.append(dict(c=c, x=cx+a*math.cos(ka)-b*math.sin(ka), y=cy+a*math.sin(ka)+b*math.cos(ka), s=s*w*kn(c), rot=ro-math.degrees(ka)-(90 if tate and c == 'ー' else 0), f=f)); z += e+gap*w
        p += w*ok if i < len(L)-1 else w
    return cs
def nuru_daimei(k, D, cs):
    """shitate: futo 縁を2重にした太い字 / hanko べた塗りに固い影 / usui 縁1つ"""
    q = D['daimei']; c = q['iro']; ft = q.get('futosa', 3.2); n = q.get('naga', 1.5)
    S = dict(futo=[['kage', 0, 1.6, 1.6, '140c10', .5, ft], ['naga', 0, n, c[3], ft], ['fuchi', ft, c[3]], ['fuchi', ft*.5, c[2]], ['nuri', c[:2]], ['tsuya', .4, .3]],
             hanko=[['naga', n*1.1, n*1.1, c[3], ft*.5], ['fuchi', ft*.5, c[2]], ['nuri', c[:2]]], usui=[['kage', 0, .9, 1.2, '140c10', .35, ft*.5], ['fuchi', ft*.5, c[3]], ['nuri', c[:2]]])
    k.dm = k.daimei(cs, S[q.get('shitate', 'futo')])
def ji_mm(T, w, lo=3.5, hi=4.8):
    """全員の名前が幅 w に入る字の大きさ"""
    mm = min([hi]+[w/(font('maru', 10).getlength(t['name'])/PX/10+1.24) for t in T])
    if mm < lo: raise SystemExit(f"名前「{max(T, key=lambda t: font('maru', 10).getlength(t['name']))['name']}」が長く、{lo}mm の字で幅 {w:.0f}mm に入りません。tai の namae で短くする")
    return mm
def junban(T, seed=1):
    """隣どうしの色が似ない順に並べる"""
    g = np.random.default_rng(seed); best = None
    for _ in range(800):
        p = g.permutation(len(T)); s = min(np.linalg.norm(T[a]['iro']-T[b]['iro']) for a, b in zip(p, p[1:]))+.3*np.mean([np.linalg.norm(T[a]['iro']-T[b]['iro']) for a, b in zip(p, p[1:])])
        if best is None or s > best[0]: best = (s, p)
    return [T[i] for i in best[1]]
def mieru(k, ow, ids, cam):
    """体ごとに、見えている割合"""
    k.mieru = {}
    for n, m in ow.items(): im = Image.new('1', (540, 540)); dr = ImageDraw.Draw(im); P = utsusu(m.p.reshape(-1, 3), cam, 540, 540).reshape(-1, 3, 2); [dr.polygon([tuple(v) for v in t], fill=1) for t in P]; k.mieru[n] = (ids[2::4, 2::4] == n).sum()/max(1, np.asarray(im).sum())
