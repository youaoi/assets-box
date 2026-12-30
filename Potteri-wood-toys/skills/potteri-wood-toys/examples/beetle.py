# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# カブトムシ: 骨タイプ quad（前足＝腕、後ろ足＝脚。中足は床に残す）。顔レベル3、体レベル5。先が二またの大きい角と、背中の羽の合わせ目
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('beetle')
shell = two_tone(lambda p: (p[:,2] > -.06) & (np.abs(p[:,0]) < .009), 'darkbrown', 'brown')
body = t.add(ball(.315, .36, .25, 5, k=6), shell, at=(0, .17, .335), grain='y', wear=.15)
head = t.add(ball(.29, .255, .235, 3, n=2.15, k=6), 'brown', at=(0, -.215, .37), grain='x', wear=.15)
t.eye(head, .165, .345, .032)
horn = t.add(tube([(0,-.40,.43), (0,-.56,.50), (0,-.66,.64), (0,-.68,.79)], [.076, .066, .058, .054], seg=8, n=2), 'darkbrown', wear=.15)
fork = t.add(tube([(0,-.68,.77), (.075,-.69,.845), (.135,-.68,.93)], [.050, .050, .050], seg=8, n=1), 'darkbrown', mirror=True, wear=.15)
nub = t.add(tube([(0,-.20,.56), (0,-.25,.66), (0,-.32,.71)], [.062, .054, .052], seg=8, n=1), 'darkbrown', wear=.15)
L = lambda x, y, r: t.add(ball(.10, .080, .095, 0, n=2.5, k=3, seat=.06), 'darkbrown', at=(x, y, .095), rot=(0, 0, r), mirror=True, wear=.15)
fore = L(.215, -.15, -25); mid = L(.265, .13, 0); hind = L(.215, .39, 25)
JOINTS = {'Hips': (0,.34,.30), 'Spine': (0,.30,.30), 'Chest': (0,.12,.32), 'UpperChest': (0,-.02,.34), 'Neck': (0,-.05,.35), 'Head': (0,-.08,.35),
  'LeftShoulder': (.12,-.15,.26), 'LeftUpperArm': (.20,-.15,.20), 'LeftLowerArm': (.21,-.15,.12), 'LeftHand': (.215,-.15,.05),
  'LeftUpperLeg': (.20,.39,.20), 'LeftLowerLeg': (.21,.39,.12), 'LeftFoot': (.215,.39,.05)}
t.paint(main='brown', sub='darkbrown')
# 作家性版（_sakka）
t.sakka(body, *sakka.join(shell, lambda p: p[:,1]-.02+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.03, .11), lambda p: p[:,0] > .03, w=.055))       # 左の脇腹
t.sakka(head, mark=sakka.brush())
for i in (fore, mid, hind): t.sakka(i, *sakka.leave('darkbrown', sakka.end(2, -.045)))
t.sakka(fork, *sakka.leave('darkbrown', sakka.end(2, .885, -1)))
t.sakka(nub, 'natural')       # 小さい角だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='quad', joints=JOINTS, bind={body: 'Spine', fore: 'LeftUpperArm', mid: 'Hips', mid+1: 'Hips', hind: 'LeftUpperLeg'}, amp=dict(head=.55, body=.2))
