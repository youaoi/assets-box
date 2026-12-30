# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 魚。レベル3。前後に短く横に太い丸、低く離れた目、ハート形の尾びれ、小さく丸いひれ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('fish')
skin = two_tone(lambda p: (p[:,1] < -.115-.9*p[:,2]**2) | (np.abs(p[:,1]-.125+.5*p[:,2]**2) < .042), 'natural', 'orange')
body = t.add(ball(.285, .385, .325, 3, n=2.1, k=8, seat=.05), skin, at=(0, 0, .32), grain='y', wear=.15)
heart = [(0,-.055), (.08,.05), (.16,.185), (.27,.215), (.335,.13), (.285,0), (.335,-.13), (.27,-.215), (.16,-.185), (.08,-.05)]
tl = t.add(plate(heart, .105, .028, n=2, seg=1), 'deeporange', at=(0,.315,.34), rot=(0,-14,90), grain='x', wear=.4)
top = t.add(plate([(-.15,-.02), (-.10,.10), (.02,.155), (.13,.12), (.165,.02), (.10,-.07), (-.10,-.08)], .10, .027, n=2, seg=1), 'deeporange', at=(0,.035,.63), rot=(0,0,90), grain='x', wear=.4)
fin = t.add(plate([(-.03,.05), (.08,.085), (.18,.05), (.205,-.03), (.14,-.09), (.03,-.075), (-.03,-.04)], .085, .024, n=2, seg=1), 'deeporange', at=(.245,-.03,.235), rot=(-58,24,-14), mirror=True, grain='x', wear=.4)
t.eye(body, 0, .325, .036, y=-.235, d=(1,-.6,.05))
JOINTS = {'Hips': (0,.12,.32), 'Spine': (0,.05,.32), 'Head': (0,-.18,.33), 'LeftShoulder': (.14,-.03,.25), 'LeftUpperArm': (.24,-.03,.24), 'LeftLowerArm': (.33,-.03,.20), 'LeftHand': (.42,-.03,.17), 'Tail': (0,.34,.33)}
t.paint(main='orange', sub='deeporange')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
LN = lambda p: p[:,2]+.215-sakka.wob(p[:,1], 3, .016, 8)-sakka.wob(p[:,0], 8, .012, 8)       # お腹の塗り残し
t.sakka(body, *sakka.join(skin, lambda p: p[:,1]+.018+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (.045, .175), lambda p: p[:,0] > .02, w=.052, line=LN, ax=1))
t.sakka(tl, *sakka.leave('deeporange', sakka.end(0, .245, -1))); t.sakka(top, mark=sakka.brush()); t.sakka(fin+1, mark=sakka.brush())
t.sakka(fin, 'natural', only=True)       # 左の胸びれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='fish', joints=JOINTS, bind={body: 'Hips', top: 'Hips', tl: 'Tail', fin: 'LeftUpperArm'})
