# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 赤血球: 骨タイプ stand。硬くもちっとした円盤（真ん中がへこむ）が、水色の酸素の玉を右手で運ぶ。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_sekkekkyu'); R2 = C(176,76,56)
disc = lathe([(0,-.090), (.13,-.098), (.205,-.160), (.275,-.188), (.355,-.165), (.415,-.095), (.436,0), (.415,.095), (.355,.165), (.275,.188), (.205,.160), (.13,.098), (0,.090)], seg=24, n=1)
DC = two_tone(lambda p: np.hypot(p[:,0], p[:,1]) < .195, R2, 'red')
body = t.add(disc, DC, at=(0, 0, .535), rot=(90, 0, 0), grain='x', wear=.15)
t.eye(body, .092, .535, .034)
for q in t.parts[-2:]:       # 減面で面が動いても縁が埋まらないよう、わずかに浮かせる
    for v in q[0].data.vertices: v.co.y -= .004
arm = t.add(ball(.068, .080, .125, 0, n=2.3, k=3), 'red', at=(.435, -.055, .420), rot=(-14, -36, 0), mirror=True, wear=.15)
foot = t.add(ball(.110, .150, .080, 0, n=2.5, k=3, seat=.08), R2, at=(.150, -.060, .074), mirror=True, grain='y', wear=.15)
o1 = t.add(ball(.118, .118, .118, 0, k=4), 'sky', at=(-.500, -.165, .335), grain='x', wear=.15)       # 酸素の玉（2つで1組）
o2 = t.add(ball(.118, .118, .118, 0, k=4), 'sky', at=(-.500, -.165, .515), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.15), 'Spine': (0,0,.22), 'Chest': (0,0,.34), 'UpperChest': (0,0,.50), 'Neck': (0,0,.62), 'Head': (0,0,.66),
  'LeftShoulder': (.20,0,.52), 'LeftUpperArm': (.375,-.03,.51), 'LeftLowerArm': (.435,-.055,.42), 'LeftHand': (.50,-.09,.33),
  'LeftUpperLeg': (.15,0,.16), 'LeftLowerLeg': (.15,0,.11), 'LeftFoot': (.15,-.03,.05)}
t.paint(main=['red', R2], sub='sky')
# 作家性版（_sakka）: ローカルの y が上下（円盤を寝かせて作り、起こしてある）
t.sakka(body, *sakka.join(DC, lambda p: p[:,0]-.0+.008*np.sin(p[:,1]*16), lambda p: p[:,1], (.315, -.32), lambda p: np.abs(p[:,1]) > .19, w=.052, ax=1))
t.sakka(arm, *sakka.leave('red', sakka.end(2, -.060, seed=6))); t.sakka(foot, *sakka.leave(R2, sakka.end(2, -.035, seed=4)))
t.sakka(o2, 'natural'); t.sakka(o1, mark=sakka.brush())       # 酸素の玉を1つだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind={body: 'Chest', arm: 'LeftUpperArm', foot: 'LeftLowerLeg', o1: 'RightUpperArm', o2: 'RightUpperArm'}, amp=dict(arm=.75, kubi=0))
