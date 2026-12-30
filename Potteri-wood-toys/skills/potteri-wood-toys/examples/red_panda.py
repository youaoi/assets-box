# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# レッサーパンダ: 骨タイプ quad（4足）。顔レベル3、体レベル5。大きい頭を体に付け、足は短く丸く。前足＝腕、後ろ足＝脚
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('red_panda')
body = t.add(ball(.255, .33, .225, 5, k=6), 'rust', at=(0, .13, .335), grain='y', wear=.15)
face = two_tone(lambda p: (p[:,1] < 0) & ((np.hypot((np.abs(p[:,0])-.165)/.075, (p[:,2]-.085)/.045) < 1) | (np.hypot((np.abs(p[:,0])-.235)/.105, (p[:,2]+.115)/.085) < 1)), 'natural', 'rust')
head = t.add(ball(.355, .345, .265, 3, n=2.2, k=9), face, at=(0, -.155, .625), grain='x', wear=.15)
ear = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.008) < .058), 'darkbrown', 'natural')
ring = [(.105*math.cos(a), .10*math.sin(a)) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
ears = t.add(plate(ring, .105, .03, n=1, seg=1), ear, at=(.245, -.15, .845), rot=(0, 32, 0), mirror=True, wear=.15)
t.add(ball(.105, .070, .072, 0, n=2.2, k=4), 'natural', at=(0, -.485, .54), grain='x', wear=.15)
t.add(ball(.037, .023, .025, 0, n=2.2, k=2), 'ink', at=(0, -.548, .568), paint=True)
t.eye(head, .17, .585, .031)
fore = t.add(ball(.088, .098, .115, 0, n=2.7, k=3, seat=.06), 'darkbrown', at=(.135, -.06, .112), mirror=True, wear=.15)
hind = t.add(ball(.092, .105, .115, 0, n=2.7, k=3, seat=.06), 'darkbrown', at=(.14, .30, .112), mirror=True, wear=.15)
stripe = two_tone(lambda p: (np.floor((p[:,2]-.34)/.085) % 2) == 1, 'orange', 'rust')
tail = t.add(tube([(0,.38,.34), (0,.56,.40), (0,.68,.55), (0,.70,.72)], [.08, .11, .12, .085], seg=10), stripe, grain='z', wear=.15)
JOINTS = {'Hips': (0,.30,.30), 'Spine': (0,.27,.30), 'Chest': (0,.10,.36), 'UpperChest': (0,-.03,.40), 'Neck': (0,-.03,.44), 'Head': (0,-.07,.47),
  'LeftShoulder': (.10,-.06,.28), 'LeftUpperArm': (.135,-.06,.21), 'LeftLowerArm': (.135,-.06,.12), 'LeftHand': (.135,-.06,.05),
  'LeftUpperLeg': (.14,.30,.21), 'LeftLowerLeg': (.14,.30,.12), 'LeftFoot': (.14,.30,.05), 'Tail': (0,.40,.35)}
t.paint(main=['rust', 'orange'], sub='darkbrown')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join('rust', lambda p: p[:,1]-.10+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.05, .08), lambda p: p[:,0] > .03, w=.052))       # 左の脇腹
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.05), lambda p: p[:,1] > .02, w=.065))       # 後頭部
for i in (fore, hind): t.sakka(i, *sakka.leave('darkbrown', sakka.end(2, -.055)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ears+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', tail: 'Tail'})
