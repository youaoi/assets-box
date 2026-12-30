# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""型: 情景。段のある場所に、全員が立つ。"""
from kyotsu import *
AKI, RZ = .075, 1.55
def haichi(D, T, th, kmax=1.5):
    """体を段に分け、いちばん大きく見える並びを探す。戻り: 段（奥から）ごとの体、大きさ、名前の mm、段の高さ"""
    n = len(T); dan = D.get('dan') or (2 if n <= 10 else 3); S = {}
    for t in T:
        for s in (-1, 1): S[t['no'], s] = muki(t, s)[1:]
    half = lambda r: (90-D.get('haji', HAJI))/MM*(15-(.62-RZ*r))/15-.075; fw = {}; ob = [1+(.09*(dan-1-i)*-1+.09 if dan > 2 else 0) for i in range(dan)]      # ob: 3段のときは手前ほど少し大きく
    for mm in (4.4, 4.1, 3.8, 3.5):
        for t in T: fw[t['no'], mm] = (font('maru', mm).getlength(t['name'])/PX+mm*1.24)/MM
    g = np.random.default_rng(D.get('seed', 1)); best = None; base = [n//dan+(1 if i < n % dan else 0) for i in range(dan)]; sizes = set(itertools.permutations(base))
    if D.get('narabi'): kouho = [[[next(t for t in T if t['id'].endswith(q)) for q in r] for r in D['narabi']]]
    else:
        kouho = []
        for _ in range(1500):
            p = [T[i] for i in g.permutation(n)]; sz = list(sizes)[g.integers(len(sizes))]; r, q = [], 0
            for c in sz: r.append(p[q:q+c]); q += c
            kouho.append(r)
    for r in kouho:
        ws = [[S[t['no'], -1 if j < (len(q)-1)/2 else 1][0] for j, t in enumerate(q)] for q in r]; hs = [max(S[t['no'], 1][1] for t in q) for q in r]; ten = 0
        for a in r:
            for x, y in zip(a, a[1:]): ten -= .10*max(0, .35-np.linalg.norm(x['iro']-y['iro']))/.35+.05*(x['rig'] == y['rig'])
        ten -= .05*sum(abs(S[a['no'], 1][1]-S[b['no'], 1][1]) < .08 for q in r for a, b in zip(q, q[1:]))-.10*hs[0]+.0
        kt = (6-(6.6+th)/MM-.31*(dan-1))/sum(h*o for h, o in zip(hs, ob))
        for mm in (4.4, 4.1, 3.8, 3.5):
            lo, hi = 0, min(kt, kmax)
            for _ in range(14):
                k = (lo+hi)/2; ok = all(sum(max(w*k*ob[i], fw[t['no'], mm]*(14.38+RZ*(dan-1-i))/15) for w, t in zip(a, q))+AKI*(len(q)-1) <= 2*half(dan-1-i) for i, (a, q) in enumerate(zip(ws, r))); lo, hi = (k, hi) if ok else (lo, k)
            s = lo+.09*(mm-3.5)/.9+ten*.5
            if lo > .3 and (best is None or s > best[0]): best = (s, r, lo, mm, hs)
    if not best: raise SystemExit('体が段に入りません。dan を増やすか、名前を短くする')
    s, r, k, mm, hs = best; return r, [k*o for o in ob], mm, [h*k*o+.31 for h, o in zip(hs[1:], ob[1:])]          # 段の高さ = 手前の段でいちばん高い体＋札の分

# ---- 情景 ----
def jokei(D, k):
    T = k.T; q = D['daimei']; tashikameru(D); cs, ty = daimei_ji(D); th = ty+D.get('yohaku', 1); km = D.get('ookisa', 1.4); d = 15; fov = 2*math.degrees(math.atan(3/math.hypot(d, 1.55))); C = lambda lk: dict(pos=(0, lk+1.55, d), look=(0, lk, 0), fov=fov)
    for _ in range(9):                                         # 奥の段の頭が題名に届かなくなるまで、少しずつ小さくする
        R, kk, mm, dh = haichi(D, T, th, km); dan = len(R); ys = [0]
        for h in dh[::-1]: ys.append(ys[-1]+h)                 # ys[r]: 手前から r 段目の床の高さ
        zs = [.62-RZ*r for r in range(dan)]; back = zs[-1]-2.6; lo, hi = 0, 6
        for _ in range(30): lk = (lo+hi)/2; v = utsusu([[0, 0, zs[0]+.34]], C(lk), W, W)[0][1]/PX+3.4+mm*.84; lo, hi = (lk, hi) if v < D.get('sita', 174.6) else (lo, lk)
        cam = C(lk); ue = min(utsusu([[0, ys[-1]+muki(t, 1)[2]*kk[0], zs[-1]]], cam, W, W)[0][1]/PX for t in R[0])
        if ue >= th+D.get('kasanari', 0): break
        km = kk[0]/(.91 if dan > 2 else 1)*.965
    else: raise SystemExit('題名が大きすぎて、体の入る高さが足りません。題名か dan を小さくする')
    hy = utsusu([[0, ys[-1], back]], cam, W, W)[0][1]/PX; I = D['iro']
    # 遠くの絵
    iro3(k, I['sora'], max(hy, 60)); [ENPO[e[0]](k, hy, **(e[1] if len(e) > 1 else {})) for e in D.get('enkei', [])]
    # 3D
    b = Bamen(); e = KAGE[D.get('hikari', 'hiru')]; b.env = [hexl(c)*p for c, p in e[:3]]; [b.sun(a, c, p, w) for a, c, p, w in e[3]]; Y = I['yuka']; ku = I.get('yuka_ue') or Y; X = 4.2
    b.add(maru_hako(2*X, .4, 9, .02, mat=ki(Y, 1, D.get('tsuya', .9), .09), uvs=.35).move((0, -.4, 3.6)))
    if 'ichimatsu' in D: s = .62; [b.add(maru_hako(s-.01, .03, s-.01, .01, 1, ki(D['ichimatsu'][(i+j) % 2], (i*3+j) % 5, .35, .04), .6).move(((i-7)*s+.31, -.012, zs[0]+.9-j*s))) for i in range(14) for j in range(5)]
    for r in range(1, dan):
        z = zs[r-1]-1.04; [b.add(o) for o in kabe(D['kabe'][0], -X+.4, X-.4, ys[r-1], ys[r]-.12, z, D['kabe'][1], 2+r, *(D['kabe'][2:]))]; f = D.get('fuchi', 'maru'); dp = z-back+.4 if r == dan-1 else RZ+.5; m = ki(ku, 2, D.get('tsuya', .9), .10)
        if f == 'kumo': [b.add(tama(1, m, 32, .03, i, (.42, .17, .4)).move((x, ys[r]-.12, z-.1))) for i, x in enumerate(np.arange(-X, X, .52))]
        b.add(maru_hako(2*X, .16, dp, .07 if f == 'maru' else .03, mat=m, uvs=.5).move((0, ys[r]-.16, z-dp/2+(.10 if f != 'kumo' else -.1))))
        if 'tare' in D: g = rnd(r); [b.add(o.move((x, ys[r]-.05, z+.13))) for x in np.arange(-X+.6, X, 1.25) for o in dougu.tare([float(v) for v in g.uniform(.12, .5, 5)], D['tare'])]
        if 'fuchi_hikari' in D: [b.add(o.move((0, ys[r]-.20, z+.15))) for o in neon([(-X, 0, 0), (0, 0, 0), (X, 0, 0)], D['fuchi_hikari'], .028)]
    o_, tt, rt, up = np.array(cam['pos']), nrm(np.array(cam['look'], float)-np.array(cam['pos'])), None, None; rt = nrm(np.cross(tt, [0, 1, 0])); up = np.cross(rt, tt); hh = math.tan(math.radians(fov/2))
    def basho(x, y, z): v = tt+rt*(x/90-1)*hh+up*(1-y/90)*hh; return o_+v*(z-o_[2])/v[2]
    for i, p in enumerate(D.get('dougu', [])):
        p = dict(p); n = p.pop('d'); at = p.pop('mm', None); z = p.pop('z', None); dn = p.pop('dan', dan-1); x, y, yw, rl, sc, hk = p.pop('x', 0), p.pop('y', 0), p.pop('yaw', 0), p.pop('roll', 0), p.pop('k', 1), p.pop('hanten', False); dougu.L.clear()
        if n not in DOUGU: raise SystemExit(f'小道具 {n} はありません（{" ".join(sorted(DOUGU))}）')
        for xx, yy in ((x, yw), (-x, -yw)) if hk else ((x, yw),):
            dougu.L.clear(); ms = DOUGU[n](**p); z_ = (zs[dn]-1.1 if dn == dan-1 else zs[dn]-.55) if z is None else z; q_ = basho(at[0] if xx == x else 180-at[0], at[1], z_) if at else np.array([xx, ys[dn]+y, z_])
            for m in ms: b.add(m.move(yaw=yy, roll=rl, scale=sc).move(q_))
            for l in dougu.L: v = rotm(yy, 'y') @ np.array(l[:3])*sc+q_; b.lamp(v, l[3], l[4]*sc**2*D.get('lamp', 1), l[5])
    pos = {}; ow = {}
    for r, row in enumerate(R[::-1]):                          # 手前から
        hf = (90-D.get('haji', HAJI))/MM*(15-zs[r])/15-.075; q_ = (15-zs[r])/15; kr = kk[dan-1-r]; ms = [muki(t, -1 if j < (len(row)-1)/2 else 1) for j, t in enumerate(row)]; ws = [max(m[1]*kr, (font('maru', mm).getlength(t['name'])/PX+mm*1.24)/MM*q_) for m, t in zip(ms, row)]; aki = min((2*hf-sum(ws))/(len(ws)-1), .60) if len(ws) > 1 else 0; x = -(sum(ws)+aki*(len(ws)-1))/2
        for w, t, (m, _, h) in zip(ws, row, ms): c = np.array([x+w/2, ys[r], zs[r]]); m = m.move(scale=kr).move(c); b.add(m, t['no']); pos[t['no']] = utsusu([c+[0, 0, .34]], cam, W, W)[0]/PX; ow[t['no']] = m; x += w+aki
    rgb, a, ids, _ = toru(b, W, W, cam, 60, D.get('akarusa', 1.1)); k.shashin(rgb, a, ids=ids, nos={t['no']: t['no'] for t in T}); k.shashin_c = k.c.copy()
    # 見えている割合（ほかの体や小道具に隠れていないか）
    mieru(k, ow, ids, cam)
    # 文字
    if 'kage' in q: k.nuru(np.clip(1-np.hypot((k.X-90)/(q['kage'][2] if len(q['kage']) > 2 else 92), (k.Y-(7.5+ty)/2)/((ty-4)*.80)), 0, 1)**.7, q['kage'][0], q['kage'][1])
    nuru_daimei(k, D, cs); dm = k.dm
    z = D.get('maru_r', 12.5); hb = [(x, y+3.4, (font('maru', mm).getlength(t['name'])/PX+mm*1.3)/2) for t in T for x, y in [pos[t['no']]]]; k.zenshu(*oku(k, dm, hb, z), z, len(T), I['maru'][0], I['maru'][1], I['maru'][2]); k.info = f'大きさ {'/'.join(f'{q:.2f}' for q in kk)} 名前 {mm}mm 段 '+'/'.join(str(len(r)) for r in R)
    return [(t, pos[t['no']][0], pos[t['no']][1]+3.4, mm) for t in T]
