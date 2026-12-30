# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# リス。顔レベル3、体レベル5。骨タイプ stand。背中で大きく巻き上がるしっぽ、小さく丸い耳、白木のほおとお腹。両手の間にどんぐり
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('squirrel')
RED, DARK = C(168,106,68), C(110,70,48)       # キツネやレッサーパンダと分けるため、赤みを抑えた栗色と、その暗い色
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.03)/.165)**2 < 1)       # お腹の白木
tummy = two_tone(OV, 'natural', RED)
body = t.add(ball(.245, .225, .235, 5, k=5), tummy, at=(0, 0, .305), grain='x', wear=.15)
FC = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.095)/.098, (p[:,2]+.122)/.080) < 1)       # ふくらんだほお
face = two_tone(FC, 'natural', RED)
head = t.add(ball(.345, .30, .265, 3, n=2.2, k=7), face, at=(0, -.03, .70), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0]/.042, (p[:,2]+.012)/.055) < 1), 'natural', RED)
ear = t.add(plate([(-.075,-.08), (.075,-.08), (.082,.01), (.048,.080), (0,.108), (-.048,.080), (-.082,.01)], .10, .03, n=2, seg=1), inner, at=(.200, -.02, .935), rot=(0, 20, 0), mirror=True, wear=.15)
t.add(ball(.034, .024, .025, 0, n=2.2, k=2), 'ink', at=(0, -.330, .635), paint=True)
t.eye(head, .175, .665, .034)
arm = t.add(ball(.066, .075, .125, 0, n=2.3, k=3), RED, at=(.232, -.125, .365), rot=(-32, -20, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.105, .15, .075, 0, n=2.7, k=3, seat=.06), DARK, at=(.135, -.075, .072), mirror=True, grain='y', wear=.15)
nut = t.add(ball(.072, .068, .080, 0, k=3), 'orange', at=(0, -.265, .335), wear=.15)
cap = t.add(ball(.086, .082, .046, 0, n=2.3, k=3), DARK, at=(0, -.265, .392), wear=.15)
tail = t.add(tube([(0,.14,.16), (0,.37,.21), (0,.52,.45), (0,.54,.74), (0,.68,.95), (0,.83,.87), (0,.80,.71)], [.07, .135, .19, .20, .165, .13, .085], seg=10, n=3), two_tone(lambda p: (np.abs(p[:,0]) < .075) & (p[:,1] > np.interp(p[:,2], [.2, .45, .74, .95], [.37, .52, .56, .64])), DARK, RED), grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.17), 'Spine': (0,0,.23), 'Chest': (0,0,.31), 'UpperChest': (0,0,.39), 'Neck': (0,0,.46), 'Head': (0,0,.49),
  'LeftShoulder': (.11,-.03,.45), 'LeftUpperArm': (.200,-.075,.450), 'LeftLowerArm': (.232,-.125,.365), 'LeftHand': (.262,-.175,.285),
  'LeftUpperLeg': (.135,0,.16), 'LeftLowerLeg': (.135,0,.10), 'LeftFoot': (.135,0,.05), 'Tail': (0,.18,.16)}
t.paint(main=RED, sub=DARK)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.105,), OV, w=.048, key=DARK))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(arm, *sakka.leave(RED, sakka.end(2, -.060, seed=6))); t.sakka(leg, *sakka.leave(DARK, sakka.end(2, -.020, seed=4)))
t.sakka(tail, mark=sakka.brush()); t.sakka(ear+1, 'natural')       # 右耳だけ白木
# 背の高いしっぽが、前へ振れたときに後頭部へ食い込むので、前へ倒す角度だけ小さくする
import motions; _drive = motions.drive
def drive(*a, **k):
    K = _drive(*a, **k); p, y, r = K['Tail']; K['Tail'] = (p*0.15 if p > 0 else p, y, r); return K
motions.drive = drive
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', nut: 'Chest', cap: 'Chest', tail: 'Tail'}, amp=dict(body=.6, head=.75))
