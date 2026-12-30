# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ワシ（ハクトウワシ）。顔レベル3、体レベル5。骨タイプ stand（翼＝腕）。白木の頭と尾、大きな黄色いかぎ形のくちばし、左右に広げた羽先つきの翼
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import potteri, sakka
t = Toy('eagle')
RF = lambda p: p[:,2] > .085+.045*np.abs((np.arctan2(p[:,0], -p[:,1])*9/math.pi+.5) % 2-1)      # 首もとの白い羽（ぎざぎざ）
coat = two_tone(RF, 'natural', 'brown')
body = t.add(ball(.265, .25, .25, 5, k=5), coat, at=(0, 0, .325), grain='x', wear=.15)
head = t.add(ball(.305, .28, .245, 3, n=2.2, k=7), 'natural', at=(0, -.03, .725), grain='x', wear=.15)
beak = t.add(tube([(0,-.255,.69), (0,-.35,.69), (0,-.405,.645), (0,-.405,.585)], [.066, .066, .05, .026], seg=8, n=2), 'yellow', grain='y', wear=.15)
t.eye(head, .148, .705, .033)
wing = t.add(plate([(-.05,.08), (.10,.17), (.25,.20), (.35,.17), (.375,.09), (.29,.045), (.315,-.035), (.255,-.075), (.185,-.045), (.175,-.13), (.10,-.165), (-.03,-.11)], .10, .028, n=2, seg=1), 'darkbrown', at=(.20, .05, .43), rot=(0,-8,12), mirror=True, grain='x', wear=.3)
foot = t.add(ball(.098, .13, .055, 0, n=2.5, k=3, seat=.08), 'yellow', at=(.12, -.085, .05), mirror=True, grain='y', wear=.15)
tail = t.add(plate([(-.07,.05), (-.15,-.11), (-.105,-.20), (0,-.215), (.105,-.20), (.15,-.11), (.07,.05)], .09, .023, n=2, seg=1), 'natural', at=(0, .225, .24), rot=(68,0,0), grain='z', wear=.3)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.22), 'Chest': (0,0,.31), 'UpperChest': (0,0,.41), 'Neck': (0,0,.49), 'Head': (0,0,.52),
  'LeftShoulder': (.10,.04,.43), 'LeftUpperArm': (.20,.05,.43), 'LeftLowerArm': (.38,.07,.46), 'LeftHand': (.55,.10,.49),
  'LeftUpperLeg': (.12,0,.15), 'LeftLowerLeg': (.12,0,.10), 'LeftFoot': (.12,-.02,.06), 'Tail': (0,.21,.25)}
t.paint(main=['brown', 'darkbrown'], sub='yellow')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(coat, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.015, -.11), lambda p: (p[:,1] < 0) & ~RF(p), w=.055))
t.sakka(head, *sakka.join('natural', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (-.01,), lambda p: p[:,1] > 0, w=.065, key='yellow'))       # 後頭部
t.sakka(wing, *sakka.leave('darkbrown', sakka.end(0, .27, -1))); t.sakka(foot, *sakka.leave('yellow', sakka.end(1, -.07, seed=4)))
t.sakka(foot+1, 'natural', wear=.15)       # 右足だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, amp=dict(arm=.45, armf=.5), bind={body: 'spine', wing: 'LeftUpperArm', foot: 'LeftLowerLeg', tail: 'Hips'})
