# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ネズミ。顔レベル3、体レベル5。骨タイプ stand。大きな丸い耳、前へすぼんだ鼻先、長いしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('mouse'); CORAL = (.78, .51, .45)        # 耳の中、鼻、足、しっぽ
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.140)**2+((p[:,2]+.04)/.135)**2 < 1)       # お腹の白木
tummy = two_tone(OV, 'natural', 'slate')
body = t.add(ball(.245, .225, .215, 5, k=5), tummy, at=(0, 0, .280), grain='x', wear=.15)
head = t.add(ball(.310, .295, .245, 3, n=2.1, k=7), 'slate', at=(0, -.02, .630), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]) < .122), CORAL, 'slate')
ring = [(.178*math.cos(a), .172*math.sin(a)) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)]
ear = t.add(plate(ring, .11, .03, n=1, seg=1), inner, at=(.285, .02, .885), rot=(0, 38, 0), mirror=True, grain='z', wear=.15)
snout = t.add(ball(.120, .135, .095, 0, n=2.0, k=4), 'slate', at=(0, -.285, .555), grain='x', wear=.15)
nose = t.add(ball(.040, .036, .036, 0, n=2.0, k=3), CORAL, at=(0, -.425, .568), grain='x', wear=.15)
t.eye(head, .150, .625, .031)
arm = t.add(ball(.062, .072, .115, 0, n=2.3, k=3), 'slate', at=(.250, -.06, .335), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.095, .140, .062, 0, n=2.6, k=3, seat=.07), CORAL, at=(.125, -.085, .058), mirror=True, grain='y', wear=.15)
tail = t.add(tube([(0,.17,.15), (.06,.33,.10), (.19,.43,.16), (.28,.44,.32), (.25,.42,.46)], [.045, .045, .045, .043, .038], seg=8, n=3), CORAL, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.21), 'Chest': (0,0,.28), 'UpperChest': (0,0,.36), 'Neck': (0,0,.42), 'Head': (0,0,.45),
  'LeftShoulder': (.11,-.03,.41), 'LeftUpperArm': (.210,-.05,.415), 'LeftLowerArm': (.250,-.06,.335), 'LeftHand': (.29,-.07,.26),
  'LeftUpperLeg': (.125,0,.14), 'LeftLowerLeg': (.125,0,.08), 'LeftFoot': (.125,-.03,.04), 'Tail': (0,.19,.15)}
t.paint(main='slate', sub=[CORAL])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.04,), OV, w=.058, key=CORAL))
t.sakka(head, *sakka.join('slate', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.04, -.10), lambda p: p[:,1] > 0, w=.062))       # 後頭部
t.sakka(arm, *sakka.leave('slate', sakka.end(2, -.046, seed=6))); t.sakka(leg, *sakka.leave(CORAL, sakka.end(1, -.085, seed=4)))
t.sakka(tail, *sakka.leave(CORAL, sakka.end(2, .405, -1, seed=7))); t.sakka(ear+1, 'natural')       # しっぽの先、右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail'})
