# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 鋲リストバンドのゴリラ（用心棒）。顔レベル3、体レベル5。骨タイプ stand。床まで届く太い腕、だいだい色の角刈り、鋲の並ぶたすき、銀の鼻輪
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_gorilla'); BLU, ORG = C(110,128,150), C(222,134,66)
SASH = lambda p: np.abs(p[:,2]-.72*p[:,0]+.01) < .052
sash = two_tone(SASH, LEATHER, BLU)
body = t.add(ball(.315, .275, .275, 5, k=7), sash, at=(0, .01, .355), grain='x', wear=.15)
bul = []
for x in (-.19, -.115, -.035, .045, .125, .20): bul += stud(t, body, (x, .01, .355+.72*x-.01), (0, -1, 0), .030, .050)
light(t, body, .32)
FC = lambda p: (p[:,1] < 0) & ((np.hypot((np.abs(p[:,0])-.105)/.115, (p[:,2]-.0)/.092) < 1) | (np.hypot(p[:,0]/.19, (p[:,2]+.115)/.105) < 1))
TOP = lambda p: p[:,2] > .130+.10*np.clip(p[:,1]+.02, 0, 1)-.35*np.clip(p[:,1]-.08, 0, 1)       # 角刈りの生えぎわ
face = lambda p: np.where(FC(p)[:,None], color('natural'), np.where(TOP(p)[:,None], ORG, BLU))
head = t.add(ball(.300, .29, .25, 3, n=2.2, k=7), face, at=(0, -.07, .765), grain='x', wear=.15); light(t, head, .36)
muz = t.add(ball(.150, .085, .090, 0, n=2.3, k=4), 'natural', at=(0, -.345, .672), grain='x', wear=.15); light(t, muz, .55)
nos = t.add(ball(.022, .016, .018, 0, k=2), 'ink', at=(.034, -.428, .702), mirror=True, paint=True)
nr = ring(t, (0, -.438, .660), .036, .012, seg=9, side=4)
t.eye(head, .118, .768, .032)
ear = t.add(ball(.050, .045, .062, 0, k=2), 'natural', at=(.300, -.05, .765), mirror=True, wear=.15)
flat = t.add(rbox(.40, .44, .23, .05, 2), ORG, at=(0, -.050, 1.005), rot=(-6, 0, 0), grain='z', wear=.3); light(t, flat, .8)
arm = t.add(ball(.125, .135, .235, 3, n=2.4, k=4), BLU, at=(.395, -.07, .335), rot=(-6, -12, 0), mirror=True, grain='z', wear=.15); light(t, arm, .5)
wb = []
for s in (1, -1): wb.append(band(t, (s*.412, -.083, .245), .140, .150, .085, [a*s for a in (-25, 30, 85, 140)], rot=(-6, -12*s, 0), r=.030, sh=.055, seg=10))
leg = boots(t, .15, -.03, .12, .15, .088, .5)
t.paint(main=[BLU], sub=[ORG])
t.sakka(body, *sakka.join(sash, lambda p: p[:,0]-.10+.008*np.sin(p[:,2]*22), Z, (-.10,), lambda p: (p[:,1] < 0) & (p[:,2] < .0), w=.055))
t.sakka(head, *sakka.join(face, HEADSEAM, Z, (.05, -.09), lambda p: p[:,1] > 0, w=.062))
t.sakka(arm, *sakka.leave(BLU, sakka.end(2, -.165, seed=6))); t.sakka(leg, *sakka.leave(LEATHER, sakka.end(2, -.018, seed=4)))
t.sakka(flat, mark=sakka.brush()); t.sakka(bul[0], 'natural', wear=.15)
# 腕の付け根は、体に触れている高さに置く。肩の上に置くと、腕を上げた時に体から離れて宙に浮く
t.build(OUT, bones='stand', joints=standj((.31,.40), (.43,.15), -.05, .55, .15), amp=dict(head=.7, body=.8, arm=.75),
        bind={body: 'spine', **B(bul, 'spine'), arm: 'LeftUpperArm', **B(wb[0], 'LeftUpperArm'), **B(wb[1], 'RightUpperArm'), leg: 'LeftLowerLeg'})
