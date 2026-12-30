# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 古テレビの付喪神。箱レベル2（硬い）。骨タイプ stand。画面に、片目をつぶった顔が映る。曲がったアンテナが頭の骨で動く
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_terebi'); M = 'deeporange'
def box():
    return pottari(ball(.43, .31, .285, 0, n=4.5, k=6), 2)
body = t.add(box(), M, at=(0, 0, .425), grain='x', wear=.3)
def tv(p):
    x, z = p[:,0], p[:,2]; c = np.where((np.abs((z/.052) % 1-.5) > .36)[:,None], color('teal')*.90, color('teal'))
    dot = np.hypot((x-.095)/.040, (z-.01)/.054) < 1
    L = lambda x0, z0, x1, z1: np.hypot(x-x0-np.clip(((x-x0)*(x1-x0)+(z-z0)*(z1-z0))/((x1-x0)**2+(z1-z0)**2), 0, 1)*(x1-x0), z-z0-np.clip(((x-x0)*(x1-x0)+(z-z0)*(z1-z0))/((x1-x0)**2+(z1-z0)**2), 0, 1)*(z1-z0)) < .014
    wink = L(-.145,.055,-.065,.01) | L(-.065,.01,-.145,-.035)
    return np.where((dot | wink)[:,None], color('ink'), c)
bez = t.add(ball(.285, .06, .225, 0, n=4, k=4), 'natural', at=(-.095, -.275, .435), grain='x', wear=.2)
scr = t.add(ball(.24, .055, .18, 0, n=3.4, k=5), tv, at=(-.095, -.305, .435), grain='x', wear=0)
knob = [t.add(lathe([(.02,0), (.055,0), (.062,.02), (.052,.055), (.02,.06)], seg=12, n=1), 'natural', at=(.295, -.275, z), rot=(90, 0, 0), grain='x', wear=.15) for z in (.545, .405)]
hub = t.add(ball(.13, .12, .075, 0, k=3), 'brown', at=(0, .03, .715), grain='x', wear=.15)
an1 = t.add(tube([(.03,.03,.74), (.13,.03,.88), (.215,.03,1.0)], [.048,.045,.045], seg=6, n=1), 'brown', grain='z', wear=.15)
an2 = t.add(tube([(-.03,.03,.74), (-.13,.03,.87), (-.27,.03,.86)], [.048,.045,.045], seg=6, n=1), 'brown', grain='z', wear=.15)
tips = [t.add(ball(.074, .074, .074, 0, k=3), 'yellow', at=a, grain='x', wear=.15) for a in ((.225,.03,1.015), (-.29,.03,.858))]
arm = t.add(ball(.056, .062, .11, 0, n=2.3, k=3), 'brown', at=(.462, -.05, .37), rot=(-10, -24, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.10, .13, .10, 0, n=2.6, k=3, seat=.06), 'brown', at=(.20, -.04, .09), mirror=True, grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.20), 'Chest': (0,0,.32), 'UpperChest': (0,0,.46), 'Neck': (0,.03,.66), 'Head': (0,.03,.70),
  'LeftShoulder': (.20,0,.46), 'LeftUpperArm': (.41,-.04,.45), 'LeftLowerArm': (.462,-.05,.37), 'LeftHand': (.50,-.06,.28),
  'LeftUpperLeg': (.20,0,.20), 'LeftLowerLeg': (.20,0,.14), 'LeftFoot': (.20,-.02,.05)}
t.paint(main=M, sub='brown')
AZ = math.radians(80)
t.sakka(body, *sakka.join(M, lambda p: p[:,1]-.02+.010*np.sin(p[:,2]*14), lambda p: p[:,2], (.13, -.215), lambda p: p[:,0] > .2, w=.055))
t.sakka(bez, mark=None); t.sakka(knob[1], 'yellow')
t.sakka(leg, *sakka.leave('brown', sakka.end(2, -.03, seed=4))); t.sakka(arm, *sakka.leave('brown', sakka.end(2, -.045, seed=6))); t.sakka(hub, mark=sakka.brush(seed=3)); t.sakka(tips[1], 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(body=.7, arm=.8), bind={body: 'Chest', bez: 'Chest', scr: 'Chest', **{i: 'Chest' for i in knob}, arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
