# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 歩く脳みそ。レベル3。骨タイプ jelly。左右2つのふくらみ、うねるしわ（塗り分け）、短い触手8本
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('uchu_nou'); P, D, T = C(216,152,142), C(180,112,106), C(134,104,142)
def folds(p):      # しわ: 波打つ濃い線
    x, y, z = p[:,0], p[:,1], p[:,2]; u = z+.058*np.sin(y*17+1.3)+.035*np.sin(x*23+.6); v = np.abs((u/.125) % 1-.5)
    return np.where(((v < .100) & (z > -.115+.03*np.sin(np.arctan2(y, x)*7)))[:, None], color(D), color(P))
lobe = t.add(ball(.255, .390, .285, 3, n=2.15, k=8, seat=.10), folds, at=(.180, .0, .600), grain='y', wear=.15, mirror=True)
face = t.add(ball(.285, .210, .160, 5, k=5), P, at=(0, -.225, .455), grain='x', wear=.15)
t.eye(face, .150, .445, .036)
bind = {lobe: 'UpperChest', lobe+1: 'UpperChest', face: 'UpperChest'}; legs = []
for a, b in ((24, 'LeftUpperArm'), (72, 'LeftUpperArm'), (118, 'LeftUpperLeg'), (160, 'LeftUpperLeg')):
    s, c = math.sin(math.radians(a)), -math.cos(math.radians(a))
    i = t.add(tube([(.18*s, .17*c, .42), (.25*s, .24*c, .22), (.36*s, .34*c, .065)], [.062, .062, .062], seg=6, n=1), T, mirror=True, wear=.15); bind[i] = b; legs.append(i)
JOINTS = {'Hips': (0,0,.36), 'UpperChest': (0,0,.52), 'Head': (0,0,.72), 'LeftShoulder': (.1,-.1,.42), 'LeftUpperArm': (.13,-.13,.42), 'LeftLowerArm': (.18,-.17,.22), 'LeftHand': (.25,-.24,.03),
  'LeftUpperLeg': (.13,.13,.42), 'LeftLowerLeg': (.18,.17,.22), 'LeftFoot': (.25,.24,.03)}
t.paint(main=[P, D], sub=T)
# 作家性版（_sakka）: 継ぎ目のまわりはしわを抜き、蝶を読みやすくする
seam = lambda p: p[:,1]+.06+.010*np.sin(p[:,2]*10)
calm = lambda p: np.where((np.abs(seam(p)) < .085)[:, None] & (p[:,0] > 0)[:, None], color(P), folds(p))
t.sakka(lobe, *sakka.join(calm, seam, lambda p: p[:,2], (-.03, .115), lambda p: p[:,0] > .03, w=.055), only=True)
t.sakka(lobe+1, mark=sakka.brush(), only=True); t.sakka(face, mark=sakka.brush(seed=8))
for i in legs: t.sakka(i, *sakka.leave(T, sakka.end(2, .070)))
t.sakka(legs[1]+1, 'natural', only=True)       # 右の足を1本だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='jelly', joints=JOINTS, bind=bind)
