# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 化け下駄。板はレベル0の角丸。骨タイプ quad（2枚の歯を左右に分けて4本の足にする）。鼻緒の前にカエルのような目が2つ
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_geta'); M = 'rust'
top = lambda p: (p[:,2] > .01) & ((p[:,0]/.235)**2+((p[:,1]-.02)/.40)**2 < 1)
board = t.add(ball(.335, .48, .115, 0, n=3.0, k=6), M, at=(0, 0, .30), grain='y', wear=.3)
fr = t.add(rbox(.27, .15, .235, .03, 1), 'natural', at=(.135, -.235, .118), mirror=True, grain='x', wear=.3)
bk = t.add(rbox(.27, .15, .235, .03, 1), 'natural', at=(.135, .215, .118), mirror=True, grain='x', wear=.3)
strap = t.add(tube([(.0,-.10,.40), (.075,-.05,.505), (.175,.10,.525), (.235,.235,.37)], [.05,.06,.062,.055], seg=8, n=2), 'blue', mirror=True, grain='y', wear=.15)
knot = t.add(ball(.075, .075, .085, 0, k=3), 'blue', at=(0, -.105, .44), grain='x', wear=.15)
eye = t.add(ball(.125, .115, .125, 0, k=5), eyeball(M, .30, -.05, -.10, .46, .22, .125), at=(.155, -.315, .455), rot=(-4, 0, 10), mirror=True, grain='x', wear=0)
tongue = t.add(plate([(-.07,.05), (.07,.05), (.08,-.06), (.05,-.14), (0,-.155), (-.05,-.14), (-.08,-.06)], .07, .02, n=1, seg=1), 'red', at=(.0, -.49, .275), rot=(-14, 0, 0), grain='z', wear=.15)
JOINTS = {'Hips': (0,.22,.30), 'Spine': (0,.12,.30), 'Chest': (0,0,.30), 'UpperChest': (0,-.10,.31), 'Neck': (0,-.25,.40), 'Head': (0,-.31,.44),
  'LeftShoulder': (.10,-.235,.27), 'LeftUpperArm': (.135,-.235,.25), 'LeftLowerArm': (.135,-.235,.13), 'LeftHand': (.135,-.235,.02),
  'LeftUpperLeg': (.135,.215,.25), 'LeftLowerLeg': (.135,.215,.13), 'LeftFoot': (.135,.215,.02)}
t.paint(main=M, sub='blue')
t.sakka(board, *sakka.join(M, lambda p: p[:,1]-.03+.008*np.sin(p[:,0]*22), lambda p: p[:,0]-p[:,2], (.0, .335), lambda p: p[:,2] > -.2, w=.055, ax=0))
t.sakka(strap, mark=sakka.brush(seed=4)); t.sakka(knot, 'natural')
for i in (fr, bk): t.sakka(i, *sakka.leave('blue', lambda p: -(p[:,2]+.07)-sakka.wob(p[:,0]+p[:,1], 4, .010, 9)))
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='quad', joints=JOINTS, amp=dict(kubi=0, head=.35, body=.6, leg=.6), bind={board: 'Spine', strap: 'Spine', strap+1: 'Spine', knot: 'Spine', tongue: 'Spine', fr: 'LeftUpperArm', bk: 'LeftUpperLeg'})
