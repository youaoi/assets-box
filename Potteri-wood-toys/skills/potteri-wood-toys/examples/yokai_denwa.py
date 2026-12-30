# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 黒電話の付喪神。胴レベル2（硬い）。骨タイプ stand（腕なし）。ダイヤルのまん中が一つ目、受話器が垂れ耳の頭、コードがしっぽ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_denwa'); M = C(92,84,84)
def case():
    bm = ball(.41, .36, .26, 2, n=3.6, k=6)
    for v in bm.verts:
        s = (v.co.z+.26)/.52
        if v.co.y < 0: v.co.y *= 1-.42*s
        v.co.x *= 1-.16*s
    return bm
body = t.add(case(), M, at=(0, .02, .33), grain='x', wear=.3)
def face(p):
    a = np.arctan2(p[:,1], p[:,0]); r = np.hypot(p[:,0], p[:,1]); n = 9; a = (a+math.radians(60)) % (2*np.pi)-math.radians(60); k = np.round((a-math.radians(-20))/math.radians(34)); k = np.clip(k, 0, n-1)
    q = math.radians(-20)+k*math.radians(34); h = np.hypot(p[:,0]-.170*np.cos(q), p[:,1]-.170*np.sin(q)) < .032
    return np.where(h[:,None], color('ink'), color('natural'))
D = place((0, -.205, .335), (68, 0, 0))
dial = t.add(lathe([(.02,0), (.225,0), (.24,.02), (.24,.05), (.222,.07), (.02,.072)], seg=24, n=1), face, matrix=D, grain='x', wear=.15)
eye = t.add(ball(.118, .085, .118, 0, k=5), eyeball(M, .40, .0, -.08, .48, 0, .118), at=(0, -.272, .362), rot=(-22, 0, 0), grain='x', wear=0)
fork = t.add(rbox(.11, .21, .14, .03, 1), M, at=(.135, .07, .60), mirror=True, grain='z', wear=.3)
bar = t.add(tube([(-.36,.07,.70), (-.20,.07,.765), (0,.07,.785), (.20,.07,.765), (.36,.07,.70)], [.075,.072,.07,.072,.075], seg=9, n=1), M, grain='x', wear=.2)
cup = t.add(lathe([(.02,0), (.105,0), (.125,.025), (.115,.09), (.07,.14), (.02,.15)], seg=14, n=1), M, at=(.385, .07, .585), rot=(0, -8, 0), mirror=True, grain='x', wear=.2)
cord = t.add(tube([(.20,.30,.20), (.24,.44,.16), (.36,.47,.22), (.36,.40,.32), (.27,.42,.36), (.30,.52,.44)], [.042,.045,.045,.045,.045,.055], seg=6, n=2), 'red', grain='y', wear=.15)
leg = t.add(ball(.10, .115, .075, 0, n=2.6, k=3, seat=.07), 'red', at=(.22, -.13, .07), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,.03,.10), 'Spine': (0,.03,.16), 'Chest': (0,.03,.26), 'UpperChest': (0,.03,.42), 'Neck': (0,.07,.62), 'Head': (0,.07,.66),
  'LeftUpperLeg': (.22,-.10,.15), 'LeftLowerLeg': (.22,-.10,.11), 'LeftFoot': (.22,-.12,.05), 'Tail': (.20,.30,.20)}
t.paint(main=M, sub='red')
AZ = math.radians(72)
t.sakka(body, *sakka.join(M, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*14), lambda p: p[:,2], (-.09, .06), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.06, line=sakka.end(2, -.225, seed=3)))
t.sakka(leg, *sakka.leave('red', sakka.end(2, -.025, seed=4))); t.sakka(bar, *sakka.join(M, lambda p: p[:,0]-.0+.006*np.sin(p[:,1]*30), lambda p: p[:,1]-.07, (.0,), lambda p: p[:,2] > .74, w=.05, ax=1))
t.sakka(cup, mark=sakka.brush(seed=5)); t.sakka(cup+1, 'natural'); t.sakka(cord, *sakka.leave('red', sakka.end(2, .41, -1, seed=7))); t.sakka(fork, mark=sakka.brush(seed=9))
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(body=.5, head=.6), bind={body: 'Chest', dial: 'Chest', eye: 'Chest', fork: 'Chest', fork+1: 'Chest', cord: 'Chest', leg: 'LeftLowerLeg'})
