# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ドラムに乗るミミズク（ドラマー）。顔レベル3、体レベル5。骨タイプ bird_perch（枝のかわりに大太鼓）。目のまわりの白塗りと黒いくま取り、長い羽角、両手にばち
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_owl'); TEAL, VIO = C(104,142,142), C(150,92,116)
R0 = .225; X = lambda p: (np.abs(np.abs(p[:,0])-np.abs(p[:,1])) < .030) & (np.hypot(p[:,0], p[:,1]) < .125)
def dc(p):
    r = np.hypot(p[:,0], p[:,1]); f = np.abs(p[:,2]) > .165; c = np.where((f & (r < .190))[:,None], color('natural'), VIO)
    c = np.where((((np.abs(p[:,2]) > .125) & ~(f & (r < .190))))[:,None], SILVER, c); return np.where((f & X(p) & (p[:,2] > 0))[:,None], LEATHER, c)
drum = t.add(lathe([(R0-.03, -.175), (R0+.012, -.170), (R0+.012, -.125), (R0, -.12), (R0, .12), (R0+.012, .125), (R0+.012, .170), (R0-.03, .175)], seg=14, n=1), dc, at=(0, .0, R0+.014), rot=(90, 0, 0), grain='z', wear=.2)
foot = t.add(ball(.045, .12, .045, 0, n=2.6, k=2, seat=.08), LEATHER, at=(.165, -.03, .044), mirror=True, grain='y', wear=.15)
lug = [t.add(cone(.028, .05, 6, False), SILVER, matrix=Matrix.Translation((R0*.98*math.sin(a), y, R0+.014+R0*.98*math.cos(a))) @ Vector((math.sin(a), 0, math.cos(a))).to_track_quat('Z','Y').to_matrix().to_4x4(), mirror=True, wear=.3) for a in (rad(62), rad(100)) for y in (0,)]
zb = .02
toe = t.add(ball(.055, .085, .040, 0, k=2), LEATHER, at=(.095, -.06, .475+zb), mirror=True, wear=.15)
BL = lambda p: (p[:,1] < 0) & ((p[:,0]/.155)**2+((p[:,2]+.03)/.165)**2 < 1)
belly = two_tone(BL, 'natural', TEAL)
body = t.add(ball(.25, .235, .235, 5, k=5), belly, at=(0, .02, .68+zb), rot=(6,0,0), grain='x', wear=.15); light(t, body, .5)
def face(p):       # 白塗り → 黒いくま取り（上下にとがる）→ 黄色い目
    x, z, f = np.abs(p[:,0])-.125, p[:,2]+.02, p[:,1] < 0; c = np.broadcast_to(TEAL, p.shape).copy()
    c[f & (np.hypot(x/.125, (z+.005)/.140) < 1)] = color('natural'); c[f & (np.abs(x)/.052+np.abs(z)/.135 < 1)] = LEATHER; c[f & (np.hypot(x, z) < .058)] = SILVER; return c
head = t.add(ball(.300, .275, .225, 3, n=2.15, k=8), face, at=(0, -.03, 1.00+zb), grain='x', wear=.15); light(t, head, .32)
t.eye(head, .125, .980+zb, .034)
beak = t.add(cone(.046, .085, 6, True), 'natural', at=(0, -.285, .985+zb), rot=(155, 0, 0), wear=.15)
tuft = t.add(tube([(.15,-.04,1.14+zb), (.235,-.03,1.255+zb), (.345,.0,1.35+zb)], [.075, .056, .022], seg=6, n=1), TEAL, mirror=True, grain='z', wear=.15)
wing = t.add(ball(.055, .105, .175, 1, n=2.2, k=3), TEAL, at=(.248, -.01, .69+zb), rot=(-14,-12,0), mirror=True, grain='z', wear=.15); light(t, wing, .7)
stick = t.add(tube([(.275,-.03,.575+zb), (.19,-.33,.615+zb)], [.024, .020], seg=6, n=1), 'natural', mirror=True, grain='y', wear=.15)
tip = t.add(ball(.032, .038, .032, 0, k=2), 'natural', at=(.182, -.355, .620+zb), mirror=True, wear=.15)
tail = t.add(plate([(-.07,.05), (-.085,-.10), (-.05,-.19), (.05,-.19), (.085,-.10), (.07,.05)], .08, .023, n=1, seg=1), TEAL, at=(0, .235, .60+zb), rot=(30,0,0), wear=.15)
z = .49+zb; J = {'Hips': (0,.02,z+.03), 'Spine': (0,.03,z+.11), 'UpperChest': (0,.0,z+.29), 'Neck': (0,-.02,z+.33), 'Head': (0,-.03,z+.36),
  'LeftShoulder': (.12,.0,z+.32), 'LeftUpperArm': (.215,-.01,z+.35), 'LeftLowerArm': (.245,-.01,z+.22), 'LeftHand': (.275,-.03,z+.09), 'LeftUpperLeg': (.095,.0,z+.05), 'LeftLowerLeg': (.095,-.01,z+.02), 'LeftFoot': (.095,-.02,z-.005), 'Tail': (0,.20,.62+zb)}
t.paint(main=[TEAL], sub=[VIO])
t.sakka(body, *sakka.join(belly, MIDSEAM, Z, (-.04,), BL, w=.055, key=VIO))
t.sakka(head, *sakka.join(face, HEADSEAM, Z, (.05, -.08), lambda p: p[:,1] > 0, w=.058))
t.sakka(wing, *sakka.leave(TEAL, sakka.end(2, -.10))); t.sakka(tail, *sakka.leave(TEAL, sakka.end(2, -.13))); t.sakka(drum, mark=sakka.brush())
t.sakka(tuft+1, 'natural', wear=.15)
t.build(OUT, bones='bird_perch', joints=J, amp=dict(head=.8, body=.8), bind={drum: 'Root', foot: 'Root', foot+1: 'Root', **B([i+k for i in lug for k in (0, 1)], 'Root'), toe: 'LeftFoot', body: 'Hips', wing: 'LeftUpperArm', stick: 'LeftUpperArm', tip: 'LeftUpperArm', tail: 'Tail'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), OUT, 'punk_owl'], check=True)
