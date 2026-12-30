# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ブタ: 骨タイプ quad（4足）。顔レベル3、体レベル5。丸い体、前に折れた三角の耳、平たく丸い鼻、くるんと巻いたしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('pig')
PINK, ROSE = C(224,160,146), C(196,120,108)
body = t.add(ball(.30, .345, .25, 5, k=5), PINK, at=(0, .14, .35), grain='y', wear=.15)
head = t.add(ball(.345, .325, .27, 3, n=2.2, k=7), PINK, at=(0, -.15, .635), grain='x', wear=.15)
snout = t.add(ball(.128, .085, .095, 0, n=2.6, k=4), ROSE, at=(0, -.475, .585), grain='x', wear=.15)
t.eye(snout, .045, .588, .020)
t.eye(head, .19, .635, .032)
tri = [(-.105,-.075), (0,-.095), (.105,-.075), (.085,.03), (.0,.125), (-.085,.03)]
ear = two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .058*(1-(p[:,2]+.06)/.17)) & (p[:,2] > -.06), ROSE, PINK)
ears = t.add(plate(tri, .075, .024, n=2, seg=1), ear, at=(.225, -.235, .875), rot=(66, 20, 12), mirror=True, wear=.15)
leg = two_tone(lambda p: p[:,2] < -.045, ROSE, PINK)       # 下はひづめ
fore = t.add(ball(.092, .10, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.15, -.06, .118), mirror=True, wear=.15)
hind = t.add(ball(.096, .105, .125, 0, n=2.8, k=3, seat=.06), leg, at=(.155, .31, .118), mirror=True, wear=.15)
a = np.linspace(0, 2*math.pi*1.2, 13)
tail = t.add(tube([(.066*math.sin(x), .44+.012*i, .43+.066*(1-math.cos(x))) for i, x in enumerate(a)], [.036]*12+[.028], seg=6, n=1), ROSE, grain='x', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.15,-.06,.22), 'LeftLowerArm': (.15,-.06,.13), 'LeftHand': (.15,-.06,.05),
  'LeftUpperLeg': (.155,.31,.22), 'LeftLowerLeg': (.155,.31,.13), 'LeftFoot': (.155,.31,.05), 'Tail': (0,.43,.42)}
t.paint(main=[PINK], sub=[ROSE])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(PINK, lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.055))       # 左の脇腹
t.sakka(head, *sakka.join(PINK, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.062))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.080)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
