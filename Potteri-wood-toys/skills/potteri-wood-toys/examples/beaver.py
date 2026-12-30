# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ビーバー。顔レベル3、体レベル5。骨タイプ stand。大きな前歯、白木の広い口元、網目のある平たいしっぽ。耳は小さく低い
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('beaver')
TAN, DARK, LINE, TOOTH = C(170,118,74), C(104,74,58), C(74,53,42), C(252,244,228)       # くまより明るい黄茶。しっぽと足は同じ色みの焦げ茶
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.175)**2+((p[:,2]+.04)/.165)**2 < 1)
tummy = two_tone(OV, 'natural', TAN)
body = t.add(ball(.290, .25, .245, 5, k=5), tummy, at=(0, 0, .32), grain='x', wear=.15)
head = t.add(ball(.365, .315, .275, 3, n=2.3, k=7), TAN, at=(0, -.03, .72), grain='x', wear=.15)
ear = t.add(ball(.062, .05, .062, 0, k=3), DARK, at=(.262, .0, .935), mirror=True, wear=.15)
muz = t.add(ball(.175, .095, .098, 0, n=2.3, k=5), 'natural', at=(0, -.310, .625), grain='x', wear=.15)
t.add(ball(.056, .032, .036, 0, n=2.3, k=3), 'ink', at=(0, -.395, .685), paint=True)
tooth = t.add(rbox(.105, .040, .105, .012, 1), two_tone(lambda p: np.abs(p[:,0]) < .0045, C(150,120,95), TOOTH), at=(0, -.372, .530), paint=True)
t.eye(head, .205, .700, .032)
arm = t.add(ball(.075, .082, .132, 0, n=2.3, k=3), TAN, at=(.295, -.07, .375), rot=(-14, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.120, .155, .080, 0, n=2.7, k=3, seat=.06), DARK, at=(.150, -.08, .077), mirror=True, grain='y', wear=.15)
def net(p):       # うろこの網目
    a, b = (p[:,0]+p[:,2])/.088, (p[:,0]-p[:,2])/.088; d = np.minimum(np.abs(a-np.rint(a)), np.abs(b-np.rint(b)))
    return np.where((d < .055)[:,None], LINE, DARK)
tail = t.add(plate([(-.075,-.06), (.075,-.06), (.155,.12), (.185,.30), (.125,.46), (0,.51), (-.125,.46), (-.185,.30), (-.155,.12)], .095, .03, n=2, seg=1), net, at=(0, .20, .135), rot=(-62, 0, 0), grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.12,-.03,.46), 'LeftUpperArm': (.245,-.055,.46), 'LeftLowerArm': (.295,-.07,.375), 'LeftHand': (.335,-.08,.29),
  'LeftUpperLeg': (.15,0,.17), 'LeftLowerLeg': (.15,0,.10), 'LeftFoot': (.15,0,.05), 'Tail': (0,.21,.14)}
t.paint(main=TAN, sub=[DARK, LINE])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.04,), OV, w=.062, key=DARK))
t.sakka(head, *sakka.join(TAN, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(arm, *sakka.leave(TAN, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(DARK, sakka.end(2, -.022, seed=4)))
t.sakka(tail, *sakka.leave(net, sakka.end(2, .43, -1))); t.sakka(ear+1, 'natural')       # しっぽの先と、右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail'})
