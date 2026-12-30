# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ペンギン。顔レベル3、体レベル5。骨タイプ stand（翼＝腕）。大きい頭、白木のお腹と顔、短い翼とくちばし
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('penguin')
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.185)**2+((p[:,2]+.02)/.20)**2 < 1)       # お腹の白木
tummy = two_tone(OV, 'natural', 'blue')
body = t.add(ball(.285, .255, .265, 5, k=6), tummy, at=(0, 0, .335), grain='x', wear=.15)
FC = lambda p: (p[:,1] < 0) & ((np.hypot((np.abs(p[:,0])-.118)/.128, (p[:,2]+.03)/.125) < 1) | (np.hypot(p[:,0]/.17, (p[:,2]+.105)/.095) < 1))       # 顔の白木（ハート形）
face = two_tone(FC, 'natural', 'blue')
head = t.add(ball(.335, .30, .262, 3, n=2.2, k=8), face, at=(0, -.03, .755), grain='x', wear=.15)
beak = t.add(ball(.062, .062, .036, 0, n=2.2, k=3), 'deeporange', at=(0, -.335, .672), grain='x', wear=.15)
t.eye(head, .155, .725, .032)
wing = t.add(ball(.052, .105, .165, 0, n=2.3, k=3), 'blue', at=(.292, .0, .385), rot=(0, -24, 0), mirror=True, grain='z', wear=.15)
foot = t.add(ball(.105, .135, .055, 0, n=2.6, k=3, seat=.08), 'deeporange', at=(.125, -.09, .05), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.075, .085, .05, 0, k=2), 'blue', at=(0, .255, .175), grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.22), 'Chest': (0,0,.32), 'UpperChest': (0,0,.42), 'Neck': (0,0,.50), 'Head': (0,0,.53),
  'LeftShoulder': (.12,0,.50), 'LeftUpperArm': (.235,0,.51), 'LeftLowerArm': (.292,0,.385), 'LeftHand': (.35,0,.26),
  'LeftUpperLeg': (.125,0,.15), 'LeftLowerLeg': (.125,0,.10), 'LeftFoot': (.125,-.02,.06), 'Tail': (0,.21,.18)}
t.paint(main='blue', sub='deeporange')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.03,), OV, w=.062, key='deeporange'))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(wing, *sakka.leave('blue', sakka.end(2, -.075, seed=6))); t.sakka(foot, *sakka.leave('deeporange', sakka.end(1, -.075, seed=4)))
t.sakka(tail, 'natural')       # しっぽだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', wing: 'LeftUpperArm', foot: 'LeftLowerLeg', tail: 'Hips'})
