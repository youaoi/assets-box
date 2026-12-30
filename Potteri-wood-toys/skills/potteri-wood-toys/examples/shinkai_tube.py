# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# チューブワーム: 骨タイプ round。長さの違う白木の管3本から、赤い羽のような房が顔を出す
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
# 三角形を減らすと下の面が動くので、目を面の外へ置き直す
import potteri
_red = potteri._reduce
def _reseat(t, n):
    _red(t, n)
    for j, i in t.eye_on.items():
        b = bmesh.new(); b.from_mesh(t.parts[i][0].data); tr = BVHTree.FromBMesh(b); b.free(); V = t.parts[j][0].data.vertices; c = V[len(V)-1].co.copy(); d = (c-sum((v.co for v in V), Vector())/len(V)).normalized()
        g = lambda p: (p-tr.find_nearest(p)[0]).dot(tr.find_nearest(p)[1]); up = max(0, .0025-min(g(v.co*(1-k)+c*k) for v in V for k in (0, .3)))
        for v in V: v.co += d*up
potteri._reduce = _reseat
t = Toy('shinkai_tube'); R, W = 'red', 'natural'
rock = t.add(ball(.43, .385, .15, 3, n=2.4, k=4, seat=.06), 'slate', at=(0, -.01, .14), grain='x', wear=.15)
def pipe(x, y, z, h, r, a): return t.add(lathe([(.001,0), (r*1.08,0), (r*.96,h*.4), (r*.98,h*.80), (r*1.16,h*.84), (r*1.16,h*.97), (r*1.0,h), (.001,h)], seg=16, n=1), W, at=(x, y, z), rot=(0, a, 0), wear=.4)
def plume(x, y, z, s, a, m):       # 房: まん中に1枚、まわりに外へ開いた m 枚
    I = []; M = place((x, y, z), (0, a, 0))
    for i in range(m+1):
        th = 2*math.pi*(i+.5)/m-math.pi/2; tilt = 0 if i == m else 34
        L = Matrix.Rotation(th, 4, 'Z') @ Matrix.Rotation(_r(tilt), 4, 'Y') @ Matrix.Translation((0, 0, s*(.19 if i == m else .15)))
        I.append(t.add(ball(s*.082, s*.095, s*(.215 if i == m else .185), 0, n=2, k=3), R, matrix=M @ L, wear=.15))
    return I
_r = math.radians
p1 = pipe(0, .06, .15, .60, .185, 0); h1 = plume(0, .06, .73, 1.05, 0, 5)
p2 = pipe(.262, -.10, .17, .31, .130, 14); h2 = plume(.335, -.10, .455, .74, 14, 3)
p3 = pipe(-.258, -.11, .165, .255, .125, -14); h3 = plume(-.318, -.11, .398, .68, -14, 3)
t.eye(p1, .085, .53, .038); t.eye(p2, .374, .345, .026, mirror=False); t.eye(p2, .269, .371, .026, mirror=False); t.eye(p3, -.352, .300, .025, mirror=False); t.eye(p3, -.248, .326, .025, mirror=False)
JOINTS = {'Hips': (0,.06,.15), 'Spine': (0,.06,.19), 'Chest': (0,.06,.36), 'UpperChest': (0,.06,.54), 'Neck': (0,.06,.64), 'Head': (0,.06,.72), 'LeftShoulder': (.15,-.07,.2), 'LeftUpperArm': (.265,-.08,.20), 'LeftLowerArm': (.31,-.08,.33), 'LeftHand': (.35,-.08,.47)}
t.paint(main=R, sub='slate')
bind = {rock: 'Hips', p1: 'Spine', **dict.fromkeys(range(p2, h2[-1]+1), 'LeftUpperArm'), **dict.fromkeys(range(p3, h3[-1]+1), 'RightUpperArm')}
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(p1, *sakka.join(W, lambda p: p[:,0]+.006*np.sin(p[:,2]*18), lambda p: p[:,2], (.20,), lambda p: (p[:,1] < 0) & (p[:,2] < .285), w=.050, key=R))      # 顔の下
t.sakka(rock, *sakka.leave('slate', sakka.end(2, -.085, a=.016, f=6)))
for i in h1+h2+h3: t.sakka(i, *sakka.leave(R, sakka.end(2, .150 if i in h1 else .098, -1)))
t.sakka(h1[0], 'natural')       # 房を1枚だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='round', joints=JOINTS, bind=bind, amp=dict(arm=.12, head=.6, body=.45))
