# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# シマウマ。顔レベル3、体レベル5。骨タイプ quad（4足）。白木の体に墨色の太い縞、縞の入った立つたてがみ、墨色の鼻先
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('zebra')
SUMI = C(88, 76, 74); HOOF = C(104, 88, 84)
def band(u, half): return np.abs(u-np.rint(u)) < half       # u の整数の所に、半幅 half の帯
def bstripe(p, wide=False):      # 胴: 縦の縞。下へ行くほど細くなり、お腹と胸の正面は白木。wide は作家性版で蝶を置く左の1本だけ太くする
    x, y, z = p.T; u = (y+.035*np.sin(z*9)+.02)/.145; h = .27*np.clip((z+.17)/.20, 0, 1)
    if wide: h = np.where((x > 0) & (np.rint(u) == 1), .43, h)
    return band(u, h) & (y > -.235)
def hstripe(p, wide=False):      # 頭: ほほから後ろは横の縞、おでこは中央から広がる縦の縞。目と鼻のまわりは空ける
    x, y, z = p.T; a = np.abs(x); u = (z+.30*(y+.1)+.03)/.125; h = .25*np.clip((y+.10)/.10, 0, 1)
    if wide: h = np.where((x > 0) & (y > .02) & (np.rint(u) == 1), .43, h)
    brow = (y < -.06) & (a < .130) & (z > .115+.25*a) & band(a/.088, .25*np.clip((z-.115-.25*a)/.07, 0, 1)*np.clip((-.06-y)/.05, 0, 1))
    return ((y > -.10) & (z < .235) & band(u, h)) | brow
body = t.add(ball(.255, .325, .225, 5, k=5), two_tone(bstripe, SUMI, 'natural'), at=(0, .13, .365), grain='y', wear=.15)
head = t.add(ball(.300, .300, .265, 3, n=2.2, k=7), two_tone(hstripe, SUMI, 'natural'), at=(0, -.14, .685), grain='x', wear=.15)
NOSE = two_tone(lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.072)/.018, (p[:,2]-.030)/.016) < 1), 'ink', HOOF)
muz = t.add(ball(.178, .150, .128, 2, n=2.3, k=4), NOSE, at=(0, -.40, .585), grain='x', wear=.15)
t.eye(head, .195, .700, .031)
ring = [(0, -.10), (.062, -.04), (.066, .04), (.036, .105), (0, .125), (-.036, .105), (-.066, .04), (-.062, -.04)]
EAR = two_tone(lambda p: (p[:,1] < -.02) & ((p[:,0]/.036)**2+((p[:,2]-.005)/.075)**2 < 1), SUMI, 'natural')
ears = t.add(plate(ring, .09, .026, n=1, seg=1), EAR, at=(.185, -.10, .965), rot=(0, 24, 0), mirror=True, wear=.15)
crest = [(-.30, .90), (-.27, .99), (-.17, 1.05), (-.04, 1.055), (.09, 1.01), (.18, .91), (.225, .78), (.225, .65), (.17, .56), (0, .70), (-.15, .82)]
MANE = two_tone(lambda p: band(np.arctan2(p[:,2]-.72, -p[:,0]-.06)/.42, .30), SUMI, 'natural')
mane = t.add(plate(crest, .105, .03, n=1, seg=1), MANE, rot=(0, 0, 90), grain='z', wear=.15)       # 頭のてっぺんから首の後ろへ続くたてがみ
LEG = lambda p: np.where((p[:,2] < -.062)[:, None], HOOF, two_tone(lambda q: band((q[:,2]-.022)/.085, .24), SUMI, 'natural')(p))
fore = t.add(ball(.088, .094, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.135, -.05, .140), mirror=True, wear=.15)
hind = t.add(ball(.092, .100, .150, 0, n=2.7, k=3, seat=.05), LEG, at=(.140, .30, .140), mirror=True, wear=.15)
TAIL = two_tone(lambda p: p[:,2] < .345, SUMI, 'natural')
tail = t.add(tube([(0, .41, .46), (0, .50, .42), (0, .545, .32), (0, .55, .21)], [.045, .046, .074, .055], seg=8, n=2), TAIL, grain='z', wear=.15)
t.paint(main=SUMI, sub=HOOF)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(two_tone(lambda p: bstripe(p, True), SUMI, 'natural'), lambda p: p[:,1]+.035*np.sin(p[:,2]*9)-.125, lambda p: p[:,2], (-.035, .085), lambda p: p[:,0] > .03, w=.048))       # 左の脇腹。太くした縞の中
t.sakka(head, *sakka.join(two_tone(lambda p: hstripe(p, True), SUMI, 'natural'), lambda p: p[:,0]-.165+.008*np.sin(p[:,2]*12), lambda p: p[:,2], (.035,), lambda p: p[:,1] > .02, w=.050))       # 後頭部の左（まん中はたてがみ）
for i in (fore, hind): t.sakka(i, *sakka.leave(LEG, sakka.end(2, -.105)))
t.sakka(muz, mark=sakka.brush()); t.sakka(tail, *sakka.leave(TAIL, sakka.end(2, .205))); t.sakka(ears+1, 'natural')       # 右耳だけ白木
JOINTS = {'Hips': (0,.30,.33), 'Spine': (0,.27,.33), 'Chest': (0,.10,.39), 'UpperChest': (0,-.03,.44), 'Neck': (0,-.03,.48), 'Head': (0,-.06,.52),
  'LeftShoulder': (.10,-.05,.32), 'LeftUpperArm': (.135,-.05,.25), 'LeftLowerArm': (.135,-.05,.14), 'LeftHand': (.135,-.05,.05),
  'LeftUpperLeg': (.14,.30,.25), 'LeftLowerLeg': (.14,.30,.14), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.41,.45)}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
