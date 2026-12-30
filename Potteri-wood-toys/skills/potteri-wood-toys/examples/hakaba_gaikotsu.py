# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# がいこつ。顔レベル3、体は積み輪。骨タイプ stand。大きな頭、輪を重ねたあばら、頭のてっぺんに咲いた赤い花
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_gaikotsu'); W, R = C(242,234,220), 'red'
SOCK = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.150)/.078, (p[:,2]+.045)/.088) < 1)       # 目の穴
NOSE = lambda p: (p[:,1] < 0) & (p[:,2] < -.112) & (p[:,2] > -.162) & (np.abs(p[:,0]) < .008+.6*(-.112-p[:,2]))
face = two_tone(lambda p: SOCK(p) | NOSE(p), 'ink', W)
head = t.add(ball(.375, .335, .275, 3, n=2.25, k=8), face, at=(0, -.02, .745), grain='x', wear=.15)
teeth = two_tone(lambda p: (p[:,1] < 0) & (np.abs(p[:,0]) < .15) & (p[:,2] > -.045) & (np.abs((p[:,0]/.066+.5) % 1-.5) < .085), 'ink', W)
jaw = t.add(ball(.195, .160, .085, 0, n=3.2, k=4), teeth, at=(0, -.130, .485), grain='x', wear=.15)
ribs = [t.add(ball(r, r*.88, .062, 0, n=2.4, k=4), W, at=(0, .02, z), grain='x', wear=.15) for r, z in ((.205, .195), (.245, .290), (.225, .385))]
arm = t.add(tube([(0,0,.125), (0,0,.06), (0,0,-.06), (0,0,-.125)], [.066, .043, .043, .070], seg=8, n=2), W, at=(.300, -.04, .315), rot=(-14, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.105, .140, .080, 0, n=2.6, k=3, seat=.06), W, at=(.125, -.06, .078), mirror=True, grain='y', wear=.15)
stem = t.add(tube([(0,0,0), (.01,0,.07), (.035,0,.14)], [.032, .030, .030], seg=6, n=1), R, at=(.09, -.02, .985), grain='z', wear=.15)
petal = [((.105+.032*math.cos(5*a))*math.cos(a), (.105+.032*math.cos(5*a))*math.sin(a)) for a in np.linspace(0, 2*math.pi, 20, endpoint=False)]
flower = t.add(plate(petal, .075, .022, n=1, seg=1), two_tone(lambda p: np.hypot(p[:,0], p[:,2]) < .046, 'natural', R), at=(.135, -.065, 1.150), rot=(-22, 0, 12), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.21), 'Chest': (0,0,.28), 'UpperChest': (0,0,.36), 'Neck': (0,0,.42), 'Head': (0,0,.46),
  'LeftShoulder': (.10,-.02,.42), 'LeftUpperArm': (.225,-.02,.425), 'LeftLowerArm': (.285,-.04,.315), 'LeftHand': (.33,-.06,.21),
  'LeftUpperLeg': (.125,0,.16), 'LeftLowerLeg': (.125,0,.10), 'LeftFoot': (.125,0,.05)}
t.paint(main=W, sub=R)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える。白い面なので、蝶は赤
sakka.brush.__defaults__ = (None, 5, 2, .055)
SIDE = lambda p: (p[:,0] > 0) & (p[:,2] > .055) & (p[:,1] < .02)       # 本人の左の額を通る、頭のひび
front = sakka.join(face, lambda p: p[:,0]-.150+.012*np.sin(p[:,2]*26), lambda p: p[:,2], (.135,), SIDE, w=.050, key=R)
back = sakka.join(front[0], lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.09), lambda p: p[:,1] > .02, w=.066, key=R)
t.sakka(head, back[0], lambda p: np.where(p[:,1] > .02, back[1](p), front[1](p)))
t.sakka(arm, *sakka.leave(W, sakka.end(2, -.085, seed=6))); t.sakka(leg, *sakka.leave(W, sakka.end(2, -.020, seed=4)))
t.sakka(ribs[1], 'natural')       # まん中のあばらだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={ribs[0]: 'Hips', ribs[1]: 'Spine', ribs[2]: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
