# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 寝ぼけた死神。顔レベル3、体レベル7（すそ広がり）。骨タイプ stand。ずきんの先がナイトキャップのように垂れ、片目だけ閉じている。背中に三日月の刃の鎌をしょう
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_shinigami'); P, D, Y = C(122,98,124), C(122,98,124)*.78, 'yellow'
robe = t.add(ball(.320, .290, .285, 7, n=2.15, k=6, seat=.10), two_tone(lambda p: p[:,2] < -.165, D, P), at=(0, .01, .285), grain='x', wear=.15)
FC = lambda p: np.where(p[:,1] < 0, np.hypot(p[:,0]/.250, (p[:,2]+.045)/.185), 9)
def face(p):
    c = np.broadcast_to(P, p.shape).copy(); c[FC(p) < 1.18] = D; c[FC(p) < 1] = color('natural')
    x, z = p[:,0]-.128, p[:,2]+.050; c[(p[:,1] < 0) & (np.abs(x) < .050) & (np.abs(z-7*x*x+.009) < .0105)] = color('ink')       # 閉じた左目
    return c
head = t.add(ball(.365, .325, .280, 3, n=2.2, k=8), face, at=(0, -.03, .715), grain='x', wear=.15)
t.eye(head, -.128, .672, .033, mirror=False)
cap = t.add(tube([(0,.02,.90), (-.06,.05,1.03), (-.20,.06,1.06), (-.33,.05,.97)], [.20, .135, .085, .055], seg=10, n=2), P, grain='x', wear=.15)
pom = t.add(ball(.080, .080, .078, 0, k=3), Y, at=(-.375, .04, .885), grain='x', wear=.15)
arm = t.add(ball(.078, .090, .135, 0, n=2.3, k=3), P, at=(.305, -.09, .365), rot=(-22, -28, 0), mirror=True, grain='z', wear=.15)
stick = t.add(tube([(-.20,.315,.09), (.10,.365,.52), (.36,.375,.97)], [.036, .034, .036], seg=7, n=1), 'natural', grain='z', wear=.15)
moon = [(.04,.055), (-.09,.07), (-.20,.02), (-.265,-.09), (-.26,-.19), (-.20,-.11), (-.14,-.075), (.04,-.055)]
blade = t.add(plate(moon, .085, .024, n=2, seg=1), Y, at=(.36, .375, .97), rot=(0, 22, 180), grain='x', wear=.3)
foot = t.add(ball(.090, .110, .050, 0, n=2.5, k=3, seat=.08), 'natural', at=(.115, -.185, .045), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.12), 'Spine': (0,0,.20), 'Chest': (0,0,.30), 'UpperChest': (0,0,.39), 'Neck': (0,0,.45), 'Head': (0,0,.48),
  'LeftShoulder': (.12,-.03,.44), 'LeftUpperArm': (.240,-.05,.455), 'LeftLowerArm': (.305,-.09,.365), 'LeftHand': (.35,-.13,.28),
  'LeftUpperLeg': (.115,-.03,.12), 'LeftLowerLeg': (.115,-.05,.08), 'LeftFoot': (.115,-.10,.04)}
t.paint(main=[P, D], sub=Y)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(robe, *sakka.join(two_tone(lambda p: p[:,2] < -.165, D, P), lambda p: p[:,0]-.03+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.005,), lambda p: p[:,1] < 0, w=.066, line=sakka.end(2, -.215)))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.066))       # 後頭部
t.sakka(cap, mark=sakka.brush()); t.sakka(arm, *sakka.leave(P, sakka.end(2, -.060, seed=6)))
t.sakka(blade, *sakka.leave(Y, sakka.end(2, -.120))); t.sakka(pom, 'natural')       # ずきんの玉だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, amp=dict(head=.75, body=.8, arm=.9), bind={robe: 'Chest', arm: 'LeftUpperArm', stick: 'Chest', blade: 'Chest', foot: 'LeftLowerLeg'})
