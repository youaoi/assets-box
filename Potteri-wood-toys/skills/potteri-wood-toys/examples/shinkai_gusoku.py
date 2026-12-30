# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ダイオウグソクムシ: 骨タイプ quad。顔レベル3。重なる殻5枚、白木の縁、ななめ前を向く大きい目、短い足、扇の尾
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_gusoku'); S, D = 'slate', C(122, 130, 132)
def shell(y, z, rx, ry, rz, c, k=4): return t.add(ball(rx, ry, rz, 3, n=2.25, k=k), two_tone(lambda p: p[:,2] < -rz*.42, 'natural', c), at=(0, y, z), grain='x', wear=.15)
head = shell(-.30, .315, .335, .235, .235, S, 7)
s1 = shell(-.08, .345, .385, .185, .275, D); s2 = shell(.115, .345, .39, .180, .280, S); s3 = shell(.30, .315, .355, .170, .250, D); s4 = shell(.455, .27, .29, .150, .205, S)
rim = t.add(ball(.098, .062, .098, 0, k=4), 'natural', at=(.195, -.475, .335), rot=(0, 0, 32), mirror=True, wear=.15)
t.eye(rim, .222, .335, .058, y=-.48, d=(.53, -.85, .06))
ant = t.add(tube([(.075,-.42,.47), (.12,-.52,.60), (.22,-.57,.68), (.33,-.55,.69)], [.042, .040, .038, .050], seg=7, n=2), 'deeporange', mirror=True, wear=.15)
F = [(-.155,-.05), (-.20,.10), (-.12,.21), (0,.235), (.12,.21), (.20,.10), (.155,-.05)]
tail = t.add(plate(F, .10, .028, n=2, seg=1), 'deeporange', at=(0, .56, .20), rot=(-68, 0, 0), wear=.3)
bind = {s1: 'Spine', s2: 'Hips', s3: 'Hips', s4: 'Hips', tail: 'Tail'}; legs = []
for y, b in ((-.21, 'LeftUpperArm'), (-.05, 'LeftUpperArm'), (.12, 'LeftUpperLeg'), (.28, 'LeftUpperLeg')):
    l = t.add(ball(.10, .062, .085, 0, n=2.5, k=3, seat=.06), 'deeporange', at=(.27, y, .08), rot=(0, 0, 0), mirror=True, wear=.15); legs.append(l); bind[l] = b
JOINTS = {'Hips': (0,.28,.28), 'Spine': (0,.20,.28), 'Chest': (0,.06,.30), 'UpperChest': (0,-.10,.31), 'Neck': (0,-.13,.32), 'Head': (0,-.17,.33),
  'LeftShoulder': (.10,-.12,.24), 'LeftUpperArm': (.24,-.13,.18), 'LeftLowerArm': (.26,-.13,.11), 'LeftHand': (.27,-.13,.05),
  'LeftUpperLeg': (.24,.20,.18), 'LeftLowerLeg': (.26,.20,.11), 'LeftFoot': (.27,.20,.05), 'Tail': (0,.52,.22)}
t.paint(main=[S, D], sub='deeporange')
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
def seam(c, rz): return two_tone(lambda p: p[:,2] < -rz*.42, 'natural', c)
t.sakka(s2, *sakka.join(seam(S, .28), lambda p: p[:,1]+.02+.007*np.sin(p[:,2]*18), lambda p: p[:,2], (.0, .15), lambda p: (p[:,0] > .02) & (p[:,2] > -.10), w=.050))      # 左の脇腹
t.sakka(head, *sakka.join(seam(S, .235), lambda p: p[:,0]+.008*np.sin(p[:,1]*16), lambda p: p[:,1], (.02,), lambda p: (p[:,2] > .05) & (p[:,1] > -.16), w=.055))      # 頭のてっぺん
for i, c, z in ((s1, D, .275), (s3, D, .250), (s4, S, .205)): t.sakka(i, seam(c, z), sakka.brush())
for l in legs: t.sakka(l, *sakka.leave('deeporange', sakka.end(2, -.030)))
t.sakka(tail, *sakka.leave('deeporange', sakka.end(2, .175, -1))); t.sakka(ant+1, 'natural')       # 右の触角だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind=bind, amp=dict(kubi=-4, head=.6, body=.6))
