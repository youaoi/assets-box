# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 古ばさみの妖怪。レベル0（金物）。骨タイプ stand（刃が足）。持ち手の輪がぎょろ目のめがね、留め金が鼻
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
def eyeball(lid, z, px=0, pz=0, pr=.5, s=0, r=.1):
    """大きな目玉の塗り。白目は白木、まぶたは lid 色で高さ z（半径比）より上。s: まぶたの傾き。px,pz,pr: 黒目の位置と大きさ（半径比）"""
    def f(p):
        x, h = p[:,0]/r, p[:,2]/r; c = np.where((np.hypot(x-px, h-pz) < pr)[:,None] & (p[:,1] < 0)[:,None], color("ink"), color("natural"))
        return np.where(((h > z+s*x) | (p[:,1] > .3*r))[:,None], color(lid), c)
    return f
t = Toy('yokai_hasami'); M = 'blue'
def ring(R, r, a=16, b=8, sx=1., sz=1.):
    """XZ 面の輪"""
    bm = bmesh.new(); V = [[bm.verts.new(((R+r*math.cos(q))*math.cos(u)*sx, r*1.9*math.sin(q), (R+r*math.cos(q))*math.sin(u)*sz)) for q in np.linspace(0, 2*math.pi, b, endpoint=False)] for u in np.linspace(0, 2*math.pi, a, endpoint=False)]
    for i in range(a):
        for j in range(b): bm.faces.new((V[i][j], V[(i+1)%a][j], V[(i+1)%a][(j+1)%b], V[i][(j+1)%b]))
    return bm
hoop = t.add(ring(.165, .072, 16, 7, 1, 1.08), M, at=(.225, 0, .76), rot=(0, 12, 0), mirror=True, grain='x', wear=.2)
eye = t.add(ball(.145, .15, .15, 0, k=4), eyeball(M, .50, -.18, -.12, .44, .30, .145), at=(.225, -.015, .76), mirror=True, grain='x', wear=0)
shank = t.add(tube([(.125,0,.60), (.06,0,.50), (-.02,0,.42)], [.095,.11,.105], seg=8, n=1), M, mirror=True, grain='z', wear=.2)
blade = t.add(plate([(-.115,.21), (.02,.235), (.085,.12), (.085,-.05), (.055,-.20), (.0,-.24), (-.055,-.205), (-.095,-.02)], .25, .04, n=1, seg=1), two_tone(lambda p: p[:,0] < -.035+.12*(p[:,2]+.2), 'natural', 'slate'), at=(.125, 0, .238), rot=(0, -17, 0), mirror=True, grain='z', wear=.3)
nose = t.add(lathe([(.02,0), (.082,0), (.09,.02), (.082,.05), (.02,.06)], seg=14, n=1), 'yellow', at=(0, -.112, .43), rot=(90, 0, 0), grain='x', wear=.15)
back = t.add(lathe([(.02,0), (.082,0), (.09,.02), (.082,.05), (.02,.06)], seg=10, n=1), 'yellow', at=(0, .112, .43), rot=(-90, 0, 0), grain='x', wear=.15)
JOINTS = {'Hips': (0,0,.40), 'Spine': (0,0,.42), 'Chest': (0,0,.44), 'UpperChest': (0,0,.46), 'Neck': (0,0,.48), 'Head': (0,0,.50),
  'LeftUpperLeg': (.03,0,.43), 'LeftLowerLeg': (.05,0,.40), 'LeftFoot': (.18,0,.03)}
t.paint(main=M, sub='slate')
SM = lambda p: p[:,2]-.0+.006*np.sin(p[:,0]*30)
steel = two_tone(lambda p: p[:,0] < -.035+.12*(p[:,2]+.2), 'natural', 'slate')
t.sakka(blade, *sakka.leave(steel, sakka.end(2, -.175, seed=4))); t.sakka(blade, *sakka.join(steel, lambda p: p[:,2]-.055+.006*np.sin(p[:,0]*30), lambda p: p[:,0], (.030,), lambda p: p[:,0] > -.02, w=.045, key='natural', line=sakka.end(2, -.175, seed=4)), only=True)
AN = lambda p: np.arctan2(p[:,2], p[:,0])
t.sakka(hoop, mark=sakka.brush(seed=6)); t.sakka(hoop, *sakka.join(M, lambda p: (AN(p)-1.0)*.17, lambda p: np.hypot(p[:,0], p[:,2])-.17, (.0,), lambda p: np.abs(AN(p)-1.0) < .8, w=.055), only=True)
t.sakka(shank, mark=sakka.brush(seed=8)); t.sakka(nose, 'natural')
t.build(sys.argv[1] if len(sys.argv) > 1 else "out", max_tris=1400, bones='stand', joints=JOINTS, amp=dict(head=.7, body=.7), bind={blade: 'LeftLowerLeg', nose: 'Hips', back: 'Hips'})
