# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ウサギ。顔レベル3、体レベル5。骨タイプ stand。まっすぐ立った長い耳、白木のお腹と口もと、丸い綿しっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('bunny'); ROSE = (.66, .47, .42)        # 足。体の pink と同じ色みで、明るさだけ下げる
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.04)/.145)**2 < 1)       # お腹の白木
tummy = two_tone(OV, 'natural', 'pink')
body = t.add(ball(.255, .235, .225, 5, k=5), tummy, at=(0, 0, .295), grain='x', wear=.15)
head = t.add(ball(.345, .305, .265, 3, n=2.2, k=7), 'pink', at=(0, -.03, .665), grain='x', wear=.15)
EAR = [(0,-.20), (.070,-.15), (.104,-.02), (.102,.10), (.062,.190), (0,.212), (-.062,.190), (-.102,.10), (-.104,-.02), (-.070,-.15)]
inner = two_tone(lambda p: (p[:,1] < -.02) & ((p[:,0]/.060)**2+((p[:,2]-.03)/.125)**2 < 1), 'natural', 'pink')
ear = t.add(plate(EAR, .115, .03, n=1, seg=1), inner, at=(.145, .0, 1.045), rot=(4, 9, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.092, .060, .062, 0, n=2.2, k=4), 'natural', at=(0, -.312, .582), grain='x', wear=.15)
t.add(ball(.030, .020, .021, 0, n=2.2, k=2), 'ink', at=(0, -.366, .610), paint=True)
t.eye(head, .170, .625, .032)
arm = t.add(ball(.068, .078, .125, 0, n=2.3, k=3), 'pink', at=(.252, -.06, .352), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.105, .165, .078, 0, n=2.6, k=3, seat=.06), ROSE, at=(.135, -.095, .075), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.092, .085, .088, 0, k=3), 'natural', at=(0, .255, .215), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.17), 'Spine': (0,0,.22), 'Chest': (0,0,.30), 'UpperChest': (0,0,.38), 'Neck': (0,0,.44), 'Head': (0,0,.47),
  'LeftShoulder': (.11,-.03,.43), 'LeftUpperArm': (.220,-.05,.435), 'LeftLowerArm': (.262,-.06,.350), 'LeftHand': (.30,-.07,.27),
  'LeftUpperLeg': (.135,0,.15), 'LeftLowerLeg': (.135,0,.09), 'LeftFoot': (.135,-.03,.05), 'Tail': (0,.20,.215)}
t.paint(main='pink', sub=[ROSE])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.04,), OV, w=.060, key=ROSE))
t.sakka(head, *sakka.join('pink', lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(arm, *sakka.leave('pink', sakka.end(2, -.050, seed=6))); t.sakka(leg, *sakka.leave(ROSE, sakka.end(2, -.020, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Hips'})
