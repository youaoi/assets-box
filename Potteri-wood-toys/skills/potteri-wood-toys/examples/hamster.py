# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ハムスター。顔レベル3、体レベル5。骨タイプ stand。ふくらんだ白木のほっぺ、小さな耳、頭とほぼ同じ幅の丸い体
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('hamster'); CORAL = (.78, .51, .45); STRIPE = color('orange')*.72       # 背中のすじ。体の orange を同じ割合で暗くする（色みが違うと、色替えで紫に寄る）
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.205)**2+((p[:,2]+.03)/.185)**2 < 1)       # お腹の白木
back = lambda p: (np.abs(p[:,0]) < .055) & (p[:,1] > 0)
fur = two_tone(back, STRIPE, 'orange')
tummy = lambda p: np.where(OV(p)[:, None], color('natural'), fur(p))
body = t.add(ball(.325, .290, .245, 5, k=6), tummy, at=(0, 0, .285), grain='x', wear=.15)
FC = lambda p: (p[:,1] < 0) & (((np.abs(p[:,0])-.10)/.165)**2+((p[:,2]+.15)/.135)**2 < 1)       # 口もとの白木
def face(p): q = two_tone(lambda p: (np.abs(p[:,0]) < .050) & ((p[:,2] > .06) | (p[:,1] > 0)), STRIPE, 'orange')(p); return np.where(FC(p)[:, None], color('natural'), q)
head = t.add(ball(.350, .310, .245, 3, n=2.25, k=7), face, at=(0, -.03, .640), grain='x', wear=.15)
cheek = t.add(ball(.135, .125, .112, 2, n=2.1, k=4), 'natural', at=(.225, -.175, .545), mirror=True, grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0], p[:,2]+.004) < .040), CORAL, 'orange')
ring = [(.074*math.cos(a), .072*math.sin(a)) for a in np.linspace(0, 2*math.pi, 11, endpoint=False)]
ear = t.add(plate(ring, .095, .026, n=1, seg=1), inner, at=(.225, -.01, .850), rot=(0, 34, 0), mirror=True, grain='z', wear=.15)
t.add(ball(.030, .022, .021, 0, n=2.2, k=2), 'ink', at=(0, -.338, .592), paint=True)
t.eye(head, .150, .655, .034)
arm = t.add(ball(.058, .070, .092, 0, n=2.3, k=3), 'orange', at=(.265, -.165, .345), rot=(-38, -14, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.085, .120, .055, 0, n=2.6, k=3, seat=.08), CORAL, at=(.150, -.150, .050), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.048, .055, .045, 0, k=2), CORAL, at=(0, .285, .200), grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.20), 'Chest': (0,0,.29), 'UpperChest': (0,0,.38), 'Neck': (0,0,.44), 'Head': (0,0,.47),
  'LeftShoulder': (.13,-.06,.42), 'LeftUpperArm': (.245,-.12,.405), 'LeftLowerArm': (.265,-.165,.345), 'LeftHand': (.28,-.22,.28),
  'LeftUpperLeg': (.15,-.03,.13), 'LeftLowerLeg': (.15,-.05,.08), 'LeftFoot': (.15,-.09,.04), 'Tail': (0,.25,.20)}
t.paint(main=['orange', STRIPE], sub=[CORAL])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.05,), OV, w=.062, key=CORAL))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(arm, *sakka.leave('orange', sakka.end(2, -.036, seed=6))); t.sakka(leg, *sakka.leave(CORAL, sakka.end(1, -.070, seed=4)))
t.sakka(ear+1, 'natural')       # 右耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Hips'})
