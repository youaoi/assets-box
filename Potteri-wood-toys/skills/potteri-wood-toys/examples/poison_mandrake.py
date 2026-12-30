# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# マンドラゴラ: 骨タイプ stand。顔レベル3、体レベル5。二またの根が手足、頭に広い葉と紫の花。根のしわは塗り分け
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'scripts'))
from potteri import *
import sakka
t = Toy('poison_mandrake')
R, D, G, F = C(196,140,96), C(146,98,66), C(124,140,86), C(158,122,176)
wr = lambda L: (lambda p: np.any([(np.abs(p[:,2]-z-.012*np.sin(p[:,0]*18+z*40)) < .0085) & (np.abs(np.arctan2(p[:,0], -p[:,1])-a) < w) for z, a, w in L], axis=0))
body = t.add(ball(.235, .215, .225, 5, k=5), two_tone(wr([(.05,.55,.45), (-.02,-.5,.5), (-.09,.35,.4)]), D, R), at=(0, 0, .315), grain='x', wear=.15)
head = t.add(ball(.335, .30, .285, 3, n=2.1, k=8), two_tone(wr([(.13,.0,.30), (.165,.25,.22), (-.10,1.15,.3), (-.14,-1.1,.3), (.05,2.4,.5), (-.03,-2.5,.5)]), D, R), at=(0, -.01, .665), grain='x', wear=.15)
t.eye(head, .165, .635, .036)
arm = t.add(tube([(.16,-.02,.40), (.30,-.05,.35), (.385,-.07,.255), (.40,-.10,.16)], [.075, .07, .052, .028], seg=8, n=1), R, mirror=True, grain='z', wear=.15)
twig = t.add(tube([(.345,-.06,.31), (.43,-.06,.29), (.475,-.07,.24)], [.045, .036, .022], seg=6, n=1), R, mirror=True, wear=.15)
leg = t.add(tube([(.10,.0,.24), (.145,-.02,.13), (.165,-.05,.065), (.20,-.15,.045)], [.115, .10, .075, .040], seg=8, n=1), R, mirror=True, grain='z', wear=.15)
LF = [(0,-.05), (.10,-.10), (.24,-.135), (.37,-.09), (.43,.0), (.37,.09), (.24,.135), (.10,.10), (0,.05)]
leaves = [t.add(plate([(x*s, z*s) for x, z in LF], .075, .02, n=1, seg=1), G, matrix=place((0, .02, .92)) @ place(rot=(0, 0, yaw)) @ place((.02, 0, 0), (90, -el, 0)), grain='x', wear=.15)
          for yaw, el, s in ((20, 34, 1), (92, 40, .95), (165, 34, 1), (232, 62, .9), (308, 62, .9))]
flw = [t.add(ball(.052, .052, .040, 0, k=2), F, at=(.062*math.sin(a), -.10-.062*math.cos(a)*.8, .985+.02*math.cos(a)), wear=.15) for a in np.radians((0, 72, 144, 216, 288))]
t.add(ball(.036, .036, .036, 0, k=2), 'natural', at=(0, -.115, 1.015), wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.23), 'Chest': (0,0,.31), 'UpperChest': (0,0,.38), 'Neck': (0,0,.42), 'Head': (0,0,.45),
  'LeftShoulder': (.10,-.01,.42), 'LeftUpperArm': (.19,-.02,.40), 'LeftLowerArm': (.32,-.05,.33), 'LeftHand': (.395,-.08,.21),
  'LeftUpperLeg': (.11,0,.22), 'LeftLowerLeg': (.13,0,.16), 'LeftFoot': (.165,-.05,.06)}
t.paint(main=[R, D], sub=G)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(R, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.03,), lambda p: p[:,1] < 0, w=.055))       # お腹。継ぎ目が読めるよう、しわは抜く
t.sakka(head, *sakka.join(two_tone(wr([(.13,.0,.30), (.165,.25,.22), (-.10,1.15,.3), (-.14,-1.1,.3)]), D, R), lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > .02, w=.062))       # 後頭部
t.sakka(arm, *sakka.leave(R, sakka.end(2, .215))); t.sakka(leg, *sakka.leave(R, sakka.end(2, .045))); t.sakka(twig, mark=sakka.brush())
for l in leaves: t.sakka(l, *sakka.leave(G, sakka.end(0, .33, -1)))
t.sakka(leaves[2], 'natural')       # 葉を1枚だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', twig: 'LeftUpperArm', leg: 'LeftLowerLeg'}, amp=dict(arm=.7, head=.8))
if __name__ == '__main__' and not FAST:       # ふちに出る暗い焼きむらを直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dokuhaka_naosu.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'poison_mandrake'], check=True)
