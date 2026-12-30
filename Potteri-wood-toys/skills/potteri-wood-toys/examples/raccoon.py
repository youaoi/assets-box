# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# アライグマ。顔レベル3、体レベル5。骨タイプ stand。目のまわりの黒いマスク、白木のまゆと口元、しま模様のしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('raccoon')
GRAY, DARK = C(150,143,137), C(106,95,90)       # あたたかい灰色と、同じ色みの暗い灰色
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.05)/.145)**2 < 1)
tummy = two_tone(OV, 'natural', GRAY)
body = t.add(ball(.265, .235, .235, 5, k=5), tummy, at=(0, 0, .315), grain='x', wear=.15)
def face(p):       # 灰色 → 白木のまゆ・ほお → 黒いマスク → 目の輪
    x, z, f = np.abs(p[:,0]), p[:,2], p[:,1] < 0
    c = np.where((f & (np.hypot((x-.175)/.205, (z+.045)/.155) < 1))[:,None], color('natural'), GRAY)
    m = f & (np.hypot((x-.185-.25*(z+.06)*-1)/.150, (z+.055+.30*(x-.18))/.082) < 1)
    return np.where(m[:,None], DARK, c)
head = t.add(ball(.375, .32, .275, 3, n=2.2, k=8), face, at=(0, -.03, .715), grain='x', wear=.15)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.hypot(p[:,0]/.060, (p[:,2]+.015)/.065) < 1), 'natural', DARK)
ear = t.add(plate([(-.115,-.08), (.115,-.08), (.105,.03), (.05,.11), (-.05,.11), (-.105,.03)], .105, .03, n=2, seg=1), inner, at=(.245, -.02, .945), rot=(0, 28, 0), mirror=True, wear=.15)
t.add(ball(.110, .085, .075, 0, n=2.2, k=4), 'natural', at=(0, -.325, .615), grain='x', wear=.15)
t.add(ball(.040, .026, .028, 0, n=2.2, k=2), 'ink', at=(0, -.400, .650), paint=True)
t.eye(head, .175, .668, .031)
arm = t.add(ball(.075, .082, .138, 0, n=2.3, k=3), GRAY, at=(.278, -.06, .375), rot=(-12, -26, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.115, .145, .088, 0, n=2.7, k=3, seat=.06), DARK, at=(.142, -.07, .085), mirror=True, grain='y', wear=.15)
stripe = two_tone(lambda p: (np.floor(((p[:,1]-.2)*.75+(p[:,2]-.2)*.66)/.098) % 2) == 1, DARK, GRAY)
tail = t.add(tube([(0,.15,.19), (0,.36,.20), (0,.53,.33), (0,.61,.52), (0,.62,.70)], [.08, .125, .150, .145, .09], seg=10, n=3), stripe, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.32), 'UpperChest': (0,0,.40), 'Neck': (0,0,.47), 'Head': (0,0,.50),
  'LeftShoulder': (.11,-.03,.46), 'LeftUpperArm': (.232,-.05,.465), 'LeftLowerArm': (.278,-.06,.375), 'LeftHand': (.32,-.07,.29),
  'LeftUpperLeg': (.14,0,.17), 'LeftLowerLeg': (.14,0,.10), 'LeftFoot': (.14,0,.05), 'Tail': (0,.19,.19)}
t.paint(main=GRAY, sub=DARK)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(tummy, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.05,), OV, w=.062, key=DARK))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.06, -.09), lambda p: p[:,1] > 0, w=.065))       # 後頭部
t.sakka(arm, *sakka.leave(GRAY, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(DARK, sakka.end(2, -.022, seed=4)))
t.sakka(tail, *sakka.leave(stripe, sakka.end(2, .70, -1))); t.sakka(ear+1, 'natural')       # しっぽの先と、右耳だけ白木
# しっぽが前へ振れたときに後頭部へ食い込むので、前へ倒す角度だけ小さくする
import motions; _drive = motions.drive
def drive(*a, **k):
    K = _drive(*a, **k); p, y, r = K['Tail']; K['Tail'] = (p*.55 if p > 0 else p, y, r); return K
motions.drive = drive
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail'})
