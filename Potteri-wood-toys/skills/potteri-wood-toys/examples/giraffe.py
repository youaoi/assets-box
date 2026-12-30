# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# キリン: 骨タイプ quad（4足）。顔レベル3、体レベル5。太めの長い首、茶色のまだら、先の丸い2本の角
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
from potteri import _h
import sakka
t = Toy('giraffe')
def spots(cell, gap, seed, keep=lambda c: np.ones(len(c), bool)):
    """まだら: ずらした格子の点ごとに、角の丸い多角形を1つ。gap はすき間の幅、keep は残すまだらの中心の範囲"""
    def f(p):
        q = p/cell; b = np.floor(q).astype(np.int64); D, Q = [], []
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                for k in (-1, 0, 1):
                    c = b+np.array([i, j, k]); o = np.stack([_h(c[:,0], c[:,1], c[:,2], seed+s) for s in (1, 2, 3)], 1)*.6+.2; Q.append(c+o); D.append(np.linalg.norm(q-c-o, axis=1))
        D = np.array(D); m = np.array(Q)[D.argmin(0), np.arange(len(p))]*cell; D = np.sort(D, 0); return (D[1]-D[0] > gap/cell) & (D[0] < .75) & keep(m)
    return f
bsp = spots(.17, .042, 3, lambda c: c[:,2] > -.13); nsp = spots(.155, .036, 12, lambda c: (c[:,2] < .80) & (c[:,2] > .53))
body = t.add(ball(.225, .30, .20, 5, k=6), two_tone(bsp, 'brown', 'yellow'), at=(0, .15, .425), grain='y', wear=.15)
neck = t.add(tube([(0,-.03,.42), (0,-.075,.56), (0,-.11,.70), (0,-.13,.86)], [.150, .132, .118, .110], seg=12, n=2), two_tone(nsp, 'brown', 'yellow'), grain='z', wear=.15)
head = t.add(ball(.225, .225, .185, 3, n=2.2, k=7), 'yellow', at=(0, -.165, .94), grain='x', wear=.15)
muz = t.add(ball(.140, .115, .100, 0, n=2.3, k=5), 'natural', at=(0, -.365, .885), grain='x', wear=.15)
t.eye(muz, .052, .905, .013)
t.eye(head, .142, .955, .029)
horn = t.add(tube([(0,0,-.03), (0,0,.05), (0,0,.092), (0,0,.115)], [.036, .034, .050, .050], seg=8, n=2), two_tone(lambda p: p[:,2] > .066, 'brown', 'yellow'), at=(.085, -.13, 1.115), rot=(0, 10, 0), mirror=True, wear=.15)
EO = [(-.05,-.035), (.03,-.058), (.10,-.045), (.145,.0), (.10,.045), (.03,.058), (-.05,.035)]
ear = t.add(plate(EO, .07, .025, n=1, seg=1), two_tone(lambda p: (p[:,1] < -.015) & (np.hypot((p[:,0]-.055)/.062, p[:,2]/.030) < 1), 'natural', 'yellow'), at=(.215, -.13, 1.015), rot=(0, -18, 12), mirror=True, grain='x', wear=.15)
hoof = two_tone(lambda p: p[:,2] < -.095, 'brown', 'yellow')
fore = t.add(ball(.078, .086, .165, 0, n=2.8, k=4, seat=.05), hoof, at=(.120, -.03, .158), mirror=True, wear=.15)
hind = t.add(ball(.080, .090, .165, 0, n=2.8, k=4, seat=.05), hoof, at=(.125, .315, .158), mirror=True, wear=.15)
tail = t.add(tube([(0,.42,.48), (0,.49,.44), (0,.515,.34), (0,.52,.26)], [.045, .045, .046, .060], seg=8, n=2), two_tone(lambda p: p[:,2] < .325, 'brown', 'yellow'), grain='z', wear=.15)
JOINTS = {'Hips': (0,.31,.38), 'Spine': (0,.28,.38), 'Chest': (0,.10,.44), 'UpperChest': (0,-.06,.55), 'Neck': (0,-.10,.70), 'Head': (0,-.13,.84),
  'LeftShoulder': (.09,-.03,.36), 'LeftUpperArm': (.12,-.03,.29), 'LeftLowerArm': (.12,-.03,.16), 'LeftHand': (.12,-.03,.05),
  'LeftUpperLeg': (.125,.315,.29), 'LeftLowerLeg': (.125,.315,.16), 'LeftFoot': (.125,.315,.05), 'Tail': (0,.43,.48)}
t.paint(main='yellow', sub='brown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(two_tone(lambda p: bsp(p) & ~((p[:,0] > 0) & (np.abs(p[:,1]-.08) < .066)), 'brown', 'yellow'), lambda p: p[:,1]-.08+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.055, .06), lambda p: p[:,0] > .03, w=.052))       # 左の脇腹
t.sakka(head, *sakka.join('yellow', lambda p: p[:,0]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.075, -.035), lambda p: p[:,1] > .02, w=.055))       # 後頭部
hf = sakka.end(2, -.110)
for i in (fore, hind): t.sakka(i, *sakka.leave('yellow', hf))
t.sakka(neck, mark=sakka.brush()); t.sakka(tail, *sakka.leave(two_tone(lambda p: p[:,2] < .325, 'brown', 'yellow'), sakka.end(2, .235)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', neck: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
