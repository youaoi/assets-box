# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ふてぶてしいバーガー: 骨タイプ stand。上のバンズ（顔）レベル3、下のバンズ レベル3。上のバンズが頭で、うなずくと具がのぞく。垂れたチーズは舌。半分閉じたまぶた
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_burger'); B, L = C(214,142,78), 'green'
SEED = [(-.25,.10), (-.12,.17), (.02,.10), (.15,.18), (.27,.10), (-.02,.22), (-.33,.0), (.36,.01)]
def sesame(p):
    a = np.arctan2(p[:,0], -p[:,1]); z = p[:,2]; r = np.hypot(p[:,0], p[:,1]); k = np.zeros(len(p), bool)
    for i in range(11): q = i*2.4; zz = .10+.105*((i*.618) % 1); k |= (((np.angle(np.exp(1j*(a-q))))*r/.021)**2+((z-zz)/.032)**2 < 1)
    return k
top = two_tone(sesame, 'natural', B)
bun = t.add(ball(.435, .405, .27, 3, n=2.2, k=6, seat=.20), top, at=(0, 0, .80), grain='x', wear=.15)
WV = [((.445+.030*math.cos(a*8))*math.cos(a), (.415+.030*math.cos(a*8))*math.sin(a)) for a in np.linspace(0, 2*math.pi, 32, endpoint=False)]
leaf = t.add(plate(WV, .075, .02, n=1, seg=1), L, at=(0, 0, .625), rot=(90, 0, 0), grain='x', wear=.15)
TG = [(-.16,.045), (.16,.045), (.165,-.03), (.145,-.11), (.09,-.17), (.0,-.195), (-.09,-.17), (-.145,-.11), (-.165,-.03)]
tongue = t.add(plate(TG, .07, .02, n=1, seg=1), 'yellow', at=(.10, -.392, .605), rot=(-6, 0, 12), grain='x', wear=.15)
patty = t.add(ball(.425, .395, .075, 0, n=2.7, k=4), 'darkbrown', at=(0, 0, .535), grain='x', wear=.15)
base = t.add(ball(.395, .365, .165, 3, n=2.5, k=4, seat=.05), B, at=(0, 0, .335), grain='x', wear=.15)
t.eye(bun, .165, .765, .040)
lid = t.add(ball(.074, .046, .032, 0, k=3), C(176,108,56), at=(.165, -.358, .800), rot=(0, -12, 24), mirror=True, wear=.15)
arm = t.add(ball(.075, .085, .135, 0, n=2.3, k=3), B, at=(.425, -.05, .36), rot=(-10, -24, 0), mirror=True, wear=.15)
leg = t.add(ball(.120, .150, .095, 0, n=2.7, k=3, seat=.06), 'brown', at=(.165, -.05, .090), mirror=True, grain='y', wear=.15)
J = {'Hips': (0,0,.18), 'Spine': (0,0,.25), 'Chest': (0,0,.34), 'UpperChest': (0,0,.50), 'Neck': (0,-.12,.62), 'Head': (0,-.12,.66),      # 頭の付け根は前寄り。後ろに置くと、うつむいた時に上のバンズがレタスを突き抜け、目がチーズに隠れる
 
  'LeftShoulder': (.2,-.03,.45), 'LeftUpperArm': (.375,-.03,.46), 'LeftLowerArm': (.425,-.05,.36), 'LeftHand': (.47,-.07,.27),
  'LeftUpperLeg': (.165,0,.18), 'LeftLowerLeg': (.165,0,.11), 'LeftFoot': (.165,0,.05)}
t.paint(main=[B, C(176,108,56)], sub=L)
AZ = math.radians(62)
t.sakka(bun, *sakka.join(top, lambda p: p[:,0]*math.cos(AZ)+p[:,1]*math.sin(AZ)+.010*np.sin(p[:,2]*14), lambda p: p[:,2], (-.03, .12), lambda p: p[:,0]*math.sin(AZ)-p[:,1]*math.cos(AZ) > .05, w=.058))
t.sakka(arm, *sakka.leave(B, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave('brown', sakka.end(2, -.022, seed=4)))
t.sakka(base, *sakka.leave(B, sakka.end(2, -.10))); t.sakka(leaf, mark=sakka.brush()); t.sakka(tongue, 'natural')       # 舌のチーズだけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='stand', joints=J, amp=dict(head=.4, body=.7),
        bind={leaf: 'UpperChest', tongue: 'UpperChest', patty: 'UpperChest', base: 'Chest', arm: 'LeftUpperArm', leg: 'LeftLowerLeg'})
