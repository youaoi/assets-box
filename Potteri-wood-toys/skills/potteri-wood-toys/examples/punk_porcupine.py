# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 鋲だらけのヤマアラシ（ギターテク）。骨タイプ quad。顔レベル3、体レベル5。背中一面の革色のとげは先だけ銀、鼻先は白木
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_porcupine'); ROSE, DEEP = C(196,112,126), C(150,86,97)
body = t.add(ball(.29, .35, .255, 5, k=6), ROSE, at=(0, .14, .355), grain='y', wear=.15)
FC = lambda p: (p[:,1] < 0) & (np.hypot(p[:,0]/.235, (p[:,2]+.07)/.155) < 1)
face = two_tone(FC, 'natural', ROSE)
head = t.add(ball(.315, .31, .25, 3, n=2.15, k=7), face, at=(0, -.15, .60), grain='x', wear=.15)
nose = t.add(ball(.085, .085, .066, 0, n=2.2, k=3), 'natural', at=(0, -.455, .535), grain='x', wear=.15); light(t, nose, .6)
t.add(ball(.040, .026, .028, 0, n=2.2, k=2), 'ink', at=(0, -.53, .562), paint=True)
t.eye(head, .150, .585, .031)
ear = t.add(ball(.062, .036, .058, 0, k=2), DEEP, at=(.265, -.20, .775), rot=(0, 35, 0), mirror=True, wear=.15)
hq, bq = [], []; H = .24
def quill(i, o, d, h, L, m=False):
    q = two_tone(lambda p: p[:,2] > h*.50, SILVER, LEATHER); L += stud(t, i, o, d, .058, h, q, m, aim=(d[0], d[1]+.40, d[2]), seg=6, mid=False, sink=.03, wear=.25)
for y, z, h in ((-.42, 1, .17), (.02, 1, .25), (.50, .95, .28)): quill(head, (0, -.15, .60), (0, y, z), h, hq)
for x, y, z, h in ((.36, -.28, .95, .19), (.52, .18, .90, .26), (.92, .40, .62, .24)): quill(head, (0, -.15, .60), (x, y, z), h, hq, True)
O = (0, .14, .355)
for y, z, h in ((.25, 1, .28), (.80, .95, .30), (1.2, .38, .28)): quill(body, O, (0, y, z), h, bq)
for x, y, z, h in ((.62, .15, .95, .28), (.50, .62, .85, .30), (1.05, .22, .42, .25), (.95, .75, .45, .27), (.55, 1.1, .30, .27), (1.05, .72, -.05, .20)): quill(body, O, (x, y, z), h, bq, True)
light(t, head, .42); light(t, body, .42)
leg = two_tone(lambda p: p[:,2] < -.045, LEATHER, DEEP)
fore = t.add(ball(.092, .10, .115, 0, n=2.8, k=3, seat=.06), leg, at=(.16, -.06, .110), mirror=True, wear=.15); light(t, fore, .5)
hind = t.add(ball(.096, .105, .115, 0, n=2.8, k=3, seat=.06), leg, at=(.165, .31, .110), mirror=True, wear=.15); light(t, hind, .5)
J = quadj(.16, -.06, .165, .31); J.pop('Tail')
t.paint(main=[ROSE], sub=[DEEP])
t.sakka(body, *sakka.join(ROSE, lambda p: p[:,1]+.17+.008*np.sin(p[:,2]*14), Z, (-.06, .06), lambda p: p[:,0] > .03, w=.045))
t.sakka(head, *sakka.join(face, HEADSEAM, Z, (.0, -.12), lambda p: p[:,1] > .02, w=.05))
for i in (fore, hind): t.sakka(i, *sakka.leave(leg, sakka.end(2, -.065)))
t.sakka(ear+1, 'natural')
t.build(OUT, bones='quad', joints=J, amp=dict(head=.7, body=.8), bind={body: 'Spine', **B(bq, 'Spine'), fore: 'LeftUpperArm', hind: 'LeftUpperLeg'})
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), sys.argv[1] if len(sys.argv) > 1 else 'out', 'punk_porcupine'], check=True)
