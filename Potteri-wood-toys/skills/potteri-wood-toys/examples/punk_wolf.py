# SPDX-FileCopyrightText: youaoi
# SPDX-License-Identifier: CC-BY-SA-4.0 OR GPL-3.0-or-later
# 長髪のオオカミ（メタルのボーカル）。顔レベル3、体レベル5。骨タイプ stand。胸まで垂れる金髪、とがった耳、鋲の首輪、左手にマイク
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")]
from punk_parts import *
t = Toy('punk_wolf'); GR, HAIR = C(134,138,146), C(232,184,96)
OV = lambda p: (p[:,1] < 0) & ((p[:,0]/.125)**2+((p[:,2]+.03)/.17)**2 < 1)
tummy = two_tone(OV, 'natural', LEATHER)
body = t.add(ball(.265, .235, .235, 5, k=5), tummy, at=(0, 0, .315), grain='x', wear=.15); light(t, body, .55)
FC = lambda p: (p[:,1] < 0) & (np.hypot((np.abs(p[:,0])-.11)/.15, (p[:,2]+.10)/.115) < 1)
face = two_tone(FC, 'natural', GR)
head = t.add(ball(.335, .31, .27, 3, n=2.2, k=7), face, at=(0, -.05, .725), grain='x', wear=.15); light(t, head, .42)
muz = t.add(ball(.105, .125, .078, 0, n=2.3, k=4), 'natural', at=(0, -.385, .640), grain='y', wear=.15); light(t, muz, .5)
t.add(ball(.044, .030, .031, 0, n=2.2, k=2), 'ink', at=(0, -.500, .678), paint=True)
t.eye(head, .165, .690, .032)
inner = two_tone(lambda p: (p[:,1] < -.02) & (np.abs(p[:,0]) < .055*(1-(p[:,2]+.07)/.17)) & (p[:,2] > -.07), 'natural', GR)
ear = t.add(plate([(-.10,-.10), (.10,-.10), (.085,.03), (.022,.155), (-.022,.155), (-.085,.03)], .10, .028, n=1, seg=1), inner, at=(.200, -.08, 1.035), rot=(0, 16, 0), mirror=True, wear=.15)
side = t.add(tube([(.16,-.20,.965), (.33,-.17,.86), (.385,-.13,.62), (.365,-.17,.40), (.33,-.20,.27)], [.075, .092, .098, .078, .034], seg=7, n=1), HAIR, mirror=True, grain='z', wear=.15)
lock = t.add(tube([(.24,.06,.95), (.36,.06,.82), (.385,.08,.55), (.345,.10,.33), (.30,.11,.19)], [.09, .115, .120, .090, .036], seg=7, n=1), HAIR, mirror=True, grain='z', wear=.15)
back = t.add(ball(.30, .13, .34, 3, n=2.4, k=5), HAIR, at=(0, .235, .660), grain='z', wear=.15); light(t, back, .4)
tips = [t.add(tube([(x,.27,.50), (x*1.1,.29,.34), (x*1.15,.30,.17)], [.10, .085, .034], seg=6, n=1), HAIR, grain='z', wear=.15) for x in (0, .16, -.16)]
light(t, side, .6); light(t, lock, .5)
for i in tips: light(t, i, .55)
top = t.add(ball(.185, .26, .085, 0, n=2.2, k=4), HAIR, at=(.165, .0, .955), rot=(0, 24, 0), mirror=True, grain='y', wear=.15); light(t, top, .4)
col = band(t, (0, -.02, .485), .235, .225, .07, (-50, -25, 0, 25, 50), sh=.055, seg=12)
arm = t.add(ball(.075, .082, .138, 0, n=2.3, k=3), GR, at=(.278, -.09, .375), rot=(-22, -26, 0), mirror=True, grain='z', wear=.15); light(t, arm, .6)
stick = t.add(lathe([(.026, -.11), (.036, .05)], seg=8, n=1), LEATHER, at=(.335, -.215, .315), rot=(28, 10, 0), wear=.2)
mic = t.add(ball(.062, .062, .062, 0, k=3), SILVER, at=(.343, -.258, .395), wear=.3); light(t, mic, .7)
leg = boots(t, ratio=.5)
tail = t.add(ball(.075, .14, .08, 2, k=3), GR, at=(0, .34, .12), rot=(-22, 0, 0), grain='y', wear=.15); light(t, tail, .6)
t.paint(main=[GR], sub=[HAIR])
t.sakka(body, *sakka.join(tummy, MIDSEAM, Z, (-.05,), OV, w=.058, key=HAIR))
t.sakka(back, *sakka.join(HAIR, HEADSEAM, Z, (.09, -.09), lambda p: p[:,1] > 0, w=.062))
t.sakka(side, *sakka.leave(HAIR, sakka.end(2, .36, seed=6))); t.sakka(arm, *sakka.leave(GR, sakka.end(2, -.055, seed=6))); t.sakka(leg, *sakka.leave(LEATHER, sakka.end(2, -.018, seed=4)))
for i in tips: t.sakka(i, *sakka.leave(HAIR, sakka.end(2, .24, seed=5)))
t.sakka(top, mark=sakka.brush()); t.sakka(head, mark=sakka.brush()); t.sakka(ear+1, 'natural')
t.build(OUT, bones='stand', joints=standj(tail=(0,.20,.20)), amp=dict(head=.6, body=.8, arm=.8),
        bind={body: 'spine', arm: 'LeftUpperArm', stick: 'LeftHand', mic: 'LeftHand', leg: 'LeftLowerLeg', tail: 'Hips', **B(col, 'UpperChest')})
if __name__ == '__main__' and not FAST:       # 髪に焼き付いたマイクと尾の影を消す
    import hosen_naoshi; hosen_naoshi.naosu(OUT, 'punk_wolf', [((.332, .411, .238), .24, .9), ((0, .141, -.275), .15, .9)])
if __name__ == '__main__' and not FAST:       # 動くと見える黒い帯を直す
    import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'kage_naoshi.py'), OUT, 'punk_wolf'], check=True)
