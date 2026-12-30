# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# オウム。顔レベル3、体レベル5。骨タイプ bird_perch。赤い体、白木の顔、大きなかぎ形のくちばし、冠羽、三色の翼、枝の下まで下がる長い尾
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import potteri, sakka
t = Toy('parrot')
branch = t.add(tube([(-.37,0,.09), (-.1,.01,.095), (.15,0,.09), (.37,-.01,.105)], [.08, .083, .078, .076], seg=8, n=1), 'darkbrown', grain='x')
toe = t.add(ball(.058, .085, .042, 0, k=2), 'slate', at=(.095, -.055, .18), mirror=True)
body = t.add(ball(.25, .235, .255, 5, k=5), 'red', at=(0, .02, .43), rot=(10,0,0), grain='x', wear=.15)
FC = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.115)/.112, (p[:,2]+.058)/.098) < 1)      # 目のまわりの白木
face = two_tone(FC, 'natural', 'red')
head = t.add(ball(.265, .25, .225, 3, n=2.1, k=7), face, at=(0, -.04, .765), grain='x', wear=.15)
beak = t.add(tube([(0,-.235,.745), (0,-.322,.745), (0,-.385,.695), (0,-.392,.625)], [.070, .074, .058, .032], seg=8, n=2), 'darkbrown', grain='y', wear=.15)
t.eye(head, .140, .748, .031)
crest = [t.add(plate([(-.035,-.05), (-.05,.05), (-.02,.135), (.025,.135), (.05,.05), (.035,-.05)], .095, .028, n=2, seg=1), 'red', at=(0, y, z), rot=(0, r, 90), grain='z', wear=.3) for y, z, r in ((-.09, .965, 22), (.01, .968, 48), (.10, .925, 78))]
WG = lambda p: np.where((p[:,2] > .045)[:,None], color('red'), np.where((p[:,2] > -.035)[:,None], color('yellow'), color('blue')))
wing = t.add(ball(.055, .12, .20, 1, n=2.2, k=4), WG, at=(.235, .055, .44), rot=(22,-8,0), mirror=True, grain='z', wear=.15)
tail = t.add(plate([(-.05,.04), (-.08,-.13), (-.068,-.27), (0,-.325), (.068,-.27), (.08,-.13), (.05,.04)], .08, .023, n=2, seg=1), two_tone(lambda p: p[:,2] > -.13, 'red', 'blue'), at=(0, .215, .36), rot=(28,0,0), grain='z', wear=.3)
JOINTS = {'Hips': (0,.02,.22), 'Spine': (0,.03,.32), 'UpperChest': (0,.0,.52), 'Neck': (0,-.02,.57), 'Head': (0,-.03,.60),
  'LeftShoulder': (.12,.03,.57), 'LeftUpperArm': (.215,.01,.60), 'LeftLowerArm': (.24,.06,.45), 'LeftHand': (.26,.13,.28), 'LeftUpperLeg': (.095,.0,.24), 'LeftLowerLeg': (.095,-.01,.21), 'LeftFoot': (.095,-.02,.185), 'Tail': (0,.20,.36)}
t.paint(main='red', sub='blue')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join('red', lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.03, -.09), lambda p: p[:,1] < 0, w=.055))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.005, -.125), lambda p: p[:,1] > 0, w=.058))       # 後頭部
t.sakka(wing, *sakka.leave(WG, sakka.end(2, -.13))); t.sakka(tail, *sakka.leave(two_tone(lambda p: p[:,2] > -.13, 'red', 'blue'), sakka.end(2, -.245)))
ENDS = lambda p: .365-np.abs(p[:,0])-sakka.wob(p[:,1]+p[:,2], 3, .012, 12); t.sakka(branch, sakka.leave('darkbrown', ENDS)[0], wear=.2)       # 枝の切り口
t.sakka(crest[1], 'natural', wear=.15)       # まん中の冠羽だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='bird_perch', joints=JOINTS, bind={branch: 'Root', toe: 'LeftFoot', body: 'Hips', wing: 'LeftUpperArm', tail: 'Tail'})
