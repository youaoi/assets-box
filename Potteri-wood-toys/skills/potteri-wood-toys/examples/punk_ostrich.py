# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# とげ髪のダチョウ（キーボード）。顔レベル3、体レベル5。骨タイプ stand（翼＝腕）。長い首の先に、放射状に立てた黄緑のとげ髪。首に鋲のチョーカー、革ブーツ
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_ostrich'); PLM, LIM = C(112,92,114), C(168,178,84)
body = t.add(ball(.285, .33, .245, 5, k=6), PLM, at=(0, .09, .435), grain='y', wear=.15); light(t, body, .36)
neck = t.add(tube([(0,-.10,.50), (0,-.20,.62), (0,-.215,.76), (0,-.20,.90)], [.125, .100, .088, .088], seg=9, n=1), 'natural', grain='z', wear=.15)
ruff = t.add(ball(.165, .155, .075, 0, k=4), LEATHER, at=(0, -.165, .575), rot=(32, 0, 0), grain='x', wear=.15); light(t, ruff, .6)
head = t.add(ball(.215, .21, .180, 3, n=2.1, k=6), 'natural', at=(0, -.225, .985), grain='x', wear=.15)
beak = t.add(ball(.098, .105, .040, 0, n=2.3, k=3), LEATHER, at=(0, -.430, .945), grain='x', wear=.15); light(t, beak, .7)
t.eye(head, .118, .985, .033)
hs = []
for a in (-84, -56, -28, 0, 28, 56, 84):
    d = (math.sin(rad(a)), .28, math.cos(rad(a))); hs += stud(t, head, (0, -.225, .985), d, .058, .25 if abs(a) < 80 else .20, LIM, aim=d, seg=6, mid=True, sink=.03, wear=.2)
for a in (-42, 0, 42): d = (math.sin(rad(a)), 1.0, .9*math.cos(rad(a))); hs += stud(t, head, (0, -.225, .985), d, .055, .21, LIM, aim=d, seg=6, mid=True, sink=.03, wear=.2)
light(t, head, .45)
col = band(t, (0, -.216, .765), .108, .108, .062, (-108, -54, 0, 54, 108), r=.024, sh=.050, seg=10)
wing = t.add(ball(.065, .19, .135, 2, n=2.2, k=4), PLM, at=(.275, .08, .46), rot=(-14, -10, 0), mirror=True, grain='y', wear=.15); light(t, wing, .35)
plume = [t.add(ball(.085, .105, .10, 0, k=2), c, at=(x, .42, z), rot=(-30, 0, 0), wear=.15) for x, z, c in ((0, .60, LIM), (.105, .53, PLM), (-.105, .53, PLM))]
leg = t.add(tube([(.125,.03,.32), (.125,.03,.08)], [.062, .056], seg=8, n=1), 'natural', mirror=True, wear=.15)
foot = boots(t, .13, -.02, .105, .15, .082, .5)
t.paint(main=[PLM], sub=[LIM])
t.sakka(body, mark=sakka.brush())
t.sakka(wing, *sakka.join(PLM, lambda p: p[:,1]+.02+.006*np.sin(p[:,2]*16), Z, (.04, -.055), lambda p: p[:,0] > 0, w=.045, line=sakka.end(1, .125, -1), key='natural'), only=True)
t.sakka(wing+1, *sakka.leave(PLM, sakka.end(1, .125, -1)), only=True); t.sakka(foot, *sakka.leave(LEATHER, sakka.end(2, -.018, seed=4)))
t.sakka(hs[2], 'natural', wear=.15)
J = {'Hips': (0,.06,.26), 'Spine': (0,.06,.32), 'Chest': (0,.0,.42), 'UpperChest': (0,-.12,.52), 'Neck': (0,-.21,.80), 'Head': (0,-.21,.86),
  'LeftShoulder': (.14,.0,.52), 'LeftUpperArm': (.245,-.03,.53), 'LeftLowerArm': (.285,.08,.47), 'LeftHand': (.31,.22,.42), 'LeftUpperLeg': (.125,.03,.32), 'LeftLowerLeg': (.125,.03,.28), 'LeftFoot': (.125,.03,.06), 'Tail': (0,.36,.52)}
t.build(OUT, bones='stand', joints=J, amp=dict(head=.8, body=.6, arm=.6),
        bind={body: 'Spine', neck: 'UpperChest', ruff: 'UpperChest', **B(col, 'UpperChest'), wing: 'LeftUpperArm', leg: 'LeftLowerLeg', foot: 'LeftLowerLeg', **B(plume, 'Tail')})
