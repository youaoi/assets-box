# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# とまる鳥。顔レベル3、体レベル5。頭と体がくっついた丸い小鳥。翼は体に沿わせ、枝に葉を1枚
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('bird_perch')
branch = t.add(tube([(-.37,0,.09), (-.1,.01,.095), (.15,0,.09), (.37,-.01,.105)], [.08, .083, .078, .076], seg=8, n=1), 'darkbrown', grain='x')
leaf = t.add(plate([(0,0), (.04,.065), (.13,.09), (.21,.05), (.225,-.01), (.15,-.065), (.05,-.05)], .075, .022, n=2, seg=1), 'green', at=(.30,-.03,.16), rot=(-20,-48,0), grain='x')
toe = t.add(ball(.058, .085, .042, 0, k=2), 'deeporange', at=(.095, -.055, .18), mirror=True)
body = t.add(ball(.265, .25, .245, 5, k=5), two_tone(lambda p: (p[:,1] < 0) & ((p[:,0]/.175)**2+((p[:,2]+.035)/.20)**2 < 1), 'natural', 'yellow'), at=(0, .02, .425), rot=(10,0,0), grain='x', wear=.15)
head = t.add(ball(.262, .245, .222, 3, n=2.1, k=7), 'yellow', at=(0, -.045, .735), grain='x', wear=.15)
tuft = t.add(plate([(-.055,-.03), (-.035,.05), (.02,.085), (.085,.075), (.06,.03), (.075,-.03)], .07, .022, n=2, seg=1), 'yellow', at=(0,-.03,.945), rot=(0,0,90), grain='z', wear=.3)
beak = t.add(ball(.046, .058, .036, 0, k=3), 'deeporange', at=(0, -.292, .685), grain='y', wear=.15)
t.eye(head, .135, .715, .030)
wing = t.add(ball(.055, .115, .165, 2, n=2.2, k=3), 'orange', at=(.245, .045, .45), rot=(24,-9,0), mirror=True, grain='z', wear=.15)
tail = t.add(plate([(-.055,.03), (-.085,-.12), (-.06,-.20), (.06,-.20), (.085,-.12), (.055,.03)], .085, .023, n=2, seg=1), 'orange', at=(0, .225, .36), rot=(62,0,0), grain='z')
JOINTS = {'Hips': (0,.02,.22), 'Spine': (0,.03,.32), 'UpperChest': (0,.0,.50), 'Neck': (0,-.02,.55), 'Head': (0,-.03,.58),
  'LeftShoulder': (.12,.03,.55), 'LeftUpperArm': (.225,.03,.57), 'LeftLowerArm': (.25,.07,.45), 'LeftHand': (.27,.12,.33), 'LeftUpperLeg': (.095,.0,.24), 'LeftLowerLeg': (.095,-.01,.21), 'LeftFoot': (.095,-.02,.185), 'Tail': (0,.22,.36)}
t.paint(main='yellow', sub='orange')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.175)**2+((p[:,2]+.035)/.20)**2 < 1)
t.sakka(body, *sakka.join(two_tone(OV, 'natural', 'yellow'), lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.03,), OV, w=.062, key='orange'))
t.sakka(head, *sakka.join('yellow', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.06), lambda p: p[:,1] > 0, w=.062))       # 後頭部
t.sakka(wing, *sakka.leave('orange', sakka.end(2, -.085)))
ENDS = lambda p: .365-np.abs(p[:,0])-sakka.wob(p[:,1]+p[:,2], 3, .012, 12); t.sakka(branch, sakka.leave('darkbrown', ENDS)[0], wear=.2)       # 枝の切り口
t.sakka(tuft, 'natural', wear=.15)
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='bird_perch', joints=JOINTS, bind={branch: 'Root', leaf: 'Root', toe: 'LeftFoot', body: 'Hips', wing: 'LeftUpperArm', tail: 'Tail'})
