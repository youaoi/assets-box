# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# オニキンメ: 骨タイプ fish。レベル3。まん丸の体に、受け口の大きなあごと白木の牙。小さい目
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_onikinme'); B, F = C(98, 104, 122), C(70, 74, 88)
MO = lambda p: ((p[:,1]+.42)/.36)**2+((p[:,2]+.055-.35*p[:,0]**2)/.10)**2 < 1
body = t.add(ball(.355, .40, .375, 3, n=2.15, k=8, seat=.05), two_tone(MO, C(196,104,92), B), at=(0, 0, .37), grain='y', wear=.15)
jaw = t.add(ball(.300, .215, .125, 0, n=2.5, k=6), B, at=(0, -.27, .19), grain='x', wear=.15)
tooth = lambda x, y, z, h, r, up: t.add(tube([(0,0,0), (0,0,h*.55), (0,0,h)], [r, r*.85, r*.45], seg=7, n=1), 'natural', at=(x, y, z), rot=(0 if up else 180, 0, 0), mirror=True, wear=.3)
f1 = tooth(.185, -.385, .26, .165, .042, True); f2 = tooth(.075, -.435, .27, .085, .034, True); f3 = tooth(.125, -.37, .425, .085, .032, False)
t.eye(body, .215, .53, .034, y=-.20, d=(.55, -.8, .25))
top = t.add(plate([(-.19,-.05), (-.15,.08), (-.09,.03), (-.03,.13), (.03,.06), (.10,.13), (.15,.04), (.20,.02), (.16,-.08), (0,-.05)], .095, .026, n=1, seg=1), F, at=(0, .07, .745), rot=(0, 0, 90), grain='x', wear=.4)
heart = [(0,-.055), (.08,.05), (.16,.185), (.25,.205), (.30,.13), (.255,0), (.30,-.13), (.25,-.205), (.16,-.185), (.08,-.05)]
tl = t.add(plate(heart, .105, .028, n=2, seg=1), F, at=(0, .34, .39), rot=(0, -14, 90), grain='x', wear=.4)
fin = t.add(plate([(-.03,.05), (.08,.085), (.18,.05), (.205,-.03), (.14,-.09), (.03,-.075), (-.03,-.04)], .085, .024, n=2, seg=1), F, at=(.325, .03, .29), rot=(-58, 24, -14), mirror=True, grain='x', wear=.4)
JOINTS = {'Hips': (0,.12,.36), 'Spine': (0,.05,.36), 'Head': (0,-.10,.22), 'LeftShoulder': (.2,.03,.30), 'LeftUpperArm': (.32,.03,.29), 'LeftLowerArm': (.42,.03,.25), 'LeftHand': (.50,.03,.22), 'Tail': (0,.36,.38)}
t.paint(main=B, sub=F)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
skin = two_tone(MO, C(196,104,92), B)
LN = lambda p: p[:,2]+.275-sakka.wob(p[:,1], 3, .016, 8)-sakka.wob(p[:,0], 8, .012, 8)
t.sakka(body, *sakka.join(skin, lambda p: p[:,1]-.10+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (.05, .20), lambda p: p[:,0] > .02, w=.052, line=LN, ax=1))      # 左の脇腹
t.sakka(jaw, *sakka.leave(B, sakka.end(2, -.075))); t.sakka(tl, *sakka.leave(F, sakka.end(0, .225, -1))); t.sakka(top, mark=sakka.brush()); t.sakka(fin+1, mark=sakka.brush())
t.sakka(fin, 'natural', only=True)       # 左の胸びれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='fish', joints=JOINTS, bind={body: 'Hips', f3: 'Hips', f3+1: 'Hips', top: 'Hips', tl: 'Tail', fin: 'LeftUpperArm'}, amp=dict(head=.5))
if __name__ == '__main__' and not FAST:       # 背びれの黒い穴と、動くと見える黒い帯を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shinkai_onikinme_sebire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out'], check=True)
