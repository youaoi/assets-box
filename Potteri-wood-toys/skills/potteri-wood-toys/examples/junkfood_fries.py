# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 逆立ちポテト: 骨タイプ stand の硬い動き。箱レベル2。ポテトがモヒカンのように立ち、前の2本が怒ったまゆになる。腕もポテト
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_fries'); T, Y, Y2 = C(92,140,140), 'yellow', C(216,150,52)
def cup(w, d, h, b, k, seg=2):
    bm = rbox(w, d, h, b, seg)
    for v in bm.verts: f = 1+k*v.co.z/h; v.co.x *= f; v.co.y *= f
    return bm
band = two_tone(lambda p: p[:,2] < -.125, 'natural', T)
box = t.add(pottari(cup(.56, .46, .50, .06, .22, 3), 2), band, at=(0, 0, .37), grain='x', wear=.3)
F = []
for x, y, l, rx, ry, c in ((-.21,-.02,.40,0,-24,Y), (-.115,.05,.55,-3,-11,Y2), (0,.0,.68,0,0,Y), (.115,.05,.60,-3,9,Y2), (.215,-.02,.43,0,22,Y), (-.05,.13,.50,-14,-5,Y), (.07,.14,.46,-14,8,Y)):
    F.append(t.add(rbox(.100, .100, l, .022, 1), c, at=(x+math.sin(math.radians(ry))*(l/2-.08), y+.02-math.sin(math.radians(rx))*(l/2-.08), .60+l/2-.10), rot=(rx, ry, 0), wear=.3))
brow = t.add(rbox(.255, .085, .085, .02, 1), Y, at=(.125, -.252, .550), rot=(6, -24, 0), mirror=True, grain='x', wear=.3)
t.eye(box, .125, .425, .036)
arm = t.add(rbox(.095, .095, .30, .022, 1), Y, at=(.375, -.04, .37), rot=(-10, -24, 0), mirror=True, wear=.3)
leg = t.add(ball(.120, .145, .095, 0, n=3, k=3, seat=.06), T, at=(.145, -.05, .090), mirror=True, grain='y', wear=.15)
J = {'Hips': (0,0,.18), 'Spine': (0,0,.24), 'Chest': (0,0,.34), 'UpperChest': (0,0,.46), 'Neck': (0,0,.55), 'Head': (0,.0,.58),
  'LeftShoulder': (.16,0,.48), 'LeftUpperArm': (.315,-.02,.49), 'LeftLowerArm': (.375,-.04,.37), 'LeftHand': (.43,-.06,.25),
  'LeftUpperLeg': (.145,0,.18), 'LeftLowerLeg': (.145,0,.11), 'LeftFoot': (.145,0,.05)}
t.paint(main=T, sub=[Y, Y2])
t.sakka(box, *sakka.join(band, lambda p: p[:,0]+.008*np.sin(p[:,2]*20), lambda p: p[:,2], (-.045,), lambda p: (p[:,1] < 0) & (p[:,2] > -.125) & (p[:,2] < .10), w=.058))
t.sakka(arm, *sakka.leave(Y, sakka.end(2, -.06, seed=6))); t.sakka(leg, *sakka.leave(T, sakka.end(2, -.025, seed=4)))
for i in F: t.sakka(i, mark=sakka.brush())
t.sakka(F[3], 'natural')       # 中央の隣の1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, hard=True, amp=dict(head=.45, body=.7),
        bind={box: 'Chest', brow: 'Chest', brow+1: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'junkfood_fries'], check=True)
