# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# でんでん太鼓の妖怪。太鼓レベル0（真円）。骨タイプ stand。ひもと玉が腕。破れた皮につぎあて、下がり目
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_denden'); M = 'teal'
def drum(p):      # ろくろの軸 z が前（-Y）を向く
    r = np.hypot(p[:,0], p[:,1]); skin = (r < .285) & (np.abs(p[:,2]) > .12)
    c = np.where(skin[:,None], color('natural'), color(M))
    patch = (p[:,2] > .12) & (np.abs((p[:,0]-.135)*.94-(p[:,1]-.155)*.34) < .062) & (np.abs((p[:,0]-.135)*.34+(p[:,1]-.155)*.94) < .062)
    x, y = p[:,0], p[:,1]; tm = np.zeros(len(p), bool)      # 裏の皮には三つどもえ
    for q in (90, 210, 330):
        g = math.radians(q); u, v = x*math.cos(g)+y*math.sin(g), -x*math.sin(g)+y*math.cos(g); an = np.arctan2(v, u)
        tm |= (np.hypot(u-.125, v) < .062) | ((an > 0) & (an < 1.75) & (np.abs(np.hypot(u, v)-.172-.012*an) < .030*(1-an/1.75)))
    c = np.where((tm & (p[:,2] < -.12))[:,None], color('red'), c)
    return np.where(patch[:,None], color('yellow'), c)
body = t.add(lathe([(.02,-.225), (.26,-.22), (.325,-.185), (.368,-.08), (.378,0), (.368,.08), (.325,.185), (.26,.22), (.02,.23)], seg=26, n=1), drum, at=(0, 0, .635), rot=(90, 0, 0), grain='x', wear=.15)
stud = [t.add(ball(.046, .046, .046, 0, k=3), 'red', at=(.375*math.cos(a), 0, .635+.375*math.sin(a)), grain='x', wear=.15) for a in (math.radians(q) for q in (50, 90, 130))]
eye = t.add(ball(.088, .06, .088, 0, k=4), eyeball('natural', 9, -.15, -.15, .50, 0, .088), at=(.135, -.227, .625), mirror=True, grain='x', wear=0)
brow = t.add(ball(.10, .068, .052, 0, k=3), M, at=(.140, -.233, .688), rot=(0, 20, 0), mirror=True, grain='x', wear=.15)
rope = t.add(tube([(.33,0,.62), (.43,-.01,.56), (.475,-.02,.44)], [.045,.045,.045], seg=6, n=1), 'natural', mirror=True, grain='x', wear=.15)
bead = t.add(ball(.092, .092, .092, 0, k=4), 'red', at=(.485, -.02, .36), mirror=True, grain='x', wear=.15)
stick = t.add(tube([(0,0,.33), (0,0,.20), (0,0,.10)], [.095,.10,.13], seg=10, n=1), 'brown', grain='z', wear=.15)
leg = t.add(ball(.105, .135, .08, 0, n=2.6, k=3, seat=.07), 'brown', at=(.12, -.045, .075), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.12), 'Spine': (0,0,.17), 'Chest': (0,0,.21), 'UpperChest': (0,0,.25), 'Neck': (0,0,.28), 'Head': (0,0,.30),
  'LeftShoulder': (.20,0,.60), 'LeftUpperArm': (.34,0,.62), 'LeftLowerArm': (.45,-.01,.52), 'LeftHand': (.485,-.02,.36),
  'LeftUpperLeg': (.12,0,.15), 'LeftLowerLeg': (.12,0,.10), 'LeftFoot': (.12,-.02,.05)}
t.paint(main=M, sub='red')
t.sakka(body, *sakka.join(drum, lambda p: p[:,2]*1.0+.008*np.sin(np.arctan2(p[:,1], p[:,0])*8), lambda p: (np.arctan2(p[:,1], p[:,0])-math.radians(24))*.37, (.0, ), lambda p: (np.hypot(p[:,0], p[:,1]) > .33) & (np.abs(p[:,2]) < .13), w=.06, ax=2))
t.sakka(brow, mark=sakka.brush(seed=3)); t.sakka(bead, mark=sakka.brush(seed=5)); t.sakka(bead+1, 'natural')
t.sakka(leg, *sakka.leave('brown', sakka.end(2, -.025, seed=4))); t.sakka(stick, mark=sakka.brush(seed=8))
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(head=.6, body=.55, arm=.65), bind={rope: 'LeftUpperArm', bead: 'LeftUpperArm', stick: 'Hips', leg: 'LeftLowerLeg'})
