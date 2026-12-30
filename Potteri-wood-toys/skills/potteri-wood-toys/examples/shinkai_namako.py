# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# センジュナマコ: 骨タイプ quad。体レベル5。ぷっくりした薄紫の体、ぷにぷにの足、頭の上の長い角、口のまわりの房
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
t = Toy('shinkai_namako'); P, D = C(206, 170, 180), C(176, 132, 150)
body = t.add(ball(.325, .435, .29, 5, n=2.1, k=7), P, at=(0, .07, .385), grain='y', wear=.15)
t.eye(body, .155, .405, .033)
ruff = [t.add(ball(.052, .055, .055, 0, k=2), 'natural', at=(x, y, z), mirror=True, wear=.15) for x, y, z in ((.050, -.360, .225), (.140, -.318, .235))]
horn = t.add(tube([(.12,-.14,.58), (.155,-.17,.75), (.235,-.20,.88)], [.060, .052, .070], seg=8, n=2), D, mirror=True, wear=.15)
horn2 = t.add(tube([(.10,.24,.58), (.13,.30,.70), (.20,.36,.78)], [.056, .048, .064], seg=8, n=2), D, mirror=True, wear=.15)
bind = {body: 'Spine', horn2: 'Spine'}; legs = []
for y, x, b in ((-.16, .20, 'LeftUpperArm'), (.075, .245, 'LeftUpperLeg'), (.31, .20, 'LeftUpperLeg')):
    l = t.add(ball(.092, .090, .105, 5, n=2.2, k=4, seat=.06), D, at=(x, y, .095), mirror=True, wear=.15); legs.append(l); bind[l] = b
for r in ruff: bind[r] = 'Spine'
bind[ruff[0]+1] = bind[ruff[1]+1] = bind[horn2+1] = 'Spine'
JOINTS = {'Hips': (0,.30,.36), 'Spine': (0,.27,.36), 'Chest': (0,.10,.40), 'UpperChest': (0,-.03,.44), 'Neck': (0,-.10,.52), 'Head': (0,-.14,.60),
  'LeftShoulder': (.12,-.08,.28), 'LeftUpperArm': (.21,-.08,.24), 'LeftLowerArm': (.22,-.08,.13), 'LeftHand': (.23,-.08,.05),
  'LeftUpperLeg': (.21,.25,.24), 'LeftLowerLeg': (.22,.25,.13), 'LeftFoot': (.23,.25,.05)}
t.paint(main=P, sub=D)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(body, *sakka.join(P, lambda p: p[:,1]-.03+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (-.02, .14), lambda p: p[:,0] > .02, w=.054, key='natural'))      # 左の脇腹
for l in legs: t.sakka(l, *sakka.leave(D, sakka.end(2, -.060)))
t.sakka(horn, *sakka.leave(D, sakka.end(2, .86, -1))); t.sakka(horn2, mark=sakka.brush())
t.sakka(horn+1, 'natural')       # 右の前の角だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=JOINTS, bind=bind, amp=dict(kubi=0, head=.6))
