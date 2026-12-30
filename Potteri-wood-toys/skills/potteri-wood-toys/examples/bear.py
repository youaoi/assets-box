# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# くま。顔レベル3、体レベル5。頭を大きく、目は低く離し、鼻先は小さく。手足は短く丸く、しっぽ付き
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('bear')
tummy = two_tone(lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.05)/.145)**2 < 1), 'natural', 'brown')
body = t.add(ball(.265, .235, .235, 5, k=5), tummy, at=(0, 0, .315), grain='x', wear=.15)
head = t.add(ball(.375, .315, .29, 3, n=2.25, k=7), 'brown', at=(0, -.03, .725), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.008) < .063), 'natural', 'brown')
ring = [(.112*math.cos(a), .108*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ear = t.add(plate(ring, .11, .03, n=1, seg=1), inner, at=(.255, -.02, .955), rot=(0, 32, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.115, .075, .080, 0, n=2.2, k=4), 'natural', at=(0, -.325, .635), grain='x', wear=.15)
t.add(ball(.040, .024, .027, 0, n=2.2, k=2), 'ink', at=(0, -.393, .668), paint=True)
t.eye(head, .185, .675, .031)
arm = t.add(ball(.075, .082, .138, 0, n=2.3, k=3), 'brown', at=(.278, -.06, .375), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.115, .145, .088, 0, n=2.7, k=3, seat=.06), 'darkbrown', at=(.142, -.07, .085), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.065, .06, .062, 0, k=2), 'brown', at=(0, .235, .24), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.11,-.03,.46), 'LeftUpperArm': (.232,-.05,.465), 'LeftLowerArm': (.278,-.06,.375), 'LeftHand': (.32,-.07,.29),
  'LeftUpperLeg': (.14,0,.17), 'LeftLowerLeg': (.14,0,.10), 'LeftFoot': (.14,0,.05), 'Tail': (0,.20,.24)}
t.paint(main='brown', sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.05)/.145)**2 < 1)
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.05,), OV, w=.062, key='darkbrown'))
t.sakka(head, *sakka.join('brown', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.11), lambda p: p[:,1] > 0, w=.07))       # 後頭部
t.sakka(arm, *sakka.leave('brown', sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave('darkbrown', sakka.end(2, -.022, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Hips'})
