# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ニュウドウカジカ: 骨タイプ round。レベル7。とろんと垂れた体、大きな垂れ鼻、への字の口、ひれ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_blob'); P, D = C(222, 164, 150), C(200, 134, 122)
FR = lambda p: (p[:,1] < -.10) & (np.abs(p[:,2]+.10+1.1*p[:,0]**2) < .017) & (np.abs(p[:,0]) < .235)
body = t.add(ball(.46, .40, .36, 7, n=2.2, k=9, seat=.03), two_tone(FR, C(120,70,62), P), at=(0, 0, .36), grain='x', wear=.15)
nose = t.add(ball(.105, .115, .135, 8, k=5), D, at=(0, -.405, .355), rot=(-10, 0, 0), grain='z', wear=.15)
t.eye(body, .185, .47, .032)
lip = t.add(tube([(-.23,-.355,.165), (-.13,-.435,.215), (0,-.462,.23), (.13,-.435,.215), (.23,-.355,.165)], [.040, .046, .048, .046, .040], seg=8, n=2), D, grain='x', wear=.15)
fin = t.add(plate([(-.03,.07), (.09,.13), (.21,.10), (.25,-.02), (.18,-.12), (.04,-.11), (-.03,-.06)], .10, .028, n=2, seg=1), D, at=(.375, .03, .25), rot=(-20, 28, -16), mirror=True, grain='x', wear=.4)
tail = t.add(plate([(0,-.09), (.12,-.13), (.25,-.15), (.30,0), (.25,.15), (.12,.13), (0,.09)], .10, .028, n=2, seg=1), D, at=(0, .32, .22), rot=(0, 0, 90), grain='x', wear=.4)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.2), 'Chest': (0,0,.32), 'UpperChest': (0,0,.42), 'Neck': (0,0,.5), 'Head': (0,0,.55), 'LeftShoulder': (.2,.03,.27), 'LeftUpperArm': (.37,.03,.26), 'LeftLowerArm': (.47,.03,.22), 'LeftHand': (.58,.03,.18), 'Tail': (0,.34,.22)}
t.paint(main=P, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
skin = two_tone(FR, C(120,70,62), P)
LN = lambda p: p[:,2]+.285-sakka.wob(p[:,1], 3, .016, 7)-sakka.wob(p[:,0], 8, .012, 7)
t.sakka(body, *sakka.join(skin, lambda p: p[:,1]+.06+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (-.02, .15), lambda p: p[:,0] > .05, w=.052, line=LN))      # 左のほほの後ろ
t.sakka(tail, *sakka.leave(D, sakka.end(0, .225, -1))); t.sakka(nose, mark=sakka.brush()); t.sakka(lip, mark=sakka.brush())
t.sakka(fin+1, 'natural')       # 右のひれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, bind={body: 'round', nose: 'Chest', lip: 'Spine', fin: 'LeftUpperArm', tail: 'Tail'}, amp=dict(arm=.5, body=.8, head=.8))
