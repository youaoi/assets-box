# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 白血球: 骨タイプ stand。体レベル3。でこぼこの白い丸が、つかまえた緑のばい菌をぎゅっと抱える。首がないのでまっすぐ
import os, sys; sys.path.insert(0, os.environ.get("POTTERI") or os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('micro_hakkekkyu'); W, W2 = C(232,224,208), C(214,204,188)       # 生成りの白
body = t.add(ball(.405, .360, .360, 3, n=2.1, k=7), W, at=(0, 0, .455), grain='x', wear=.15)
t.eye(body, .165, .560, .036)
for q in t.parts[-2:]:       # 減面で面が動いても縁が埋まらないよう、わずかに浮かせる
    for v in q[0].data.vertices: v.co.y -= .004
bumps = []
for x, y, z, r in ((.0,.02,.80,.150), (.235,-.02,.735,.130), (-.225,.05,.745,.140), (.345,.10,.50,.135), (-.355,.08,.53,.125), (.17,.28,.60,.140), (-.16,.29,.47,.150)):
    bumps.append(t.add(ball(r, r, r*.92, 0, k=3), W, at=(x, y, z), grain='x', wear=.15))
germ = t.add(ball(.165, .105, .098, 0, n=2.5, k=4), 'green', at=(0, -.405, .315), rot=(0, -14, 0), grain='x', wear=.15)       # つかまったばい菌
t.eye(germ, .058, .325, .017, flat=.3)
for q in t.parts[-2:]:       # 減面で面が動いても縁が埋まらないよう、わずかに浮かせる
    for v in q[0].data.vertices: v.co.y -= .004
hair = [t.add(tube([(x, -.405, z), (x*1.25, -.415, z+dz)], [.026, .026], seg=6, n=1), 'darkgreen', wear=.15) for x, z, dz in ((-.075,.38,.085), (.0,.395,.085), (.080,.415,.080))]
arm = t.add(tube([(.315,-.16,.37), (.315,-.36,.335), (.175,-.485,.30)], [.092, .084, .076], seg=8, n=2), W2, mirror=True, wear=.15)
foot = t.add(ball(.135, .155, .075, 0, n=2.5, k=3, seat=.08), W2, at=(.170, -.06, .069), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.14), 'Spine': (0,0,.20), 'Chest': (0,0,.30), 'UpperChest': (0,0,.45), 'Neck': (0,0,.60), 'Head': (0,0,.66),
  'LeftShoulder': (.18,-.05,.38), 'LeftUpperArm': (.30,-.15,.37), 'LeftLowerArm': (.315,-.36,.335), 'LeftHand': (.175,-.485,.30),
  'LeftUpperLeg': (.17,0,.16), 'LeftLowerLeg': (.17,-.02,.11), 'LeftFoot': (.17,-.05,.05)}
t.paint(main=[W, W2], sub=['green', 'darkgreen'])
# 作家性版（_sakka）: 白い塗りなので刷毛目は薄め
t.sakka(body, *sakka.join(W, lambda p: p[:,0]-.0+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.235,), lambda p: (p[:,1] < 0) & (p[:,2] > .15), w=.055, key='green'))
t.sakka(arm, *sakka.leave(W2, sakka.end(1, -.455, 1), ax=1)); t.sakka(foot, *sakka.leave(W2, sakka.end(2, -.030, seed=4)))
t.sakka(bumps[3], 'natural')       # 左のこぶ1つだけ白木
b = {i: 'Chest' for i in [body, germ]+bumps+hair}; b.update({arm: 'Chest', arm+1: 'Chest', foot: 'LeftLowerLeg'})
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400,  bones='stand', joints=JOINTS, bind=b, amp=dict(kubi=0))
