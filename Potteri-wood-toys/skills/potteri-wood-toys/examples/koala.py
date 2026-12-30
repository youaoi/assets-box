# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# コアラ。顔レベル3、体レベル5。骨タイプ stand。横に張り出した大きな耳と、縦長の大きな鼻
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('koala')
G, D = 'slate', C(112,118,120)
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.165)**2+((p[:,2]+.04)/.150)**2 < 1)
tummy = two_tone(OV, 'natural', G)
body = t.add(ball(.265, .245, .235, 5, k=5), tummy, at=(0, 0, .315), grain='x', wear=.15)
head = t.add(ball(.350, .315, .275, 3, n=2.25, k=8), G, at=(0, -.03, .715), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot((p[:,0]+.008)/.105, (p[:,2]+.012)/.098) < 1), 'natural', G)
ring = [(.168*math.cos(a), .158*math.sin(a)) for a in np.linspace(0, 2*math.pi, 14, endpoint=False)]
ear = t.add(plate(ring, .13, .038, n=1, seg=1), inner, at=(.375, -.02, .862), rot=(0, 20, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.060, .042, .088, 0, n=2.3, k=4), 'ink', at=(0, -.342, .668), paint=True)
t.eye(head, .165, .690, .031)
arm = t.add(ball(.076, .083, .140, 0, n=2.3, k=3), G, at=(.279, -.06, .375), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.115, .145, .088, 0, n=2.7, k=3, seat=.06), D, at=(.142, -.07, .085), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.11,-.03,.46), 'LeftUpperArm': (.233,-.05,.466), 'LeftLowerArm': (.279,-.06,.375), 'LeftHand': (.32,-.07,.29),
  'LeftUpperLeg': (.14,0,.17), 'LeftLowerLeg': (.14,0,.10), 'LeftFoot': (.14,0,.05)}
t.paint(main=G, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.045,), OV, w=.062, key=D))
t.sakka(head, *sakka.join(G, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.07))       # 後頭部
t.sakka(arm, *sakka.leave(G, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.022, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
