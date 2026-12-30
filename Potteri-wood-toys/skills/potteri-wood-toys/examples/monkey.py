# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# サル。顔レベル3、体レベル5。骨タイプ stand。ハート形の白木の顔、真横に付いた丸い耳、くるんと上がる長いしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('monkey')
M, D = C(176,116,72), 'darkbrown'
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.140)**2+((p[:,2]+.04)/.140)**2 < 1)
tummy = two_tone(OV, 'natural', M)
body = t.add(ball(.245, .225, .235, 5, k=5), tummy, at=(0, 0, .315), grain='x', wear=.15)
FC = lambda p: (p[:,1] < 0) & ((np.hypot((np.abs(p[:,0])-.105)/.120, (p[:,2]-.005)/.115) < 1) | (np.hypot(p[:,0]/.205, (p[:,2]+.105)/.105) < 1))
face = two_tone(FC, 'natural', M)
head = t.add(ball(.335, .310, .275, 3, n=2.2, k=8), face, at=(0, -.03, .720), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0]-.006, p[:,2]) < .066), 'natural', M)
ring = [(.112*math.cos(a), .115*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ear = t.add(plate(ring, .10, .03, n=1, seg=1), inner, at=(.385, -.02, .715), mirror=True, grain='z', wear=.15)
t.add(ball(.135, .055, .070, 0, n=2.2, k=4), 'natural', at=(0, -.318, .620), grain='x', wear=.15)
t.add(ball(.030, .020, .021, 0, n=2.2, k=2), 'ink', at=(0, -.368, .652), paint=True)
t.eye(head, .118, .712, .031)
arm = t.add(ball(.068, .075, .158, 0, n=2.3, k=3), M, at=(.275, -.05, .355), rot=(-12, -24, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.108, .145, .082, 0, n=2.7, k=3, seat=.06), D, at=(.132, -.07, .080), mirror=True, grain='y', wear=.15)
tail = t.add(tube([(0,.17,.20), (.09,.33,.16), (.25,.42,.24), (.35,.42,.39), (.29,.41,.52), (.18,.40,.49)], [.05, .05, .05, .05, .05, .046], seg=8, n=3), M, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.10,-.03,.46), 'LeftUpperArm': (.222,-.04,.468), 'LeftLowerArm': (.275,-.05,.355), 'LeftHand': (.32,-.06,.25),
  'LeftUpperLeg': (.13,0,.17), 'LeftLowerLeg': (.13,0,.10), 'LeftFoot': (.13,0,.05), 'Tail': (0,.20,.20)}
t.paint(main=M, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.045,), OV, w=.058, key=D))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.066))       # 後頭部
t.sakka(arm, *sakka.leave(M, sakka.end(2, -.065, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.020, seed=4)))
t.sakka(tail, *sakka.leave(M, lambda p: np.linalg.norm(p-np.array([.18,.40,.49]), axis=1)-.115-sakka.wob(p[:,1], 5))); t.sakka(ear+1, 'natural')       # しっぽの先と、右耳だけ白木
import motions      # 長いしっぽが前へ振れて後頭部に食い込まないよう、前向きの角度だけ小さくする
_drive = motions.drive
def drive(*a, **k):
    F = _drive(*a, **k)
    if 'Tail' in F: x, y, z = F['Tail']; F['Tail'] = (x*.3 if x > 0 else x, y, z)
    return F
motions.drive = drive
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail'})
