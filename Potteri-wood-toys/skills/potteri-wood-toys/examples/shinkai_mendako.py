# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# メンダコ: 骨タイプ jelly。体レベル5。ぺたんと広がるスカート、耳のようなひれ、離れた目
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('shinkai_mendako'); R, D = 'red', C(176, 80, 60)
cap = t.add(ball(.36, .33, .27, 5, n=2.15, k=8), R, at=(0, 0, .385), grain='x', wear=.15)
def frill(n=8, a=.055):
    bm = lathe([(.02,.30), (.25,.27), (.41,.17), (.525,.065), (.53,.02), (.47,.0), (.02,.0)][::-1], seg=32, n=1)
    for v in bm.verts:
        th = math.atan2(v.co.y, v.co.x); r = math.hypot(v.co.x, v.co.y); w = max(0, (r-.22)/.31); f = 1+a*2*w*math.cos(n*th); v.co.x *= f; v.co.y *= f*.94
    return bm
skirt = t.add(frill(), two_tone(lambda p: p[:,2] < .035, 'natural', D), at=(0, 0, 0), grain='x', wear=.15)
fin = t.add(plate([(-.06,-.05), (-.02,.05), (.08,.10), (.20,.135), (.275,.08), (.255,-.01), (.15,-.065), (.04,-.08)], .10, .03, n=2, seg=1), D, at=(.285, .02, .50), rot=(0, -14, 0), mirror=True, wear=.3)
t.eye(cap, .19, .40, .048)
JOINTS = {'Hips': (0,0,.14), 'UpperChest': (0,0,.24), 'Head': (0,0,.45), 'LeftShoulder': (.1,0,.5), 'LeftUpperArm': (.27,.02,.50), 'LeftLowerArm': (.40,.02,.54), 'LeftHand': (.52,.02,.58),
  'LeftUpperLeg': (.2,.1,.15), 'LeftLowerLeg': (.3,.15,.08), 'LeftFoot': (.4,.2,.03)}
t.paint(main=[R, D])
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える
AZ = math.radians(62)
t.sakka(cap, *sakka.join(R, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*10), lambda p: p[:,2], (.0, .15), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.052))
t.sakka(skirt, *sakka.leave(D, sakka.end(2, .062, a=.016, f=6))); t.sakka(fin, *sakka.leave(D, sakka.end(0, .20, -1)))
t.sakka(fin+1, 'natural')       # 右のひれだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=JOINTS, bind={cap: 'UpperChest', fin: 'LeftUpperArm', skirt: 'Hips'}, amp=dict(kubi=0, arm=.45, body=.6))
