# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# フクロウナギ: 骨タイプ fish。体より大きい袋の口、鼻先の小さな目、くるんと巻いて先が光る尾
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_fukuro'); B, IN = 'darkbrown', C(180, 92, 84)
def bowl(rx, ry, rz, th=.055, seg=24):
    """上が開いた器。口の袋"""
    a = np.linspace(0, math.pi/2, 7); o = [(math.sin(x), -math.cos(x)) for x in a]
    P = [(r, z*1.) for r, z in o]+[(1, .06), (.95, .09)]+[(r*.88, z*.86) for r, z in reversed(o)]
    bm = lathe([(max(r, .001), z) for r, z in P], seg=seg, n=1)
    for v in bm.verts: v.co.x *= rx*(1-.30*max(0, -v.co.y)**1.5); v.co.y *= ry; v.co.z = max(v.co.z*rz, -rz*.93)
    return bm
inside = two_tone(lambda p: (p[:,0]/.36/(1-.30*np.clip(-p[:,1]/.42, 0, 1)**1.5))**2+(p[:,1]/.46)**2+(p[:,2]/.36)**2 < .86, IN, B)
bag = t.add(bowl(.36, .46, .36), inside, at=(0, -.12, .34), grain='x', wear=.15)
up = ball(.335, .47, .135, 0, n=2.2, k=6)
for v in up.verts: v.co.x *= 1-.42*max(0, -v.co.y/.47)**1.3
lid = t.add(up, two_tone(lambda p: p[:,2] < -.035, IN, B), at=(0, .02, .69), rot=(-36, 0, 0), grain='y', wear=.15)
knob = t.add(ball(.075, .075, .075, 0, k=3), 'natural', at=(.125, -.29, 1.0), mirror=True, wear=.15)
t.eye(knob, .135, 1.0, .044, y=-.29, d=(.35, -.9, .1))
neck = t.add(ball(.265, .25, .285, 3, k=5), B, at=(0, .27, .40), grain='y', wear=.15)
tail = t.add(tube([(0,.38,.33), (0,.55,.20), (0,.72,.17), (0,.86,.27), (0,.86,.44), (0,.74,.52)], [.195, .150, .110, .085, .070, .058], seg=9, n=2), B, grain='y', wear=.15)
L = IN*1.2       # 灯り。口の中と色みをそろえ、色を替えても濁らない
lamp = t.add(ball(.088, .088, .088, 0, k=4), L, at=(0, .69, .52), wear=.15)
fin = t.add(ball(.10, .06, .055, 0, k=3), L, at=(.285, .27, .40), rot=(0, 20, 20), mirror=True, wear=.15)
JOINTS = {'Hips': (0,.25,.30), 'Spine': (0,.20,.32), 'Head': (0,.30,.52), 'LeftShoulder': (.12,.27,.38), 'LeftUpperArm': (.18,.27,.38), 'LeftLowerArm': (.24,.27,.40), 'LeftHand': (.32,.27,.43), 'Tail': (0,.44,.28)}
t.paint(main=B, sub=[IN, L])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
t.sakka(bag, *sakka.join(inside, lambda p: p[:,1]+.04+.008*np.sin(p[:,2]*14), lambda p: p[:,2], (-.20, -.07), lambda p: (p[:,0] > .05) & ((p[:,0]/.36)**2+(p[:,1]/.46)**2+(p[:,2]/.36)**2 > .86), w=.050, line=lambda p: p[:,2]+.285-sakka.wob(p[:,1], 3, .016, 6)))      # 袋の左
t.sakka(neck, mark=sakka.brush()); t.sakka(tail, *sakka.leave(B, sakka.end(2, .095)))
t.sakka(lid, *sakka.join(two_tone(lambda p: p[:,2] < -.035, IN, B), lambda p: p[:,0]+.008*np.sin(p[:,1]*14), lambda p: p[:,1], (.02,), lambda p: p[:,2] > .0, w=.056))      # 上あごの背
t.sakka(fin+1, 'natural')       # 右のひれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='fish', joints=JOINTS, bind={bag: 'Hips', neck: 'Hips', tail: 'Tail', lamp: 'Tail', fin: 'LeftUpperArm'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯（隠れた所の影）を直す（描いた確認の画像は、直す前の絵のまま）
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'shinkai_fukuro'], check=True)
