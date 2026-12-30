# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# お供えのろうそく。レベル2。骨タイプ round。とけたろうがたれ、大きな炎が頭になる。目のある赤いろうそくと、取っ手つきの皿
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
import rig
t = Toy('hakaba_rousoku'); R, D, Y, O = color('red'), color('red')*.84, color('yellow'), color('yellow')*.86
dish = t.add(lathe([(0,0), (.30,0), (.30,0), (.40,.055), (.425,.115), (.375,.125), (.30,.075), (0,.07)], seg=20, n=1), O, at=(0, 0, 0), grain='x', wear=.15)
ring = t.add(tube([(.38,.0,.10), (.50,0,.135), (.565,0,.10), (.53,0,.045), (.42,0,.045)], [.036]*5, seg=7, n=2), O, rot=(0, 0, 42), grain='x', wear=.15)
wax = t.add(ball(.250, .240, .320, 1, n=3.6, k=8), R, at=(0, 0, .375), grain='x', wear=.15)
e = t.eye(wax, .108, .378, .034)
for q in t.parts[e:]:      # ろうが曲がっても埋まらないよう、目を少し前へ出す
    for v in q[0].data.vertices: v.co.y -= .004
def drip(a, L, r, z=.665):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a)); q = .235
    return t.add(tube([(q*.62*s, q*.62*c, z), (q*.95*s, q*.95*c, z-.035), (q*1.04*s, q*1.04*c, z-L*.6), (q*1.05*s, q*1.05*c, z-L)], [r, r, r*.90, r*1.18], seg=7, n=2), R, grain='z', wear=.15)
drips = [drip(-8, .075, .052), drip(72, .32, .062), drip(-68, .22, .058), drip(140, .22, .060), drip(-135, .34, .062)]
pool = t.add(ball(.125, .105, .050, 0, k=3, seat=.1), R, at=(.225, -.175, .105), grain='x', wear=.15)
flame = lathe([(0,-.02), (.085,.005), (.140,.085), (.135,.17), (.090,.27), (.048,.35), (.020,.40), (0,.405)], seg=14, n=1)
for v in flame.verts: v.co.x += .55*max(0, v.co.z-.16)**2*2.2; v.co.y *= .86
fl = t.add(flame, two_tone(lambda p: (np.hypot(p[:,0]/.082, (p[:,2]-.09)/.10) < 1) & (np.abs(p[:,1]) > .03), 'natural', Y), at=(0, 0, .725), grain='z', wear=.15)
wick = t.add(tube([(0,0,.66), (0,0,.76)], [.030, .030], seg=6, n=1), 'ink', grain='z', wear=0)
JOINTS = {'Hips': (0,0,.10), 'Spine': (0,0,.20), 'Chest': (0,0,.32), 'UpperChest': (0,0,.45), 'Neck': (0,0,.55), 'Head': (0,0,.62)}
t.paint(main=R, sub=[Y, O])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
f = sakka.join(R, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.135,), lambda p: (p[:,1] < 0) & (p[:,2] < -.03), w=.066, line=sakka.end(2, -.235))
b = sakka.join(f[0], lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.10, -.10), lambda p: p[:,1] > 0, w=.066)
t.sakka(wax, b[0], lambda p: np.where(p[:,1] > 0, b[1](p), f[1](p)))
t.sakka(dish, *sakka.leave(O, sakka.end(2, .032))); t.sakka(fl, mark=sakka.brush()); t.sakka(ring, 'natural')       # 取っ手だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, amp=dict(head=.8, body=.55), bind={dish: 'Root', ring: 'Root', pool: 'Root', wax: 'round', **{i: 'round' for i in drips}})
if __name__ == '__main__' and not FAST:       # たれの曲がり目の黒いしみを直す（描いた確認の画像は、直す前のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dokuhaka_naosu.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'hakaba_rousoku'], check=True)
