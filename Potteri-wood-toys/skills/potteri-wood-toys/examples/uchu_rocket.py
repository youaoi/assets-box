# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ロケットだき虫。寄生体レベル5、ロケットレベル2。骨タイプ stand（ロケットは床、だきつく寄生体が頭、前の触手が腕）
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('uchu_rocket'); W, R, T = 'natural', C(196,88,72), C(112,150,150)
def hull(p): return np.where((p[:,2] < .155)[:, None], color(R), np.where((((p[:,1] < 0) & (np.hypot(p[:,0], p[:,2]-.335) < .062)))[:, None], color('ink')*1.6, color(W)))
body = t.add(lathe([(.150,.045), (.185,.06), (.235,.20), (.245,.36), (.225,.52), (.18,.66)], seg=18, n=1), hull, grain='z', wear=.3)
F = [(.0,.10), (.10,.06), (.185,-.05), (.215,-.17), (.165,-.205), (.06,-.15), (-.02,-.13)]
fins = [t.add(plate(F, .095, .03, n=1, seg=1), R, matrix=Matrix.Rotation(math.radians(a), 4, 'Z') @ place((.175, 0, .205)), wear=.3) for a in (45, 135, 225, 315)]
blob = t.add(ball(.330, .305, .205, 5, k=7), T, at=(0, -.015, .680), grain='x', wear=.15)
t.eye(blob, .165, .645, .038)
nose = t.add(lathe([(.200,.0), (.190,.09), (.135,.215), (.068,.335), (.0,.365)], seg=14, n=1), R, at=(0, -.01, .785), wear=.3)
arm = t.add(tube([(.21,-.15,.58), (.255,-.205,.50), (.245,-.245,.415), (.19,-.27,.365), (.13,-.275,.385)], [.066, .061, .057, .054, .054], seg=6, n=1), T, mirror=True, wear=.15)
side = t.add(tube([(.235,.07,.585), (.295,.09,.49), (.29,.09,.40), (.32,.10,.33), (.385,.115,.305)], [.064, .060, .056, .053, .053], seg=6, n=1), T, mirror=True, wear=.15)
back = t.add(tube([(.09,.21,.585), (.105,.27,.49), (.105,.275,.40), (.13,.30,.32)], [.064, .060, .056, .054], seg=6, n=1), T, mirror=True, wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.24), 'Chest': (0,0,.36), 'UpperChest': (0,0,.46), 'Neck': (0,0,.53), 'Head': (0,0,.56),
  'LeftShoulder': (.10,-.08,.56), 'LeftUpperArm': (.21,-.155,.57), 'LeftLowerArm': (.27,-.22,.46), 'LeftHand': (.20,-.275,.365)}
t.paint(main=T, sub=R)
# 作家性版（_sakka）
t.sakka(blob, *sakka.join(T, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.08), lambda p: p[:,1] > 0, w=.060))       # 後頭部
t.sakka(body, *sakka.join(hull, lambda p: p[:,0]-.110+.005*np.sin(p[:,2]*20), lambda p: p[:,2]-.27, (.0,), lambda p: (p[:,1] < 0) & (p[:,2] > .155), w=.046, key=R))
t.sakka(arm, *sakka.leave(T, lambda p: .075-p[:,0]*0+(np.abs(p[:,0])-.225)+.0*p[:,2]+np.where(p[:,2] > .44, 1, 0)))
for i in (side, back): t.sakka(i, *sakka.leave(T, sakka.end(2, .365)))
t.sakka(nose, mark=sakka.brush(seed=8)); t.sakka(fins[0], 'natural')       # 左前の羽だけ白木
b = {body: 'Hips', arm: 'LeftUpperArm', side: 'Head', back: 'Head', side+1: 'Head', back+1: 'Head', **{f: 'Hips' for f in fins}}
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind=b, amp=dict(head=.35, body=.35, arm=.6, armf=.4, kubi=-4))
