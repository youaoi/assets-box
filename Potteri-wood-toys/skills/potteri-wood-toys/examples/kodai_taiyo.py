# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 太陽の石。顔レベル0（まん丸の石）、体レベル5。骨タイプ stand。丸い石の顔に太い光が8本、舌をぺろり
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('kodai_taiyo'); Y, O, D, K = C(234,176,84), C(204,98,66), C(197,148,71), C(218,164,78)
def FC(p):      # 顔のまわりの輪と目もり、口
    x, z = p[:,0], p[:,2]; r = np.hypot(x, z); a = np.arctan2(z, x)/(2*math.pi); c = np.broadcast_to(color(Y), p.shape).copy()
    c[(r > .228)] = color(O); c[(r > .246) & (r < .300) & (np.abs((a*24) % 1-.5) < .27)] = color(Y)
    f = p[:,1] < 0; c[f & (np.abs(z+.100-.9*x*x*1.2) < .009) & (np.abs(x) < .092)] = color('ink'); return c
head = t.add(ball(.335, .235, .335, 0, n=2.35, k=7), FC, at=(0, -.02, .690), grain='x', wear=.15)
ray = [(-.115,0), (-.085,.120), (-.028,.235), (.028,.235), (.085,.120), (.115,0)]
small = [(-.085,0), (-.066,.095), (-.026,.165), (.026,.165), (.066,.095), (.085,0)]
rays = []
for k in range(5):
    a = k*45; s = math.radians(a); big = k % 2 == 0
    rays.append(t.add(plate(ray if big else small, .150, .035, n=1, seg=1), K if big else O, at=(.300*math.sin(s), 0, .690+.300*math.cos(s)), rot=(0, a, 0), mirror=0 < a < 180, wear=.15))
t.eye(head, .118, .715, .034)
nose = t.add(ball(.040, .045, .048, 3, k=2), D, at=(0, -.252, .668), wear=.15)
tongue = t.add(ball(.045, .030, .062, 0, n=2.4, k=2), O, at=(0, -.242, .552), rot=(-10, 0, 0), wear=.15)
def BD(p): z = p[:,2]; return (np.abs(z+.02+.045*(np.abs(((np.arctan2(p[:,0], -p[:,1])*2.55) % 1)-.5)*2)) < .017)
belt = two_tone(BD, O, D)
body = t.add(ball(.225, .200, .165, 5, k=4), belt, at=(0, 0, .245), grain='x', wear=.15)
arm = t.add(ball(.068, .074, .120, 0, n=2.3, k=3), Y, at=(.250, -.05, .290), rot=(-12, -32, 0), mirror=True, wear=.15)
leg = t.add(ball(.105, .135, .078, 0, n=2.7, k=3, seat=.06), O, at=(.125, -.05, .076), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.19), 'Chest': (0,0,.25), 'UpperChest': (0,0,.31), 'Neck': (0,0,.36), 'Head': (0,0,.38),
  'LeftShoulder': (.09,-.03,.36), 'LeftUpperArm': (.195,-.04,.365), 'LeftLowerArm': (.250,-.05,.290), 'LeftHand': (.30,-.06,.21),
  'LeftUpperLeg': (.125,0,.14), 'LeftLowerLeg': (.125,0,.09), 'LeftFoot': (.125,0,.04)}
t.paint(main=[Y, D, K], sub=[O])
# 作家性版（_sakka）
t.sakka(body, *sakka.join(belt, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (.055,), lambda p: p[:,1] < 0, w=.044))
t.sakka(head, *sakka.join(FC, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.09, -.09), lambda p: p[:,1] > .02, w=.070))
t.sakka(arm, *sakka.leave(Y, sakka.end(2, -.050, seed=6))); t.sakka(leg, *sakka.leave(O, sakka.end(2, -.026, seed=4)))
t.sakka(rays[1]+1, 'natural')       # 右上の小さい光だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', bones='stand', joints=JOINTS, amp=dict(arm=.7, head=.6, body=.75), bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
if __name__ == '__main__' and not FAST:       # 背中に突き出た光の角を直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'yuenchi_kodai_teire.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'kodai_taiyo'], check=True)
