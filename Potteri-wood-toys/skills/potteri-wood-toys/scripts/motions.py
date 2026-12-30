# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
"""ゲーム（core/gfx/figure_pose.gd）と同じ名前・長さの動き。
channels(名前, u, 硬い) が「頭をどれだけ下げる」などの共通の量を返し、drive(骨タイプ, …) が骨タイプごとの骨に割り当てる。
角度は度。前へ＋、本人の左を向く＋、本人の左へ倒す＋。跳びは全高に対する割合。どの動きも休めの姿勢で始まり、終わる。"""
import math
from math import sin, pi
TAU = 2*pi
SEC = dict(joy=1.1, frustrated=.8, sorrow=1.0, fun=1.4, surprise=.6, idea=.55, shy=.9, root=.7, whew=.8, nod=.5, breath=1.8, sway=2.4, look=1.8)
clamp = lambda x: min(1., max(0., x))
eio = lambda x: .5-.5*math.cos(pi*clamp(x))
bump = lambda x: sin(clamp(x)*pi)
hold = lambda u, a, b, c: eio(u/a) if u < a else 1. if u < b else 1-eio((u-b)/(c-b))
def hop(u, h):                       # 沈む → のびる → 空中 → 着地。(高さ, 縦の拡縮)
    if u < .18: return 0, 1-.10*eio(u/.18)
    if u < .5: k = (u-.18)/.32; return h*sin(k*pi/2), .90+.17*eio(k)
    if u < .82: k = (u-.5)/.32; return h*math.cos(k*pi/2), 1.07-.07*eio(k)
    return 0, 1-.10*sin((u-.82)/.18*pi)

ZERO = dict(y=0, sy=1, ps=1, lean=0, tilt=0, turn=0, hp=0, hy=0, hr=0, al=0, ar=0, af=0, legs=0, tp=0, ty=0, drive=0, spin=0, bank=0)
def channels(n, u, hard=False):
    """y 跳び / sy 縦の拡縮 / ps 全体の拡縮 / lean tilt turn 体 / hp hy hr 頭 / al ar 左右の腕を外へ上げる / af 腕を前へ /
    legs 足を開く / tp ty しっぽ / drive 車が前へ進む量 / spin 回転（プロペラ・コマ。0〜1 で割り切れる回数）/ bank 大きく傾く（飛ぶ物・コマ）"""
    c = dict(ZERO); s2 = sin(u*TAU*2); b = bump(u)
    if n == 'joy':
        k = min(u/.62, 1)*2; i = min(int(k), 1); c['y'], c['sy'] = hop(k-i, .22 if i == 0 else .16)
        air = c['y']/.22; late = eio((u-.5)/.5)*(1-eio((u-.7)/.3))
        c.update(hp=-12*air+(1-c['sy'])*60*(air == 0), lean=-5*air, al=115*air+25*late, ar=115*air+25*late, legs=16*air, tilt=6*s2*late, hr=10*s2*late, tp=22*air, ty=22*sin(u*TAU*3)*b,
                 drive=.16*sin(u*TAU*1.5)*b, spin=2*eio(u), bank=16*sin(u*TAU)*b)
    elif n == 'frustrated':
        q = eio(u/.15)*(1-eio((u-.62)/.18)); sh = clamp((u-.12)/.15)*(1-clamp((u-.6)/.15)); pop = bump((u-.62)/.38) if u > .62 else 0
        if hard:                     # かたい物: かくっと傾いて止まり、ぱっと戻る
            z = min(u/.1, 1)*(1-eio((u-.55)/.14)); c.update(tilt=9*z, hr=9*z, hp=12*z, al=28*z, ar=28*z, bank=13*z, drive=-.05*z)
        else: c.update(sy=1-.15*q+.05*pop, lean=9*q, hp=13*q-5*pop, hy=11*sin(u*TAU*4.5)*sh, tilt=2.2*sin(u*TAU*8)*sh, al=(30+14*sin(u*TAU*8))*q, ar=(30-14*sin(u*TAU*8))*q, af=26*q, legs=5*q, tp=-14*q, ty=12*sin(u*TAU*4.5)*sh, bank=5*sin(u*TAU*7)*sh)
    elif n == 'sorrow':
        d = hold(u, .4, .72, 1); c.update(sy=1 if hard else 1-.05*d, lean=20*d, hp=26*d, hy=4*sin(u*TAU*1.5)*d, af=-16*d, al=-3*d, ar=-3*d, tp=-24*d, bank=24*d, drive=-.10*d)
    elif n == 'fun':
        a = abs(s2)*b; c.update(y=.035*a, sy=1 if hard else 1+.03*a, tilt=9*s2*b, hr=11*s2*b, hy=5*s2*b, turn=6*s2*b, al=(42+34*s2)*b, ar=(42-34*s2)*b, ty=26*s2*b, tp=8*b, drive=.05*s2*b, spin=2*eio(u), bank=14*s2*b)
    elif n == 'surprise':
        ia, m, k = clamp(u/.12), clamp((u-.12)/.14), 1-eio((u-.5)/.5); q = m*k
        c.update(y=.20*bump(u/.55) if hard else .11*q, sy=1 if hard else 1-.07*ia*(1-m)*k+.10*q, lean=-7*q, hp=-13*q, al=88*q, ar=88*q, legs=13*q, tp=30*q, bank=-6*q, drive=-.07*q)
    elif n == 'idea':
        q = hold(u, .2, .5, .95); c.update(y=.17*q, sy=1 if hard else 1+.10*q, hp=-9*q, hr=-6*q, al=120*q, ar=12*q, legs=6*q, tp=24*q, lean=-3*q, bank=-5*q, spin=eio(u))
    elif n == 'shy':
        q = hold(u, .22, .75, 1); w = sin(u*TAU*2)*q; c.update(turn=24*q+6*w, hy=16*q+4*w, hp=11*q, hr=8*q+3*w, tilt=3*w, lean=4*q, af=44*q, al=8*q, ar=8*q, ps=1-.06*q, tp=-6*q, ty=14*w, bank=7*w, legs=-3*q)
    elif n == 'root':
        k = min(u/.9, 1)*2; i = min(int(k), 1); c['y'], c['sy'] = hop(k-i, .13 if i == 0 else .10); g = bump(k-i) if u < .9 else 0; w = s2*b
        c.update(al=(110 if i == 0 else 30)*g, ar=(30 if i == 0 else 110)*g, tilt=6*w, hr=7*w, hp=-6*g, turn=5*w, tp=14*g, ty=20*w, legs=6*g, bank=10*w, drive=.05*g)
        if hard: c['sy'] = 1
    elif n == 'whew':
        t, p = hold(u, .2, .36, .52), bump((u-.5)/.5) if u > .5 else 0
        c.update(ps=1-.09*t+.04*p, lean=8*t-6*p, hp=13*t-11*p, al=20*t+22*p, ar=20*t+22*p, af=30*t, tp=-12*t+10*p, legs=-3*t+4*p, bank=8*t-6*p, drive=-.05*t)
    elif n == 'nod': c.update(hp=20*b, lean=5*b, sy=1 if hard else 1-.02*b, tp=5*b, bank=6*b)
    elif n == 'breath': c.update(sy=1 if hard else 1+.022*b, lean=-1.5*b, hp=-3*b, al=6*b, ar=6*b, tp=4*b, legs=2*b, bank=2*b)
    elif n == 'sway': w = sin(u*TAU)*b; c.update(tilt=4*w, hr=5*w, al=5*b, ar=5*b, ty=12*w, bank=5*w, drive=.02*w)
    elif n == 'look': w = sin(u*TAU)*b; c.update(turn=9*w, hy=27*w, hr=3*w, ty=-10*w, hp=-3*b, bank=3*w)
    if hard: c['sy'] = 1
    return c

WHEELS = [s+b for s in ('Left', 'Right') for b in ('Hand', 'Foot')]; FEET = ['LeftFoot', 'RightFoot']
def drive(kind, n, u, hard=False, arm=1., head=1., body=1., armf=1., leg=1.):
    """その瞬間の {骨: (前へ, ひねり, 横)}。'Root' は {y, sy, ps, p, w, r, fwd, spin}。plant=床に残す骨、reach=前へ出す足、wheels=転がす骨。arm/armf/head/body/leg: 腕の上げ・腕の前後・頭・体・4足の後ろ足の動きの大きさ（部品が食い込むおもちゃは小さくする）"""
    c = channels(n, u, hard)
    for k, f in (('hp', head), ('hy', head), ('hr', head), ('lean', body), ('tilt', body)): c[k] *= f
    R = dict(y=c['y'], sy=c['sy'], ps=c['ps'], p=0, r=0, w=c['turn'], fwd=0, spin=0); K = {'Root': R}
    L, T, Al, Ar, A = c['lean'], c['tilt'], c['al']*arm, c['ar']*arm, c['af']*arm*armf
    def arms(k, f=1): K['LeftUpperArm'] = (-A*f, 0, -Al*k); K['RightUpperArm'] = (-A*f, 0, Ar*k)
    if kind in ('stand', 'round'):
        for b, f in (('Spine', .4), ('Chest', .35), ('UpperChest', .25)): K[b] = (L*f, 0, T*f)
        K['Head'] = (c['hp'], c['hy'], c['hr']); K['Tail'] = (c['tp'], c['ty'], 0)
        if arm: arms(1)
        if kind == 'round': K['LeftUpperLeg'] = (0, 0, -c['legs']*.3)      # 積み木の横の円柱
        if kind == 'stand' and not hard: K['LeftLowerLeg'] = (0, 0, -c['legs']); K['RightLowerLeg'] = (0, 0, c['legs'])
    elif kind == 'quad':
        K['Spine'] = (L*.45, 0, 0); R['r'] = T*.55; K['Head'] = (c['hp']+L*.25, c['hy'], c['hr']); K['Tail'] = (c['tp'], c['ty'], 0)
        if L > 0: K['reach'] = ['LeftUpperArm', 'RightUpperArm']
        else: K['LeftUpperArm'] = (-Al*.3-A*.3, 0, 0); K['RightUpperArm'] = (-Ar*.3-A*.3, 0, 0)
        K['LeftUpperLeg'] = K['RightUpperLeg'] = (c['legs']*1.3*leg, 0, 0)
    elif kind == 'car':
        K['Spine'] = (L*.45+c['hp']*.2, 0, T*.8+c['hr']*.15); K['plant'] = WHEELS; K['wheels'] = WHEELS; R['fwd'] = c['drive']; R['w'] = c['turn']+c['hy']*.4
        if n in ('surprise', 'idea'): R['p'] = -7*c['y']/.2
    elif kind in ('fish', 'bird_fly'):
        K['Hips'] = (L*.6+c['hp']*.35, c['hy']*.6, T*.7+c['bank']*.35 if n not in ('sorrow', 'surprise', 'whew', 'nod', 'breath', 'idea') else 0); K['Tail'] = (c['tp']*.6, c['ty']*1.1, 0)
        K['Head'] = (c['hp']*.5, c['hy']*.5, c['hr']*.6); arms(.42, .3)
        if kind == 'bird_fly' and n in ('joy', 'fun', 'root', 'idea', 'surprise'):      # 羽ばたく
            f = 22*sin(u*SEC[n]*TAU*3.2)*bump(u); K['LeftUpperArm'] = (0, 0, -Al*.2-f); K['RightUpperArm'] = (0, 0, Ar*.2+f)
            R['y'] = max(R['y'], .16*bump(u) if n != 'surprise' else 0)
    elif kind == 'bird_perch':
        R['y'] = 0; R['w'] = 0; K['Hips'] = (L*.8, c['turn'], T*.8); K['Head'] = (c['hp']*.8, c['hy'], c['hr']); K['Tail'] = (c['tp'], c['ty']*.5, 0); K['plant'] = FEET; arms(.8, .3)
    elif kind == 'plane':            # 機首＝プロペラを Head にし、前後の軸で回す
        t = u*SEC[n]; pw = dict(joy=3, fun=3, surprise=1, idea=2, root=2, look=1, breath=1, sway=1).get(n, 0); fly = n in ('joy', 'fun', 'root', 'idea', 'surprise')
        K['Head'] = (0, 0, 360*pw*eio(u)); R['y'] = max(R['y'], .16*bump(u)) if fly else R['y']
        side = n in ('joy', 'fun', 'root', 'sway', 'look', 'shy') or (n == 'frustrated')
        K['Hips'] = (L*.5+c['hp']*.35, c['hy']*.4, c['bank'] if side else 0); K['Tail'] = (0, 0, 0); arms(.07, 0)
    elif kind == 'jelly':            # かさがふくらんで縮み、足が遅れて開く
        K['Hips'] = (L*.2+c['hp']*.12, c['hy']*.5, T*.7); K['UpperChest'] = (L*.5+c['hp']*.3, 0, T*.4+c['hr']*.3)
        if n in ('sorrow', 'whew', 'nod', 'breath', 'sway', 'look', 'shy'): K['plant'] = ['LeftUpperArm', 'RightUpperArm', 'LeftUpperLeg', 'RightUpperLeg']; return K
        f = max(-14, min(34, (Al+Ar)*.13+c['legs']*.6)); w = 6*sin(u*TAU*3)*bump(u); d = (Al-Ar)*.10
        K['LeftUpperArm'] = (-f-w, 0, -f-d); K['RightUpperArm'] = (-f+w, 0, f-d); K['LeftUpperLeg'] = (f+w, 0, -f-d); K['RightUpperLeg'] = (f-w, 0, f-d)
    elif kind == 'top':              # 先端を軸に、軸を傾けて回す
        a = c['bank']; R['spin'] = 360*c['spin']; R['w'] = c['turn']+c['hy']
        if n in ('joy', 'fun', 'root'): e = 12*bump(u); R['p'], R['r'] = e*sin(u*TAU*2), e*math.cos(u*TAU*2)
        elif n in ('frustrated', 'sway', 'look', 'shy'): R['r'] = a
        elif n == 'sorrow': R['r'] = a; R['p'] = a*.3
        else: R['p'] = a
        K['Head'] = (0, 0, 0)
    return K
