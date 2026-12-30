# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 骨つきフライドチキンのトリ: 骨タイプ stand。レベル5のしずく形のころもに、骨のちょんまげ。小さい翼と、眠そうなまぶた
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_chicken'); K, D = C(196,120,56), C(172,101,46)
crumb = lambda p: np.where((noise(p*15, 21) > .69)[:,None], color(D), color(K))
bm = lathe([(0,0), (.20,.0), (.335,.09), (.395,.24), (.385,.40), (.33,.56), (.235,.71), (.150,.82), (.105,.88), (.0,.89)], 18, 2)
for v in bm.verts:      # ころものでこぼこ
    if .03 < v.co.z < .84: f = 1+.045*math.sin(5*math.atan2(v.co.y, abs(v.co.x))+v.co.z*9)*math.sin(v.co.z*13+1); v.co.x *= f; v.co.y *= f*.95
body = t.add(bm, crumb, at=(0, 0, .11), grain='x', wear=.15)
bone = t.add(tube([(0,0,.88), (0,0,1.0), (0,0,1.10)], [.078, .072, .078], seg=10, n=1), 'natural', wear=.15)
knob = t.add(ball(.092, .088, .092, 0, k=3), 'natural', at=(.066, 0, 1.165), mirror=True, wear=.15)
beak = t.add(ball(.075, .080, .048, 0, n=2.2, k=3), 'yellow', at=(0, -.375, .555), rot=(8, 0, 0), grain='y', wear=.15)
e = t.eye(body, .135, .605, .038)
lid = t.add(ball(.062, .040, .030, 0, k=3), D, at=(.142, -.288, .645), rot=(0, 6, 26), mirror=True, wear=.15)
wing = t.add(ball(.070, .130, .170, 5, n=2.2, k=3), crumb, at=(.405, .0, .40), rot=(-8, -20, 0), mirror=True, wear=.15)
leg = t.add(ball(.110, .155, .070, 0, n=2.7, k=3, seat=.08), 'yellow', at=(.150, -.08, .066), mirror=True, grain='y', wear=.15)
tail = t.add(ball(.10, .09, .10, 0, k=3), crumb, at=(0, .375, .36), wear=.15)
for i in (beak, lid, lid+1): t.eye_on[i] = body
J = {'Hips': (0,0,.17), 'Spine': (0,0,.26), 'Chest': (0,0,.38), 'UpperChest': (0,0,.50), 'Neck': (0,0,.80), 'Head': (0,0,.88),
  'LeftShoulder': (.16,0,.52), 'LeftUpperArm': (.345,0,.53), 'LeftLowerArm': (.405,0,.40), 'LeftHand': (.45,0,.26),
  'LeftUpperLeg': (.15,0,.16), 'LeftLowerLeg': (.15,-.04,.12), 'LeftFoot': (.15,-.06,.05), 'Tail': (0,.32,.36)}
t.paint(main=[K, D], sub='yellow')
t.sakka(body, *sakka.join(crumb, lambda p: p[:,0]+.008*np.sin(p[:,2]*18), lambda p: p[:,2], (.17,), lambda p: (p[:,1] < 0) & (p[:,2] < .38), w=.062))
t.sakka(wing, *sakka.leave(crumb, sakka.end(2, -.075, seed=6))); t.sakka(leg, *sakka.leave('yellow', sakka.end(1, -.118))); t.sakka(tail, 'natural')       # しっぽだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, amp=dict(body=.8, head=.7),
        bind={body: 'round', wing: 'LeftUpperArm', leg: 'LeftLowerLeg', tail: 'Tail'})
