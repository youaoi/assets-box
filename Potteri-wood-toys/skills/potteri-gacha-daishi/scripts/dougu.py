# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0
"""情景の部品（3D の小道具・段の壁・床）と、遠くの絵（2D）。どれも木のおもちゃの仲間に見えるよう、丸い角と木目で作る。
小道具は fn(**値) → Mesh の一覧。底が y=0、まん中が x=z=0。長さの 1 は台紙の 30mm。ランプは L に足す。"""
import math
import numpy as np
from moderu import *
from kami import noise, W, PX, co

L = []                                        # この場面のランプ (x,y,z,色,強さ,大きさ)。置くときに場所へ動かす
def mokume(col, k=.10, seed=0, n=256):
    g = np.random.default_rng(seed); a = sum(np.interp(np.arange(n)+3*np.sin(np.arange(n)/n*6.28), np.linspace(0, n, c+1), np.r_[(v := g.normal(size=c)), v[:1]])/z for c, z in ((9, 1.5), (31, 2), (90, 3))); y = np.arange(n)[:, None]+2.5*np.sin(np.arange(n)[None]/n*2*np.pi)+1.5*np.sin(np.arange(n)[None]/n*6*np.pi+1); return ita(hexc(col)*(1+k*np.interp(y % n, np.arange(n), a)[..., None]))
_k = {}
def ki(col, seed=0, rough=.62, k=.09):
    q = (col, seed % 7, rough, k)
    if q not in _k: _k[q] = dict(tex=mokume(col, k, seed % 7), rough=rough)
    return _k[q]
def hikari(col, pw=1.1, base='6a4a3a'): return dict(col=base, emi=col, pw=pw, flag=2, rough=.8)
def rnd(s): return np.random.default_rng(s)

# ---- 形 ----
def kuda(P, r, mat, seg=14, maru=True):
    """点をつなぐ管。r は1つか、点ごと"""
    P = np.array(P, float); n = len(P)
    if n > 2:                                    # なめらかに通す
        t = np.linspace(0, n-1, (n-1)*6+1); i = np.clip(t.astype(int), 0, n-2); f = (t-i)[:, None]; Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); a, b, c, d = Q[i], Q[i+1], Q[i+2], Q[i+3]; r = np.interp(t, np.arange(n), np.broadcast_to(r, n)); P = .5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f**2+(-a+3*b-3*c+d)*f**3); n = len(P)
    r = np.broadcast_to(np.asarray(r, float), n).copy(); T = nrm(np.gradient(P, axis=0)); u = nrm(np.cross(T[0], [.13, .31, .94])); R = []
    if maru: e = [.0, .45, .8]; P = np.vstack([[P[0]-T[0]*r[0]*(1-k)*.9 for k in e], P, [P[-1]+T[-1]*r[-1]*(1-k)*.9 for k in e[::-1]]]); T = np.vstack([[T[0]]*3, T, [T[-1]]*3]); r = np.r_[[r[0]*math.sqrt(1-(1-k)**2) if k else 1e-4 for k in e], r, [r[-1]*math.sqrt(1-(1-k)**2) if k else 1e-4 for k in e[::-1]]]
    a = np.linspace(0, 2*np.pi, seg, endpoint=False)
    for p, t, q in zip(P, T, r): u = nrm(u-t*(u @ t)); v = np.cross(t, u); R.append(p+q*(np.cos(a)[:, None]*u+np.sin(a)[:, None]*v))
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return grid(R, (1, max(.3, d[-1])), True, mat)
def hira(pts, atsu, mat, dan=7):
    """平たい形（中心から見て星形ならよい）をふっくら厚くする。xy 平面、まん中が z=0"""
    p = np.array(pts, float); c = p.mean(0); q = []
    for i in range(len(p)): a, b = p[i], p[(i+1) % len(p)]; m = max(1, int(np.linalg.norm(b-a)/.03)); q += [a+(b-a)*k/m for k in range(m)]
    q = np.array(q); out = []
    for s in (1, -1): t = np.r_[1, np.cos(np.linspace(.35, np.pi/2, dan))]; z = atsu/2*np.sqrt(np.clip(1-t**4, 0, 1)); P = np.stack([np.column_stack([c+(q-c)*k, np.full(len(q), s*h)]) for k, h in zip(t, z)]); out.append(grid(P[:, ::s], close=True))
    m = awase(out, mat); m.uv = m.p[..., :2].copy(); return m
def hako(w, h, d, col, r=.05, seed=0, uvs=.6, rough=.62): return maru_hako(w, h, d, r, 4, ki(col, seed, rough), uvs)
def hoshi_pts(r, n=5, k=.45, rot=90): return [(q*math.cos(t), q*math.sin(t)) for i in range(n*2) for q, t in [(r if i % 2 == 0 else r*k, math.radians(rot)+i*math.pi/n)]]

# ---- 小道具 ----
def take(h=5, r=.085, col='7f9a4a', seed=0):
    g = rnd(seed); out = []; y = 0; M = ki(col, seed, .45, .07); F = ki('5f7a35', seed+2, .5, .05)
    while y < h: q = g.uniform(.42, .58); out.append(rokuro([(r*1.12, y), (r*1.14, y+.018), (r*.96, y+.045), (r*.94, y+q*.5), (r*.98, y+q-.03), (r*1.12, y+q)], 28, M)); y += q
    for _ in range(9): a, yy, l = g.uniform(0, 6.3), g.uniform(h*.45, h), g.uniform(.28, .5); out.append(tama(1, F, 14, sc=(l/2, .012, .045)).move((l/2, 0, 0)).move((0, yy, 0), yaw=math.degrees(a), roll=-g.uniform(15, 50)))
    return out
def chochin(r=.17, col='ffb347', pw=.8, himo=3., akari='ffba62'):
    t = np.linspace(-1, 1, 41); P = [(r*(1-abs(k)**2.6*.45)*(1+.025*np.cos(k*np.pi*9)), k*r*1.15) for k in t]; w = dict(col='3a2a24', rough=.5); L.append((0, 0, .35, akari, 1.5, .12))
    return [rokuro(P, 40, hikari(akari, pw, '8a4a1c')), *(rokuro([(0, 0), (r*.60, 0), (r*.62, .02), (r*.60, .05), (0, .05)], 28, w).move((0, s, 0)) for s in (r*1.12, -r*1.12-.05)), rokuro([(.008, 0), (.008, himo)], 8, w).move((0, r*1.2, 0))]
def ki_maru(h=1.7, r=.55, ha='6d8a4c', miki='7a5638', seed=0, mi=None):
    g = rnd(seed); o = [kuda([(0, 0, 0), (.03, h*.35, 0), (-.02, h*.7, 0)], [.15, .10, .08], ki(miki, seed))]; M = [ki(ha, seed+i, .8) for i in range(2)]
    for i, (x, y, q) in enumerate(((0, .0, 1), (-.62, -.25, .66), (.62, -.2, .7), (.1, .52, .72))): o.append(tama(r*q, M[i % 2], 36, .05, seed+i).move((x*r, h*.72+y*r+r*.3, g.uniform(-.1, .1)), yaw=50*i))
    if mi: o += [tama(.065, ki(mi, 1), 14).move((x*r, h*.72+y*r+r*.3, r*.86)) for x, y in ((-.5, .1), (.25, .35), (.55, -.25), (-.1, -.35))]
    return o
def ki_hari(h=2.2, r=.6, ha='4f7358', miki='7a5638', dan=3, seed=0):
    o = [rokuro([(0, 0), (.11, 0), (.09, h*.3)], 20, ki(miki, seed))]
    for i in range(dan): k = 1-i/dan*.52; y = h*.16+i*h*.25; q = h*.36; o.append(rokuro([(0, y), (r*k*.8, y-.02), (r*k, y+.05), (r*k*.93, y+.12), (r*k*.42, y+q*.62), (.05, y+q), (0, y+q+.02)], 36, ki(ha, seed+i, .8), (2, 1)))
    return o
def acacia(h=2.3, ha='7f8a3c', miki='6b4a34', seed=0):
    o = [kuda([(0, 0, 0), (.05, h*.4, 0), (-.05, h*.62, 0)], [.13, .09, .08], ki(miki, seed))]
    for x, y, r in ((-.72, .93, .55), (.62, .86, .5), (0, 1.03, .62)): o += [kuda([(-.03, h*.55, 0), (x*.5, h*(y-.16), 0), (x*.8, h*y, 0)], .055, ki(miki, seed+1)), tama(r, ki(ha, seed, .8), 36, .06, seed+int(r*100), (1, .34, .7)).move((x, h*y, 0))]
    return o
def ki_kare(h=2., col='5a4a48', seed=0):
    g = rnd(seed); M = ki(col, seed, .8); o = [kuda([(0, 0, 0), (.06, h*.35, 0), (-.05, h*.7, 0), (.05, h, 0)], [.15, .10, .065, .03], M)]
    for i, (y, s, l) in enumerate(((.42, 1, .75), (.55, -1, .85), (.72, 1, .5), (.8, -1, .42))): o.append(kuda([(0, h*y, 0), (s*l*.5, h*y+l*.22, .04), (s*l*.72, h*y+l*.62, 0)], [.055, .04, .02], M)); o.append(kuda([(s*l*.45, h*y+l*.2, .04), (s*l*.85, h*y+l*.25, 0)], [.03, .016], M))
    return o
def kinoko(h=.6, r=.34, kasa='cb6048', ten='f3eadc', kuki='efe3cf', akari=None, seed=0):
    o = [rokuro([(0, 0), (.13, 0), (.15, .05), (.09, h*.5), (.08, h)], 28, ki(kuki, seed))]; m = hikari(akari, .55, kasa) if akari else ki(kasa, seed, .5)
    o.append(rokuro([(0, h-.04), (r*.86, h-.06), (r, h+.01), (r*.95, h+.13), (r*.66, h+.30), (r*.3, h+.37), (0, h+.385)], 40, m, (2, 1)))
    if akari: L.append((0, h*.6, .3, akari, .7, .1))
    for a, k in ((90, .55), (20, .78), (150, .8), (60, .85), (112, .92)): o.append(tama(.06*(1.2-k*.3), ki(ten, 1), 14, sc=(1, .5, 1)).move((r*k*math.cos(math.radians(a)), h+.38-.30*k**2.4, r*k*math.sin(math.radians(a))), pitch=k*40))
    return o
def hana(h=.5, r=.17, col='e9a24a', shin='7a4a2a', n=7, seed=0):
    o = [kuda([(0, 0, 0), (.03, h*.5, 0), (0, h, 0)], .022, ki('6d8a4c', seed)), tama(1, ki('7f9a4a', 1), 14, sc=(.12, .02, .05)).move((.1, h*.35, 0), roll=25)]
    return o+[tama(1, ki(col, seed, .6), 14, sc=(r*.5, r*.30, .035)).move((r*.62, 0, 0)).move((0, h, .02), roll=360/n*i) for i in range(n)]+[tama(r*.36, ki(shin, 2), 16, sc=(1, 1, .6)).move((0, h, .05))]
def kusa(h=.4, n=7, col='7f9a4a', haba=.3, seed=0):
    g = rnd(seed); return [kuda([(x*.4, 0, z), (x*.7, q*.6, z), (x*1.25, q, z)], [.035, .028, .008], ki(col, seed+i % 2)) for i in range(n) for x, z, q in [((i/(n-1)-.5)*2*haba, g.uniform(-.06, .06), h*g.uniform(.65, 1.1)*(1-.35*abs(i/(n-1)-.5)))]]
def iwa(r=.35, col='8a8a90', hh=.7, seed=0): return [tama(r, ki(col, seed, .85), 40, .14, seed, (1, hh, .85)).move((0, r*hh*.55, 0), yaw=40*seed)]
def kessho(h=.9, r=.13, col='8fc4cc', n=5, akari=None, seed=0):
    g = rnd(seed); o = []
    for i in range(n):
        a = (i-(n-1)/2)*(48/max(1, n-1)*1.5); q = h*(1-.5*abs(i-(n-1)/2)/max(1, (n-1)/2))*g.uniform(.85, 1.1); w = r*g.uniform(.8, 1.15); m = rokuro([(w*.8, 0), (w, q*.72), (.012, q)], 6, hikari(akari, .45, col) if akari else dict(ki(col, seed+i, .28, .05), spec=.07)); p = m.p; fn = nrm(np.cross(p[:, 1]-p[:, 0], p[:, 2]-p[:, 0])); m.n = np.repeat(fn[:, None], 3, 1); o.append(m.move(((i-(n-1)/2)*r*1.05, 0, g.uniform(-.08, .12)), roll=-a, yaw=0))
    if akari: L.append((0, h*.5, .4, akari, .6, .1))
    return o
def saku(n=7, h=.8, w=.17, col='f2eadc', aida=.23, seed=0):
    o = [hako(n*aida+.1, .07, .05, col, .02, 1).move((0, y, -.05)) for y in (h*.28, h*.66)]
    return o+[hira([(-w/2, 0), (w/2, 0), (w/2, h*.86), (0, h), (-w/2, h*.86)], .07, ki(col, i)).move(((i-(n-1)/2)*aida, 0, 0)) for i in range(n)]
def tetsusaku(n=9, h=1., col='4a4650', aida=.2):
    M = ki(col, 1, .5, .05); return [kuda([(-n*aida/2, y, 0), (n*aida/2, y, 0)], .025, M) for y in (h*.2, h*.78)]+[m for i in range(n) for x in [(i-(n-1)/2)*aida] for m in (kuda([(x, 0, 0), (x, h, 0)], .022, M), rokuro([(0, h), (.05, h+.05), (.03, h+.10), (0, h+.20)], 12, M).move((x, 0, 0)))]
def kumo(w=1.2, col='fbf6ee', seed=0):
    g = rnd(seed); return [tama(r*w, ki(col, seed+i, .8, .035), 36, .03, seed+i).move((x*w, y*w, z*w), yaw=40*i) for i, (x, y, z, r) in enumerate(((-.34, .02, 0, .19), (-.10, .13, -.03, .26), (.17, .07, .02, .23), (.38, .0, -.02, .16), (.02, -.03, .1, .2)))]
def torii(h=2.5, w=2.6, col='c2503a', kasa='3f3638'):
    M = ki(col, 1, .55); o = [m for s in (1, -1) for m in (rokuro([(0, 0), (.13, 0), (.115, h*.9), (0, h*.9)], 32, M).move((s*w*.34, 0, 0), roll=s*2), rokuro([(0, 0), (.19, 0), (.19, .16), (.14, .2)], 28, ki(kasa, 2)).move((s*w*.34, 0, 0)))]
    return o+[hako(w*.86, .13, .15, col, .03, 1).move((0, h*.68, 0)), kuda([(-w/2, h*.955, 0), (-w*.25, h*.90, 0), (0, h*.89, 0), (w*.25, h*.90, 0), (w/2, h*.955, 0)], .095, M), kuda([(-w*.54, h*1.05, 0), (-w*.27, h*.985, 0), (0, h*.97, 0), (w*.27, h*.985, 0), (w*.54, h*1.05, 0)], .085, ki(kasa, 3)), hako(.16, h*.18, .1, col, .02, 2).move((0, h*.74, 0))]
def hitodama(r=.16, col='7fd0e8', pw=1.):
    L.append((0, 0, .25, col, .8, .1)); return [kuda([(0, 0, 0), (.02, r*1.0, 0), (r*.75, r*1.9, 0), (r*.45, r*2.9, 0)], [r, r*.72, r*.36, .01], hikari(col, pw, '3a6a80'), 24)]
def bohi(h=.8, w=.55, col='9a98a4', seed=0):
    pts = [(-w/2, 0), (w/2, 0), (w/2, h-w/2)]+[(w/2*math.cos(t), h-w/2+w/2*math.sin(t)) for t in np.linspace(0, np.pi, 14)[1:-1]]+[(-w/2, h-w/2)]; return [hira(pts, .22, ki(col, seed, .85)).move((0, .06, 0), roll=(-5, 4, 7, -3)[seed % 4]), hako(w*1.35, .12, .4, col, .04, seed+1), hako(w*.5, .035, .03, '5e5c68', .01).move((0, h*.62, .1), roll=(-5, 4, 7, -3)[seed % 4]), hako(w*.36, .035, .03, '5e5c68', .01).move((0, h*.48, .11), roll=(-5, 4, 7, -3)[seed % 4])]
def rousoku(h=.45, r=.085, col='f1e4cc', hi='ffb347'):
    L.append((0, h+.15, .2, hi, .9, .08)); return [rokuro([(0, 0), (r*1.5, 0), (r*1.4, .03), (r, .06), (r*.95, h-.03), (r*.8, h), (0, h-.02)], 28, ki(col, 1)), kuda([(r*.8, h-.03, r*.55), (r*.95, h*.72, r*.6)], .024, ki(col, 2)), kuda([(0, h+.03, 0), (0, h+.11, 0), (.015, h+.23, 0)], [.045, .042, .004], hikari(hi, 1.1, '8a4a1c'))]
def hashira(h=1.8, r=.2, col='d8b888', ore=False, seed=0):
    a = np.linspace(0, 2*np.pi, 72, endpoint=False); q = r*(1-.07*np.abs(np.sin(a*6))); P = np.stack([np.stack([k*q*np.cos(a), np.full_like(a, y)+(np.where(np.full_like(a, y) > h-.05, .09*np.sin(a*2+1)+.05*np.sin(a*5), 0) if ore else 0), -k*q*np.sin(a)], -1) for y, k in ((.14, 1.04), (h*.5, 1.), (h-.06, .93), (h, .9), (h, .02))]); o = [grid(P, (1, h), True, ki(col, seed, .8)), hako(r*2.9, .14, r*2.9, col, .04, seed+1)]
    return o if ore else o+[rokuro([(r*.9, h-.05), (r*1.35, h+.08), (r*1.35, h+.12)], 36, ki(col, seed+2, .8)), hako(r*3, .13, r*3, col, .04, seed+3).move((0, h+.10, 0))]
def taimatsu(h=1.1, hi='ff9a3c'):
    L.append((0, h+.35, .3, hi, 1.8, .12)); return [rokuro([(0, 0), (.12, 0), (.05, .06), (.045, h*.8), (.16, h), (.17, h+.09), (.12, h+.08), (0, h+.04)], 28, ki('8a5a34', 1)), kuda([(0, h+.08, 0), (0, h+.24, 0), (.05, h+.46, 0)], [.13, .11, .008], hikari(hi, 1.1, '8a3a1c')), kuda([(0, h+.08, .06), (-.02, h+.2, .08), (-.03, h+.3, .07)], [.075, .06, .006], hikari('ffd97a', 1.1, '8a5a1c'))]
def supika(w=.8, h=1.2, col='3f3a44', kon='2a2630', ac='c4707e', seed=0):
    o = [hako(w, h, .6, col, .06, seed)]
    for y, r in ((h*.33, min(w*.36, h*.27)), (h*.76, min(w*.22, h*.17))): o += [rokuro([(0, .02), (r*.3, .035), (r*.34, .02), (r*.80, .085), (r*.92, .11), (r, .075), (r*1.02, 0)], 36, ki(kon, 1, .5)).move((0, 0, 0), pitch=90).move((0, y, .30)), tama(r*.3, ki(ac, 2, .5), 20, sc=(1, 1, .55)).move((0, y, .34)), kuda([(r*.96*math.cos(t), r*.96*math.sin(t), 0) for t in np.linspace(0, 2*np.pi, 17)], .018, ki(ac, 3, .4), 8, False).move((0, y, .40))]
    return o
def spot(r=.2, col='3f3a44', hi='ffe0a0', muki=20):
    o = [rokuro([(0, 0), (r*.7, 0), (r*.75, .08), (r, .42), (r*.94, .42), (r*.86, .36)], 32, ki(col, 1, .4)), rokuro([(0, .37), (r*.86, .36)], 28, hikari(hi, 1.1))]; return [m.move((0, 0, 0), pitch=115, yaw=0).move((0, 0, 0), yaw=muki) for m in o]+[kuda([(0, 0, -.1), (0, .4, -.1)], .03, ki(col, 2))]
def truss(w=6.4, col='8a8894'):
    M = ki(col, 1, .35, .05); o = [kuda([(-w/2, y, 0), (w/2, y, 0)], .035, M) for y in (0, .3)]; n = int(w/.3); return o+[kuda([(-w/2+i*.3, 0 if i % 2 else .3, 0), (-w/2+(i+1)*.3, .3 if i % 2 else 0, 0)], .018, M, 8) for i in range(n)]
def koppu(h=1.1, r=.32, col='cb6048', col2='f3eadc', suto='f0c040', seed=0):
    n = 16; o = []
    for i in range(n): a = np.linspace(2*np.pi*i/n, 2*np.pi*(i+1)/n, 5); o.append(grid([np.stack([k*np.cos(a), np.full(5, y), -k*np.sin(a)], -1) for k, y in ((r*.72, 0), (r, h))], mat=ki(col if i % 2 else col2, i)))
    return o+[rokuro([(r*.98, h-.03), (r*1.09, h), (r*1.09, h+.06), (r*.95, h+.09), (r*.5, h+.13), (0, h+.14)], 36, ki(col2, 1)), kuda([(.05, h+.1, 0), (.09, h+.42, 0), (.28, h+.54, 0)], .035, ki(suto, 2))]
def bin_(h=.9, r=.22, col='7fd06a', gara='4a3a5a', pw=.5):
    L.append((0, h*.3, r+.2, col, .6, .1)); return [rokuro([(0, 0), (r*.92, 0), (r, .05), (r, h*.45), (r*.8, h*.6), (r*.34, h*.70), (r*.32, h*.88)], 36, hikari(col, pw, col)), rokuro([(r*.32, h*.85), (r*.46, h*.87), (r*.46, h*.93), (r*.3, h*.94), (r*.27, h*1.06), (0, h*1.07)], 28, ki('8a5a3a', 1)), rokuro([(r*1.012, h*.13), (r*1.02, h*.14), (r*1.02, h*.38), (r*1.012, h*.39)], 36, ki('efe3cf', 2)), tama(r*.16, ki(gara, 1), 16, sc=(1, 1, .4)).move((-.05, h*.27, r*1.02)), tama(r*.16, ki(gara, 1), 16, sc=(1, 1, .4)).move((.05, h*.27, r*1.02))]
def sango(h=1., col='d8707a', n=5, seed=0):
    g = rnd(seed); M = ki(col, seed, .7); o = []
    for i in range(n):
        x = (i-(n-1)/2)*.17; q = h*(1-.3*abs(i-(n-1)/2)/(n/2))*g.uniform(.8, 1.1); o.append(kuda([(x*.4, 0, 0), (x*1.2, q*.5, 0), (x*1.7, q, 0)], [.085, .065, .05], M)); s = 1 if i % 2 else -1; o.append(kuda([(x*1.15, q*.48, 0), (x*1.2+s*.15, q*.68, .05), (x*1.3+s*.17, q*.88, .05)], [.05, .045, .036], M))
    return o
def kaisou(h=1.6, col='4f8a6a', n=4, seed=0):
    g = rnd(seed); return [m.move((0, 0, 0), scale=(1, 1, .35)) for i in range(n) for x, q, f in [((i-(n-1)/2)*.16, h*g.uniform(.6, 1.05), g.uniform(0, 6))] for m in [kuda([(x+.09*math.sin(f+k*1.5), q*k/6, .1*(i % 2)) for k in range(7)], [.055, .075, .08, .08, .07, .055, .01], ki(col, seed+i % 3))]]
def entotsu(h=1.4, col='5c5660', hi='ff8a4a', seed=0):
    L.append((0, h, .4, hi, .7, .1)); return [rokuro([(0, 0), (.42, 0), (.33, h*.25), (.27, h*.3), (.29, h*.5), (.2, h*.62), (.23, h*.85), (.16, h), (.09, h-.02), (.08, h-.1), (0, h-.1)], 36, ki(col, seed, .9, .12)), rokuro([(0, h-.05), (.085, h-.06)], 20, hikari(hi, .9))]
def hata(w=5.6, tare=.45, n=11, cols=('cb6048', 'eab054', '7a9a8a', 'f2eadc'), k=1.):
    f = lambda x: -tare*(1-(2*x/w)**2); X = np.linspace(-w/2, w/2, 25); o = [kuda([(x, f(x), 0) for x in X], .014, ki('5a4a40', 1), 8, False)]
    for i in range(n): x = (i+.5)/n*w-w/2; s = w/n*.40*k; o.append(hira([(-s, 0), (s, 0), (s*.12, -s*2.1), (-s*.12, -s*2.1)], .05, ki(cols[i % len(cols)], i)).move((x, f(x), .01), roll=math.degrees(math.atan(8*tare*x/w**2))))
    return o
def denkyu(w=5.6, tare=.4, n=13, cols=('ffd27a',), pw=1.1, r=.06, kire=()):
    f = lambda x: -tare*(1-(2*x/w)**2); X = np.linspace(-w/2, w/2, 25); o = [kuda([(x, f(x), 0) for x in X], .012, dict(col='3a3036', rough=.6), 8, False)]
    for i in range(n): x = (i+.5)/n*w-w/2; o += [tama(r, dict(col='5a5458', rough=.4) if i in kire else hikari(cols[i % len(cols)], pw), 20, sc=(1, 1.15, 1)).move((x, f(x)-r*1.5, 0)), rokuro([(.028, 0), (.03, .06)], 12, dict(col='4a4046', rough=.5)).move((x, f(x)-.06, 0))]
    return o
def tento(h=2.2, r=1., col='b9524a', col2='efe3cf', seed=0):
    n = 16; o = []
    for i in range(n): a = np.linspace(2*np.pi*i/n, 2*np.pi*(i+1)/n, 5); M = ki(col if i % 2 else col2, i); o += [grid([np.stack([k*np.cos(a), np.full(5, y), -k*np.sin(a)], -1) for k, y in ((r*.86, 0), (r*.88, h*.5))], mat=M), grid([np.stack([k*np.cos(a), np.full(5, y), -k*np.sin(a)], -1) for k, y in ((r*1.02, h*.46), (r*1.03, h*.52), (r*.62, h*.70), (r*.22, h*.90), (.02, h))], mat=M)]
    return o+[tama(.07, ki('e0a840', 1), 18).move((0, h+.05, 0))]
def tsumiki(kumi=(('hako', 'cb6048'), ('tsutsu', 'eab054'), ('sankaku', '6f96a8')), s=.42, seed=0):
    y = 0; o = []; g = rnd(seed)
    for i, (k, c) in enumerate(kumi):
        M = ki(c, seed+i); yw = g.uniform(-14, 14); m = dict(hako=lambda: maru_hako(s, s, s, .035, 4, M, .8), naga=lambda: maru_hako(s*1.9, s*.55, s, .035, 4, M, .8), tsutsu=lambda: rokuro([(0, 0), (s*.46, 0), (s*.5, .03), (s*.5, s-.03), (s*.46, s), (0, s)], 40, M), sankaku=lambda: hira([(-s*.62, 0), (s*.62, 0), (0, s*.8)], s*.95, M), tama=lambda: tama(s*.5, M, 36).move((0, s*.5, 0)), hashi=lambda: hira([(-s*.9, 0), (-s*.42, 0)]+[(s*.42*math.cos(t), s*.42*math.sin(t)) for t in np.linspace(np.pi, 0, 9)[1:-1]]+[(s*.42, 0), (s*.9, 0), (s*.9, s*.8), (-s*.9, s*.8)], s*.9, M))[k](); o.append(m.move((g.uniform(-.03, .03), y, 0), yaw=yw)); y += dict(hako=s, naga=s*.55, tsutsu=s, sankaku=s*.8, tama=s, hashi=s*.8)[k]
    return o
def wakusei(r=.4, col='d8955c', wa=None, seed=0):
    o = [tama(r, ki(col, seed, .7, .16), 48).move((0, 0, 0), roll=18)]
    return o+([rokuro([(r*1.35, 0), (r*1.9, .012), (r*1.92, 0), (r*1.9, -.012), (r*1.35, 0)], 72, ki(wa, seed+1)).move((0, 0, 0), roll=18, pitch=16)] if wa else [])
def kureta(r=.3, col='8a84a0'): return [rokuro([(0, .02), (r*.6, .03), (r*.82, .09), (r, .10), (r*1.25, .015), (r*1.3, -.02)], 40, ki(col, 2, .9), (2, 1))]
def kekkyu(r=.3, col='cb5a50', kata=(20, 0, 25)):
    return [rokuro([(0, -.10*r), (r*.35, -.12*r), (r*.75, -.32*r), (r*.97, -.18*r), (r, 0), (r*.97, .18*r), (r*.75, .32*r), (r*.35, .12*r), (0, .10*r)], 48, ki(col, 1, .5, .05), (2, 1)).move((0, 0, 0), pitch=60+kata[0], yaw=kata[1], roll=kata[2])]
def hida(h=1., r=.2, n=4, col='d98a88', seed=0):
    g = rnd(seed); return [kuda([(x, 0, z), (x*1.03, q*.55, z), (x*1.12, q-r, z)], [r*1.1, r*.92, r*.86], ki(col, seed+i % 3, .55, .05), 24) for i in range(n) for x, z, q in [((i-(n-1)/2)*r*1.75, -.12*(i % 2), h*g.uniform(.7, 1.05))]]
def gama(h=1.5, n=4, seed=0):
    g = rnd(seed); return [m for i in range(n) for x, q in [((i-(n-1)/2)*.2, h*g.uniform(.72, 1.05))] for m in (kuda([(x*.6, 0, 0), (x, q*.6, 0), (x*1.2, q, 0)], .022, ki('7f9a4a', i)), kuda([(x*1.18, q-.12, 0), (x*1.24, q+.18, 0)], .06, ki('7a4a2c', i)), kuda([(x*.6, 0, .05), (x*1.5+.1, q*.45, .05), (x*2+.25*(1 if i % 2 else -1), q*.8, .05)], [.04, .035, .006], ki('6d8a4c', i)))]
def hasu(r=.4, col='7f9a5a', hana_=None):
    a = np.radians(np.linspace(25, 335, 30)); o = [hira([(0, 0)]+[(r*math.cos(t), r*math.sin(t)) for t in a], .06, ki(col, 1, .55)).move((0, .03, 0), pitch=-90)]
    return o+([tama(1, ki(hana_, i), 14, sc=(.05, .13, .03)).move((0, .11, .07)).move((0, .04, 0), pitch=0, yaw=i*51) .move((0, 0, 0)) for i in range(7)]+[tama(.05, ki('eab054', 1), 14).move((0, .12, 0))] if hana_ else [])
def subako(h=1.7, col='cf8a4a', yane='7a5a44'):
    return [rokuro([(0, 0), (.06, 0), (.055, h)], 20, ki('8a6a4a', 1)), hako(.6, .62, .5, col, .04, 1).move((0, h, 0)), rokuro([(.0, 0), (.13, 0)], 28, dict(col='2b2623', rough=.9)).move((0, 0, 0), pitch=90).move((0, h+.36, .257)), kuda([(0, h+.14, .24), (0, h+.14, .36)], .025, ki('8a6a4a', 2)), *(hako(.52, .07, .66, yane, .03, 3).move((0, 0, 0), roll=-s*38).move((s*.19, h+.70, 0)) for s in (1, -1))]
def neon(P, col='ff6a8a', r=.03, pw=1.2, tomeru=True): return [kuda(P, r, hikari(col, pw, col), 12, True)]
def neon_maru(rx=1., ry=1., col='ff6a8a', r=.03, pw=1.2): return [kuda([(rx*math.cos(t), ry*math.sin(t), 0) for t in np.linspace(0, 2*np.pi, 33)], r, hikari(col, pw, col), 12, False)]
def hoshi(r=.2, col='eab054', akari=None): return [hira(hoshi_pts(r), r*.5, hikari(akari, .9, col) if akari else ki(col, 1))]
def tare(ws=(.3, .55, .2, .45, .35), col='8ac45a', aida=.24, r=.09, akari=None): return [kuda([((i-(len(ws)-1)/2)*aida, .05, 0), ((i-(len(ws)-1)/2)*aida, -q, .02)], [r*.8, r], hikari(akari, .4, col) if akari else dict(ki(col, i, .25, .04), spec=.08)) for i, q in enumerate(ws)]
def tama_(r=.25, col='cb6048', shima=None): return [tama(r, ki(col, 1, .5), 36).move((0, r, 0))]+([kuda([(r*math.cos(t), r, r*math.sin(t)) for t in np.linspace(0, 2*np.pi, 25)], .028, ki(shima, 2), 8, False)] if shima else [])
def sekkan(h=.8, w=1.5, col='d9b27a', dan=3): return [hako(w*(1-i/dan*.62), h/dan, w*.7*(1-i/dan*.62), col, .035, i).move((0, i*h/dan, 0)) for i in range(dan)]
def fune(col='b98a5a'): return [m.move((0, 0, 0)) for m in [hira([(-.6, .28), (.6, .28), (.42, 0), (-.42, 0)], .45, ki(col, 1)), kuda([(0, .2, 0), (0, 1.1, 0)], .03, ki('7a5a3a', 1)), hira([(.05, .4), (.55, .45), (.05, 1.05)], .05, ki('f2eadc', 2))]]
DOUGU = {k.strip('_'): v for k, v in dict(take=take, chochin=chochin, ki_maru=ki_maru, ki_hari=ki_hari, acacia=acacia, ki_kare=ki_kare, kinoko=kinoko, hana=hana, kusa=kusa, iwa=iwa, kessho=kessho, saku=saku, tetsusaku=tetsusaku, kumo=kumo, torii=torii, hitodama=hitodama, bohi=bohi, rousoku=rousoku, hashira=hashira, taimatsu=taimatsu, supika=supika, spot=spot, truss=truss, koppu=koppu, bin=bin_, sango=sango, kaisou=kaisou, entotsu=entotsu, hata=hata, denkyu=denkyu, tento=tento, tsumiki=tsumiki, wakusei=wakusei, kureta=kureta, kekkyu=kekkyu, hida=hida, gama=gama, hasu=hasu, subako=subako, neon=neon, neon_maru=neon_maru, hoshi=hoshi, tare=tare, tama=tama_, sekkan=sekkan, fune=fune).items()}

# ---- 段の壁 ----
def kabe(kind, x0, x1, y0, y1, z, cols, seed=2, n=None):
    """段の正面。kind: ishi 丸い石 / renga れんが / block 大きな切り石 / ita 縦の板 / yoko 横の板 / maruta 丸太 / iwa 岩 / kumo 雲 / shima しま / tsumiki 積み木 / anp アンプ / mizo 金属の帯 / saibou 細胞"""
    g = rnd(seed); M = [ki(c, i, .8) for i, c in enumerate(cols)]; dk = '#'+''.join('%02x' % int(v*255*.52) for v in hexc(cols[0])); o = [maru_hako(x1-x0, y1-y0, .3, .02, mat=dict(col=dk, rough=.9)).move(((x0+x1)/2, y0, z-.2))]; H = y1-y0; pick = lambda: M[g.integers(len(M))]
    if kind in ('ishi', 'renga', 'block'):
        n = n or max(2, round(H/dict(ishi=.29, renga=.21, block=.44)[kind])); h = H/n; w0, w1, r = dict(ishi=(.34, .62, .09), renga=(.46, .46, .03), block=(.75, 1.25, .045))[kind]
        for a in range(n):
            x = x0-g.uniform(0, .3)-(w0/2 if a % 2 else 0)
            while x < x1: w = g.uniform(w0, w1); o.append(maru_hako(w-.02, h-.02, .34, r, 4, pick(), .8).move((x+w/2, y0+a*h+.01, z-.1+g.uniform(-.02, .02)), roll=g.uniform(-1, 1) if kind == 'ishi' else 0)); x += w
    elif kind in ('ita', 'shima', 'anp'):
        w = dict(ita=.3, shima=.34, anp=1.02)[kind]; k = int((x1-x0)/w)+1; X = -k*w/2
        for i in range(k):
            if kind == 'anp': o += [m.move((X+w*(i+.5), y0, z-.27)) for m in supika(w-.03, H, cols[i % len(cols)], '2a2630', cols[-1], i)]
            else: o.append(maru_hako(w-.02, H-.01, .3, .03, 4, M[i % len(M)] if kind == 'shima' else pick(), .5).move((X+w*(i+.5), y0, z-.1+(g.uniform(-.015, .015) if kind == 'ita' else 0))))
    elif kind in ('yoko', 'mizo'):
        n = n or max(2, round(H/dict(yoko=.31, mizo=.22)[kind])); h = H/n
        for a in range(n): o.append(maru_hako(x1-x0, h-.02, .3, .05 if kind == 'mizo' else .03, 4, M[a % len(M)], .5).move(((x0+x1)/2, y0+a*h+.01, z-.1)))
    elif kind == 'maruta':
        n = n or max(2, round(H/.34)); r = H/n/2
        for a in range(n):
            x = x0-g.uniform(0, 1.2)
            sg = '#'+''.join('%02x' % int(v*255*.60) for v in hexc(cols[0])); o.append(kuda([(x0-.2, y0+r*(2*a+1), z-.05), (x1+.2, y0+r*(2*a+1), z-.05)], r*.925, ki(sg, a, .85), 28, False))      # 継ぎ目の奥。黒く落ちないように
            while x < x1: w = g.uniform(1.3, 2.2); o.append(kuda([(x+.012, y0+r*(2*a+1), z-.05), (x+w-.012, y0+r*(2*a+1), z-.05)], r*.97, pick(), 28, False)); o += [rokuro([(0, .0), (r*.9, 0)], 24, ki('e2c08e', a)).move((0, 0, 0), roll=-90).move((x+w-.012, y0+r*(2*a+1), z-.05))]; x += w
    elif kind == 'iwa':
        for x in np.arange(x0, x1, .52):
            for a in range(max(1, round(H/.45))): h = H/max(1, round(H/.45)); o.append(tama(1, pick(), 32, .13, int(g.integers(99)), (.38, h*.62, .28)).move((x+g.uniform(-.08, .08)+(a % 2)*.26, y0+h*(a+.5), z-.08), yaw=g.uniform(-20, 20)))
    elif kind in ('kumo', 'saibou'):
        s = .46 if kind == 'kumo' else .40; n = max(2, round(H/(s*.72))); h = H/n
        for a in range(n):
            for x in np.arange(x0+(a % 2)*s*.5, x1, s): o.append(tama(1, pick() if kind == 'saibou' else M[0], 30, .03 if kind == 'kumo' else .015, int(g.integers(99)), (s*.58, h*.66, .27)).move((x+g.uniform(-.03, .03), y0+h*(a+.5), z-.08)))
    elif kind == 'tsumiki':
        n = n or max(2, round(H/.42)); h = H/n
        for a in range(n):
            x = x0-(.2 if a % 2 else 0); i = a*2
            while x < x1: w = (h, h*2, h)[i % 3]; o.append(maru_hako(w-.02, h-.02, .34, .04, 4, M[(i*3+a) % len(M)], .8).move((x+w/2, y0+a*h+.01, z-.1))); x += w; i += 1
    return o

# ---- 遠くの絵（k は Kami、hy は地平の mm）----
def maze(a, b, t): return hexc(a)*(1-t)+hexc(b)*t
def iro3(k, cs, y1):
    t = np.clip(k.Y/y1, 0, 1)[..., None]; c = [hexc(q) for q in cs]; k.c = np.where(t < .5, c[0]*(1-t*2)+c[1]*t*2, c[1]*(2-t*2)+c[2]*(t*2-1)).astype('f4')
def f_hoshi(k, hy, n=90, col='fff4d0', seed=4, r=(.12, .34), y1=None):
    g = rnd(seed)
    for _ in range(n): k.maru(g.uniform(-2, 182), g.uniform(-2, y1 or hy), g.uniform(*r), col, g.uniform(.35, .95))
def f_maru(k, hy, x=90, y=42, r=34, col='ffe9ac', col2='f3cb74', hikari_=.30, mura=.55):
    if hikari_: k.maru(x, y, r+7, col, hikari_, 6)
    k.maru(x, y, r, col); q = np.hypot(k.X-x, k.Y-y) < r-.1; k.nuru(np.clip(noise(W, W, 150, 2)*.5, 0, 1)*q, col2, mura); k.nuru(np.clip((np.hypot(k.X-x+r*.24, k.Y-y+r*.24)-r*.75)/r, 0, 1)*q, col2, .7)
def f_yama(k, hy, cols=('2b3a72', '1f2b58'), taka=20, seed=0, togari=0):
    for j, c in enumerate(cols):
        y = hy-taka*(1-j*.42); s = np.sin(k.X/19+j*2+seed)*.6+np.sin(k.X/8.3+j+seed)*.22
        if togari: s = np.abs(((k.X/(26-j*6)+j*.4+seed*.3) % 1)-.5)*3.2-.6+np.sin(k.X/5+j)*.06
        k.nuru(np.clip((k.Y-(y+taka*.42*s))*PX, 0, 1), c)
def f_mori(k, hy, cols=('6f8a78', '56735f'), taka=34, seed=0, hari=True):
    g = rnd(seed)
    for j, c in enumerate(cols):
        for x in np.arange(-6, 190, 11-j*1.5):
            x += g.uniform(-3, 3); h = taka*g.uniform(.7, 1.1)*(1-j*.22); b = hy+6
            if hari: [k.men([(x-h*.24*(1-q*.25), b-h*(.1+q*.27)), (x+h*.24*(1-q*.25), b-h*(.1+q*.27)), (x, b-h*(.52+q*.25))], c) for q in range(3)]; k.shikaku(x-.8, b-h*.2, x+.8, b, c)
            else: k.maru(x, b-h*.62, h*.36, c); k.maru(x-h*.2, b-h*.42, h*.26, c); k.maru(x+h*.2, b-h*.44, h*.26, c); k.shikaku(x-.9, b-h*.4, x+.9, b, c)
def f_machi(k, hy, cols=('3a3560', '2a2650'), mado='ffd27a', taka=40, seed=0, w=(9, 17)):
    g = rnd(seed)
    for j, c in enumerate(cols):
        x = -4
        while x < 186:
            q = g.uniform(*w); h = taka*g.uniform(.45, 1)*(1-j*.3); k.shikaku(x, hy-h, x+q-.6, hy+8, c, .8)
            for a in np.arange(x+2, x+q-3, 3.4):
                for b in np.arange(hy-h+3, hy, 4.6):
                    if g.uniform() < .38: k.shikaku(a, b, a+1.5, b+2.1, mado, .3, .8)
            x += q
def f_kosen(k, hy, x=90, y=-30, col='bfe6f0', al=.22, n=9, hiro=.9, seed=0):
    th = np.arctan2(k.X-x, k.Y-y); g = rnd(seed); m = np.zeros((W, W), 'f4')
    for i in range(n): a, w = (i/(n-1)-.5)*2*hiro+g.uniform(-.05, .05), g.uniform(.03, .09); m = np.maximum(m, np.clip(1-np.abs(th-a)/w, 0, 1)*g.uniform(.5, 1))
    k.nuru(m*np.clip(1-(k.Y-y)/210, 0, 1), col, al)
def f_awa(k, hy, n=40, col='d8f2f6', seed=0, r=(.6, 2.6), al=.5):
    g = rnd(seed)
    for _ in range(n): x, y, q = g.uniform(0, 180), g.uniform(4, hy+4), g.uniform(*r); k.maru(x, y, q, col, al*.45); k.maru(x-q*.3, y-q*.3, q*.28, 'ffffff', al)
def f_suji(k, hy, x=90, y=60, a='e8b85a', al=.5, n=32):
    th = (np.arctan2(k.Y-y, k.X-x)/(2*np.pi)*n) % 1; r = np.hypot(k.X-x, k.Y-y); k.nuru(np.clip((.25-np.abs(th-.5))*2*np.pi*r/n*PX+.5, 0, 1), a, al)
def f_mizutama(k, hy, col='ffffff', al=.35, ch=11, r=1.7):
    u, v = (k.X+k.Y)/ch, (k.X-k.Y)/ch; k.nuru(np.clip((r-np.hypot(u-np.round(u), v-np.round(v))*ch/1.414)*PX, 0, 1), col, al)
def f_tate(k, hy, col='ffffff', al=.2, ch=12): k.nuru(np.clip((ch*.25-np.abs(((k.X/ch) % 1)-.5)*ch)*PX+.5, 0, 1), col, al)
def f_kumo(k, hy, ps=((20, 60, 26), (150, 74, 30)), col='ffffff', al=.8):
    for x, y, w in ps:
        im = np.zeros((W, W), 'f4')
        for a, b, r in ((-.32, .02, .15), (-.12, -.07, .22), (.12, -.03, .19), (.34, .03, .13)): im = np.maximum(im, np.clip((r*w-np.hypot(k.X-x-a*w, k.Y-y-b*w))*PX, 0, 1))
        k.nuru(im*(k.Y < y+w*.12), col, al)
def f_suyari(k, hy, ps=((-8, 66, 66, 3.6), (118, 190, 71, 3.6), (40, 150, 79, 3.0)), col='c4cdf0', al=.5, seed=1):
    for j, (x0, x1, y, h) in enumerate(ps):
        g = rnd(seed+j); m = np.zeros((W, W), 'f4')           # まん中の帯をいちばん長くして、すき間を作らない
        for i in range(3): q = (x1-x0)*.35*(i != 1); a, b, c = x0+g.uniform(0, 1)*q, x1-g.uniform(0, 1)*q, y+i*h*.86+h/2; m = np.maximum(m, np.clip((h/2-np.hypot(np.maximum(np.maximum(a+h/2-k.X, k.X-b+h/2), 0), k.Y-c))*PX+.5, 0, 1))
        k.nuru(m, col, al)
def f_niji(k, hy, x=90, y=None, r=80, cols=('cb6048', 'e8a04a', 'efcf6a', '8fae7a', '7a9ab8'), h=5.4, al=.75):
    y = y or hy+10; d = np.hypot(k.X-x, k.Y-y)
    for i, c in enumerate(cols): k.nuru(np.clip((h/2-np.abs(d-r+i*h))*PX+.5, 0, 1), c, al)
def f_pyramid(k, hy, ps=((34, 58, 36), (140, 74, 46), (96, 40, 22)), cols=('d9a868', 'c48f54')):
    for x, w, h in sorted(ps, key=lambda q: q[2]): k.men([(x-w/2, hy+5), (x+w/2, hy+5), (x, hy-h)], cols[0]); k.men([(x+w*.12, hy+5), (x+w/2, hy+5), (x, hy-h)], cols[1])
def f_kanransha(k, hy, x=138, y=62, r=34, col='4a3f66', n=10, gon=('b9524a', 'c9954a', '6a8a8a')):
    for q, w in ((r, 1.3), (r*.82, .8)): k.nuru(np.clip((w/2-np.abs(np.hypot(k.X-x, k.Y-y)-q))*PX+.5, 0, 1), col)
    for s in (-1, 1): k.men([(x-1, y), (x+1, y), (x+s*r*.55+1.4, hy+6), (x+s*r*.55-1.4, hy+6)], col)
    for i in range(n): t = 2*np.pi*i/n+.2; a, b = x+r*math.cos(t), y+r*math.sin(t); k.men([(x-.3, y-.3), (x+.3, y+.3), (a+.3, b+.3), (a-.3, b-.3)], col); k.shikaku(a-3, b, a+3, b+5, gon[i % len(gon)] if i != 3 else col, 1.4); k.shikaku(a-3, b-.6, a+3, b+1.4, col, .6)
    k.maru(x, y, 3.2, col)
def f_wakusei(k, hy, x=150, y=60, r=15, col='c87a5a', wa=None, col2='a8604a'):
    if wa: d = np.hypot((k.X-x)*.95+(k.Y-y)*.3, ((k.Y-y)*.95-(k.X-x)*.3)*3.6); k.nuru(np.clip((r*.22-np.abs(d-r*1.62))*PX/3, 0, 1), wa, .9)
    k.maru(x, y, r, col); q = np.hypot(k.X-x, k.Y-y) < r-.1; k.nuru(np.clip(np.sin((k.Y-y+(k.X-x)*.25)/r*9)*1.4, 0, 1)*q, col2, .45); k.nuru(np.clip((np.hypot(k.X-x+r*.35, k.Y-y+r*.35)-r*.85)/r*2.4, 0, 1)*q, '1a1430', .45)
    if wa: k.nuru(np.clip((r*.22-np.abs(d-r*1.62))*PX/3, 0, 1)*((k.Y-y)*.95-(k.X-x)*.3 > 0), wa, 1)
def f_saibou(k, hy, n=26, col='e8a09a', col2='c9706c', seed=0, r=(5, 12), al=.55):
    g = rnd(seed)
    for _ in range(n): x, y, q = g.uniform(-4, 184), g.uniform(-4, hy+6), g.uniform(*r); k.maru(x, y, q, col, al); k.maru(x+q*.1, y+q*.08, q*.38, col2, al)
def f_kiri(k, hy, col='ffffff', al=.5, h=36): k.nuru(np.clip(1-np.abs(k.Y-hy)/h, 0, 1)**1.5*np.clip(.75+noise(W, W, 260, 7)*.25, 0, 1), col, al)
def f_kurage(k, hy, x=90, y=44, rx=62, ry=34, col='0f2c4a', al=.35, boke=8): k.nuru(np.clip(1-np.hypot((k.X-x)/rx, (k.Y-y)/ry), 0, 1)**.6, col, al)
def f_ha(k, hy, cols=('55713f', '6d8a4c'), seed=0, n=34, taka=26):
    """上のふちから垂れる葉むら"""
    g = rnd(seed)
    for j, c in enumerate(cols):
        for _ in range(n): x = g.uniform(-6, 186); y = g.uniform(-4, taka*(.25+.75*(abs(x-90)/90)**1.6)-j*5); k.maru(x, y, g.uniform(5, 9), c)
ENPO = {n[2:]: f for n, f in list(globals().items()) if n.startswith('f_')}
