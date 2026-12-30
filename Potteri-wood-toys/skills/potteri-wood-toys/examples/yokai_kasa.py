# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# からかさお化け。体レベル5。骨タイプ stand（足は1本で Hips）。すぼめた傘に大きな一つ目、べろ、一本足に下駄。白い輪は蛇の目、四角はつぎあて
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_kasa'); M = 'purple'
def paper(p):
    a = np.arctan2(p[:,0], -p[:,1]); ring = (p[:,2] > .455) & (p[:,2] < .555)
    rib = np.abs((a/(2*np.pi)*10+.5) % 1-.5) > .47
    c = np.where(ring[:,None], color('natural'), color(M)); c = np.where((rib & ~ring)[:,None], color(M)*.80, c)
    patch = (p[:,1] < 0) & (np.abs(p[:,0]-.215-.12*(p[:,2]-.13)) < .062) & (np.abs(p[:,2]-.10) < .062)
    return np.where(patch[:,None], color('yellow'), c)
def cone(*a, **k):      # すその骨と骨の間を少し持ち上げ、傘のふちらしく波打たせる
    bm = lathe(*a, **k)
    for v in bm.verts:
        if math.hypot(v.co.x, v.co.y) > .22 and v.co.z < .06 and round(math.degrees(math.atan2(v.co.y, v.co.x))/18) % 2 == 0: v.co.z += .045; v.co.x *= .955; v.co.y *= .955
    return bm
body = t.add(cone([(.02,.035), (.25,.03), (.37,.0), (.39,.05), (.355,.20), (.285,.36), (.180,.53), (.085,.65), (.03,.69)], seg=20, n=2), paper, at=(0, 0, .30), grain='z', wear=.15)
eye = t.add(ball(.15, .11, .15, 0, k=5), eyeball(M, .52, 0, -.08, .46, 0, .15), at=(0, -.292, .535), rot=(-12, 0, 0), grain='x', wear=0)
tongue = t.add(plate([(-.062,.05), (.062,.05), (.072,-.08), (.05,-.165), (0,-.19), (-.05,-.165), (-.072,-.08)], .075, .02, n=1, seg=1), 'red', at=(-.03, -.385, .33), rot=(-10, 0, 0), grain='z', wear=.15)
tip = t.add(ball(.062, .062, .075, 0, k=3), 'darkbrown', at=(0, 0, .995), grain='z', wear=.15)
arm = t.add(ball(.052, .056, .115, 0, n=2.3, k=3), 'natural', at=(.395, -.03, .455), rot=(0, -58, 0), mirror=True, grain='z', wear=.15)
leg = t.add(tube([(0,0,.39), (0,0,.24), (0,-.01,.10)], [.085,.085,.095], seg=10, n=1), 'natural', grain='z', wear=.15)
geta = t.add(ball(.165, .225, .05, 0, n=3.2, k=3), 'darkbrown', at=(0, -.05, .125), grain='y', wear=.15)
teeth = [t.add(rbox(.28, .08, .10, .018, 1), 'darkbrown', at=(0, y, .05), grain='x', wear=.3) for y in (-.145, .05)]
JOINTS = {'Hips': (0,0,.16), 'Spine': (0,0,.30), 'Chest': (0,0,.42), 'UpperChest': (0,0,.55), 'Neck': (0,0,.80), 'Head': (0,0,.90),
  'LeftShoulder': (.12,0,.47), 'LeftUpperArm': (.31,-.02,.51), 'LeftLowerArm': (.395,-.03,.455), 'LeftHand': (.48,-.03,.40)}
t.paint(main=[M, color(M)*.80], sub=['darkbrown'])
LN = lambda p: np.where((np.hypot(p[:,0], p[:,1]) < .345) & (p[:,2] < .10), -1, p[:,2]-.055-.022*np.cos(np.arctan2(p[:,1], p[:,0])*10)-sakka.wob(np.arctan2(p[:,1], p[:,0]), 4, .010, 2))      # 裏は全部白木
AZ = math.radians(38)
t.sakka(body, *sakka.join(paper, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.008*np.sin(p[:,2]*20), lambda p: p[:,2], (.30,), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .02, w=.05, key='natural', line=LN))
t.sakka(geta, mark=sakka.brush(seed=7)); t.sakka(teeth[0], *sakka.leave('darkbrown', sakka.end(2, -.015, seed=3))); t.sakka(teeth[1], *sakka.leave('darkbrown', sakka.end(2, -.015, seed=4)))
t.sakka(tip, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(kubi=0, arm=.55, body=.42), bind={body: 'Chest', eye: 'Chest', tongue: 'Chest', tip: 'Chest', arm: 'LeftUpperArm', leg: 'Hips', geta: 'Hips', **{i: 'Hips' for i in teeth}})
