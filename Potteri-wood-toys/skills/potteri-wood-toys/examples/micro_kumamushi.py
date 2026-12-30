# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# クマムシ: 骨タイプ quad（いちばん前の対＝前足、いちばん後ろの対＝後ろ足、真ん中の2対は床に残す）。顔レベル3、体レベル5。ふくらんだ節が4つ、短い足8本、筒の口
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_kumamushi'); M, D = C(170,142,110), C(134,110,84)       # 苔の茶色。同じ色みの明暗
S = lambda y, z, rx, ry, rz, c, k: t.add(ball(rx, ry, rz, 5, n=2.15, k=k), c, at=(0, y, z), grain='x', wear=.15)
s1 = S(-.03, .375, .272, .185, .245, D, 4); s2 = S(.185, .385, .300, .19, .270, M, 5); s3 = S(.395, .355, .262, .185, .235, D, 4)
head = t.add(ball(.275, .245, .225, 3, n=2.2, k=6), M, at=(0, -.255, .465), grain='x', wear=.15)
snout = t.add(lathe([(.10,0), (.112,.06), (.105,.115), (.066,.125), (.050,.075), (0,.07)], seg=12, n=1), two_tone(lambda p: (np.hypot(p[:,0], p[:,1]) < .060) & (p[:,2] > .05), D, 'natural'), at=(0, -.445, .425), rot=(90, 0, 0), grain='x', wear=.15)
t.eye(head, .150, .470, .032)
F = lambda x, y, sp: t.add(ball(.088, .092, .115, 0, n=2.4, k=3, seat=.05), two_tone(lambda p: p[:,2] < -.055, 'natural', M), at=(x, y, .105), rot=(0, 0, sp), mirror=True, wear=.15)
f1, f2, f3, f4 = F(.175, -.175, 0), F(.225, .035, 0), F(.225, .245, 0), F(.165, .445, 0)
JOINTS = {'Hips': (0,.36,.32), 'Spine': (0,.32,.33), 'Chest': (0,.16,.36), 'UpperChest': (0,.0,.38), 'Neck': (0,-.08,.40), 'Head': (0,-.12,.41),
  'LeftShoulder': (.10,-.175,.28), 'LeftUpperArm': (.175,-.175,.21), 'LeftLowerArm': (.175,-.175,.13), 'LeftHand': (.175,-.175,.05),
  'LeftUpperLeg': (.165,.445,.21), 'LeftLowerLeg': (.165,.445,.13), 'LeftFoot': (.165,.445,.05)}
t.paint(main=[M, D])
# 作家性版（_sakka）
t.sakka(s2, *sakka.join(M, lambda p: p[:,1]+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (.10, -.04), lambda p: p[:,0] > .03, w=.050))       # 左の脇腹
t.sakka(head, *sakka.join(M, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.10,), lambda p: p[:,1] > .0, w=.06))
for i, c in ((s1, D), (s3, D)): t.sakka(i, mark=sakka.brush())
LG = two_tone(lambda p: p[:,2] < -.055, 'natural', M)
for i in (f1, f2, f3, f4): t.sakka(i, *sakka.leave(M, sakka.end(2, -.045)))
t.sakka(f2, 'natural', only=True)       # 左の2番目の足だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='quad', joints=JOINTS, bind={s1: 'Spine', s2: 'Spine', s3: 'Spine', f1: 'LeftUpperArm', f2: 'Hips', f2+1: 'Hips', f3: 'Hips', f3+1: 'Hips', f4: 'LeftUpperLeg'}, amp=dict(head=.45, body=.6, leg=.6))
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'micro_kumamushi'], check=True)
