# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""台紙の型。型 = 目の行く順番と、題名・体・背景の置き方。どの型も fn(D, k) → 名前の一覧 [(体, x, y, mm)]。
体は1つの 3D の場面にまとめて描き、台紙の mm の位置に立たせる。長さは mm、左上が 0,0。"""
from kyotsu import *
from kata_jokei import jokei

# ---- 切り抜きの場面 ----
class Kiri:
    def __init__(s, D, k, el=11):
        s.D = D; s.k = k; s.b = b = Bamen(); e = KAGE[D.get('hikari', 'hiru')]; b.env = [hexl(c)*p*1.05 for c, p in e[:3]]; [b.sun(a, c, p, w) for a, c, p, w in e[3]]; d = 40; a = math.radians(el)
        s.cam = dict(pos=(0, d*math.sin(a), d*math.cos(a)), look=(0, 0, 0), fov=2*math.degrees(math.atan(3/d))); s.o = np.array(s.cam['pos']); s.t = nrm(-s.o); s.r = np.array([1., 0, 0]); s.u = np.cross(s.r, s.t); s.ow = {}; s.hako = {}; s.ashi = []; s.zu = (0, 0, HEN, HEN)
    def basho(s, x, y, z=0.): v = s.t+(s.r*(x/90-1)+s.u*(1-y/90))*3/40; return s.o+v*(z-s.o[2])/v[2]
    def hakaru(s, t, x, w, h, yaw=None): t = t if yaw is None or 'yaw' in t else dict(t, yaw=yaw); m, bw, bh = muki(t, x-90); return m, bw, bh, min(w/bw, h/bh)/MM
    def narabu(s, L, soroe=1.16, kage=True):
        """L: [(体, 足もとの x, y, 幅, 高さ, {roll z yaw})]。枠に入る大きさにし、飛びぬけて大きい体だけ抑える"""
        Q = [(q, s.hakaru(q[0], q[1], q[3], q[4], (q[5] if len(q) > 5 else {}).get('yaw'))) for q in L]; me = np.median([m[3] for _, m in Q])*soroe
        for q, (m, bw, bh, z) in Q:
            o = q[5] if len(q) > 5 else {}; z = min(z, me); t = q[0]; m = m.move(scale=z); c = np.array([0, bh*z/2, 0]); m = m.move(-c).move(roll=o['roll']).move(c) if o.get('roll') else m; p = s.basho(q[1], q[2], o.get('z', 0)); m = m.move(p); s.b.add(m, t['no']); s.ow[t['no']] = m; v = utsusu(m.p.reshape(-1, 3), s.cam, W, W)/PX; s.hako[t['no']] = (*v.min(0), *v.max(0))
            if kage and o.get('kage', True): a, h = bw*z, bh*z; x0, x1, z0, z1 = -a*.85, a*.85+h*.55, -h*.9, a*.6; s.yuka(p, x0, x1, z0, z1); s.ashi.append((q[1], q[2], a*MM))
    def yuka(s, p, x0, x1, z0, z1): s.b.add(Mesh(np.array([[[x0, 0, z1], [x1, 0, z1], [x1, 0, z0]], [[x0, 0, z1], [x1, 0, z0], [x0, 0, z0]]])+p, np.tile([0, 1, 0], (2, 3, 1)), mat=dict(col='e8dccb', flag=1)))
    def add(s, m, x, y, z=0): s.b.add(m.move(s.basho(x, y, z)))
    def dougu(s):
        for p in s.D.get('dougu', []):
            p = dict(p); n = p.pop('d'); x, y = p.pop('mm'); z = p.pop('z', -.9); yw, rl, sc, hk = p.pop('yaw', 0), p.pop('roll', 0), p.pop('k', 1), p.pop('hanten', False)
            if n not in DOUGU: raise SystemExit(f'小道具 {n} はありません（{" ".join(sorted(DOUGU))}）')
            for xx, yy in ((x, yw), (180-x, -yw)) if hk else ((x, yw),):
                dougu.L.clear(); q = s.basho(xx, y, z)
                for m in DOUGU[n](**p): s.b.add(m.move(yaw=yy, roll=rl, scale=sc).move(q))
                for l in dougu.L: s.b.lamp(rotm(yy, 'y') @ np.array(l[:3])*sc+q, l[3], l[4]*sc**2*s.D.get('lamp', 1), l[5])
    def kaku(s, fuchi=None, katai=None, kage='2a1c20', koi=.5):
        """描いて台紙に置く。fuchi=(mm, 色) で体のまわりに縁、katai=(mm, 色) で固い影"""
        k = s.k; rgb, a, ids, sh = toru(s.b, W, W, s.cam, 60, s.D.get('akarusa', 1.12)); x0, y0, x1, y1 = s.zu; R = ((k.X > x0) & (k.X < x1) & (k.Y > y0) & (k.Y < y1)).astype('f4'); a = a*R; ids = ids*(R > 0); k.shashin_c = None
        if katai or fuchi:
            M = Image.fromarray(((ids > 0)*255).astype('u1')); hiro = lambda r: np.clip((np.asarray(M.filter(ImageFilter.GaussianBlur(px(r)*.8)), 'f4')/255-.09)*9, 0, 1) if r else np.asarray(M, 'f4')/255
            f = fuchi[0] if fuchi else 0
            if katai: q = hiro(f); n = round(px(katai[0])); k.nuru(np.roll(q, (n, n), (0, 1)), katai[1])
            if fuchi: k.nuru(hiro(f), fuchi[1])
        ka = np.zeros((W, W), 'f4')                        # 影は足もとのまわりだけ。端は消す
        for x, y, w in s.ashi: ka = np.maximum(ka, np.clip(1.5-1.5*np.hypot((k.X-x-w*.10)/(w*.80), (k.Y-y+1)/np.where(k.Y < y, max(4., min(w*.13, 9)), max(4.5, w*.20))), 0, 1))
        k.shashin(rgb, a, sh*R*ka if s.ashi and not katai else None, kage=kage, kk=koi, ids=ids, nos={t['no']: t['no'] for t in k.T}); k.shashin_c = k.c.copy(); mieru(k, s.ow, ids, s.cam)

# ---- 背景の足し算 ----
def f_hosha(k, hy, x=90, y=90, col='ffffff', al=.3, n=20, r0=0):
    th = (np.arctan2(k.Y-y, k.X-x)/(2*np.pi)*n) % 1; r = np.hypot(k.X-x, k.Y-y); k.nuru(np.clip((.25-np.abs(th-.5))*2*np.pi*r/n*PX+.5, 0, 1)*(r > r0), col, al)
def f_ami(k, hy, col='000000', al=.2, ch=3.2, x=180, y=180, r=170):
    u, v = (k.X+k.Y)/ch, (k.X-k.Y)/ch; d = np.hypot(u-np.round(u), v-np.round(v)); q = np.clip(1-np.hypot(k.X-x, k.Y-y)/r, 0, 1); k.nuru(np.clip((q*.7-d)*ch*PX/1.4+.5, 0, 1)*(q > .02), col, al)
def f_masume(k, hy, col='7aa0b0', al=.35, ch=6):
    f = lambda a: np.clip(.11-np.abs((a/ch+.5) % 1-.5)*ch, 0, 1)*PX; k.nuru(np.clip(np.maximum(f(k.X), f(k.Y)), 0, 1), col, al)
def f_naname(k, hy, col='ffffff', al=.25, ch=16): k.nuru(np.clip((ch*.25-np.abs((((k.X+k.Y)/ch) % 1)-.5)*ch)*PX+.5, 0, 1), col, al)
def f_ichimatsu(k, hy, col='ffffff', al=.25, ch=15): k.nuru((((k.X//ch)+(k.Y//ch)) % 2).astype('f4'), col, al)
def f_tobichiri(k, hy, cols=('ffd23a', 'ff7aa8', '7ae0ff'), kinds=('hoshi', 'maru', 'wa', 'sen'), n=40, seed=0, al=.9, r=(1.2, 3.2)):
    """小さな形を散らす"""
    g = rnd(seed)
    for i in range(n):
        x, y, q, c, d = g.uniform(0, 180), g.uniform(0, 180), g.uniform(*r), cols[i % len(cols)], kinds[int(g.integers(len(kinds)))]; w = g.uniform(0, 6.28)
        if d == 'hoshi': k.men([(x+a*math.cos(b+w), y+a*math.sin(b+w)) for a, b in [(q if j % 2 == 0 else q*.45, j*math.pi/5) for j in range(10)]], c, al)
        elif d == 'maru': k.maru(x, y, q*.55, c, al)
        elif d == 'wa': k.kata(lambda dr, f: dr.ellipse([*f([(x-q*.8, y-q*.8)])[0], *f([(x+q*.8, y+q*.8)])[0]], outline=255, width=round(px(q*.3)*3)), (x-q-1, y-q-1, x+q+1, y+q+1), c, al)
        else: k.men([(x+a*math.cos(w)-b*math.sin(w), y+a*math.sin(w)+b*math.cos(w)) for a, b in ((-q*1.3, -q*.2), (q*1.3, -q*.2), (q*1.3, q*.2), (-q*1.3, q*.2))], c, al)
def f_obi(k, hy, x0=0, x1=60, y0=-3, y1=183, col='000000', al=1.): k.shikaku(x0, y0, x1, y1, col, 0, al)
def f_shimi(k, hy, col='000000', al=.12, cell=300, seed=5): k.nuru(np.clip(noise(W, W, cell, seed)*.8, 0, 1), col, al)
ENPO.update({n[2:]: f for n, f in list(globals().items()) if n.startswith('f_')})
def haikei(D, k, hy=120): iro3(k, D['iro']['sora'], D.get('sora_y', 180)); [ENPO[e[0]](k, D.get('chihei', hy), **(e[1] if len(e) > 1 else {})) for e in D.get('enkei', [])]
def sen(k, P, w, col, al=1., boke=0, ten=None):
    """太さ w mm の線。ten=(線, すき間) で破線"""
    P = np.asarray(P, float); L = [P]
    if ten:
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; f = lambda a: np.stack([np.interp(a, d, P[:, i]) for i in (0, 1)], -1); L = [f(np.linspace(a, a+ten[0], 8)) for a in np.arange(0, d[-1]-ten[0], sum(ten))]
    def fn(d, f):
        for q in L: r = px(w)/2*3; v = f(q); d.line(v, fill=255, width=round(r*2), joint='curve'); [d.ellipse([a-r, b-r, a+r, b+r], fill=255) for a, b in v]
    a = np.concatenate(L); k.kata(fn, (*(np.maximum(a.min(0), -20)-w-boke*3), *(np.minimum(a.max(0), 200)+w+boke*3)), col, al, boke)
def nameraka(P, n=16):
    """点をなめらかにつなぐ"""
    P = np.asarray(P, float); Q = np.concatenate([[2*P[0]-P[1]], P, [2*P[-1]-P[-2]]]); o = []
    for i in range(1, len(Q)-2):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = Q[i-1:i+3]; o.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(-a+3*b-3*c+d)*t**3))
    return np.concatenate(o+[P[-1:]])

# ---- 名前と丸 ----
def namae(D, k, t, x, y, mm):
    c = D['iro']['fuda']; f = D.get('fuda', 'maru')
    if f == 'maru': k.fuda(x, y, t['name'], mm, c[0], c[1], no=t['no'])
    else:
        w = font('maru', mm).getlength(t['name'])/PX/2+mm*.62; k.waku.append((t['name'], x-w, y-mm*.84, x+w, y+mm*.84))
        if f == 'kaku': k.shikaku(x-w+.4, y-mm*.84+.5, x+w+.4, y+mm*.84+.5, '1a1210', .4, .35, .4); k.shikaku(x-w, y-mm*.84, x+w, y+mm*.84, c[0], .5); k.ji(x, y, t['name'], mm, c[1], no=t['no'])
        elif f == 'fuchi': k.ji(x, y, t['name'], mm, c[1], fuchi=.75, fcol=c[0], no=t['no'])
        else: k.ji(x, y, t['name'], mm, c[1], no=t['no'])
def maru_oku(k, D, N, xy=None, r=12.5):
    r = D.get('maru_r', r); xy = D.get('maru_xy', xy); I = D['iro']['maru']; hb = [(x, y, (font('maru', mm).getlength(t['name'])/PX+mm*1.3)/2) for t, x, y, mm in N]; k.zenshu(*(xy or oku(k, k.dm, hb, r)), r, len(k.T), *I)
def waru(n, d):
    """n を d 行へ、なるべく同じ数で。多い行を手前（下）に"""
    return [n//d+(1 if i >= d-n % d else 0) for i in range(d)]
def yoko(m, x0, x1): p = (x1-x0)/m; return [x0+p*(i+.5) for i in range(m)], p

# ---- 型: 主役 ----
def shuyaku(D, k):
    T = k.T; I = D['iro']; h = next((t for t in T if t['id'].endswith(D.get('shujinko', '@'))), None)
    if h is None: raise SystemExit('主役の型には shujinko（主役の体の id の終わり）が要る')
    L = junban([t for t in T if t is not h], D.get('seed', 1)); hx, hy, hw, hh = D.get('shu', [124, 112, 94, 92]); haikei(D, k, 122); m = len(L); dan = 1 if m <= 6 else 2
    k.maru(28, hy+66, 58, maze(I['yuka_ue'], '000000', .12)); k.maru(hx+4, hy+46, 62, I['yuka_ue']); h['m'].mat = dict(h['m'].mat, tex=namerakani(h['m'].mat['tex'])) if h['m'].mat.get('tex') is not None else h['m'].mat; k.nuru(np.clip((k.Y-(139-(k.X-90)**2/900))*PX+.5, 0, 1)*(1-0*k.X), I['yuka']); k.nuru(np.clip(noise(W, W, 14, 3)*.6, 0, 1)*(k.Y > 125), '000000', .06)
    s = Kiri(D, k); s.dougu(); s.narabu([(h, hx, hy, hw, hh)]); N = [(h, hx, hy+8.5, D.get('shu_mm', 6.4))]; R = [L] if dan == 1 else [L[:m//2], L[m//2:]]; LN = lambda r, mm: [max(font('maru', 10).getlength(t['name'])/PX/10*mm+1.24*mm+1, 29 if dan == 1 and m < 6 else 0) for t in r]; mm = next((q/10 for q in range(48, 34, -1) if all(sum(LN(r, q/10)) <= 170 for r in R)), None)
    if mm is None: raise SystemExit('脇の体の名前が長く、1段に入りません。tai の namae で短くする')
    ys = [164.5] if dan == 1 else [133, 164.5]; Q = []
    for r, y in zip(R, ys):
        l = LN(r, mm); l = [q+(170-sum(l))/len(l) for q in l]; xs = [5+sum(l[:i])+l[i]/2 for i in range(len(l))]; Q += [(t, x, y, p-3, 40 if dan == 1 else 27) for t, x, p in zip(r, xs, l)]; N += [(t, x, y+5.4, mm) for t, x in zip(r, xs)]
    s.narabu(Q); s.kaku(); nuru_daimei(k, D, waku_ji(D, (6, 6, 104, 70))); maru_oku(k, D, N); return N

# ---- 型: 図鑑 ----
def zukan(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); I = D['iro']; c, r = D.get('masu') or min(((c, r) for c in (3, 4, 5) for r in (2, 3, 4) if c*r >= n+2 and c*r-n-1 <= r), key=lambda q: (q[0]*q[1]-n, abs(q[0]-q[1]-1))); hi = c*r-n-1; haikei(D, k); s = Kiri(D, k, 9); tb = D.get('dai_h', 42)
    g = 2.4; cw, ch = (170-g*(c-1))/c, (175-tb-4-g*(r-1))/r; rows = []; rest = list(T); oo = [t for q in D.get('ookiku', []) for t in T if t['id'].endswith(q)]; oo = (oo+[t for t in T if t not in oo])[:hi]; rest = [t for t in T if t not in oo]; Q, N, M, Q2 = [], [], [], []; mm = ji_mm(T, cw-3, hi=5.2); xy = None; j = 0
    for a in range(r):
        L = [('o', oo.pop(0))] if oo else []; fr = c-2*len(L)
        if a == D.get('maru_dan', r-1): L.append(('m', None)); fr -= 1
        L += [('t', rest.pop(0)) for _ in range(min(fr, len(rest)))]; L = L if a % 2 == 0 else L[1:]+L[:1]
        if a == D.get('maru_dan', r-1) and L[0][0] == 'm' and len(L) > 1: L = L[1:]+L[:1]
        x = 5; y = tb+4+a*(ch+g)
        for kd, t in L:
            w = cw*2+g if kd == 'o' else cw; col = I['masu'][j % len(I['masu'])]; j += 1; M.append((x, y, w, col, kd))
            if kd == 'm': xy = (x+w/2, y+ch/2)
            else: o = kd == 'o'; m2 = min(mm*1.3, (w*.50-3)/(font('maru', 10).getlength(t['name'])/PX/10+1.24)) if o else mm; nw = font('maru', m2).getlength(t['name'])/PX+m2*1.24; bx = x+2+(w-nw-4)/2 if o else x+w/2; (Q2 if o else Q).append((t, bx, y+ch-(3.6 if o else 9.2), w-nw-4 if o else w-5, ch-(1.5 if o else 9.6))); N.append((t, x+w-nw/2-1.5 if o else x+w/2, y+ch*.60 if o else y+ch-4.6, m2))
            x += w+g
    for x, y, w, col, kd in M:
        if kd == 'm' and not D.get('maru_masu'): continue
        k.shikaku(x+.7, y+1., x+w+.7, y+ch+1., '1a1210', 3, .35, .7); k.shikaku(x, y, x+w, y+ch, I.get('waku', 'ffffff'), 3); k.shikaku(x+1, y+1, x+w-1, y+ch-1, col, 2.2); q = k.X*0; k.maru(x+(w/2 if kd != 'o' else w*.34), y+ch*.45, min(w, ch)*(.40 if kd != 'o' else .46), 'ffffff', D.get('masu_hikari', .28))
    s.narabu(Q, 1.12); s.narabu(Q2) if Q2 else None; s.kaku(koi=.42); nuru_daimei(k, D, waku_ji(D, (7, 5, 173, tb+1))); maru_oku(k, D, N, xy, min(13.5, ch/2-1)); return N

# ---- 型: 二段 ----
def nidan(D, k):
    T = k.T; I = D['iro']; ue = [next(t for t in T if t['id'].endswith(q)) for q in D['ue']]; L = junban([t for t in T if t not in ue], D.get('seed', 1)); haikei(D, k, 84); s = Kiri(D, k); m = len(L); ce = m+1 if m > 5 else m; dan = 1 if m <= 5 else 2; oy = D.get('obi_y', 84); oh = D.get('obi_h', 27); N, Q = [], []; mm = min(5.2, ji_mm(ue, 50, hi=5.2)); xs = [34, 90, 146]; ys = [oy-12, oy-16, oy-12]
    k.shikaku(-3, oy+oh/2, 183, 183, I['yuka']); k.nuru(np.clip(noise(W, W, 14, 3)*.6, 0, 1)*(k.Y > oy), '000000', .07); s.dougu()
    for t, x, y in zip(ue, xs, ys): s.add(maru_hako(50/MM, .62, 1.3, .05, 4, ki(I['dai'], int(x), .8), .6), x, y+.62*MM, 0); Q.append((t, x, y+1.5, 52, y-6, dict(z=.12))); N.append((t, x, y+9.5, mm))
    s.narabu(Q, 1.12); yy = oy+oh+3; hh = (175-yy)/dan; R = [L] if dan == 1 else [L[:(ce+1)//2], L[(ce+1)//2:]]; pi = 170/max(len(R[0]), ce-len(R[0]) if dan > 1 else 0); m2 = ji_mm(L, pi-2); Q = []; xy = None
    for i, r in enumerate(R):
        c = len(R[0]); xs, p = yoko(c, 5, 175); y = yy+hh*(i+1)-8.6
        for a, x in enumerate(xs):
            k.shikaku(x-p/2+1, yy+hh*i+1, x+p/2-1, yy+hh*(i+1)-.6, I['masu'][(a+i) % len(I['masu'])], 2.4)
            if a < len(r): Q.append((r[a], x, y, p-5, hh-11.5)); N.append((r[a], x, y+4.6, m2))
            elif xy is None: xy = (x, yy+hh*(i+.5))
    s.narabu(Q, 1.12); s.kaku(koi=.45); o = I['obi']; k.shikaku(-3, oy+1.6, 183, oy+oh+1.6, '1a1210', 0, .35, 1.2); k.shikaku(-3, oy, 183, oy+oh, o[0]); [k.shikaku(-3, a, 183, a+1.1, o[1]) for a in (oy+1.2, oy+oh-2.3)]; nuru_daimei(k, D, waku_ji(D, (6, oy-1.5, 174, oy+oh+2.5))); maru_oku(k, D, N, xy, min(12.5, hh/2-1.5)); return N

# ---- 型: 散らし ----
def chirashi(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); sd = 2 if n >= 8 else 0; nt = (n-sd)//2; nb = n-sd-nt; g = rnd(D.get('seed', 1)); haikei(D, k); s = Kiri(D, k); s.dougu(); kt = D.get('roll', 13); N, Q = [], []; mm = ji_mm(T, 170/max(nt, nb)-1); L = list(T); f = D.get('fuyu', False)
    for m, y, h in ((nt, 44, 35), (nb, 166, 35)):
        xs, p = yoko(m, 8, 172)
        for i, x in enumerate(xs): d = 3.2*(-1)**i*(1 if y < 90 else -1); y_ = y+d-(3.2 if y > 90 else 0); t = L.pop(0); Q.append((t, x, y_, p-3.5, h+(d if y < 90 else 0), dict(roll=(-1)**i*g.uniform(.5, 1)*kt))); N.append((t, x, y_+5.0, mm))
    for i in range(sd): x = (24, 156)[i]; y = (106, 110)[i]; t = L.pop(0); Q.append((t, x, y, 36, 36, dict(roll=(9, -9)[i]*kt/13))); N.append((t, x, y+5, mm))
    s.narabu(Q, 1.14, kage=False); fu = D.get('fuchidori'); s.kaku(fuchi=tuple(fu) if fu else None, katai=tuple(D['katai']) if 'katai' in D else None); nuru_daimei(k, D, waku_ji(D, (45, 55, 135, 124) if sd else (8, 56, 172, 122))); maru_oku(k, D, N, None, 11.5); return N

# ---- 型: 看板 ----
def kanban(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); R = []; i = 0; mi = D.get('migi', 68)
    while sum(R) < n: R.append(min((3, 2)[len(R) % 2], n-sum(R)))
    haikei(D, k); s = Kiri(D, k); s.dougu(); h = 170/len(R); N, Q = [], []; p = (175-mi)/3; mm = ji_mm(T, p-2); L = list(T)
    for j, m in enumerate(R):
        for a in range(m): x = (175+mi)/2+(a-(m-1)/2)*p*(1.12 if m == 2 else 1); t = L.pop(0); y = 5+h*(j+1)-8.6; Q.append((t, x, y, p-1.5 if m == 3 else p+5, h-8.6)); N.append((t, x, y+4.6, mm))
    s.narabu(Q, 1.3, kage=False); fu = D.get('fuchidori'); s.kaku(fuchi=tuple(fu) if fu else None, katai=tuple(D.get('katai', (1.6, '1a1420')))); nuru_daimei(k, D, waku_ji(D, (5, 5, mi-3, 146), True)); maru_oku(k, D, N, ((mi+1)/2, 160.5), 14); return N

# ---- 型: 集合写真 ----
def shugo(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); dan = D.get('dan') or (2 if n <= 7 else 3); c = waru(n, dan); I = D['iro']; c = [c[0], c[2], c[1]] if dan == 3 and c[1] < c[2] else c; k.nuru(np.ones((W, W), 'f4'), I['tsukue'][0]); [ENPO[e[0]](k, 90, **(e[1] if len(e) > 1 else {})) for e in D.get('tsukue', [])]; soto = k.c.copy(); fx0, fy0, fx1, fy1 = 12, 11, 168, 139
    haikei(D, k, 70); s = Kiri(D, k); s.zu = (fx0, fy0, fx1, fy1); s.dougu(); N, Q = [], []; ya = D.get('ue_y', 50); pt = (fy1-5-ya)/(dan-1); mm = min(ji_mm(T, 152/max(c)), 4.6); L = list(T)
    for j, m in enumerate(c):
        y = ya+pt*j-3.4; z = -1.1*(dan-1-j); s.add(maru_hako(166/MM, 1.6, 1.3, .03, 3, ki(I['dai'][j % len(I['dai'])], j, .85), .5).move((0, -1.6, -.1)), 90, y, z); s.add(maru_hako(166/MM, .10, .12, .04, 3, ki(I.get('dan_fuchi', 'ffffff'), 3, .7, .05), .5).move((0, -.10, .56)), 90, y, z); xs, p = yoko(m, fx0+1, fx1-1)
        for x in xs: t = L.pop(0); Q.append((t, x, y, min(p-1, 44), pt-5.6 if j else ya-19, dict(z=z+.18))); N.append((t, x, y+5.6, mm))
    s.narabu(Q, 1.14, kage=False); s.kaku(); k.nuru(np.clip((np.hypot((k.X-90)/90, (k.Y-75)/76)-.72)*1.5, 0, 1)**1.4, '1a1008', D.get('kageri', .45)); naka = k.c.copy(); so = k.shashin_c; k.c = soto.copy(); d = D.get('shashin', 'shiro')
    k.shikaku(6.5, 7, 175, 177, '1a1008', 1.5, .5, 2.2); k.shikaku(5.5, 5, 174.5, 175, I['waku'], 1.2); k.nuru(np.clip(noise(W, W, 5, 8)*.5, 0, 1)*((k.X > 5.5) & (k.X < 174.5) & (k.Y > 5) & (k.Y < 175)), '000000', .035)
    if d == 'gaku': k.shikaku(8.5, 8, 171.5, 142, I['fuchi'], 1.5); k.shikaku(10, 9.5, 170, 140.5, '1a1210', .8, .5)
    M = ((k.X > fx0) & (k.X < fx1) & (k.Y > fy0) & (k.Y < fy1)).astype('f4'); k.c = k.c*(1-M[..., None])+naka*M[..., None]; k.shashin_c = k.c.copy()
    if d == 'shiro' and 'teepu' in I: [k.men([(x+a*math.cos(q)-b*math.sin(q), y+a*math.sin(q)+b*math.cos(q)) for a, b in ((-13, -4), (13, -4), (13, 4), (-13, 4))], I['teepu'], .82) for x, y, q in ((16, 9, -.7), (164, 9, .7))]
    nuru_daimei(k, D, waku_ji(D, (12, 141, 136, 174))); maru_oku(k, D, N, (154, 157.5), 13.5); return N

# ---- 型: カプセル ----
def kapuseru(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); I = D['iro']; ki_ = D.get('kikai', True); c = {6: [3, 3], 7: [2, 3, 2], 8: [3, 2, 3], 9: [3, 3, 3], 10: [3, 4, 3], 11: [4, 3, 4], 12: [4, 4, 4], 13: [4, 5, 4]}[n]; y0, y1 = (7.5, D.get('mado', 131.5)-3) if ki_ else D.get('naka', (50, 176)); x0, x1 = (9, 171) if ki_ else (4, 176); hex_ = any(a != b for a, b in zip(c, c[1:])); r = min((x1-x0)/2/max(c), (y1-y0)/(2+(len(c)-1)*(D.get('tsume', 1.74) if hex_ else 2))); haikei(D, k)
    if ki_: k.shikaku(-3, -3, 183, 183, I['karada']); md = D.get('mado', 131.5); k.shikaku(-3, md, 183, 183, I['karada2']); k.shikaku(5, 4.5, 175, md+1.5, I['fuchi'], 9); naka = (7.5, 7, 172.5, md-1); kp = k.c.copy(); haikei(D, k); m = np.zeros((W, W), 'f4'); im = Image.new('L', (W, W)); ImageDraw.Draw(im).rounded_rectangle([co(v) for v in naka], px(7), fill=255); m = np.asarray(im, 'f4')[..., None]/255; k.c = kp*(1-m)+k.c*m
    if ki_:                                                    # 後ろにつまった、あいていないカプセル
        g = rnd(D.get('seed', 1)+5)
        for i, (x, y) in enumerate(D.get('ushiro', [])):
            a, col, q = g.uniform(0, 6.28), I['kapu'][(i*3+1) % len(I['kapu'])], r*.92; f = np.clip((q-np.hypot(k.X-x, k.Y-y))*PX+.5, 0, 1)*m[..., 0]; v = (k.X-x)*math.cos(a)+(k.Y-y)*math.sin(a); k.nuru(f, maze(col, 'ffffff', .62)); k.nuru(f*np.clip(v*PX, 0, 1), col); k.nuru(f*np.clip(1-abs(v)*PX/9, 0, 1), maze(col, '000000', .2)); k.nuru(f*np.clip(np.hypot(k.X-x+q*.3, k.Y-y+q*.35)/q-.35, 0, 1), '000000', .30)
        k.nuru(m[..., 0], maze(I['sora'][1], 'ffffff', .2), .34)
    s = Kiri(D, k); s.dougu(); N, Q, P = [], [], []; pt = (y1-y0-2*r)/(len(c)-1); L = list(T); mm = ji_mm(T, 1.62*r); ut = D.get('utsuwa', 'kapuseru'); g = rnd(3); j = 0
    for a, m in enumerate(c):
        for b in range(m):
            x, y = (x0+x1)/2+(b-(m-1)/2)*2*r*(1 if m == max(c) else min(1.12, (x1-x0)/2/r/m)), y0+r+a*pt; q = r-.7; co_ = I['kapu'][j % len(I['kapu'])]; j += 1; P.append((x, y, q, co_)); t = L.pop(0); w = ut == 'kapuseru'; Q.append((t, x, y+q*(.50 if w else .52), q*1.52*D.get('oo', 1), q*(1.34 if w else 1.44)*D.get('oo', 1))); N.append((t, x, y+q*(.72 if w else .78), mm))
    for x, y, q, col in P:
        k.maru(x+.8, y+1.8, q, '100c18', .35, 1.4)
        if ut == 'kapuseru': k.maru(x, y, q, maze(col, 'ffffff', .55)); k.maru(x, y, q-1, maze(col, 'ffffff', .84)); k.maru(x-q*.1, y-q*.15, q*.62, 'ffffff', .5, 3)
        else: k.maru(x, y, q, maze(col, '000000', .25), .9); k.maru(x, y, q-.9, maze(col, 'ffffff', .30)); k.maru(x, y, q-2.2, maze(col, 'ffffff', .62)); k.maru(x, y-q*.2, q*.6, 'ffffff', .45, 3)
    s.narabu(Q, 1.12); s.kaku(koi=.4)
    for x, y, q, col in P:
        if ut == 'kapuseru': f = np.clip((q-np.hypot(k.X-x, k.Y-y))*PX+.5, 0, 1); d = y+q*.46+np.sqrt(np.clip(q*q-(k.X-x)**2, 0, None))*.10; k.nuru(f*np.clip((k.Y-d)*PX+.5, 0, 1), col); k.nuru(f*np.clip(1-np.abs(k.Y-d-.9)*PX/6, 0, 1), maze(col, 'ffffff', .5)); k.nuru(f*np.clip((k.Y-y-q*.3)/q, 0, 1)**2, '000000', .22)
        R = np.hypot(k.X-x, k.Y-y); th = np.arctan2(k.Y-y, k.X-x); k.nuru(np.clip(1-np.abs(R-q*.86)/(q*.045), 0, 1)*np.clip(1-np.abs(th+2.35)/.55, 0, 1)**.5, 'ffffff', .85); k.nuru(np.clip(1-np.abs(R-q*.86)/(q*.03), 0, 1)*np.clip(1-np.abs(th+.75)/.22, 0, 1)**.5, 'ffffff', .6)
    k.shashin_c = k.c.copy()
    if ki_:
        X, Y = 157, 155.5; k.maru(X+.8, Y+1.6, 17, '100c18', .4, 1.4); k.maru(X, Y, 17, I['fuchi']); k.maru(X, Y, 15, maze(I['fuchi'], '000000', .14)); nuru_daimei(k, D, waku_ji(D, (6, md+1, 137, 177))); maru_oku(k, D, N, (X, Y), 13)
    else: nuru_daimei(k, D, waku_ji(D, (6, 5, 146, 49))); maru_oku(k, D, N, (160, 24), 13)
    return N

# ---- 型: 輪 ----
def wa(D, k):
    T = junban(k.T, D.get('seed', 1)); n = len(T); I = D['iro']; haikei(D, k, 150); cx, cy, rx, ry = D.get('wa', [90, 85, 69, 64]); bw, bh = D.get('waku', [36 if n > 9 else 40, 29 if n > 9 else 33]); kz = D.get('kazari', 'kanransha'); A = np.linspace(0, 2*np.pi, 240); mm = ji_mm(T, bw+3); P = [(cx+rx*math.sin(2*np.pi*(i+D.get('zure', 0))/n), cy-ry*math.cos(2*np.pi*(i+D.get('zure', 0))/n)) for i in range(n)]; ring = lambda f: np.stack([cx+rx*f*np.cos(A), cy+ry*f*np.sin(A)], -1)
    if kz == 'kanransha':
        c = I['wa']; [sen(k, [(cx, cy), (cx+q*52, 186)], 5, c[1]) for q in (-1, 1)]
        for f, w in ((1., 2.6), (.84, 1.6)): sen(k, ring(f), w+1, c[1], .5); sen(k, ring(f), w, c[0])
        [sen(k, [(cx, cy), p], 1.3, c[0]) for p in P]; [sen(k, [(cx+rx*f*math.sin(a), cy-ry*f*math.cos(a)) for f, a in ((.84, 2*np.pi*(i+D.get('zure', 0))/n), (1., 2*np.pi*(i+.5+D.get('zure', 0))/n), (.84, 2*np.pi*(i+1+D.get('zure', 0))/n))], 1., c[0]) for i in range(n)]
        for i in range(48): a = 2*np.pi*i/48; k.maru(cx+rx*math.cos(a), cy+ry*math.sin(a), 1.7, 'ffd27a' if i % 5 else c[1], .35, .8); k.maru(cx+rx*math.cos(a), cy+ry*math.sin(a), .8, 'fff0c0' if i % 5 else '5a4a50')
    else:
        g = rnd(4); c = I['wa']
        for i in range(190): a = g.uniform(0, 6.28); L = g.uniform(.25, .55); f = g.uniform(.86, 1.02); e = g.uniform(-.07, .07); sen(k, [(cx+rx*(f+e*u)*math.cos(a+L*u), cy+ry*(f+e*u)*math.sin(a+L*u)) for u in np.linspace(0, 1, 9)], g.uniform(1.2, 2.6), c[int(g.integers(len(c)))])
        for i in range(46): a = 6.283*i/46+g.uniform(-.05, .05); f = g.uniform(.80, 1.10); x, y, w, q = cx+rx*f*math.cos(a), cy+ry*f*math.sin(a), g.uniform(0, 6.28), g.uniform(2.4, 4.2); k.men([(x+q*u*math.cos(w)-q*v*math.sin(w), y+q*u*math.sin(w)+q*v*math.cos(w)) for u, v in ((-1, 0), (-.4, .42), (.3, .38), (1, 0), (.3, -.38), (-.4, -.42))], I['ha'][int(g.integers(len(I['ha'])))])
    s = Kiri(D, k); s.dougu(); N, Q = [], []; m = D.get('nori', kz == 'kanransha')
    for i, (t, (x, y)) in enumerate(zip(T, P)):
        nw = max(bw, font('maru', mm).getlength(t['name'])/PX+mm*1.24); x = min(max(x, 5.3+nw/2), 174.7-nw/2); fy = y+bh/2; Q.append((t, x, fy, bw-2, bh)); N.append((t, x, fy+4.8, mm))
        if m: c = I['kago'][i % len(I['kago'])]; k.maru(x, y, bh*.64, c, .92); k.maru(x, y, bh*.64-1.2, maze(c, 'ffffff', .72), .95)
    s.narabu(Q, 1.12, kage=False); s.kaku(fuchi=tuple(D['fuchidori']) if 'fuchidori' in D else None); nuru_daimei(k, D, waku_ji(D, (cx-rx+bw/2+5, cy-ry+bh/2+14, cx+rx-bw/2-5, cy+ry-bh/2-4))); maru_oku(k, D, N); return N

# ---- 型: 道 ----
def michi(D, k):
    T = k.T; T = junban(T, D.get('seed', 1)); n = len(T); I = D['iro']; haikei(D, k, 30); a = max(2, round(n*.24)); b = (n-a)//2; c = n-a-b; z = D.get('enkin', 1.); N, Q = [], []; L = list(T)
    Y = D.get('dan_y', [72, 118, 163.5]); R = [(a, D.get('ue_x', 84), 173, Y[0], 31*(2-z) if z > 1 else 31), (b, 8, 172, Y[1], 34), (c, 5, 175, Y[2], 35*z)]; St = []; mm = ji_mm(T, 168/c-1)
    for j, (m, x0, x1, y, h) in enumerate(R):
        xs, p = yoko(m, x0, x1); xs = xs[::-1] if j % 2 == 0 else xs
        for i, x in enumerate(xs): d = 2.2*(-1)**i; St.append((x, y+d)); t = L.pop(0); Q.append((t, x, y+d, min(p-2, 46), h+min(d, 0))); N.append((t, x, y+d+5.3, mm))
    e1, e2 = St[a-1], St[a]; f1, f2 = St[a+b-1], St[a+b]; P = [(190, Y[0]-16)]+[(x, y-1) for x, y in St[:a]]+[(min(e1[0], e2[0])-24 if a < 9 else 0, (Y[0]+Y[1])/2-1)]+[(x, y-1) for x, y in St[a:a+b]]+[(max(f1[0], f2[0])+20, (Y[1]+Y[2])/2)]+[(x, y-1) for x, y in St[a+b:]]+[(-14, Y[2]+4)]; P = nameraka(P, 14); w = D.get('haba', 19); c_ = I['michi']
    sen(k, P+[0, 1.4], w+3, '1a1008', .28, 1.5); sen(k, P, w+2.6, c_[1]); sen(k, P, w, c_[0]); g = rnd(7)
    for _ in range(330): i = int(g.integers(len(P)-1)); d = P[i+1]-P[i]; e = np.array([-d[1], d[0]])/max(1e-6, np.hypot(*d)); q = P[i]+e*g.uniform(-.5, .5)*(w-2.5)+d*g.uniform(0, 1); k.maru(q[0], q[1], g.uniform(.25, .85), c_[2] if g.random() < .6 else c_[1], g.uniform(.35, .75))      # 小石
    k.nuru(np.clip(noise(W, W, 12, 3)*.6, 0, 1), '000000', .05)
    if D.get('masu_maru', True): [(k.maru(x, y-.5, 9.4, c_[1]), k.maru(x, y-.5, 8.2, I['masu'][i % len(I['masu'])])) for i, (x, y) in enumerate(St)]
    s = Kiri(D, k, 16); s.dougu(); s.narabu(Q, 1.14); s.kaku(); nuru_daimei(k, D, waku_ji(D, (6, 5, 122, 45))); maru_oku(k, D, N, (161, 20), 13); return N

KATA = dict(shuyaku=shuyaku, jokei=jokei, zukan=zukan, nidan=nidan, chirashi=chirashi, kanban=kanban, shugo=shugo, kapuseru=kapuseru, wa=wa, michi=michi)
