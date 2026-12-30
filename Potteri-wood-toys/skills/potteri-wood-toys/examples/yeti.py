# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# イエティ。顔レベル3、体レベル5。骨タイプ stand。白い毛の大きな体、ぎざぎざの毛並み、青い顔と手足、長く太い腕、短い白木の角
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('yeti')
W, S, B = C(242,234,220), C(218,209,195), 'blue'      # S は毛並みの段
zig = lambda u, n, h: h*(2*np.abs((u*n) % 1-.5))       # 毛先のぎざぎざ 0〜h
around = lambda p: np.arctan2(p[:,0], -p[:,1])/(2*math.pi)+.5
furs = two_tone(lambda p: ((p[:,2]+.02-zig(around(p), 11, .06)) < 0) & ((p[:,2]+.145-zig(around(p)+.045, 11, .06)) > 0), S, W)
body = t.add(ball(.335, .285, .275, 5, k=7), furs, at=(0, .01, .345), grain='x', wear=.15)
def FC(p):
    x, z = p[:,0], p[:,2]+.04      # 下は丸く、上は前髪のぎざぎざ
    return (p[:,1] < 0) & (np.hypot(x/.235, z/.155) < 1) & (z < .058+zig(x+.055, 9, .062))
face = two_tone(FC, B, W)
head = t.add(ball(.345, .305, .265, 3, n=2.25, k=8), face, at=(0, -.05, .765), grain='x', wear=.15)
tuft = [t.add(ball(.072, .085, h, 0, k=3), W, at=(x, -.05, z), rot=(0, r, 0), grain='z', wear=.15) for x, z, h, r in ((-.082, 1.000, .085, -36), (0, 1.015, .108, 0), (.082, 1.000, .085, 36))]
horn = t.add(tube([(-.04,0,-.02), (.045,0,.015), (.075,0,.085)], [.056, .052, .036], seg=8, n=2), 'natural', at=(.275, -.04, .915), mirror=True, grain='z', wear=.15)
t.add(ball(.040, .026, .028, 0, n=2.2, k=2), 'ink', at=(0, -.350, .688), paint=True)
t.eye(head, .128, .730, .031)
HAND = lambda p: p[:,2]+.085-zig(np.arctan2(p[:,0], p[:,1])/(2*math.pi), 6, .05)
fur = two_tone(lambda p: HAND(p) < 0, B, W)
arm = t.add(ball(.100, .108, .205, 0, n=2.3, k=4), fur, at=(.372, -.05, .375), rot=(-8, -18, 0), mirror=True, grain='z', wear=.15)
leg = t.add(ball(.135, .165, .092, 0, n=2.7, k=3, seat=.06), B, at=(.165, -.06, .088), mirror=True, grain='y', wear=.15)
JOINTS = {'Hips': (0,0,.18), 'Spine': (0,0,.25), 'Chest': (0,0,.34), 'UpperChest': (0,0,.43), 'Neck': (0,0,.51), 'Head': (0,0,.54),
  'LeftShoulder': (.14,-.03,.52), 'LeftUpperArm': (.312,-.03,.535), 'LeftLowerArm': (.372,-.05,.375), 'LeftHand': (.42,-.07,.24),
  'LeftUpperLeg': (.165,0,.18), 'LeftLowerLeg': (.165,0,.10), 'LeftFoot': (.165,0,.05)}
t.paint(main=[W, S], sub=B)
# 作家性版（_sakka）: 同じ形のまま、絵だけを変える。白い面なので、蝶は青
sakka.brush.__defaults__ = (None, 5, 2, .055)      # 白い面では筋が濃く見えるので、刷毛目を標準の .085 より薄くする
t.sakka(body, *sakka.join(furs, lambda p: p[:,0]+.008*np.sin(p[:,2]*22), lambda p: p[:,2], (-.03,), lambda p: p[:,1] < 0, w=.066, key=B))
t.sakka(head, *sakka.join(face, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.05, -.10), lambda p: p[:,1] > 0, w=.066, key=B))       # 後頭部
t.sakka(arm, *sakka.leave(fur, sakka.end(2, -.150, seed=6))); t.sakka(leg, *sakka.leave(B, sakka.end(2, -.024, seed=4)))
t.sakka(tuft[1], 'natural')       # まん中の毛だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, ashiura=False, bones='stand', joints=JOINTS, bind={body: 'spine', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'}, amp={'arm': .8})      # 長い腕が速く振れすぎないよう、少し小さく
