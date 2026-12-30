# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 骨にとまるカラス。顔レベル3、体レベル5。骨タイプ bird_perch。大きなくちばしと、大きさの違う左右の目、ぼさぼさの頭。とまり木は大きな骨
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hakaba_karasu'); K, D, Y = C(92,88,98), C(92,88,98)*.80, 'yellow'
perch = t.add(tube([(-.33,0,.10), (-.1,0,.105), (.1,0,.105), (.33,0,.10)], [.068, .062, .062, .068], seg=8, n=1), 'natural', grain='x', wear=.15)
knob = [t.add(ball(.092, .092, .090, 0, k=3), 'natural', at=(.375, y, .092), mirror=True, grain='x', wear=.15) for y in (-.075, .075)]
toe = t.add(ball(.060, .088, .042, 0, k=2), Y, at=(.095, -.040, .185), mirror=True, wear=.15)
body = t.add(ball(.270, .260, .245, 5, k=5), K, at=(0, .03, .430), rot=(10, 0, 0), grain='x', wear=.15)
RING = lambda p: (p[:,1] < 0) & ((np.hypot(p[:,0]-.138, p[:,2]+.005) < .088) | (np.hypot(p[:,0]+.128, p[:,2]+.005) < .066))
face = two_tone(RING, 'natural', K)
head = t.add(ball(.292, .272, .240, 3, n=2.15, k=8), face, at=(0, -.03, .755), grain='x', wear=.15)
t.eye(head, .138, .750, .036, mirror=False); t.eye(head, -.128, .750, .026, mirror=False)
beak = t.add(tube([(0,.05,0), (0,-.06,.006), (0,-.155,-.018), (0,-.205,-.055)], [.078, .074, .055, .036], seg=8, n=2), Y, at=(0, -.285, .690), grain='y', wear=.15)
F = [(-.040,-.02), (-.052,.07), (-.012,.135), (.030,.09), (.040,-.02)]
tuft = [t.add(plate(F, .065, .02, n=1, seg=1), K, at=(x, .0, z), rot=(14, a, 0), grain='z', wear=.3) for x, z, a in ((-.085, .965, -34), (0, .985, 4), (.085, .965, 40))]
wing = t.add(ball(.058, .125, .180, 2, n=2.2, k=4), D, at=(.252, .055, .455), rot=(24, -9, 0), mirror=True, grain='z', wear=.15)
tail = t.add(plate([(-.06,.03), (-.095,-.13), (-.07,-.22), (.07,-.22), (.095,-.13), (.06,.03)], .085, .023, n=1, seg=1), D, at=(0, .235, .37), rot=(62, 0, 0), grain='z', wear=.3)
JOINTS = {'Hips': (0,.02,.22), 'Spine': (0,.03,.32), 'UpperChest': (0,.0,.50), 'Neck': (0,-.01,.55), 'Head': (0,-.02,.58),
  'LeftShoulder': (.12,.04,.55), 'LeftUpperArm': (.23,.04,.58), 'LeftLowerArm': (.255,.08,.455), 'LeftHand': (.275,.13,.33), 'LeftUpperLeg': (.095,.0,.25), 'LeftLowerLeg': (.095,-.01,.22), 'LeftFoot': (.095,-.02,.19), 'Tail': (0,.23,.37)}
t.paint(main=[K, D], sub=Y)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(K, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.02,), lambda p: p[:,1] < 0, w=.066))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.07, -.07), lambda p: p[:,1] > 0, w=.062))       # 後頭部
t.sakka(wing, *sakka.leave(D, sakka.end(2, -.095))); t.sakka(beak, *sakka.leave(Y, sakka.end(1, -.160)))
t.sakka(tuft[1], 'natural', wear=.15)       # まん中の頭の羽だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='bird_perch', joints=JOINTS, bind={perch: 'Root', knob[0]: 'Root', knob[0]+1: 'Root', knob[1]: 'Root', knob[1]+1: 'Root', toe: 'LeftFoot', body: 'Hips', wing: 'LeftUpperArm', tail: 'Tail'})
