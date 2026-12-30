# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# パンダ。顔レベル3、体レベル5。骨タイプ stand。白い頭と体に、炭色の耳・目のまわり・肩・手足。目が見えるよう、目のまわりだけ炭色を明るくする
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('giant_panda')
W, K, E = C(242,233,218), C(98,87,84), C(128,116,112)
BAND = lambda p: p[:,2]-.085-.03*np.cos(p[:,0]*9)      # 肩の帯の下の端
coat = two_tone(lambda p: BAND(p) > 0, K, W)
body = t.add(ball(.285, .255, .24, 5, k=6), coat, at=(0, 0, .315), grain='x', wear=.15)
def PATCH(p):
    x, z = np.abs(p[:,0])-.172, p[:,2]+.052; a = .6; u, v = x*math.cos(a)+z*math.sin(a), -x*math.sin(a)+z*math.cos(a)
    return (p[:,1] < 0) & (np.hypot(u/.066, v/.092) < 1)
face = two_tone(PATCH, E, W)
head = t.add(ball(.385, .335, .29, 3, n=2.25, k=8), face, at=(0, -.03, .725), grain='x', wear=.15)
ring = [(.108*math.cos(a), .104*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ear = t.add(plate(ring, .12, .034, n=1, seg=1), K, at=(.262, -.01, .962), rot=(0, 34, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.105, .062, .070, 0, n=2.2, k=4), 'natural', at=(0, -.338, .632), grain='x', wear=.15)
t.add(ball(.041, .024, .027, 0, n=2.2, k=2), 'ink', at=(0, -.393, .664), paint=True)
t.eye(head, .168, .682, .031)
arm = t.add(ball(.080, .086, .142, 0, n=2.3, k=3), K, at=(.294, -.06, .375), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.118, .150, .090, 0, n=2.7, k=3, seat=.06), K, at=(.15, -.07, .087), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.068, .06, .062, 0, k=2), W, at=(0, .255, .23), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.11,-.03,.46), 'LeftUpperArm': (.246,-.05,.468), 'LeftLowerArm': (.294,-.06,.375), 'LeftHand': (.336,-.07,.29),
  'LeftUpperLeg': (.15,0,.17), 'LeftLowerLeg': (.15,0,.10), 'LeftFoot': (.15,0,.05), 'Tail': (0,.21,.23)}
t.paint(main=W, sub=[K, E])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
sakka.brush.__defaults__ = (None, 5, 2, .055)      # 白い面では筋が濃く見えるので、刷毛目を標準の .085 より薄くする
t.sakka(body, *sakka.join(coat, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.055,), lambda p: (p[:,1] < 0) & (BAND(p) < 0), w=.062, key=K))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.11), lambda p: p[:,1] > 0, w=.07, key=K))       # 後頭部
t.sakka(arm, *sakka.leave(K, sakka.end(2, -.058, seed=6))); t.sakka(leg, *sakka.leave(K, sakka.end(2, -.022, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Hips'})
