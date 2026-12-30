# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# クリスタルゴーレム。体も顔もレベル2（石）。骨タイプ stand の硬い動き。角ばった石の体に、面取りした結晶が生える
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('crystal_golem'); S, D, K, L = C(150,140,138), C(122,112,112), C(126,168,163), C(150,200,194)
def gem(r, h):
    """六角の結晶。先は丸く落とす。面がきりっと見えるよう、辺を鋭角にする"""
    return lathe([(r*.80, 0), (r, h*.62), (r*.42, h*.95), (r*.30, h)], seg=6, n=1)
def crystal(r, h, col, at, rot=(0, 0, 0), **k):
    i = t.add(gem(r, h), col, at=at, rot=rot, grain='z', wear=.6, **k)
    for q in t.parts[i:]:
        me = q[0].data; me.polygons.foreach_set('use_smooth', [False]*len(me.polygons)); me.update()
    return i
body = t.add(ball(.325, .285, .235, 2, n=3.4, k=6), S, at=(0, 0, .37), grain='x', wear=.5)
head = t.add(ball(.285, .265, .205, 2, n=3.2, k=6), S, at=(0, -.05, .755), grain='x', wear=.5)
t.eye(head, .135, .735, .032)
crown = [crystal(.085, .27, K, (0, .0, .91), (0, 0, 15)), crystal(.065, .20, L, (.125, .02, .905), (0, 24, 40)), crystal(.060, .16, L, (-.125, -.01, .905), (0, -26, 10))]
back = [crystal(.095, .36, K, (.15, .20, .50), (-34, 30, 10)), crystal(.085, .30, L, (-.14, .20, .48), (-38, -32, 0))]
chest = crystal(.082, .11, K, (0, -.235, .39), (90, 0, 0))
arm = t.add(ball(.105, .125, .175, 2, n=3.2, k=4), D, at=(.40, -.04, .36), rot=(0, -10, 0), mirror=True, grain='z', wear=.5)
sh = crystal(.062, .16, L, (.385, .0, .50), (0, 26, 0), mirror=True)
leg = t.add(ball(.125, .15, .105, 0, n=3.2, k=3, seat=.05), D, at=(.165, -.03, .10), mirror=True, grain='z', wear=.5)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.36), 'UpperChest': (0,0,.46), 'Neck': (0,0,.55), 'Head': (0,0,.57),
  'LeftShoulder': (.16,0,.50), 'LeftUpperArm': (.35,-.02,.50), 'LeftLowerArm': (.40,-.04,.36), 'LeftHand': (.43,-.04,.22),
  'LeftUpperLeg': (.165,0,.19), 'LeftLowerLeg': (.165,0,.12), 'LeftFoot': (.165,0,.05)}
t.paint(main=[S, D], sub=[L, K])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(S, lambda p: p[:,0]-.185+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.01,), lambda p: p[:,1] < 0, w=.055))       # 胸の左寄り
t.sakka(head, *sakka.join(S, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.09), lambda p: p[:,1] > .03, w=.06))       # 後頭部
t.sakka(arm, *sakka.leave(D, sakka.end(2, -.105, seed=6))); t.sakka(leg, *sakka.leave(D, sakka.end(2, -.035, seed=4)))
t.sakka(crown[2], 'natural')       # 頭の右の結晶だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, hard=True, amp=dict(head=.6, body=.6, arm=.7),
        bind={body: 'Chest', **{i: 'Chest' for i in back+[chest]}, arm: 'LeftUpperArm', sh: 'LeftUpperArm', leg: 'LeftLowerLeg'})
