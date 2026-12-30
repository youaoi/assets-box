# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 提灯お化け。上下とも丸レベル3。骨タイプ round。胴が口のように裂け、上半分が頭の骨で動く。目は左右で大きさが違う
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_chochin'); M = 'red'
def paper(o):
    def f(p):
        k = (p[:,2]+o)/.072; c = np.where((np.abs((k % 1)-.5) > .42)[:,None], color(M)*.80, color(M)); return c
    return f
low = t.add(lathe([(.02,.0), (.20,.0), (.285,.055), (.355,.15), (.375,.23), (.35,.245), (.02,.245)], seg=20, n=1), paper(0), at=(0, 0, .07), grain='x', wear=.15)
base = t.add(lathe([(.02,0), (.20,0), (.215,.02), (.215,.08), (.20,.10), (.02,.10)], seg=16, n=1), 'darkbrown', at=(0, 0, 0), grain='x', wear=.15)
mouth = t.add(ball(.325, .315, .14, 0, k=4), 'ink', at=(0, .0, .355), grain='x', wear=0)
UP = dict(rot=(-13, 0, 0))
m = lambda x, y, z: place((0, .02, .375), (-13, 0, 0)) @ Matrix.Translation((x, y, z))
up = t.add(lathe([(.02,.0), (.35,.0), (.378,.02), (.375,.11), (.335,.26), (.26,.37), (.19,.42), (.02,.42)], seg=20, n=1), paper(.02), matrix=m(0,0,0), grain='x', wear=.15)
cap = t.add(lathe([(.02,0), (.195,0), (.21,.02), (.21,.08), (.195,.10), (.02,.10)], seg=16, n=1), 'darkbrown', matrix=m(0,0,.40), grain='x', wear=.15)
han = t.add(tube([(-.15,0,0), (-.13,0,.11), (0,0,.165), (.13,0,.11), (.15,0,0)], [.044]*5, seg=7, n=2), 'natural', matrix=m(0,0,.47), grain='x', wear=.15)
e1 = t.add(ball(.115, .085, .115, 0, k=4), eyeball(M, .45, .05, -.12, .48, -.25, .115), matrix=m(.155,-.292,.165) @ Euler((math.radians(-12), 0, math.radians(25))).to_matrix().to_4x4(), grain='x', wear=0)
e2 = t.add(ball(.085, .07, .085, 0, k=4), eyeball(M, .62, .05, -.05, .50, .25, .085), matrix=m(-.150,-.310,.150) @ Euler((math.radians(-12), 0, math.radians(-25))).to_matrix().to_4x4(), grain='x', wear=0)
TG = C(222,140,126); tongue = t.add(ball(.125, .20, .04, 0, n=2.4, k=3), TG, at=(.03, -.255, .335), rot=(4, 0, 0), grain='y', wear=.15)
ton2 = t.add(plate([(-.12,.07), (.12,.07), (.128,-.06), (.09,-.15), (0,-.185), (-.09,-.15), (-.128,-.06)], .08, .024, n=1, seg=1), two_tone(lambda p: (np.abs(p[:,0]) < .007) & (p[:,2] > -.10) & (p[:,1] < 0), C(190,104,92), TG), at=(.03, -.435, .285), rot=(-10, 0, 0), grain='z', wear=.15)
JOINTS = {'Hips': (0,0,.08), 'Spine': (0,0,.14), 'Chest': (0,0,.20), 'UpperChest': (0,.05,.30), 'Neck': (0,.15,.34), 'Head': (0,.20,.36)}
t.paint(main=[M, color(M)*.80], sub='darkbrown')
AZ = math.radians(62); sm = lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*20); wh = lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05
t.sakka(up, *sakka.join(paper(.02), sm, lambda p: p[:,2], (.11,), wh, w=.058)); t.sakka(low, *sakka.join(paper(0), sm, lambda p: p[:,2], (.14,), wh, w=.052))
t.sakka(base, *sakka.leave('darkbrown', sakka.end(2, .035, seed=4))); t.sakka(cap, 'natural'); t.sakka(han, 'darkbrown')
import rig; _fr = rig._frame
def frame(*a):      # 前へ倒すと口が閉じすぎて目がべろに当たる。閉じる側だけ小さくし、開く側はそのまま
    L, at = _fr(*a)
    def g(t):
        F = at(t)
        if 'Head' in F: p, y, r = F['Head']; F['Head'] = (p*.25 if p > 0 else p, y*.7, r*.5)
        return F
    return L, g
rig._frame = frame
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='round', joints=JOINTS, amp=dict(head=1, body=.5), bind={low: 'UpperChest', base: 'UpperChest', mouth: 'UpperChest', tongue: 'UpperChest', ton2: 'UpperChest'})
