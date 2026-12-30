# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# イヌ: 骨タイプ quad（4足）。顔レベル3、体レベル5。黄土色の体に、こげ茶のたれ耳と片目のぶち。立った耳のコーギーとは、たれ耳とぶちで見分ける
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('dog')
TAN = C(214,160,100); PATCH = 'darkbrown'
bib = two_tone(lambda p: (p[:,1] < -.10) & (np.abs(p[:,0]) < .15) & (p[:,2] < .06), 'natural', TAN)
body = t.add(ball(.255, .32, .225, 5, k=6), bib, at=(0, .13, .335), grain='y', wear=.15)
def face(p):
    c = np.broadcast_to(TAN, p.shape).copy()
    c[(p[:,1] < 0) & (((p[:,0]-.165)/.092)**2+((p[:,2]+.015)/.105)**2 < 1)] = color(PATCH)       # 本人の左目のぶち
    c[(p[:,1] < 0) & (np.abs(p[:,0]) < .048*np.sqrt(np.clip((.185-p[:,2])/.16, 0, 1))+.10*np.clip(-.02-p[:,2], 0, .3)/.3)] = color('natural')       # 鼻すじ
    return c
head = t.add(ball(.35, .335, .27, 3, n=2.2, k=9), face, at=(0, -.155, .635), grain='x', wear=.15)
ears = t.add(ball(.058, .118, .180, 4, n=2.2, k=5), PATCH, at=(.312, -.13, .672), rot=(0, -22, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.125, .085, .082, 0, n=2.2, k=4), 'natural', at=(0, -.475, .545), grain='x', wear=.15)
t.add(ball(.046, .027, .031, 0, n=2.2, k=2), 'ink', at=(0, -.552, .580), paint=True)
t.eye(head, .165, .620, .032)
fore = t.add(ball(.09, .10, .115, 0, n=2.7, k=3, seat=.06), TAN, at=(.135, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.094, .107, .115, 0, n=2.7, k=3, seat=.06), TAN, at=(.14, .29, .112), mirror=True, wear=.15)
tail = t.add(tube([(0,.40,.40), (0,.50,.47), (0,.545,.58), (0,.52,.68)], [.055, .06, .058, .045], seg=9, n=3), TAN, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.135,-.06,.21), 'LeftLowerArm': (.135,-.06,.12), 'LeftHand': (.135,-.06,.05),
  'LeftUpperLeg': (.14,.29,.21), 'LeftLowerLeg': (.14,.29,.12), 'LeftFoot': (.14,.29,.05), 'Tail': (0,.40,.40)}
t.paint(main=[TAN], sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(bib, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.052))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(TAN, sakka.end(2, -.055)))
t.sakka(tail, *sakka.leave(TAN, sakka.end(2, .64, -1))); t.sakka(ears, mark=sakka.brush(), only=True); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
