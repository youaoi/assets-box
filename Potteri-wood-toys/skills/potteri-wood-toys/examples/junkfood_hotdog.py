# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# ホットドッグの犬: 骨タイプ quad。顔レベル3。ソーセージの長い胴にパンの上着、ピクルスの耳、背中にマスタード
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts"))
from potteri import *
import sakka
t = Toy('junkfood_hotdog'); S, B = C(192,88,64), C(226,166,100)
body = t.add(tube([(0,-.20,.36), (0,.0,.335), (0,.25,.33), (0,.47,.36)], [.165, .172, .172, .160], seg=12, n=2), S, grain='y', wear=.15)
head = t.add(ball(.275, .325, .245, 3, n=2.15, k=6), S, at=(0, -.35, .60), grain='x', wear=.15)
bun = t.add(ball(.125, .335, .185, 3, n=2.4, k=4), B, at=(.170, .165, .315), rot=(0, 14, 0), mirror=True, grain='y', wear=.15)
mus = t.add(tube([(0,-.10,.515), (.07,-.01,.515), (-.07,.09,.515), (.07,.19,.515), (-.07,.29,.515), (.06,.38,.52), (0,.44,.52)], [.044]*7, seg=6, n=1), 'yellow', grain='y', wear=.15)
PK = two_tone(lambda p: np.hypot(p[:,0], p[:,2]) > .108, 'darkgreen', 'green')
ear = t.add(plate([(.140*math.cos(a), .140*math.sin(a)) for a in np.linspace(0, 2*math.pi, 16, endpoint=False)], .085, .025, n=1, seg=1), PK, at=(.285, -.255, .605), rot=(0, -10, 76), mirror=True, grain='x', wear=.15)
nose = t.add(ball(.050, .034, .036, 0, n=2.2, k=2), 'ink', at=(0, -.672, .590), paint=True)
t.eye(head, .150, .600, .035)
knot = t.add(tube([(0,.60,.40), (0,.665,.45), (0,.70,.53)], [.055, .050, .068], seg=8, n=1), S, wear=.15)
fore = t.add(ball(.085, .095, .115, 0, n=2.8, k=3, seat=.06), S, at=(.135, -.13, .110), mirror=True, wear=.15)
hind = t.add(ball(.085, .095, .115, 0, n=2.8, k=3, seat=.06), S, at=(.135, .44, .110), mirror=True, wear=.15)
J = {'Hips': (0,.42,.30), 'Spine': (0,.38,.30), 'Chest': (0,.10,.33), 'UpperChest': (0,-.12,.38), 'Neck': (0,-.16,.42), 'Head': (0,-.20,.46),
  'LeftShoulder': (.10,-.13,.28), 'LeftUpperArm': (.135,-.13,.20), 'LeftLowerArm': (.135,-.13,.12), 'LeftHand': (.135,-.13,.05),
  'LeftUpperLeg': (.135,.44,.20), 'LeftLowerLeg': (.135,.44,.12), 'LeftFoot': (.135,.44,.05), 'Tail': (0,.58,.38)}
t.paint(main=S, sub=B)
t.sakka(bun, *sakka.join(B, lambda p: p[:,1]+.006*np.sin(p[:,2]*22), lambda p: p[:,2], (.02,), lambda p: p[:,0] > .0, w=.056), only=True)
t.sakka(bun+1, mark=sakka.brush())
t.sakka(head, *sakka.join(S, lambda p: p[:,0]+.010*np.sin(p[:,2]*12), lambda p: p[:,2], (.10, -.04), lambda p: p[:,1] > .02, w=.062))
for i in (fore, hind): t.sakka(i, *sakka.leave(S, sakka.end(2, -.055)))
t.sakka(body, mark=sakka.brush()); t.sakka(knot, *sakka.leave(S, sakka.end(2, .50, -1))); t.sakka(ear+1, 'natural')       # 右の耳だけ白木
t.build(sys.argv[1] if len(sys.argv) > 1 else 'out', max_tris=1400, bones='quad', joints=J, amp=dict(head=.6, body=.6),
        bind={body: 'Spine', bun: 'Spine', bun+1: 'Spine', mus: 'Spine', fore: 'LeftUpperArm', hind: 'LeftUpperLeg', knot: 'Tail'})
