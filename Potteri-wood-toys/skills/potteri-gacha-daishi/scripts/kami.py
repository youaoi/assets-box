# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""台紙の紙: 寸法、文字、題名、札。長さはすべて mm（左上が 0,0）。置いた物を全部記録し、検査に使う。"""
import glob, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from moderu import hexc, lin

# ---- 固定のサイズ（全部の型で同じ。変えない）----
HEN = 180          # 1辺 mm（正方形）
PX = 12            # 1mm の画素 → 2160×2160
NURI = 0           # ゲーム内で使うので塗り足しなし（印刷するなら 3）
ANZEN = 4          # 題名の内側 mm
HAJI = 5           # 名前の札、体、「全◯種」の丸を端からあける mm（60画素。画面で角が切れても欠けない）
MOJI = 3.4         # 文字の最小 mm
W = (HEN+2*NURI)*PX
px = lambda v: v*PX
co = lambda v: (v+NURI)*PX

FD = os.environ.get('GACHA_FONTS', os.path.expanduser('~/gacha-fonts'))
FONT = dict(potta='potta-one-japanese-400-normal.woff2', dela='dela-gothic-one-japanese-400-normal.woff2', reggae='reggae-one-japanese-400-normal.woff2', rock='rocknroll-one-japanese-400-normal.woff2',
            maru='MPLUSRounded1c-ExtraBold.ttf')
_f = {}
def font(n, mm):
    k = (n, round(mm*PX))
    if k not in _f:
        g = glob.glob(f'{FD}/**/{FONT[n]}', recursive=True)
        if not g: raise SystemExit(f'フォント {FONT[n]} が {FD} にありません')
        _f[k] = ImageFont.truetype(g[0], k[1])
    return _f[k]
def noise(h, w, cell, seed=0):
    g = np.random.default_rng(seed).normal(size=(max(2, h//cell+2), max(2, w//cell+2))); return np.asarray(Image.fromarray(g.astype('f4')).resize((w, h), Image.BICUBIC))

def hikaku(a, b): x, y = (float(lin(c) @ [.2126, .7152, .0722])+.05 for c in (a, b)); return max(x, y)/min(x, y)

def umeru(M, mm2):
    """ふちの中に残る小さな穴（mm2 より狭い所）を埋める"""
    q = 4; im = Image.fromarray(np.where(M[::q, ::q] > .5, 1, 0).astype('u1')).copy(); ImageDraw.floodfill(im, (0, 0), 1); a = np.asarray(im).copy(); f = np.zeros_like(a); no = 2
    while (a == 0).any() and no < 200:
        y, x = np.argwhere(a == 0)[0]; im = Image.fromarray(a).copy(); ImageDraw.floodfill(im, (int(x), int(y)), no); a = np.asarray(im).copy(); t = a == no; f |= (t.sum()*(q/PX)**2 < mm2) & t; no += 1
    return np.maximum(M, np.asarray(Image.fromarray(f.astype('u1')*255).filter(ImageFilter.MaxFilter(5)).resize((W, W)), 'f4')/255) if f.any() else M
class Kami:
    def __init__(s, col='ffffff'):
        s.c = np.ones((W, W, 3), 'f4')*hexc(col).astype('f4'); s.moji = []; s.tai = []; s.waku = []; yy, xx = np.mgrid[0:W, 0:W].astype('f4'); s.X = (xx+.5)/PX-NURI; s.Y = (yy+.5)/PX-NURI
    # 塗る
    def nuru(s, m, col, al=1., at=(0, 0)):
        """m: 0〜1 のマスク。col: 色か (H,W,3)"""
        x, y = int(at[0]), int(at[1]); h, w = m.shape; x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x+w, W), min(y+h, W)
        if x1 <= x0 or y1 <= y0: return
        sl = (slice(y0-y, y1-y), slice(x0-x, x1-x)); q = (m[sl]*al)[..., None]; c = hexc(col) if isinstance(col, str) else np.asarray(col); c = c[sl] if c.ndim == 3 else c; r = s.c[y0:y1, x0:x1]; s.c[y0:y1, x0:x1] = r*(1-q)+c*q
    def kata(s, fn, box, col, al=1., boke=0):
        """fn(draw, f) を 3 倍の細かさで描いて塗る。box は mm。f(x)=その中の画素"""
        x0, y0, x1, y1 = box; X0, Y0 = math.floor(co(x0)), math.floor(co(y0)); w, h = math.ceil(co(x1))-X0, math.ceil(co(y1))-Y0; im = Image.new('L', (w*3, h*3)); d = ImageDraw.Draw(im); f = lambda pts: [((co(a)-X0)*3, (co(b)-Y0)*3) for a, b in pts]; fn(d, f); im = im.resize((w, h), Image.BOX)
        if boke: im = im.filter(ImageFilter.GaussianBlur(px(boke)))
        s.nuru(np.asarray(im, 'f4')/255, col, al, (X0, Y0))
    def maru(s, x, y, r, col, al=1., boke=0): p = r+boke*3+.3; s.kata(lambda d, f: d.ellipse([*f([(x-r, y-r)])[0], *f([(x+r, y+r)])[0]], fill=255), (x-p, y-p, x+p, y+p), col, al, boke)
    def shikaku(s, x0, y0, x1, y1, col, r=0, al=1., boke=0): p = boke*3+.3; s.kata(lambda d, f: d.rounded_rectangle([*f([(x0, y0)])[0], *f([(x1, y1)])[0]], r*PX*3, fill=255), (x0-p, y0-p, x1+p, y1+p), col, al, boke)
    def men(s, pts, col, al=1., boke=0): a = np.array(pts); p = boke*3+.3; s.kata(lambda d, f: d.polygon(f(pts), fill=255), (*(a.min(0)-p), *(a.max(0)+p)), col, al, boke)
    # 文字
    def ji(s, x, y, t, mm, col, f='maru', anchor='mm', fuchi=0, fcol='ffffff', kind='name', haba=None, tate=False, no=None):
        """1行。haba を超えたら横だけ縮める（9割まで）。はみ出すなら止める"""
        if tate:
            z = y
            for c in t:      # 縦書きの句読点は右上に寄せ、半分だけ進む
                q = c in '、。'; s.ji(x+(mm*.62 if q else 0), z-(mm*.40 if q else 0), c, mm, col, f, 'mm', fuchi, fcol, kind); z += mm*(.80 if q else 1.08)
            return
        F = font(f, mm); sw = round(px(fuchi)); b = F.getbbox(t, anchor='ls', stroke_width=sw); w, h = b[2]-b[0], b[3]-b[1]; im = Image.new('L', (w+4, h+4)); im2 = Image.new('L', im.size); ImageDraw.Draw(im).text((2-b[0], 2-b[1]), t, 255, F, 'ls'); k = 1.
        if sw: ImageDraw.Draw(im2).text((2-b[0], 2-b[1]), t, 255, F, 'ls', stroke_width=sw)
        if haba and w > px(haba):
            k = px(haba)/w
            if k < .9: raise SystemExit(f'「{t}」が幅 {haba}mm に入りません（{w/PX:.1f}mm）。短くするか、文字を小さくする')
            im, im2 = (q.resize((round(q.width*k), q.height), Image.LANCZOS) for q in (im, im2))
        a = F.getmetrics()[0]; cap = -F.getbbox('国', anchor='ls')[1]/2 if f.startswith('maru') else -(F.getbbox(t, anchor='ls')[1]+F.getbbox(t, anchor='ls')[3])/2
        X = co(x)-{'l': 0, 'm': im.width/2, 'r': im.width}[anchor[0]]; Y = co(y)-(2-b[1])+(cap if anchor[1] == 'm' else 0)
        q = s.c[max(0, round(Y)):round(Y)+im.height, max(0, round(X)):round(X)+im.width]; ura = hexc(fcol) if sw >= 3 else (q.reshape(-1, 3).mean(0) if q.size else hexc(col))
        if sw: s.nuru(np.asarray(im2, 'f4')/255, fcol, 1, (round(X), round(Y)))
        s.nuru(np.asarray(im, 'f4')/255, col, 1, (round(X), round(Y))); s.moji.append(dict(t=t, box=(X/PX-NURI, Y/PX-NURI, (X+im.width)/PX-NURI, (Y+im.height)/PX-NURI), naka=((X+sw)/PX-NURI, (Y+sw)/PX-NURI, (X+im.width-sw)/PX-NURI, (Y+im.height-sw)/PX-NURI), mm=mm, cont=hikaku(hexc(col), ura), kind=kind, no=no)); return im.width/PX
    # 題名
    def daimei(s, cs, sou, kind='title'):
        """cs: [{c,x,y,s,rot,f}]（x,y は字の中心）。sou: 下から順に
        ["naga",dx,dy,色,ふち] 押し出し / ["fuchi",太さ,色] / ["nuri",[上の色,下の色]] / ["kage",dx,dy,ぼけ,色,濃さ,ふち] / ["tsuya",ずれ,濃さ]"""
        def mask(w):
            M = np.zeros((W, W), 'f4')
            for q in cs:
                F = font(q.get('f', 'potta'), q['s']); n = int(px(q['s'])*1.7+px(w)*2+8); im = Image.new('L', (n, n)); b = F.getbbox(q['c'], anchor='ls'); ImageDraw.Draw(im).text((n/2-(b[0]+b[2])/2, n/2-(b[1]+b[3])/2), q['c'], 255, F, 'ls', stroke_width=round(px(w))); im = im.rotate(q.get('rot', 0), Image.BICUBIC); a = np.asarray(im, 'f4')/255
                X, Y = round(co(q['x'])-n/2), round(co(q['y'])-n/2); x0, y0, x1, y1 = max(X, 0), max(Y, 0), min(X+n, W), min(Y+n, W); M[y0:y1, x0:x1] = np.maximum(M[y0:y1, x0:x1], a[y0-Y:y1-Y, x0-X:x1-X])
            return umeru(M, 6 if w < 2.5 else 14) if w >= 1 else M
        M0 = mask(0); ys, xs = np.where(M0 > .5); y0, y1 = ys.min(), ys.max(); mxw = 0
        for l in sou:
            if l[0] == 'naga':
                m = mask(l[4]); n = max(1, int(max(abs(l[1]), abs(l[2]))*PX)); o = m.copy()
                for i in range(1, n+1): o = np.maximum(o, np.roll(m, (round(l[2]*PX*i/n), round(l[1]*PX*i/n)), (0, 1)))
                s.nuru(o, l[3]); mxw = max(mxw, l[4])
            elif l[0] == 'fuchi': s.nuru(mask(l[1]), l[2]); mxw = max(mxw, l[1])
            elif l[0] == 'kage': m = np.roll(mask(l[6]), (round(l[2]*PX), round(l[1]*PX)), (0, 1)); s.nuru(np.asarray(Image.fromarray((m*255).astype('u1')).filter(ImageFilter.GaussianBlur(px(l[3]))), 'f4')/255, l[4], l[5])
            elif l[0] == 'nuri': t = np.clip((np.arange(W)-y0)/max(1, y1-y0), 0, 1)[:, None, None]; s.nuru(M0, np.broadcast_to(hexc(l[1][0])*(1-t)+hexc(l[1][-1])*t, (W, W, 3)))
            elif l[0] == 'tsuya': s.nuru(np.clip(M0-np.roll(M0, (round(l[1]*PX), round(l[1]*PX)), (0, 1)), 0, 1), 'ffffff', l[2])
        s.moji.append(dict(t=''.join(q['c'] for q in cs), box=(xs.min()/PX-NURI-mxw, y0/PX-NURI-mxw, xs.max()/PX-NURI+mxw, y1/PX-NURI+mxw), naka=(xs.min()/PX-NURI, y0/PX-NURI, xs.max()/PX-NURI, y1/PX-NURI), mm=min(q['s'] for q in cs), cont=9, kind=kind, no=None)); return mask(max(l[4] if l[0] == 'naga' else l[1] if l[0] == 'fuchi' else 0 for l in sou)) > .5
    # 写真（体）
    def shashin(s, rgb, al, sh=None, at=(0, 0), kage='3a2a20', kk=.7, ids=None, nos=None):
        """rgb 0〜1（乗算なし）と透明度を画素 at に置く。ids: 体の番号の絵、nos: {絵の番号: 台紙の番号}"""
        if sh is not None: s.nuru(np.clip(sh, 0, 1), kage, kk, at)
        s.nuru(al, rgb, 1, at)
        for k, no in (nos or {}).items():
            ys, xs = np.where(ids == k)
            if len(ys): s.tai.append(dict(no=no, box=((xs.min()+at[0])/PX-NURI, (ys.min()+at[1])/PX-NURI, (xs.max()+1+at[0])/PX-NURI, (ys.max()+1+at[1])/PX-NURI), n=len(ys), mask=ids == k, at=at))
    # 決まりの部品
    def fuda(s, x, y, name, mm=4., col='2b2623', ji='ffffff', no=None):
        """名前の札。x は中心"""
        s.waku.append((name, x-font('maru', mm).getlength(name)/PX/2-mm*.62, y-mm*.84, x+font('maru', mm).getlength(name)/PX/2+mm*.62, y+mm*.84)); w = font('maru', mm).getlength(name)/PX; r = mm*.84; s.shikaku(x-w/2-mm*.62, y-r, x+w/2+mm*.62, y+r, col, r); s.ji(x, y, name, mm, ji, no=no)
    def zenshu(s, x, y, r, n, col='d8432f', ji='ffffff', wa='ffffff'):
        """「全◯種」の丸"""
        s.waku.append((f'全{n}種', x-r, y-r, x+r, y+r)); s.maru(x+.4, y+.9, r, '1a1210', .35, .8); s.maru(x, y, r, wa); s.maru(x, y, r*.92, col); s.ji(x, y-r*.55, '全', r*.42, ji, kind='badge'); h, t = r*(.98 if n < 10 else .84), max(r*.29, MOJI); a, c = font('maru', h).getlength(str(n))/PX, font('maru', t).getlength('種')/PX; q = x-(a+c+.5)/2; s.ji(q+a/2, y+r*.15, str(n), h, ji, kind='badge'); s.ji(q+a+.5+c/2, y+r*.36, '種', t, ji, kind='badge')
    # 紙の手ざわり
    def tezawari(s, k=.018, seed=3): n = noise(W, W, 2, seed)*.6+noise(W, W, 9, seed+1)*.5; s.c = np.clip(s.c+(n*k)[..., None], 0, 1)
    def shiage(s, path):
        im = Image.fromarray((np.clip(s.c, 0, 1)*255+.5).astype('u1')); im.save(path); return im
