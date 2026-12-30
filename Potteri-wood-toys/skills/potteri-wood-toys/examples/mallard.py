# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# カモ（マガモのオス）。顔レベル3、体レベル5。骨タイプ stand（翼＝腕）。緑の頭、白木の首輪、茶色の胸、平たい黄色のくちばし、青い差し色の翼、くるんと巻いた尾
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import potteri, sakka
PALETTE['mallard'] = C(78,116,92)
t = Toy('mallard')
CH = lambda p: p[:,1] < -.10+.25*p[:,2]
coat = two_tone(CH, 'brown', 'natural')       # 胸は茶色、おなかから後ろは白木
body = t.add(ball(.285, .37, .225, 5, n=2.2, k=7), coat, at=(0, .10, .295), grain='y', wear=.15)
ring = t.add(lathe([(.10,-.06), (.165,-.055), (.187,0), (.165,.045), (.10,.05)], seg=16, n=1), 'natural', at=(0, -.105, .497), rot=(4,0,0), grain='x', wear=.15)
head = t.add(ball(.262, .262, .228, 3, n=2.1, k=7), 'mallard', at=(0, -.13, .715), grain='x', wear=.15)
beak = t.add(ball(.088, .115, .036, 0, n=2.6, k=3), 'yellow', at=(0, -.415, .645), rot=(6,0,0), grain='y', wear=.15)
t.eye(head, .138, .702, .032)
WG = lambda p: np.where((np.abs(p[:,1]-.10) < .042)[:,None], color('blue'), color('brown'))
wing = t.add(ball(.055, .205, .115, 2, n=2.3, k=4), WG, at=(.272, .15, .345), rot=(-14,-10,0), mirror=True, grain='y', wear=.15)
foot = t.add(ball(.09, .13, .05, 0, n=2.5, k=3, seat=.08), 'deeporange', at=(.125, .0, .046), mirror=True, grain='y', wear=.15)
tail = t.add(tube([(0,.40,.33), (0,.50,.36), (0,.555,.44), (0,.51,.515)], [.08, .07, .06, .046], seg=8, n=2), 'brown', grain='y', wear=.15)
JOINTS = {'Hips': (0,.08,.13), 'Spine': (0,.08,.19), 'Neck': (0,-.08,.50), 'Head': (0,-.10,.52),
  'LeftShoulder': (.12,.02,.40), 'LeftUpperArm': (.25,.0,.39), 'LeftLowerArm': (.275,.15,.345), 'LeftHand': (.28,.33,.30),
  'LeftUpperLeg': (.125,.05,.15), 'LeftLowerLeg': (.125,.04,.10), 'LeftFoot': (.125,.02,.06), 'Tail': (0,.41,.34)}
t.paint(main='mallard', sub='brown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(coat, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.045, -.075), lambda p: p[:,1] < 0, w=.052))
t.sakka(head, *sakka.join('mallard', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.07), lambda p: p[:,1] > 0, w=.06))       # 後頭部
t.sakka(wing, *sakka.leave(WG, sakka.end(1, .15, -1))); t.sakka(foot, *sakka.leave('deeporange', sakka.end(1, -.07, seed=4)))
t.sakka(tail, 'natural', wear=.15)       # 巻いた尾だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, amp=dict(arm=.6, armf=0, body=.7), bind={body: 'Spine', ring: 'Spine', wing: 'LeftUpperArm', foot: 'LeftLowerLeg', tail: 'Tail'})
